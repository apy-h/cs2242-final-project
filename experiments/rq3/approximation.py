"""
RQ3(a) runtime / accuracy study: for each separable correlate (l2, entropy, support), compare the
exact solve with RAMP's piecewise linearization ("pwl") and PM's network-flow approximation ("flow")
on the real datasets (AAMAS 2015, ICLR 2018 from PM/datasets) and a synthetic instance.
avgMaxProb is included with its exact LP for its runtime.

Reported per (dataset, correlate, lambda, method): wall-clock seconds, the exact objective
sum(s x) + lam * G(x) of the returned x, its gap to the best objective found, the correlate value, and
the largest entrywise difference from the exact solution.

Usage (repo root): .venv/bin/python experiments/rq3/approximation.py [--datasets aamas2015 iclr2018]
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

import rq3Paths  # noqa: F401
from benchInstance import loadPmDataset
from explicitCorrelates import METHODS, correlateValue, solveExplicit
from pmBridge import runPm
from syntheticInstance import generateInstance

FIELDS = ["dataset", "numPapers", "numReviewers", "correlate", "lambdaScale", "lam", "method", "status", "seconds",
          "objective", "gapToBest", "correlateValue", "quality", "maxDiffFromExact"]


def datasets(names, seed):
    for name in names:
        if name == "synthetic":
            inst = generateInstance(seed=seed)
            yield name, inst.reportedSimilarity, inst.ellp, inst.ellr
        else:
            inst = loadPmDataset(name)
            yield name, inst.similarity, inst.ellp, inst.ellr


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "results" / "approximation")
    parser.add_argument("--datasets", nargs="+", default=["synthetic", "aamas2015", "iclr2018"])
    parser.add_argument("--lambda-scales", dest="lambdaScales", type=float, nargs="+", default=[0.1, 0.5])
    parser.add_argument("--maxprob", type=float, default=1.0)
    parser.add_argument("--time-limit", dest="timeLimit", type=float, default=600,
                        help="Gurobi time limit per solve (seconds); the support MIP may hit it")
    parser.add_argument("--skip", nargs="*", default=[],
                        help="dataset:correlate:method triples to skip, e.g. iclr2018:entropy:exact")
    parser.add_argument("--seed", type=int, default=0)
    return parser.parse_args(argv)


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    with open(args.out / "approximation.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for name, similarity, ellp, ellr in datasets(args.datasets, args.seed):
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
                                                timeLimit=args.timeLimit)
                        results[method] = (x, info)
                        print(f"{name} {correlate} lam={lambdaScale:g} {method}: {info['seconds']:.1f}s "
                              f"objective={info['objective']:.4f}", flush=True)
                    best = max(info["objective"] for _, info in results.values())
                    exact = results.get("exact", (None,))[0]
                    for method, (x, info) in results.items():
                        writer.writerow({
                            "dataset": name, "numPapers": similarity.shape[0], "numReviewers": similarity.shape[1],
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
