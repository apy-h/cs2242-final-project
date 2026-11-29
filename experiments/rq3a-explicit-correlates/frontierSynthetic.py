"""
RQ3(a) frontier sweep: does explicitly optimizing a PM correlate beat PM's implicit formulation?

On RQ1's synthetic adversarial instances (experiments/rq1-correlates/instanceSynthetic.py), each method family
is swept over its knob to trace a quality-vs-randomness frontier:
- PLRA over the cap Q; PM-Q over beta; PM-E over alpha (PM/python/algorithms.py, unmodified)
- explicit avgMaxProb / l2 / entropy / support over lambda (explicitCorrelates.py), with
  lambda = lambdaScale * (mean reported similarity of Default's assignment)
Every assignment gets PM's correlates and RQ1's ground-truth desiderata (BVN draws, manipulation
re-solves). analyzeFrontier.py then compares families at matched true quality.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, `make -C experiments/rq3a-explicit-correlates`):
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierSynthetic.py --quick
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierSynthetic.py --out experiments/rq3a-explicit-correlates/results/frontier-synthetic
"""

import argparse
import csv
import time
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from bvnSampler import BvnSampler
from desiderata import CORRELATES as RQ1_CORRELATES
from assignmentMetrics import withMonteCarloSe
from desiderata import DESIDERATA, SAMPLED, exactDesiderata, sampledDesiderata
from families import addFamilyArguments, configs, solve
from instanceSynthetic import generateInstance, manipulationTrials
from pmBridge import pmCorrelates, runPm
from reporting import writeConfig

FIELDS = (["instance", "seed", "family", "param", "maxprob", "reportedQuality"]
          + list(RQ1_CORRELATES) + ["maxProb"] + list(DESIDERATA) + ["conflictMass", "seconds"]
          + [f"{k}Se" for k in SAMPLED])


def runInstance(args, index, writer):
    seed = args.seed + index
    instance = generateInstance(numPapers=args.papers, numReviewers=args.reviewers, seed=seed)
    trials = manipulationTrials(instance, args.trials, np.random.default_rng(seed + 10_000))
    reported, conflicts = instance.reportedSimilarity, instance.conflicts()
    optimalTrueQuality = float((instance.trueSimilarity
                                * runPm("PLRA", instance.trueSimilarity, instance.ellp, instance.ellr, 1.0)).sum())
    default = runPm("PLRA", reported, instance.ellp, instance.ellr, 1.0)
    defaultQuality = float((reported * default).sum())
    scale = defaultQuality / default.sum()  # mean reported similarity of Default's assigned pairs
    manipulated = []
    for paper, reviewer in trials:
        s = reported.copy()
        s[paper, reviewer] = 1.0
        manipulated.append(s)

    for family, param in configs(args):
        start = time.time()
        x, maxprob = solve(family, param, reported, instance, args, scale, conflicts)
        seconds = time.time() - start
        gains = [solve(family, param, s, instance, args, scale, conflicts)[0][p, r] - x[p, r]
                 for (p, r), s in zip(trials, manipulated)]
        samples = BvnSampler(x, instance.ellr, maxprob).sampleMany(args.samples)
        row = {"instance": index, "seed": seed, "family": family, "param": param, "maxprob": maxprob,
               "reportedQuality": float((reported * x).sum()) / defaultQuality,
               **pmCorrelates(x, instance.ellp, instance.ellr),
               **exactDesiderata(instance, x, optimalTrueQuality), **withMonteCarloSe(samples, lambda s: sampledDesiderata(instance, s)),
               "manipulationGain": float(np.mean(gains)), "seconds": seconds}
        writer.writerow({k: row[k] for k in FIELDS})
    print(f"instance {index} (seed {seed}): {len(configs(args))} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "frontier-synthetic")
    parser.add_argument("--instances", type=int, default=10)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=100)
    parser.add_argument("--reviewers", type=int, default=60)
    addFamilyArguments(parser)
    parser.add_argument("--samples", type=int, default=200)
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.instances, args.papers, args.reviewers, args.samples, args.trials = 2, 40, 24, 40, 2
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "frontier-synthetic-quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "frontier.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for index in range(args.instances):
            runInstance(args, index, writer)
            handle.flush()
    print(f"wrote {args.out / 'frontier.csv'}")


if __name__ == "__main__":
    main()
