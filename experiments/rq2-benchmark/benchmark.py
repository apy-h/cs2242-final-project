"""
RQ2 benchmark: run Default, MILP, HotCRP, PLRA, PM-Q, PM-E and RAMP on the six empirical datasets
(AAMAS 2015/2016 and PrefLib 1-3 = bids, ICLR 2018 = text) and on synthetic instances under each similarity generation model
(text, bids, mixed), with synthetic metadata attached, and score them all with evaluation.BENCHMARK_METRICS.

Randomized methods (PLRA, PM-Q, PM-E, RAMP) are run at each cap Q and scored on BvN draws: PLRA and PM
with plain dependent rounding (PM/python has no sampler), RAMP with its own sampler mode
(bvn.cpp --optimize-sampling, as in RAMP/ramp/config.yaml). Default, MILP and HotCRP are deterministic.

Writes one row per (instance, method, Q) to <out>/benchmark.csv; report.py summarizes it.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, and .venv-milp for MILP). The defaults
reproduce the published run in results/all7:
    .venv/bin/python experiments/rq2-benchmark/benchmark.py --quick
    .venv/bin/python experiments/rq2-benchmark/benchmark.py
"""

import argparse
import csv
import time
from pathlib import Path

import experimentPaths  # noqa: F401
from instances import BENCHMARK_OBSERVATIONS, generateBenchmark, empiricalInstance
from evaluation import BENCHMARK_METRICS, DRAW_METRICS, DrawMetrics, exactMetrics, optimalTrueQuality
from bvnSampler import BvnSampler
from pmDatasets import EMPIRICAL_DATASETS
from methods import METHODS, runDefault, runHotcrp, runMilp, runPlra, runPme, runPmq, runRamp
from reporting import writeConfig

FIELDS = (["instance", "source", "similarityModel", "seed", "numPapers", "numReviewers", "method", "maxprob",
           "seconds", "draws"] + list(BENCHMARK_METRICS) + [f"{k}Se" for k in DRAW_METRICS])


def instances(args):
    """Synthetic instances first (small and fast), then the empirical datasets."""
    for model in args.syntheticModels:
        for seed in range(args.seed, args.seed + args.seeds):
            instance = generateBenchmark(model, numPapers=args.papers, numReviewers=args.reviewers,
                                             seed=seed)
            yield "synthetic", instance, args.samples
    for name in args.datasets:
        yield "empirical", empiricalInstance(name, seed=args.seed), args.empiricalSamples


def scoreRun(instance, result, numDraws, defaultReportedQuality, optimalTrueQuality, optimizeSampling=False):
    row = {"method": result.method, "maxprob": result.maxprob, "seconds": result.seconds,
           **exactMetrics(instance, result.x, defaultReportedQuality, optimalTrueQuality)}
    draws = DrawMetrics(instance)
    if result.maxprob < 1.0:
        sampler = BvnSampler(result.x, instance.ellr, result.maxprob, region=instance.region,
                             coauthorPairs=instance.coauthorPairs, optimizeSampling=optimizeSampling)
        for _ in range(numDraws):
            draws.add(sampler.sample())
    else:
        draws.add(result.x > 0.5)
    row.update(draws.means(), **draws.standardErrors(), draws=draws.count)
    return row


def runInstance(args, source, instance, numDraws, writer):
    bestTrueQuality = optimalTrueQuality(instance)
    default = runDefault(instance)
    defaultReportedQuality = float((instance.similarity * default.x).sum())
    base = {"instance": instance.name, "source": source, "similarityModel": instance.similarityModel,
            "seed": args.seed if source in ("empirical", "real") else int(instance.name.rsplit("-", 1)[1]),
            "numPapers": instance.numPapers, "numReviewers": instance.numReviewers}

    def emit(result, optimizeSampling=False):
        row = scoreRun(instance, result, numDraws, defaultReportedQuality, bestTrueQuality, optimizeSampling)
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
    if "MILP" in args.methods:
        emit(runMilp(instance, maxIter=args.milpMaxIter))
    if "HotCRP" in args.methods:
        emit(runHotcrp(instance, seed=args.seed))


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "all7")
    parser.add_argument("--datasets", nargs="*", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS)
    parser.add_argument("--synthetic-models", dest="syntheticModels", nargs="*",
                        default=list(BENCHMARK_OBSERVATIONS), choices=BENCHMARK_OBSERVATIONS)
    parser.add_argument("--seeds", type=int, default=3, help="synthetic instances per similarity model")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=200)
    parser.add_argument("--reviewers", type=int, default=120)
    parser.add_argument("--methods", nargs="+", default=list(METHODS), choices=METHODS)
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.5, 0.9])
    parser.add_argument("--beta", type=float, default=0.5, help="PM-Q beta (PM paper default)")
    parser.add_argument("--alpha", type=float, default=1.0,
                        help="PM-E alpha (gives about PM-Q beta = 0.5's quality on the empirical data, see RQ1)")
    parser.add_argument("--samples", type=int, default=100, help="BvN draws per randomized synthetic run")
    parser.add_argument("--empirical-samples", dest="empiricalSamples", type=int, default=30,
                        help="BvN draws per randomized run on the (larger) empirical datasets")
    parser.add_argument("--milp-max-iter", dest="milpMaxIter", type=int, default=10,
                        help="MILP row-generation rounds")
    parser.add_argument("--quick", action="store_true", help="tiny smoke run: synthetic only, small")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.seeds, args.papers, args.reviewers = [], 1, 60, 36
        args.samples, args.milpMaxIter = 20, 3
        if args.out == parser.get_default("out"):
            args.out = args.out.parent / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    start = time.time()
    with open(args.out / "benchmark.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for source, instance, numDraws in instances(args):
            print(f"{instance.name} ({instance.numPapers} x {instance.numReviewers}, "
                  f"{instance.similarityModel})", flush=True)
            runInstance(args, source, instance, numDraws, writer)
            handle.flush()
    print(f"wrote {args.out / 'benchmark.csv'} in {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
