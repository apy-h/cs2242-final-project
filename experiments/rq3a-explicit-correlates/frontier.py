"""
RQ3(a) frontier sweep: does explicitly optimizing a PM correlate beat PM's implicit formulation?

On one kind of data, each method family is swept over its knob to trace a quality-vs-randomness frontier:
- PLRA over the cap Q; PM-Q over beta; PM-E over alpha (PM/python/algorithms.py, unmodified);
- explicit avgMaxProb / l2 / entropy / support over lambda (explicitCorrelates.py), with
  lambda = lambdaScale * (mean reported similarity of Default's assignment).
analyzeFrontier.py then compares families at matched true quality.

--data picks the instances (shared/instances.suite): adversarial (planted collusion rings), benchmark
(text, bids, mixed) or empirical (the six datasets). Every kind gets the same desiderata, computed as in
experiments/rq1-correlates/sweep.py (evaluation.py): true and reported quality, conflict mass, an honest
reviewer's manipulation gain, coordinated attacks by a group of reviewers on one target paper
(groupMass / groupHitProb / groupMajorityProb), reviewer-set collision, region diversity and senior
coverage; adversarial instances also get the ring desiderata (colluderMass, ringHitProb,
ringMajorityProb). Quality is judged on the true similarity, which on empirical data is the observed one.

PM cannot forbid pairs, so conflicted pairs get similarity 0 (the explicit programs forbid them) and any
leftover mass is reported as conflictMass. Manipulation trials never use conflicted pairs or, on
adversarial instances, ring members. The --heavy-datasets (ICLR 2018) run fewer trials.

One row per (instance, family, parameter) goes to <out>/frontier.csv.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, `make -C experiments/rq3a-explicit-correlates`):
    .venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data adversarial --quick
    .venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data empirical   # -> results/frontier-empirical
    .venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-empirical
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
from families import addFamilyArguments, configs, solve
from instances import KINDS, suite
from pmBridge import pmCorrelates, runPm
from pmDatasets import EMPIRICAL_DATASETS
from reporting import writeConfig

HERE = Path(__file__).resolve().parent
FIELDS = (["instance", "kind", "similarityModel", "seed", "family", "param", "maxprob", "reportedQuality"]
          + list(CORRELATES) + ["maxProb"] + list(ALL_DESIDERATA) + ["conflictMass", "seconds"]
          + [f"{k}Se" for k in ALL_SAMPLED])


def runInstance(args, index, instance, writer):
    conflicts, ellp, ellr = instance.conflicts(), instance.ellp, instance.ellr
    heavy = instance.name in args.heavyDatasets
    numTrials, numGroupTrials = (args.heavyTrials, args.heavyTrials) if heavy else (args.trials, args.groupTrials)
    reported = np.where(conflicts, 0.0, instance.similarity)  # PM cannot forbid conflicted pairs
    excluded = conflicts.copy()
    excluded[:, sorted(instance.ringReviewers())] = True  # attackers are honest reviewers
    single, group = drawTrials(reported, excluded, numTrials, numGroupTrials, args.groupSize,
                               np.random.default_rng(args.seed + index))
    default = runPm("PLRA", reported, ellp, ellr, 1.0)
    defaultQuality = float((reported * default).sum())
    scale = defaultQuality / default.sum()  # mean reported similarity of Default's assigned pairs
    bestTrueQuality = (defaultQuality if np.array_equal(instance.trueSimilarity, instance.similarity)
                       else optimalTrueQuality(instance))

    def attacked(paper, reviewers):
        s = reported.copy()
        s[paper, reviewers] = 1.0  # the attackers report maximal similarity on the target paper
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
        samples = BvnSampler(x, ellr, maxprob).sampleMany(args.samples)
        row = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
               "seed": instance.seed, "family": family, "param": param, "maxprob": maxprob,
               "reportedQuality": float((reported * x).sum()) / defaultQuality,
               **pmCorrelates(x, ellp, ellr), **exactDesiderata(instance, x, bestTrueQuality),
               **withMonteCarloSe(samples, lambda s: sampledDesiderata(instance, s)),
               "manipulationGain": float(np.mean(gains)), "groupMass": float(np.mean(masses)),
               "groupHitProb": float(np.mean(hits)), "groupMajorityProb": float(np.mean(majorities)),
               "groupHitProbSe": meanOfProportionsSe(hits, args.groupSamples),
               "groupMajorityProbSe": meanOfProportionsSe(majorities, args.groupSamples),
               "seconds": seconds}
        writer.writerow(row)
    print(f"{instance.name}: {len(configs(args))} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data", required=True, choices=KINDS, help="instance kind (shared/instances.suite)")
    parser.add_argument("--out", type=Path, help="default: results/frontier-<data>")
    parser.add_argument("--datasets", nargs="+", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS,
                        help="which empirical datasets")
    parser.add_argument("--seed", type=int, default=0, help="seed of the manipulation trials")
    addFamilyArguments(parser)
    parser.add_argument("--samples", type=int, default=200, help="BvN draws per assignment")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5, help="coordinated trials")
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100,
                        help="BvN draws per coordinated trial")
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"],
                        help="datasets run with --heavy-trials single and group trials (as in RQ1)")
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--quick", action="store_true", help="the quick suite, few trials and draws")
    args = parser.parse_args(argv)
    if args.out is None:
        args.out = HERE / "results" / (f"frontier-{args.data}-quick" if args.quick else f"frontier-{args.data}")
    if args.quick:
        args.samples, args.trials, args.groupTrials, args.groupSamples = 30, 2, 2, 20
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "frontier.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        writer.writeheader()
        for index, instance in enumerate(suite(args.data, quick=args.quick, datasets=args.datasets)):
            runInstance(args, index, instance, writer)
            handle.flush()
    print(f"wrote {args.out / 'frontier.csv'}")


if __name__ == "__main__":
    main()
