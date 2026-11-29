"""
RQ1 sweep: run the PM paper's algorithms (PM/python: PLRA over the cap Q, PM-Q over Q x beta, PM-E over
Q x alpha) and the Goodhart programs (goodhart.py) on one kind of data, and record for every assignment
PM's structural correlates and the desiderata.

--data picks the instances (shared/instances.suite): adversarial (planted collusion rings), benchmark
(text, bids, mixed) or empirical (the six datasets). Every kind gets the same desiderata
(evaluation.py): true and reported quality, conflict mass, an honest reviewer's manipulation gain,
coordinated attacks by a group of reviewers on one target paper (groupMass / groupHitProb /
groupMajorityProb), reviewer-set collision, region diversity and senior coverage; adversarial
instances also get the ring desiderata (colluderMass, ringHitProb, ringMajorityProb). Quality is
judged on the true similarity, which on empirical data is the observed one.

PM cannot forbid pairs, so conflicted pairs get similarity 0 (the Goodhart programs forbid them) and any
leftover mass is reported as conflictMass. Manipulation trials never use conflicted pairs or, on
adversarial instances, ring members.

One row per (instance, Q, algorithm, parameter) goes to <out>/assignments.csv; analyze.py reads it.

Run from the repo root (needs Gurobi and `make -C RAMP/common` for the sampler):
    .venv/bin/python experiments/rq1-correlates/sweep.py --data adversarial --quick
    .venv/bin/python experiments/rq1-correlates/sweep.py --data empirical     # -> results/empirical
"""

import argparse
import csv
import time
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from assignmentMetrics import groupHitProbabilities, meanOfProportionsSe, withMonteCarloSe
from attackTrials import drawTrials
from bvnSampler import BvnSampler
from evaluation import ALL_DESIDERATA, ALL_SAMPLED, CORRELATES, exactDesiderata, optimalTrueQuality, sampledDesiderata
from goodhart import GOODHART_ALGORITHMS
from instances import KINDS, suite
from pmBridge import pmCorrelates, runPm
from pmDatasets import EMPIRICAL_DATASETS
from reporting import writeConfig
from sweepSetup import configLabel, goodhartFloor, quality, solveConfig, sweepConfigs

HERE = Path(__file__).resolve().parent
FIELDS = (["instance", "kind", "similarityModel", "seed", "maxprob", "algorithm", "param", "label",
           "reportedQuality"] + list(CORRELATES) + ["maxProb"] + list(ALL_DESIDERATA)
          + ["conflictMass", "solveSeconds"] + [f"{k}Se" for k in ALL_SAMPLED])


