"""
RQ1 on real data: the same sweep as sweep.py (PLRA over Q, PM-Q over Q x beta, PM-E over Q x alpha, and
the Goodhart programs), run on the real datasets in PM/datasets, using only what those datasets contain.

- AAMAS 2015 / 2016 and PrefLib 1-3 (PM/datasets/*.in): a bid similarity matrix, nothing else.
- ICLR 2018 (PM/datasets/iclr2018.in): text similarity, plus the conflict matrix from PLRA's copy
  (PLRA/experiments/data/iclr2018.npz "mask_matrix", 1 = conflict; only that key and
  "similarity_matrix" are read, never the pickled author/paper arrays). PM cannot forbid pairs, so
  conflicted pairs get similarity 0 and leftover mass is reported as conflictMass.
- Loads follow PM/python/classes.py: ellp = 3, ellr = 6, plus 6 for AAMAS, plus 1 for Preflib2.

No regions, seniority, authorship or rings exist in these datasets, so the desiderata are
desiderata.REAL_DESIDERATA: quality on the real scores, single-reviewer manipulation gain, coordinated
manipulation by a group of reviewers on one target paper, and reviewer-set predictability.

Run from the repo root (needs Gurobi and `make -C RAMP/common`):
    .venv/bin/python experiments/rq1/realSweep.py --quick
    .venv/bin/python experiments/rq1/realSweep.py --out experiments/rq1/results/real
    .venv/bin/python experiments/rq1/analyze.py experiments/rq1/results/real
"""

import argparse
import csv
import json
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from bvnSampler import BvnSampler
from desiderata import CORRELATES, REAL_DESIDERATA
from goodhart import GOODHART_ALGORITHMS
from pmBridge import REPO_ROOT, pmCorrelates, runPm
from sweep import configLabel, quality, solveConfig

REAL_DATASETS = ("preflib1", "preflib2", "preflib3", "aamas2016", "aamas2015", "iclr2018")
FIELDS = (["dataset", "instance", "seed", "maxprob", "algorithm", "param", "label", "reportedQuality"]
          + list(CORRELATES) + ["maxProb"] + list(REAL_DESIDERATA) + ["conflictMass", "solveSeconds"])


