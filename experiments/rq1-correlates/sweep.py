"""
RQ1 sweep: run the PM paper's algorithms (PM/python: PLRA over the cap Q; PM-Q over Q x beta; PM-E
over Q x alpha), plus the Goodhart programs in goodhart.py, on synthetic adversarial instances.
For every assignment it records PM's structural correlates and the ground-truth desiderata.

One row per (instance, Q, algorithm, parameter) goes to <out>/assignments.csv; analyze.py reads it.

Run from the repo root (needs Gurobi and `make -C RAMP/common` for the sampler):
    .venv/bin/python experiments/rq1-correlates/sweep.py --quick      # ~1 minute smoke run
    .venv/bin/python experiments/rq1-correlates/sweep.py --out experiments/rq1-correlates/results/main
"""

import argparse
import csv
import time
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from bvnSampler import BvnSampler
from desiderata import CORRELATES, DESIDERATA, exactDesiderata, sampledDesiderata
from goodhart import GOODHART_ALGORITHMS, runGoodhart
from pmBridge import PM_ALGORITHMS, pmCorrelates, runPm
from reporting import writeConfig
from syntheticInstance import generateInstance, manipulationTrials

FIELDS = (["instance", "seed", "maxprob", "algorithm", "param", "label", "reportedQuality"]
          + list(CORRELATES) + ["maxProb"] + list(DESIDERATA) + ["conflictMass", "solveSeconds"])
# A Goodhart program's quality floor sits this fraction below PM-Q's quality, so solver tolerance cannot
# make the matched program infeasible.
FLOOR_SLACK = 1e-7


def quality(similarity, x):
    return float((similarity * x).sum())


def configLabel(algorithm, param):
    if algorithm == "PMQ":
        return f"PMQ(beta={param:g})"
    if algorithm == "PME":
        return f"PME(alpha={param:g})"
    return algorithm


def sweepConfigs(args, skipPme=False, skipGoodhart=()):
    """(algorithm, param) for PLRA, PM-Q over the betas, PM-E over the alphas, then the Goodhart programs."""
    return ([("PLRA", None)] + [("PMQ", b) for b in args.betas]
            + ([] if skipPme else [("PME", a) for a in args.alphas])
            + [(g, None) for g in args.goodhart if g not in skipGoodhart])


def goodhartFloor(ratio, plraQuality):
    """
    Quality floor matching PM-Q(goodhartBeta): its quality as a fraction of PLRA's at the same Q (ratio),
    applied to PLRA's quality on the same input.
    """
    return ratio * plraQuality * (1 - FLOOR_SLACK)


def solveConfig(algorithm, param, similarity, instance, maxprob, qualityFloor=None):
    """
    PM's algorithms cannot forbid pairs, so conflicted pairs only have similarity 0 there; the Goodhart
    programs forbid them (instance.conflicts()).
    """
    if algorithm in PM_ALGORITHMS:
        return runPm(algorithm, similarity, instance.ellp, instance.ellr, maxprob, param)
    return runGoodhart(algorithm, similarity, instance.ellp, instance.ellr, maxprob, qualityFloor,
                       instance.conflicts())


