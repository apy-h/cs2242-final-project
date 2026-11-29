"""
RQ3(a) runtime / accuracy study: for each separable correlate (l2, entropy, support), compare the
exact solve with RAMP's piecewise linearization ("pwl") and PM's network-flow approximation ("flow").
avgMaxProb is included with its exact LP for its runtime.

Instances come from shared/instances.suite, for every kind in --data (default: all three): adversarial,
benchmark (text, bids, mixed) and empirical (the six datasets, or --datasets). --seeds narrows the
synthetic kinds to their first seeds (default: the whole suite). Conflicts are forbidden in every solve.

Reported per (instance, correlate, lambda, method): wall-clock seconds, the exact objective
sum(s x) + lam * G(x) of the returned x, its gap to the best objective found, the correlate value, and
the largest entrywise difference from the exact solution. The "dataset" column is the instance's place in
the shared data order (adversarial, benchmark <model>, or the empirical dataset); older runs called the
synthetic instance "synthetic".

Usage (repo root):
    .venv/bin/python experiments/rq3a-explicit-correlates/approximation.py [--data ...] [--seeds 1] [--datasets ...]
"""

import argparse
import csv
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from instances import KINDS, suite
from explicitCorrelates import METHODS, correlateValue, solveExplicit
from pmBridge import runPm
from pmDatasets import EMPIRICAL_DATASETS
from reporting import writeConfig

FIELDS = ["dataset", "instance", "kind", "similarityModel", "seed", "numPapers", "numReviewers", "correlate",
          "lambdaScale", "lam", "method", "status", "seconds", "objective", "gapToBest",
          "correlateValue", "quality", "maxDiffFromExact"]


def datasetOf(instance):
    """The instance's name in the shared data order: adversarial, benchmark <model>, or the dataset."""
    if instance.kind == "adversarial":
        return "adversarial"
    if instance.kind == "benchmark":
        return f"benchmark {instance.similarityModel}"
    return instance.name


def instances(args):
    """Every instance of the requested kinds, in the suite's order."""
    for kind in args.data:
        yield from suite(kind, seeds=args.seeds, datasets=args.datasets)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "approximation")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS,
                        help="instance kinds (shared/instances.suite)")
    parser.add_argument("--seeds", type=int, help="first N seeds of each synthetic kind (default: the whole suite)")
    parser.add_argument("--datasets", nargs="+", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS,
                        help="which empirical datasets")
    parser.add_argument("--lambda-scales", dest="lambdaScales", type=float, nargs="+", default=[0.1, 0.5])
    parser.add_argument("--maxprob", type=float, default=1.0)
    parser.add_argument("--time-limit", dest="timeLimit", type=float, default=600,
                        help="Gurobi time limit per solve (seconds); the support MIP may hit it")
    parser.add_argument("--skip", nargs="*", default=[],
                        help="instance:correlate:method triples to skip, e.g. iclr2018:entropy:exact")
    return parser.parse_args(argv)


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "approximation.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for instance in instances(args):
            name, ellp, ellr, conflicts = instance.name, instance.ellp, instance.ellr, instance.conflicts()
            similarity = np.where(conflicts, 0.0, instance.similarity)
            default = runPm("PLRA", similarity, ellp, ellr, 1.0)
            scale = float((similarity * default).sum() / default.sum())
            for correlate, methods in METHODS.items():
                for lambdaScale in args.lambdaScales:
                    lam = lambdaScale * scale
                    results = {}
                    for method in methods:
                        if f"{name}:{correlate}:{method}" in args.skip:
                            continue
                        x, info = solveExplicit(correlate, similarity, ellp, ellr, args.maxprob, lam, method,
                                                conflicts, timeLimit=args.timeLimit)
                        results[method] = (x, info)
                        print(f"{name} {correlate} lam={lambdaScale:g} {method}: {info['seconds']:.1f}s "
                              f"objective={info['objective']:.4f}", flush=True)
                    best = max(info["objective"] for _, info in results.values())
                    exact = results.get("exact", (None,))[0]
                    for method, (x, info) in results.items():
                        writer.writerow({
                            "dataset": datasetOf(instance), "instance": name, "kind": instance.kind,
                            "similarityModel": instance.similarityModel, "seed": instance.seed,
                            "numPapers": similarity.shape[0], "numReviewers": similarity.shape[1],
                            "correlate": correlate, "lambdaScale": lambdaScale, "lam": lam, "method": method,
                            "status": info["status"], "seconds": info["seconds"], "objective": info["objective"],
                            "gapToBest": (best - info["objective"]) / abs(best),
                            "correlateValue": correlateValue(correlate, x),
                            "quality": float((similarity * x).sum() / (similarity * default).sum()),
                            "maxDiffFromExact": "" if exact is None else float(np.abs(x - exact).max())})
                    handle.flush()
    print(f"wrote {args.out / 'approximation.csv'}")


if __name__ == "__main__":
    main()
