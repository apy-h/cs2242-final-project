"""
RQ3(a) frontier on empirical data: the same family sweep as frontierSynthetic.py (PLRA over Q, PM-Q over beta, PM-E over
alpha, and the explicit-correlate programs over lambda), on the empirical datasets in PM/datasets.

The empirical datasets have no planted rings, regions or seniority, so every assignment is scored on RQ1's
evaluation.ATTACK_DESIDERATA, computed as in experiments/rq1-correlates/sweepEmpirical.py:
- quality on the real scores;
- single-reviewer manipulation gain;
- coordinated manipulation by a group of reviewers on one target paper (groupMass, groupHitProb,
  groupMajorityProb, from BvN draws);
- reviewer-set predictability (reviewerSetCollision).
trueQuality = reportedQuality: there is no latent similarity. Each dataset is one "instance".
analyzeFrontier.py reports each dataset separately.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, `make -C experiments/rq3a-explicit-correlates`):
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierEmpirical.py --quick
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierEmpirical.py --out experiments/rq3a-explicit-correlates/results/frontier-empirical
    .venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-empirical
"""

import argparse
import csv
import time
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from bvnSampler import BvnSampler
from assignmentMetrics import groupHitProbabilities, meanOfProportionsSe, reviewerSetCollision, withMonteCarloSe
from evaluation import ATTACK_DESIDERATA, ATTACK_SAMPLED, CORRELATES
from families import addFamilyArguments, configs, solve
from pmBridge import pmCorrelates, runPm
from instances import empiricalInstance
from pmDatasets import EMPIRICAL_DATASETS
from attackTrials import drawTrials
from reporting import writeConfig

FIELDS = (["dataset", "instance", "seed", "family", "param", "maxprob", "reportedQuality"]
          + list(CORRELATES) + ["maxProb"] + list(ATTACK_DESIDERATA) + ["conflictMass", "seconds"]
          + [f"{k}Se" for k in ATTACK_SAMPLED])


def runDataset(args, index, name, writer):
    instance = empiricalInstance(name)
    conflicts, ellp, ellr = instance.conflicts(), instance.ellp, instance.ellr
    reported = np.where(conflicts, 0.0, instance.similarity)
    heavy = name in args.heavyDatasets
    numTrials = args.heavyTrials if heavy else args.trials
    numGroupTrials = args.heavyTrials if heavy else args.groupTrials
    single, group = drawTrials(reported, conflicts, numTrials, numGroupTrials, args.groupSize,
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
               "groupHitProbSe": meanOfProportionsSe(hits, args.groupSamples),
               "groupMajorityProbSe": meanOfProportionsSe(majorities, args.groupSamples),
               **withMonteCarloSe(BvnSampler(x, ellr, maxprob).sampleMany(args.samples),
                                  lambda s: {"reviewerSetCollision": reviewerSetCollision(s)}),
               "conflictMass": float(x[conflicts].sum()), "seconds": seconds}
        writer.writerow({k: row[k] for k in FIELDS})
    print(f"{name}: {len(configs(args))} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "frontier-empirical")
    parser.add_argument("--datasets", nargs="+", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS)
    parser.add_argument("--seed", type=int, default=0)
    addFamilyArguments(parser)
    parser.add_argument("--samples", type=int, default=200, help="BvN draws for reviewer-set predictability")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5)
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100)
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"],
                        help="datasets run with --heavy-trials single and group trials (as in RQ1)")
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.samples, args.trials, args.groupTrials, args.groupSamples = ["preflib2"], 30, 1, 1, 20
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "frontier-empirical-quick"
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