def runInstance(args, index, writer):
    seed = args.seed + index
    instance = generateInstance(numPapers=args.papers, numReviewers=args.reviewers, numRings=args.rings,
                                ringSize=args.ringSize, noise=args.noise, ellp=args.ellp, ellr=args.ellr,
                                seed=seed)
    trials = manipulationTrials(instance, args.trials, np.random.default_rng(seed + 10_000))
    reported = instance.reportedSimilarity
    optimalTrueQuality = quality(instance.trueSimilarity,
                                 runPm("PLRA", instance.trueSimilarity, instance.ellp, instance.ellr, 1.0))
    defaultReportedQuality = quality(reported, runPm("PLRA", reported, instance.ellp, instance.ellr, 1.0))

    configs = sweepConfigs(args)
    manipulatedSimilarity = []
    for paper, reviewer in trials:
        s = reported.copy()
        s[paper, reviewer] = 1.0  # the manipulator reports maximal similarity on the target paper
        manipulatedSimilarity.append(s)

    for maxprob in args.maxprobs:
        plraQuality, plraManipulatedQuality, goodhartRatio = None, None, None

        for algorithm, param in configs:
            label = configLabel(algorithm, param)
            floor, manipulatedFloors = None, [None] * len(trials)
            if algorithm in GOODHART_ALGORITHMS:
                floor = goodhartFloor(goodhartRatio, plraQuality)
                manipulatedFloors = [goodhartFloor(goodhartRatio, q) for q in plraManipulatedQuality]

            start = time.time()
            x = solveConfig(algorithm, param, reported, instance, maxprob, floor)
            solveSeconds = time.time() - start
            manipulated = [solveConfig(algorithm, param, s, instance, maxprob, f)
                           for s, f in zip(manipulatedSimilarity, manipulatedFloors)]
            gains = [m[paper, reviewer] - x[paper, reviewer]
                     for (paper, reviewer), m in zip(trials, manipulated)]

            if algorithm == "PLRA":
                plraQuality = quality(reported, x)
                plraManipulatedQuality = [quality(s, m) for s, m in zip(manipulatedSimilarity, manipulated)]
            if algorithm == "PMQ" and param == args.goodhartBeta:
                goodhartRatio = quality(reported, x) / plraQuality

            samples = BvnSampler(x, instance.ellr, maxprob).sampleMany(args.samples)
            correlates = pmCorrelates(x, instance.ellp, instance.ellr)
            row = {"instance": index, "seed": seed, "maxprob": maxprob, "algorithm": algorithm,
                   "param": "" if param is None else param, "label": label,
                   "reportedQuality": quality(reported, x) / defaultReportedQuality,
                   **correlates, **exactDesiderata(instance, x, optimalTrueQuality),
                   **sampledDesiderata(instance, samples),
                   "manipulationGain": float(np.mean(gains)) if gains else float("nan"),
                   "solveSeconds": solveSeconds}
            writer.writerow({k: row[k] for k in FIELDS})
        print(f"instance {index} (seed {seed}) Q={maxprob}: {len(configs)} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "main")
    parser.add_argument("--instances", type=int, default=10)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=100)
    parser.add_argument("--reviewers", type=int, default=60)
    parser.add_argument("--ellp", type=int, default=3)
    parser.add_argument("--ellr", type=int, default=6)
    parser.add_argument("--rings", type=int, default=5)
    parser.add_argument("--ring-size", dest="ringSize", type=int, default=3)
    parser.add_argument("--noise", type=float, default=0.05)
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.3, 0.5, 0.7, 1.0])
    parser.add_argument("--betas", type=float, nargs="+", default=[0.25, 0.5, 1.0])
    parser.add_argument("--alphas", type=float, nargs="+", default=[1.0, 3.0])
    parser.add_argument("--goodhart", nargs="*", default=list(GOODHART_ALGORITHMS),
                        choices=GOODHART_ALGORITHMS)
    parser.add_argument("--goodhart-beta", dest="goodhartBeta", type=float, default=0.5,
                        help="Goodhart programs match the reported quality of PMQ with this beta")
    parser.add_argument("--samples", type=int, default=200, help="BvN draws per assignment")
    parser.add_argument("--trials", type=int, default=5, help="manipulation trials per instance")
    parser.add_argument("--quick", action="store_true", help="tiny smoke run")
    args = parser.parse_args(argv)
    if args.quick:
        args.instances, args.papers, args.reviewers, args.samples, args.trials = 2, 40, 24, 50, 2
        args.maxprobs = [0.5, 1.0]
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "quick"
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
        for index in range(args.instances):
            runInstance(args, index, writer)
            handle.flush()
    print(f"wrote {args.out / 'assignments.csv'}")


if __name__ == "__main__":
    main()