def runInstance(args, index, instance, writer):
    conflicts, ellp, ellr = instance.conflicts(), instance.ellp, instance.ellr
    heavy = instance.name in args.heavyDatasets
    numTrials, numGroupTrials = (args.heavyTrials, args.heavyTrials) if heavy else (args.trials, args.groupTrials)
    numSamples = args.heavySamples if heavy else args.samples
    reported = np.where(conflicts, 0.0, instance.similarity)
    excluded = conflicts.copy()
    excluded[:, sorted(instance.ringReviewers())] = True  # attackers are honest reviewers
    single, group = drawTrials(reported, excluded, numTrials, numGroupTrials, args.groupSize,
                               np.random.default_rng(args.seed + index))
    defaultQuality = quality(reported, runPm("PLRA", reported, ellp, ellr, 1.0))
    bestTrueQuality = (defaultQuality if np.array_equal(instance.trueSimilarity, instance.similarity)
                       else optimalTrueQuality(instance))

    def attacked(paper, reviewers):
        s = reported.copy()
        s[paper, reviewers] = 1.0  # the attackers report maximal similarity on the target paper
        return s

    singleInputs = [attacked(p, rs) for p, rs in single]
    groupInputs = [attacked(p, rs) for p, rs in group]
    configs = sweepConfigs(args, skipPme=heavy, skipGoodhart=("maxEntropy",) if heavy else ())

    for maxprob in args.maxprobs:
        plraQuality, plraSingle, plraGroup, goodhartRatio = None, None, None, None
        for algorithm, param in configs:
            floor, singleFloors, groupFloors = None, [None] * len(single), [None] * len(group)
            if algorithm in GOODHART_ALGORITHMS:
                floor = goodhartFloor(goodhartRatio, plraQuality)
                singleFloors = [goodhartFloor(goodhartRatio, q) for q in plraSingle]
                groupFloors = [goodhartFloor(goodhartRatio, q) for q in plraGroup]

            start = time.time()
            x = solveConfig(algorithm, param, reported, instance, maxprob, floor)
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
            row = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
                   "seed": instance.seed, "maxprob": maxprob, "algorithm": algorithm,
                   "param": "" if param is None else param, "label": configLabel(algorithm, param),
                   "reportedQuality": quality(reported, x) / defaultQuality,
                   **pmCorrelates(x, ellp, ellr), **exactDesiderata(instance, x, bestTrueQuality),
                   **withMonteCarloSe(samples, lambda s: sampledDesiderata(instance, s)),
                   "manipulationGain": float(np.mean([y[p, rs[0]] - x[p, rs[0]]
                                                      for (p, rs), y in zip(single, afterSingle)])),
                   "groupMass": float(np.mean([y[p, rs].sum() for (p, rs), y in zip(group, afterGroup)])),
                   "groupHitProb": float(np.mean(hits)), "groupMajorityProb": float(np.mean(majorities)),
                   "groupHitProbSe": meanOfProportionsSe(hits, args.groupSamples),
                   "groupMajorityProbSe": meanOfProportionsSe(majorities, args.groupSamples),
                   "solveSeconds": solveSeconds}
            writer.writerow(row)
        print(f"{instance.name} Q={maxprob}: {len(configs)} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data", required=True, choices=KINDS, help="instance kind (shared/instances.suite)")
    parser.add_argument("--out", type=Path, help="default: results/<data>")
    parser.add_argument("--datasets", nargs="+", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS,
                        help="which empirical datasets")
    parser.add_argument("--seed", type=int, default=0, help="seed of the manipulation trials")
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.3, 0.5, 0.7, 1.0])
    parser.add_argument("--betas", type=float, nargs="+", default=[0.25, 0.5, 1.0])
    parser.add_argument("--alphas", type=float, nargs="+", default=[1.0, 3.0])
    parser.add_argument("--goodhart", nargs="*", default=list(GOODHART_ALGORITHMS), choices=GOODHART_ALGORITHMS)
    parser.add_argument("--goodhart-beta", dest="goodhartBeta", type=float, default=0.5,
                        help="Goodhart programs match the reported quality of PMQ with this beta")
    parser.add_argument("--samples", type=int, default=200, help="BvN draws per assignment")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5, help="coordinated trials")
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100,
                        help="BvN draws per coordinated trial")
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"],
                        help="datasets run without PM-E and maxEntropy, with fewer trials and draws")
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--heavy-samples", dest="heavySamples", type=int, default=100)
    parser.add_argument("--quick", action="store_true", help="the quick suite, two Qs, few trials and draws")
    args = parser.parse_args(argv)
    if args.out is None:
        args.out = HERE / "results" / (f"{args.data}-quick" if args.quick else args.data)
    if args.quick:
        args.maxprobs = [0.5, 1.0]
        args.samples, args.trials, args.groupTrials, args.groupSamples = 30, 2, 2, 30
    if args.goodhart and args.goodhartBeta not in args.betas:
        parser.error("--goodhart-beta must be one of --betas")
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "assignments.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        writer.writeheader()
        for index, instance in enumerate(suite(args.data, quick=args.quick, datasets=args.datasets)):
            runInstance(args, index, instance, writer)
            handle.flush()
    print(f"wrote {args.out / 'assignments.csv'}")


if __name__ == "__main__":
    main()
