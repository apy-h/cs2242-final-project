"""
RQ1 on real data: the same sweep as sweep.py (PLRA over Q, PM-Q over Q x beta, PM-E over Q x alpha, and
the Goodhart programs), run on the real datasets in PM/datasets, using only what those datasets contain.

The datasets and their loads come from experiments/shared/pmDatasets.py. AAMAS 2015 / 2016 and
PrefLib 1-3 are a bid similarity matrix and nothing else; ICLR 2018 is text similarity plus its real
conflicts. PM cannot forbid pairs, so conflicted pairs get similarity 0 and any leftover mass is
reported as conflictMass.

No regions, seniority, authorship or rings exist in these datasets, so the desiderata are
desiderata.REAL_DESIDERATA: quality on the real scores, single-reviewer manipulation gain, coordinated
manipulation by a group of reviewers on one target paper, and reviewer-set predictability.

Run from the repo root (needs Gurobi and `make -C RAMP/common`):
    .venv/bin/python experiments/rq1-correlates/realSweep.py --quick
    .venv/bin/python experiments/rq1-correlates/realSweep.py --out experiments/rq1-correlates/results/real
    .venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/real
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
from goodhart import GOODHART_ALGORITHMS
from pmBridge import pmCorrelates, runPm
from pmDatasets import REAL_DATASETS, loadRealDataset
from reporting import writeConfig
from sweep import configLabel, goodhartFloor, quality, solveConfig, sweepConfigs

FIELDS = (["dataset", "instance", "seed", "maxprob", "algorithm", "param", "label", "reportedQuality"]
          + list(CORRELATES) + ["maxProb"] + list(REAL_DESIDERATA) + ["conflictMass", "solveSeconds"])


def _midRange(values, allowed):
    """Indices in `allowed` whose value is within the 25th-75th percentile of `values`."""
    low, high = np.quantile(values, [0.25, 0.75])
    return np.flatnonzero(allowed & (values >= low) & (values <= high))


def drawTrials(similarity, conflicts, numTrials, numGroupTrials, groupSize, rng):
    """
    Single trials: (paper, [reviewer]) with the paper mid-ranked in that reviewer's own row, as
    syntheticInstance.manipulationTrials. Group trials: a target paper and groupSize reviewers whose
    scores on it are mid-ranked in the paper's column. Conflicted pairs are never chosen.
    """
    numPapers, numReviewers = similarity.shape
    allowed = np.ones(similarity.shape, dtype=bool) if conflicts is None else ~conflicts
    single, group = [], []
    while len(single) < numTrials:
        reviewer = int(rng.integers(numReviewers))
        candidates = _midRange(similarity[:, reviewer], allowed[:, reviewer])
        if candidates.size:
            single.append((int(rng.choice(candidates)), [reviewer]))
    while len(group) < numGroupTrials:
        paper = int(rng.integers(numPapers))
        candidates = _midRange(similarity[paper], allowed[paper])
        if candidates.size >= groupSize:
            group.append((paper, sorted(int(r) for r in rng.choice(candidates, groupSize, replace=False))))
    return single, group


def runDataset(args, index, name, writer):
    similarity, conflicts, ellp, ellr = loadRealDataset(name)
    heavy = name in args.heavyDatasets
    numTrials, numGroupTrials = ((args.heavyTrials, args.heavyTrials) if heavy
                                 else (args.trials, args.groupTrials))
    numSamples = args.heavySamples if heavy else args.samples
    reported = similarity.copy()
    if conflicts is not None:
        reported[conflicts] = 0.0
    instance = SimpleNamespace(ellp=ellp, ellr=ellr)
    single, group = drawTrials(reported, conflicts, numTrials, numGroupTrials, args.groupSize,
                               np.random.default_rng(args.seed + index))
    defaultQuality = quality(reported, runPm("PLRA", reported, ellp, ellr, 1.0))

    def attacked(paper, reviewers):
        s = reported.copy()
        s[paper, reviewers] = 1.0
        return s

    singleInputs = [attacked(p, rs) for p, rs in single]
    groupInputs = [attacked(p, rs) for p, rs in group]
    configs = sweepConfigs(args, skipPme=heavy, skipGoodhart=("maxEntropy",) if heavy else ())

    for maxprob in args.maxprobs:
        plraQuality, plraSingle, plraGroup, goodhartRatio = None, None, None, None
        for algorithm, param in configs:
            floors, singleFloors, groupFloors = None, [None] * len(single), [None] * len(group)
            if algorithm in GOODHART_ALGORITHMS:
                floors = goodhartFloor(goodhartRatio, plraQuality)
                singleFloors = [goodhartFloor(goodhartRatio, q) for q in plraSingle]
                groupFloors = [goodhartFloor(goodhartRatio, q) for q in plraGroup]

            start = time.time()
            x = solveConfig(algorithm, param, reported, instance, maxprob, floors)
            solveSeconds = time.time() - start
            afterSingle = [solveConfig(algorithm, param, s, instance, maxprob, f)
                           for s, f in zip(singleInputs, singleFloors)]
            afterGroup = [solveConfig(algorithm, param, s, instance, maxprob, f)
                          for s, f in zip(groupInputs, groupFloors)]
            if algorithm == "PLRA":
                plraQuality = quality(reported, x)
                plraSingle = [quality(s, y) for s, y in zip(singleInputs, afterSingle)]
                plraGroup = [quality(s, y) for s, y in zip(groupInputs, afterGroup)]
            if algorithm == "PMQ" and param == args.goodhartBeta:
                goodhartRatio = quality(reported, x) / plraQuality

            hits, majorities = [], []
            for (paper, reviewers), y in zip(group, afterGroup):
                draws = BvnSampler(y, ellr, maxprob).sampleMany(args.groupSamples)
                hit, majority = groupHitProbabilities(draws, paper, reviewers, ellp)
                hits.append(hit)
                majorities.append(majority)
            samples = BvnSampler(x, ellr, maxprob).sampleMany(numSamples)
            relativeQuality = quality(reported, x) / defaultQuality
            gains = [y[p, rs[0]] - x[p, rs[0]] for (p, rs), y in zip(single, afterSingle)]
            row = {"dataset": name, "instance": index, "seed": args.seed, "maxprob": maxprob,
                   "algorithm": algorithm, "param": "" if param is None else param,
                   "label": configLabel(algorithm, param),
                   "reportedQuality": relativeQuality, "trueQuality": relativeQuality,
                   **pmCorrelates(x, ellp, ellr),
                   "manipulationGain": float(np.mean(gains)),
                   "groupMass": float(np.mean([y[p, rs].sum() for (p, rs), y in zip(group, afterGroup)])),
                   "groupHitProb": float(np.mean(hits)), "groupMajorityProb": float(np.mean(majorities)),
                   "reviewerSetCollision": reviewerSetCollision(samples),
                   "conflictMass": 0.0 if conflicts is None else float(x[conflicts].sum()),
                   "solveSeconds": solveSeconds}
            writer.writerow({k: row[k] for k in FIELDS})
        print(f"{name} Q={maxprob}: {len(configs)} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "real")
    parser.add_argument("--datasets", nargs="+", default=list(REAL_DATASETS), choices=REAL_DATASETS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.3, 0.5, 0.7, 1.0])
    parser.add_argument("--betas", type=float, nargs="+", default=[0.25, 0.5, 1.0])
    parser.add_argument("--alphas", type=float, nargs="+", default=[1.0, 3.0])
    parser.add_argument("--goodhart", nargs="*", default=list(GOODHART_ALGORITHMS),
                        choices=GOODHART_ALGORITHMS)
    parser.add_argument("--goodhart-beta", dest="goodhartBeta", type=float, default=0.5)
    parser.add_argument("--samples", type=int, default=200, help="BvN draws for reviewer-set predictability")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5, help="coordinated trials")
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100,
                        help="BvN draws per coordinated trial")
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"],
                        help="datasets run without PM-E and maxEntropy, with fewer trials and draws")
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--heavy-samples", dest="heavySamples", type=int, default=100)
    parser.add_argument("--quick", action="store_true", help="smoke run on the two smallest datasets")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.maxprobs = ["preflib1", "preflib2"], [0.5, 1.0]
        args.samples, args.trials, args.groupTrials, args.groupSamples = 30, 2, 2, 30
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "real-quick"
    if args.goodhart and args.goodhartBeta not in args.betas:
        parser.error("--goodhart-beta must be one of --betas")
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "assignments.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for index, name in enumerate(args.datasets):
            runDataset(args, index, name, writer)
            handle.flush()
    print(f"wrote {args.out / 'assignments.csv'}")


if __name__ == "__main__":
    main()
