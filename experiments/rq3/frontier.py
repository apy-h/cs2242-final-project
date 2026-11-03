"""
RQ3(a) frontier sweep: does explicitly optimizing a PM correlate beat PM's implicit formulation?

On RQ1's synthetic adversarial instances (experiments/rq1/syntheticInstance.py), each method family
is swept over its knob to trace a quality-vs-randomness frontier:
- PLRA over the cap Q; PM-Q over beta; PM-E over alpha (PM/python/algorithms.py, unmodified)
- explicit avgMaxProb / l2 / entropy / support over lambda (explicitCorrelates.py), with
  lambda = lambdaScale * (mean reported similarity of Default's assignment)
Every assignment gets PM's correlates and RQ1's ground-truth desiderata (BVN draws, manipulation
re-solves). analyzeFrontier.py then compares families at matched true quality.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, `make -C experiments/rq3`):
    .venv/bin/python experiments/rq3/frontier.py --quick
    .venv/bin/python experiments/rq3/frontier.py --out experiments/rq3/results/frontier
"""

import argparse
import csv
import json
import time
from pathlib import Path

import numpy as np

import rq3Paths  # noqa: F401
from bvnSampler import BvnSampler
from desiderata import CORRELATES as RQ1_CORRELATES
from desiderata import DESIDERATA, exactDesiderata, sampledDesiderata
from explicitCorrelates import CORRELATES, solveExplicit
from pmBridge import pmCorrelates, runPm
from syntheticInstance import generateInstance, manipulationTrials

LAMBDA_GRIDS = {
    "avgMaxProb": [0.1, 0.3, 0.6, 1.0, 1.5, 2.0, 3.0],
    "l2": [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.25],
    "entropy": [0.03, 0.06, 0.1, 0.15, 0.2, 0.25, 0.3],
    "support": [0.005, 0.01, 0.02, 0.03, 0.045, 0.06, 0.08],
}
# Default solver per correlate: exact where it is an LP/QP, RAMP's linearization otherwise (the
# network flow reaches the same optimum, see approximation.py).
DEFAULT_METHOD = {"avgMaxProb": "exact", "l2": "exact", "entropy": "pwl", "support": "pwl"}
FIELDS = (["instance", "seed", "family", "param", "maxprob", "reportedQuality"]
          + list(RQ1_CORRELATES) + ["maxProb"] + list(DESIDERATA) + ["conflictMass", "seconds"])


def conflictMask(instance):
    mask = np.zeros(instance.reportedSimilarity.shape, dtype=bool)
    papers = np.flatnonzero(instance.authorOf >= 0)
    mask[papers, instance.authorOf[papers]] = True
    return mask


def configs(args):
    out = [("PLRA", q) for q in args.plraMaxprobs]
    out += [("PMQ", b) for b in args.betas] + [("PME", a) for a in args.alphas]
    out += [(f"explicit-{c}", s) for c in args.correlates for s in LAMBDA_GRIDS[c]]
    return out


def solve(family, param, similarity, instance, args, scale, conflicts):
    """(x, maxprob) for one configuration on the given (possibly manipulated) similarity."""
    if family == "PLRA":
        return runPm("PLRA", similarity, instance.ellp, instance.ellr, param), param
    if family in ("PMQ", "PME"):
        return runPm(family, similarity, instance.ellp, instance.ellr, args.maxprob, param), args.maxprob
    correlate = family.split("-", 1)[1]
    x, _ = solveExplicit(correlate, similarity, instance.ellp, instance.ellr, args.maxprob, param * scale,
                         DEFAULT_METHOD[correlate], conflicts)
    return x, args.maxprob


def runInstance(args, index, writer):
    seed = args.seed + index
    instance = generateInstance(numPapers=args.papers, numReviewers=args.reviewers, seed=seed)
    trials = manipulationTrials(instance, args.trials, np.random.default_rng(seed + 10_000))
    reported, conflicts = instance.reportedSimilarity, conflictMask(instance)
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
               **exactDesiderata(instance, x, optimalTrueQuality), **sampledDesiderata(instance, samples),
               "manipulationGain": float(np.mean(gains)), "seconds": seconds}
        writer.writerow({k: row[k] for k in FIELDS})
    print(f"instance {index} (seed {seed}): {len(configs(args))} configs done", flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "frontier")
    parser.add_argument("--instances", type=int, default=10)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=100)
    parser.add_argument("--reviewers", type=int, default=60)
    parser.add_argument("--maxprob", type=float, default=1.0,
                        help="cap for PM and the explicit programs (PLRA sweeps its own caps)")
    parser.add_argument("--plra-maxprobs", dest="plraMaxprobs", type=float, nargs="+",
                        default=[0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0])
    parser.add_argument("--betas", type=float, nargs="+", default=[0.1, 0.25, 0.5, 0.75, 1.0, 1.5])
    parser.add_argument("--alphas", type=float, nargs="+", default=[0.5, 1.0, 2.0, 3.0, 5.0])
    parser.add_argument("--correlates", nargs="+", default=list(CORRELATES), choices=CORRELATES)
    parser.add_argument("--samples", type=int, default=200)
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.instances, args.papers, args.reviewers, args.samples, args.trials = 2, 40, 24, 40, 2
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    with open(args.out / "frontier.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for index in range(args.instances):
            runInstance(args, index, writer)
            handle.flush()
    print(f"wrote {args.out / 'frontier.csv'}")


if __name__ == "__main__":
    main()