def loadRealDataset(name):
    """(similarity P x R, conflicts P x R bool or None, ellp, ellr), as PM/python/classes.py reads them."""
    lines = (REPO_ROOT / "PM" / "datasets" / f"{name}.in").read_text().split("\n")
    numPapers, numReviewers = map(int, lines[0].split())
    similarity = np.array([list(map(float, line.split())) for line in lines[1:1 + numPapers]])
    conflicts = None
    if name == "iclr2018":
        with np.load(REPO_ROOT / "PLRA" / "experiments" / "data" / "iclr2018.npz", allow_pickle=False) as data:
            if not np.array_equal(data["similarity_matrix"].T, similarity):
                raise ValueError("PLRA's and PM's ICLR 2018 similarity matrices differ")
            conflicts = data["mask_matrix"].T.astype(bool)
    ellr = 6 + 6 * name.startswith("aamas") + (name == "preflib2")
    return similarity, conflicts, 3, ellr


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
    numTrials, numGroupTrials = (args.heavyTrials, args.heavyTrials) if heavy else (args.trials, args.groupTrials)
    numSamples = args.heavySamples if heavy else args.samples
    reported = similarity.copy()
    if conflicts is not None:
        reported[conflicts] = 0.0
    instance = SimpleNamespace(ellp=ellp, ellr=ellr)
    single, group = drawTrials(reported, conflicts, numTrials, numGroupTrials, args.groupSize,
                               np.random.default_rng(args.seed + index))
    defaultQuality = quality(reported, runPm("PLRA", reported, ellp, ellr, 1.0))
    majority = ellp // 2 + 1

    def attacked(paper, reviewers):
        s = reported.copy()
        s[paper, reviewers] = 1.0
        return s

    singleInputs = [attacked(p, rs) for p, rs in single]
    groupInputs = [attacked(p, rs) for p, rs in group]
    configs = ([("PLRA", None)] + [("PMQ", b) for b in args.betas]
               + ([] if heavy else [("PME", a) for a in args.alphas])
               + [(g, None) for g in args.goodhart if not (heavy and g == "maxEntropy")])

    for maxprob in args.maxprobs:
        plraQuality, plraSingle, plraGroup, goodhartRatio = None, None, None, None
        for algorithm, param in configs:
            floors, singleFloors, groupFloors = None, [None] * len(single), [None] * len(group)
            if algorithm in GOODHART_ALGORITHMS:  # match PMQ(goodhartBeta)'s quality, as sweep.py does
                floors = goodhartRatio * plraQuality * (1 - 1e-7)
                singleFloors = [goodhartRatio * q * (1 - 1e-7) for q in plraSingle]
                groupFloors = [goodhartRatio * q * (1 - 1e-7) for q in plraGroup]

            start = time.time()
            x = solveConfig(algorithm, param, reported, instance, maxprob, floors)
            solveSeconds = time.time() - start
            afterSingle = [solveConfig(algorithm, param, s, instance, maxprob, f) for s, f in zip(singleInputs, singleFloors)]
            afterGroup = [solveConfig(algorithm, param, s, instance, maxprob, f) for s, f in zip(groupInputs, groupFloors)]
            if algorithm == "PLRA":
                plraQuality = quality(reported, x)
                plraSingle = [quality(s, y) for s, y in zip(singleInputs, afterSingle)]
                plraGroup = [quality(s, y) for s, y in zip(groupInputs, afterGroup)]
            if algorithm == "PMQ" and param == args.goodhartBeta:
                goodhartRatio = quality(reported, x) / plraQuality

            hits, majorities = [], []
            for (paper, reviewers), y in zip(group, afterGroup):
                draws = BvnSampler(y, ellr, maxprob).sampleMany(args.groupSamples)[:, paper, reviewers].sum(axis=1)
                hits.append(np.mean(draws >= 1))
                majorities.append(np.mean(draws >= majority))
            samples = BvnSampler(x, ellr, maxprob).sampleMany(numSamples)
            collisions = []
            for paper in range(x.shape[0]):
                _, counts = np.unique(np.packbits(samples[:, paper, :], axis=1), axis=0, return_counts=True)
                collisions.append((counts * (counts - 1)).sum() / (numSamples * (numSamples - 1)))

            relativeQuality = quality(reported, x) / defaultQuality
            row = {"dataset": name, "instance": index, "seed": args.seed, "maxprob": maxprob, "algorithm": algorithm,
                   "param": "" if param is None else param, "label": configLabel(algorithm, param),
                   "reportedQuality": relativeQuality, "trueQuality": relativeQuality,
                   **pmCorrelates(x, ellp, ellr),
                   "manipulationGain": float(np.mean([y[p, rs[0]] - x[p, rs[0]] for (p, rs), y in zip(single, afterSingle)])),
                   "groupMass": float(np.mean([y[p, rs].sum() for (p, rs), y in zip(group, afterGroup)])),
                   "groupHitProb": float(np.mean(hits)), "groupMajorityProb": float(np.mean(majorities)),
                   "reviewerSetCollision": float(np.mean(collisions)),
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
    parser.add_argument("--goodhart", nargs="*", default=list(GOODHART_ALGORITHMS), choices=GOODHART_ALGORITHMS)
    parser.add_argument("--goodhart-beta", dest="goodhartBeta", type=float, default=0.5)
    parser.add_argument("--samples", type=int, default=200, help="BVN draws for reviewer-set predictability")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5, help="coordinated trials")
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100,
                        help="BVN draws per coordinated trial")
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"],
                        help="datasets run without PM-E and maxEntropy, with fewer trials and draws")
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--heavy-samples", dest="heavySamples", type=int, default=100)
    parser.add_argument("--quick", action="store_true", help="smoke run on the two smallest datasets")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.maxprobs, args.samples, args.trials, args.groupTrials = ["preflib1", "preflib2"], [0.5, 1.0], 30, 2, 2
        args.groupSamples = 30
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "real-quick"
    if args.goodhart and args.goodhartBeta not in args.betas:
        parser.error("--goodhart-beta must be one of --betas")
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    with open(args.out / "assignments.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for index, name in enumerate(args.datasets):
            runDataset(args, index, name, writer)
            handle.flush()
    print(f"wrote {args.out / 'assignments.csv'}")


if __name__ == "__main__":
    main()
