"""
RQ2 benchmark: run Default, MILP, HotCRP, PLRA, PM-Q, PM-E and RAMP on the canonical instances of every
kind of data (shared/instances.suite) and score them all with evaluation.BENCHMARK_METRICS.

The kinds (--data):
- adversarial: synthetic, with planted collusion rings (also scored on colluderMass and ringHitProb);
- benchmark: synthetic, observed through each similarity model (text, bids, mixed);
- empirical: the six empirical datasets (AAMAS 2015/2016 and PrefLib 1-3 = bids, ICLR 2018 = text).
Every instance carries the suite's synthetic metadata (ICLR keeps its real conflicts as authorship).

Randomized methods (PLRA, PM-Q, PM-E, RAMP) are run at each cap Q and scored on BvN draws: PLRA and PM
with plain dependent rounding (PM/python has no sampler), RAMP with its own sampler mode
(bvn.cpp --optimize-sampling, as in RAMP/ramp/config.yaml). Default, MILP and HotCRP are deterministic.

FIRM (RQ4's algorithm) runs only when named in --methods (FIRM-PLRA, FIRM-PM-Q, FIRM-RAMP), at each cap Q
as its final pair cap Q0. It samples its own assignments: the per-draw metrics come from as many
independent FIRM runs as the BvN methods get draws, and the exact metrics from their mean. PM's four
correlates are left blank for FIRM: its marginals have no closed form, and an empirical mean over 30-100
draws understates support size and entropy and overstates avgMaxProb.

Writes one row per (instance, method, Q) to <out>/benchmark.csv; report.py summarizes it.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, and .venv-milp for MILP):
    .venv/bin/python experiments/rq2-benchmark/benchmark.py --quick
    .venv/bin/python experiments/rq2-benchmark/benchmark.py [--data adversarial benchmark empirical]
"""

import argparse
import csv
import time
from pathlib import Path

import experimentPaths  # noqa: F401
from instances import KINDS, instanceRng, suite
from evaluation import (BENCHMARK_METRICS, CORRELATES, DRAW_METRICS, DrawMetrics, exactMetrics,
                        optimalTrueQuality)
from bvnSampler import BvnSampler
from pmDatasets import EMPIRICAL_DATASETS
from methods import (ALL_METHODS, FIRM_METHODS, METHODS, runDefault, runFirmMethod, runHotcrp, runMilp,
                     runPlra, runPme, runPmq, runRamp)
from reporting import writeConfig

HERE = Path(__file__).resolve().parent
FIELDS = (["instance", "kind", "similarityModel", "seed", "numPapers", "numReviewers", "method", "maxprob",
           "seconds", "draws"] + list(BENCHMARK_METRICS) + [f"{k}Se" for k in DRAW_METRICS]
          + ["firmC", "firmRho"])


def instances(args):
    """The suite of every kind in --data, in that order."""
    for kind in args.data:
        yield from suite(kind, quick=args.quick, datasets=args.datasets)


def numDraws(args, instance):
    """BvN draws per randomized run: fewer on the (larger) empirical datasets."""
    return args.empiricalSamples if instance.kind == "empirical" else args.samples


def scoreRun(instance, result, numDraws, defaultReportedQuality, optimalTrueQuality, optimizeSampling=False):
    """One CSV row's metrics: exact ones from the marginals, per-draw ones from BvN draws (or the matching)."""
    row = {"method": result.method, "maxprob": result.maxprob, "seconds": result.seconds,
           **exactMetrics(instance, result.x, defaultReportedQuality, optimalTrueQuality)}
    draws = DrawMetrics(instance)
    if result.assignments is not None:  # FIRM: its own runs; correlates of an empirical mean are biased
        row.update({k: "" for k in CORRELATES}, firmC=result.info["c"], firmRho=result.info["rho"])
        for assignment in result.assignments:
            draws.add(assignment)
    elif result.maxprob < 1.0:
        sampler = BvnSampler(result.x, instance.ellr, result.maxprob, region=instance.region,
                             coauthorPairs=instance.coauthorPairs, optimizeSampling=optimizeSampling)
        for _ in range(numDraws):
            draws.add(sampler.sample())
    else:
        draws.add(result.x > 0.5)
    row.update(draws.means(), **draws.standardErrors(), draws=draws.count)
    return row


