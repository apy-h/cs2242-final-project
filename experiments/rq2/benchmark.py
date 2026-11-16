"""
RQ2 benchmark: run Default, MILP, HotCRP, PLRA, PM-Q, PM-E and RAMP on the empirical datasets (AAMAS 2015 = bids,
ICLR 2018 = text) and on synthetic instances under each similarity generation model (text, bids,
mixed), with synthetic metadata attached, and score them all with benchMetrics.

Randomized methods (PLRA, PM-Q, PM-E, RAMP) are run at each cap Q and scored on BVN draws: PLRA and PM
with plain dependent rounding (PM/python has no sampler), RAMP with its own sampler mode (bvn.cpp --optimize-sampling, as
in RAMP/ramp/config.yaml). Default, MILP and HotCRP are deterministic.

Writes one row per (instance, method, Q) to <out>/benchmark.csv; report.py summarizes it.

Run from the repo root (needs Gurobi, `make -C RAMP/common`, and .venv-milp for MILP):
    .venv/bin/python experiments/rq2/benchmark.py --quick
    .venv/bin/python experiments/rq2/benchmark.py --out experiments/rq2/results/main
"""

import argparse
import csv
import json
import time
from pathlib import Path

import rq2Paths  # noqa: F401
from benchInstance import attachMetadata, loadPmDataset
from benchMetrics import METRICS, DrawMetrics, exactMetrics
from bvnSampler import BvnSampler
from methods import runDefault, runHotcrp, runMilp, runPlra, runPme, runPmq, runRamp
from pmBridge import runPm
from similarityModels import SIMILARITY_MODELS, generateBenchInstance

FIELDS = ["instance", "source", "similarityModel", "seed", "numPapers", "numReviewers", "method", "maxprob",
          "seconds", "draws"] + list(METRICS)
METHODS = ("Default", "PLRA", "PM", "PME", "RAMP", "MILP", "HotCRP")  # PM = PM-Q, PME = PM-E


def instances(args):
    """Synthetic instances first (small and fast), then the real datasets."""
    for model in args.syntheticModels:
        for seed in range(args.seed, args.seed + args.seeds):
            yield "synthetic", generateBenchInstance(model, numPapers=args.papers, numReviewers=args.reviewers,
                                                     seed=seed), args.samples
    for name in args.datasets:
        yield "real", attachMetadata(loadPmDataset(name), seed=args.seed), args.realSamples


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
    row.update(draws.means(), draws=draws.count)
    return row


def runInstance(args, source, instance, numDraws, writer):
    noConflicts = instance.trueSimilarity.copy()
    noConflicts[instance.conflicts()] = 0.0
    optimalTrueQuality = float((instance.trueSimilarity
                                * runPm("PLRA", noConflicts, instance.ellp, instance.ellr, 1.0)).sum())
    default = runDefault(instance)
    defaultReportedQuality = float((instance.similarity * default.x).sum())
    base = {"instance": instance.name, "source": source, "similarityModel": instance.similarityModel,
            "seed": args.seed if source == "real" else int(instance.name.rsplit("-", 1)[1]),
            "numPapers": instance.numPapers, "numReviewers": instance.numReviewers}

    def emit(result, optimizeSampling=False):
        row = scoreRun(instance, result, numDraws, defaultReportedQuality, optimalTrueQuality, optimizeSampling)
        writer.writerow({**base, **row})
        print(f"  {instance.name}: {result.method} Q={result.maxprob} ({result.seconds:.1f}s) "
              f"trueQuality={row['trueQuality']:.3f}", flush=True)

    if "Default" in args.methods:
        emit(default)
    for maxprob in args.maxprobs:
        if "PLRA" in args.methods:
            emit(runPlra(instance, maxprob))
        if "PM" in args.methods:
            emit(runPmq(instance, maxprob, beta=args.beta))
        if "PME" in args.methods:
            emit(runPme(instance, maxprob, alpha=args.alpha))
        if "RAMP" in args.methods:
            emit(runRamp(instance, maxprob), optimizeSampling=True)
    if "MILP" in args.methods:
        emit(runMilp(instance, maxIter=args.milpMaxIter))
    if "HotCRP" in args.methods:
        emit(runHotcrp(instance, seed=args.seed))


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "main")
    parser.add_argument("--datasets", nargs="*", default=["aamas2015", "iclr2018"])
    parser.add_argument("--synthetic-models", dest="syntheticModels", nargs="*", default=list(SIMILARITY_MODELS),
                        choices=SIMILARITY_MODELS)
    parser.add_argument("--seeds", type=int, default=3, help="synthetic instances per similarity model")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=200)
    parser.add_argument("--reviewers", type=int, default=120)
    parser.add_argument("--methods", nargs="+", default=list(METHODS), choices=METHODS)
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.5, 0.9])
    parser.add_argument("--beta", type=float, default=0.5, help="PM-Q beta (PM paper default)")
    parser.add_argument("--alpha", type=float, default=1.0,
                        help="PM-E alpha (gives about PM-Q beta = 0.5's quality on the real data, see RQ1)")
    parser.add_argument("--samples", type=int, default=100, help="BVN draws per randomized synthetic run")
    parser.add_argument("--real-samples", dest="realSamples", type=int, default=30,
                        help="BVN draws per randomized run on the (larger) real datasets")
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
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    start = time.time()
    with open(args.out / "benchmark.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for source, instance, numDraws in instances(args):
            print(f"{instance.name} ({instance.numPapers} x {instance.numReviewers}, {instance.similarityModel})",
                  flush=True)
            runInstance(args, source, instance, numDraws, writer)
            handle.flush()
    print(f"wrote {args.out / 'benchmark.csv'} in {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
