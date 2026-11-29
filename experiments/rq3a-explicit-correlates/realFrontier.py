"""
RQ3(a) frontier on real data: the same family sweep as frontier.py (PLRA over Q, PM-Q over beta, PM-E over
alpha, and the explicit-correlate programs over lambda), on the real datasets in PM/datasets.

The real datasets have no planted rings, regions or seniority, so every assignment is scored on RQ1's
desiderata.REAL_DESIDERATA, computed as in experiments/rq1-correlates/realSweep.py:
- quality on the real scores;
- single-reviewer manipulation gain;
- coordinated manipulation by a group of reviewers on one target paper (groupMass, groupHitProb,
  groupMajorityProb, from BvN draws);
- reviewer-set predictability (reviewerSetCollision).
trueQuality = reportedQuality: there is no latent similarity. Each dataset is one "instance".
analyzeFrontier.py reports each dataset separately.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, `make -C experiments/rq3a-explicit-correlates`):
    .venv/bin/python experiments/rq3a-explicit-correlates/realFrontier.py --quick
    .venv/bin/python experiments/rq3a-explicit-correlates/realFrontier.py --out experiments/rq3a-explicit-correlates/results/frontier-real
    .venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-real
"""

import argparse
import csv
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import experimentPaths  # noqa: F401
from bvnSampler import BvnSampler
from desiderata import CORRELATES, REAL_DESIDERATA, groupHitProbabilities, reviewerSetCollision
from frontier import addFamilyArguments, configs, solve
from pmBridge import pmCorrelates, runPm
from pmDatasets import REAL_DATASETS, loadRealDataset
from realSweep import drawTrials
from reporting import writeConfig

FIELDS = (["dataset", "instance", "seed", "family", "param", "maxprob", "reportedQuality"]
          + list(CORRELATES) + ["maxProb"] + list(REAL_DESIDERATA) + ["conflictMass", "seconds"])


def runDataset(args, index, name, writer):
    similarity, conflicts, ellp, ellr = loadRealDataset(name)
    conflicts = np.zeros(similarity.shape, dtype=bool) if conflicts is None else conflicts
    reported = np.where(conflicts, 0.0, similarity)
    instance = SimpleNamespace(ellp=ellp, ellr=ellr)
    single, group = drawTrials(reported, conflicts, args.trials, args.groupTrials, args.groupSize,
                               np.random.default_rng(args.seed + index))
    default = runPm("PLRA", reported, ellp, ellr, 1.0)
    defaultQuality = float((reported * default).sum())
    scale = defaultQuality / default.sum()  # mean reported similarity of Default's assigned pairs

    def attacked(paper, reviewers):
        s = reported.copy()
        s[paper, reviewers] = 1.0
        return s

    for family, param in configs(args):
        start = time.time()
        x, maxprob = solve(family, param, reported, instance, args, scale, conflicts)
        seconds = time.time() - start
        gains = [solve(family, param, attacked(p, rs), instance, args, scale, conflicts)[0][p, rs[0]] - x[p, rs[0]]
                 for p, rs in single]
        masses, hits, majorities = [], [], []
        for paper, reviewers in group:
            y, _ = solve(family, param, attacked(paper, reviewers), instance, args, scale, conflicts)
            hit, majority = groupHitProbabilities(BvnSampler(y, ellr, maxprob).sampleMany(args.groupSamples),
                                                  paper, reviewers, ellp)
            masses.append(y[paper, reviewers].sum())
            hits.append(hit)
            majorities.append(majority)
        relativeQuality = float((reported * x).sum()) / defaultQuality
        row = {"dataset": name, "instance": index, "seed": args.seed, "family": family, "param": param,
               "maxprob": maxprob, "reportedQuality": relativeQuality, "trueQuality": relativeQuality,
               **pmCorrelates(x, ellp, ellr),
               "manipulationGain": float(np.mean(gains)), "groupMass": float(np.mean(masses)),
               "groupHitProb": float(np.mean(hits)), "groupMajorityProb": float(np.mean(majorities)),
               "reviewerSetCollision": reviewerSetCollision(BvnSampler(x, ellr, maxprob).sampleMany(args.samples)),
               "conflictMass": float(x[conflicts].sum()), "seconds": seconds}
        writer.writerow({k: row[k] for k in FIELDS})
    print(f"{name}: {len(configs(args))} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "frontier-real")
    parser.add_argument("--datasets", nargs="+", default=["preflib1", "preflib2", "preflib3"], choices=REAL_DATASETS)
    parser.add_argument("--seed", type=int, default=0)
    addFamilyArguments(parser)
    parser.add_argument("--samples", type=int, default=200, help="BvN draws for reviewer-set predictability")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5)
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.samples, args.trials, args.groupTrials, args.groupSamples = ["preflib2"], 30, 1, 1, 20
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "quick-real"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "frontier.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for index, name in enumerate(args.datasets):
            runDataset(args, index, name, writer)
            handle.flush()
    print(f"wrote {args.out / 'frontier.csv'}")


if __name__ == "__main__":
    main()