def runInstance(args, instance, writer):
    """Run every selected method on one instance and write one row per (method, Q)."""
    bestTrueQuality = optimalTrueQuality(instance)
    default = runDefault(instance)
    defaultReportedQuality = float((instance.similarity * default.x).sum())
    base = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
            "seed": instance.seed, "numPapers": instance.numPapers, "numReviewers": instance.numReviewers}
    draws = numDraws(args, instance)

    def emit(result, optimizeSampling=False):
        row = scoreRun(instance, result, draws, defaultReportedQuality, bestTrueQuality, optimizeSampling)
        writer.writerow({**base, **row})
        print(f"  {instance.name}: {result.method} Q={result.maxprob} ({result.seconds:.1f}s) "
              f"trueQuality={row['trueQuality']:.3f}", flush=True)

    if "Default" in args.methods:
        emit(default)
    for maxprob in args.maxprobs:
        if "PLRA" in args.methods:
            emit(runPlra(instance, maxprob))
        if "PM-Q" in args.methods:
            emit(runPmq(instance, maxprob, beta=args.beta))
        if "PM-E" in args.methods:
            emit(runPme(instance, maxprob, alpha=args.alpha))
        if "RAMP" in args.methods:
            emit(runRamp(instance, maxprob), optimizeSampling=True)
        for method in FIRM_METHODS:
            if method in args.methods:
                # This instance's own stream, restarted per (method, Q): every objective faces the same luck.
                emit(runFirmMethod(instance, method, maxprob, draws, instanceRng(args.seed, instance.name),
                                   c=args.firmC, rho=args.firmRho, beta=args.beta,
                                   maxGraphs=args.firmMaxGraphs))
    if "MILP" in args.methods:
        emit(runMilp(instance, maxIter=args.milpMaxIter))
    if "HotCRP" in args.methods:
        emit(runHotcrp(instance, seed=args.seed))


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "all7")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS,
                        help="instance kinds (shared/instances.suite), run in this order")
    parser.add_argument("--datasets", nargs="*", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS,
                        help="empirical datasets (with --data empirical)")
    parser.add_argument("--seed", type=int, default=0, help="seed of HotCRP's tie-breaking shuffle and FIRM's draws")
    parser.add_argument("--methods", nargs="+", default=list(METHODS), choices=ALL_METHODS,
                        help="default: the seven RQ2 methods; FIRM-PLRA, FIRM-PM-Q, FIRM-RAMP on request")
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.5, 0.9])
    parser.add_argument("--beta", type=float, default=0.5, help="PM-Q beta (PM paper default)")
    parser.add_argument("--alpha", type=float, default=1.0,
                        help="PM-E alpha (gives about PM-Q beta = 0.5's quality on the empirical data, see RQ1)")
    parser.add_argument("--samples", type=int, default=100,
                        help="BvN draws per randomized run on synthetic (adversarial, benchmark) instances")
    parser.add_argument("--empirical-samples", dest="empiricalSamples", type=int, default=30,
                        help="BvN draws per randomized run on the (larger) empirical datasets")
    parser.add_argument("--milp-max-iter", dest="milpMaxIter", type=int, default=10,
                        help="MILP row-generation rounds")
    parser.add_argument("--firm-c", dest="firmC", type=int, default=4,
                        help="FIRM oversampling factor (RQ4's c; lowered per instance if needed)")
    parser.add_argument("--firm-rho", dest="firmRho", type=float, default=0.5,
                        help="FIRM capacity derating (RQ4's rho; raised per instance if demand needs it)")
    parser.add_argument("--firm-max-graphs", dest="firmMaxGraphs", type=int, default=50,
                        help="FIRM candidate-graph redraws per run")
    parser.add_argument("--quick", action="store_true",
                        help="the quick suite (one small seed per synthetic setting, PrefLib 1-2), few draws")
    args = parser.parse_args(argv)
    if args.quick:
        args.samples, args.empiricalSamples, args.milpMaxIter = 20, 10, 3
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    start = time.time()
    with open(args.out / "benchmark.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        writer.writeheader()
        for instance in instances(args):
            print(f"{instance.name} ({instance.kind}, {instance.numPapers} x {instance.numReviewers}, "
                  f"{instance.similarityModel})", flush=True)
            runInstance(args, instance, writer)
            handle.flush()
    print(f"wrote {args.out / 'benchmark.csv'} in {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
