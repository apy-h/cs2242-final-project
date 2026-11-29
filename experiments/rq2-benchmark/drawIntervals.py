"""
Many-draw rerun of RQ2's randomized methods (PLRA, PM-Q, PM-E, RAMP) on the real datasets, for confidence
intervals. Each method is solved once at cap Q exactly as benchmark.py does; then the sampler is run
--draws times and every draw's desiderata are recorded: realized true quality (sum of true similarity
over the drawn pairs / the best achievable) plus benchMetrics' per-draw metrics.

Writes <out>/draws.npz (one array of per-draw values per "dataset/method/metric") and <out>/intervals.csv
(mean, standard deviation, and the 95% confidence interval of the mean, mean +- 1.96 sd / sqrt(draws)).
The deterministic methods have nothing to resample and are read from benchmark.csv by barFigure.py.

Usage (repo root; needs Gurobi and `make -C RAMP/common`):
    .venv/bin/python experiments/rq2-benchmark/drawIntervals.py [--draws 10000] [--jobs 4]
"""

import argparse
import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from benchInstance import attachMetadata, loadPmDataset
from benchMetrics import DrawMetrics
from bvnSampler import BvnSampler
from methods import runPlra, runPme, runPmq, runRamp
from pmBridge import runPm

DATASETS = ["aamas2015", "iclr2018", "preflib1", "preflib2", "preflib3"]
METHODS = {"PLRA": runPlra, "PM-Q": runPmq, "PM-E": runPme, "RAMP": runRamp}
DRAW_METRICS = ["trueQuality", "coauthorCoReviews", "twoCycles", "regionDiversity", "seniorCoverage"]
Z95 = 1.96


def drawRun(job):
    """Per-draw values {metric: array} for one (dataset, method)."""
    dataset, method, maxprob, numDraws, seed = job
    start = time.time()
    instance = attachMetadata(loadPmDataset(dataset), seed=seed)
    noConflicts = instance.trueSimilarity.copy()
    noConflicts[instance.conflicts()] = 0.0
    optimalTrueQuality = float((instance.trueSimilarity
                                * runPm("PLRA", noConflicts, instance.ellp, instance.ellr, 1.0)).sum())
    result = METHODS[method](instance, maxprob)
    sampler = BvnSampler(result.x, instance.ellr, maxprob, region=instance.region,
                         coauthorPairs=instance.coauthorPairs, optimizeSampling=(method == "RAMP"))
    metrics = DrawMetrics(instance)
    values = {m: np.empty(numDraws) for m in DRAW_METRICS}
    for d in range(numDraws):
        assignment = sampler.sample()
        values["trueQuality"][d] = (instance.trueSimilarity * assignment).sum() / optimalTrueQuality
        for m, v in metrics.values(assignment).items():
            values[m][d] = v
    print(f"  {dataset} {method}: {numDraws} draws in {time.time() - start:.0f}s", flush=True)
    return dataset, method, instance.numPapers, values


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path("experiments/rq2-benchmark/results/draws"))
    parser.add_argument("--datasets", nargs="+", default=DATASETS)
    parser.add_argument("--methods", nargs="+", default=list(METHODS), choices=list(METHODS))
    parser.add_argument("--maxprob", type=float, default=0.9)
    parser.add_argument("--draws", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=0, help="metadata seed (benchmark.py's --seed)")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    jobs = [(d, m, args.maxprob, args.draws, args.seed) for d in args.datasets for m in args.methods]
    arrays = {}
    with open(args.out / "intervals.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["instance", "numPapers", "method", "maxprob", "metric", "draws", "mean", "sd",
                         "ciLow", "ciHigh"])
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            for dataset, method, numPapers, values in pool.map(drawRun, jobs):
                for metric, v in values.items():
                    arrays[f"{dataset}/{method}/{metric}"] = v
                    mean, sd = float(v.mean()), float(v.std(ddof=1))
                    half = Z95 * sd / np.sqrt(len(v))
                    writer.writerow([dataset, numPapers, method, args.maxprob, metric, len(v), mean, sd,
                                     mean - half, mean + half])
                handle.flush()
    np.savez_compressed(args.out / "draws.npz", **arrays)
    print(f"wrote {args.out / 'intervals.csv'}")


if __name__ == "__main__":
    main()
