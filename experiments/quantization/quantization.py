"""
Quantization as a lever for PM: PM's Theorem 3 assumes few distinct similarity levels. The PM paper's
experiments compare naturally discrete data (AAMAS bids: 1, 1/2, 1/4, 0) with naturally continuous data
(ICLR text scores) but never quantize continuous scores, so the effect is untested. Here continuous
similarities are quantized to k levels before running PM, and everything is scored on the original
(unquantized) similarity.

- quantize(): k bins, either equal-mass ("quantile") or equal-width ("uniform") over the score
  range; each entry is replaced by its bin's mean, so the average similarity is preserved.
- Datasets:
  - iclr2018: PM/datasets/iclr2018.in (continuous text scores); quality on those scores.
  - synthetic-text: experiments/rq2 text model (continuous); quality on the latent similarity.
  - adversarial: experiments/rq1 instances with collusion rings; quality plus RQ1's robustness
    desiderata (BVN draws; manipulation trials re-quantize the manipulated input).
- Methods: Default (PLRA, Q = 1) and PM-Q (PM/python/algorithms.py), all on the quantized input.

Usage (repo root):
    .venv/bin/python experiments/quantization/quantization.py --quick
    .venv/bin/python experiments/quantization/quantization.py --out experiments/quantization/results/main
"""

import argparse
import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for path in (HERE.parent / "rq1", HERE.parent / "rq2", HERE.parents[1] / "RAMP"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from benchInstance import loadPmDataset  # noqa: E402  (experiments/rq2)
from bvnSampler import BvnSampler  # noqa: E402  (experiments/rq1)
from desiderata import DESIDERATA, exactDesiderata, sampledDesiderata  # noqa: E402
from pmBridge import pmCorrelates, runPm  # noqa: E402
from similarityModels import generateBenchInstance  # noqa: E402
from syntheticInstance import generateInstance, manipulationTrials  # noqa: E402

SCHEMES = ("quantile", "uniform")
CORRELATES = ("avgMaxProb", "supportSize", "entropy", "l2Norm")
ROBUSTNESS = [k for k in DESIDERATA if k != "trueQuality"]
FIELDS = (["dataset", "seed", "scheme", "levels", "distinctLevels", "method", "maxprob", "beta", "trueQuality",
           "observedQuality", "seconds"] + list(CORRELATES) + ROBUSTNESS)


def quantize(similarity, levels, scheme="quantile"):
    """Replace each score by the mean of its bin (k bins); levels=None returns the input unchanged."""
    similarity = np.asarray(similarity, dtype=float)
    if levels is None:
        return similarity.copy()
    if scheme == "quantile":
        edges = np.unique(np.quantile(similarity, np.linspace(0, 1, levels + 1)))
    elif scheme == "uniform":
        edges = np.linspace(similarity.min(), similarity.max(), levels + 1)
    else:
        raise ValueError(f"unknown scheme {scheme!r}; expected one of {SCHEMES}")
    bins = np.clip(np.searchsorted(edges, similarity, side="right") - 1, 0, len(edges) - 2)
    means = np.bincount(bins.ravel(), weights=similarity.ravel(), minlength=len(edges) - 1)
    counts = np.bincount(bins.ravel(), minlength=len(edges) - 1)
    return (means / np.maximum(counts, 1))[bins]


def datasets(args):
    """(name, seed, observed, true, ellp, ellr, rq1Instance or None)."""
    for name in args.datasets:
        if name == "iclr2018":
            inst = loadPmDataset("iclr2018")
            yield name, 0, inst.similarity, inst.similarity, inst.ellp, inst.ellr, None
        elif name == "synthetic-text":
            for seed in range(args.seeds):
                inst = generateBenchInstance("text", numPapers=args.papers, numReviewers=args.reviewers, seed=seed)
                yield name, seed, inst.similarity, inst.trueSimilarity, inst.ellp, inst.ellr, None
        elif name == "adversarial":
            for seed in range(args.seeds):
                inst = generateInstance(numPapers=args.papers, numReviewers=args.reviewers, seed=seed)
                yield name, seed, inst.reportedSimilarity, inst.trueSimilarity, inst.ellp, inst.ellr, inst
        else:
            raise ValueError(f"unknown dataset {name!r}")


def methods(args):
    yield "Default", 1.0, None
    for maxprob in args.maxprobs:
        yield "PMQ", maxprob, args.beta


def solve(method, maxprob, beta, similarity, ellp, ellr):
    return runPm("PLRA" if method == "Default" else "PMQ", similarity, ellp, ellr, maxprob, beta)


def robustness(rq1Instance, x, maxprob, optimalTrue, solveOn, scheme, levels, args):
    """RQ1 desiderata (minus trueQuality) for one assignment on an adversarial instance."""
    out = exactDesiderata(rq1Instance, x, optimalTrue)
    if maxprob < 1.0 or not np.allclose(x, np.round(x)):
        samples = BvnSampler(x, rq1Instance.ellr, maxprob).sampleMany(args.samples)
    else:  # deterministic: two identical draws (reviewerSetCollision needs at least two; it is 1)
        samples = np.repeat((x > 0.5)[None], 2, axis=0)
    out.update(sampledDesiderata(rq1Instance, samples))
    trials = manipulationTrials(rq1Instance, args.trials, np.random.default_rng(rq1Instance.seed + 10_000))
    gains = []
    for paper, reviewer in trials:
        manipulated = rq1Instance.reportedSimilarity.copy()
        manipulated[paper, reviewer] = 1.0
        gains.append(solveOn(quantize(manipulated, levels, scheme))[paper, reviewer] - x[paper, reviewer])
    out["manipulationGain"] = float(np.mean(gains))
    return {k: out[k] for k in ROBUSTNESS}


def runDataset(args, item, writer):
    name, seed, observed, true, ellp, ellr, rq1Instance = item
    optimalTrue = float((true * runPm("PLRA", true, ellp, ellr, 1.0)).sum())
    defaultObserved = float((observed * runPm("PLRA", observed, ellp, ellr, 1.0)).sum())
    for scheme in args.schemes:
        for levels in list(args.levels) + [None]:
            if levels is None and scheme != args.schemes[0]:
                continue  # the continuous baseline is the same for every scheme
            quantized = quantize(observed, levels, scheme)
            for method, maxprob, beta in methods(args):
                start = time.time()
                x = solve(method, maxprob, beta, quantized, ellp, ellr)
                row = {"dataset": name, "seed": seed, "scheme": scheme if levels else "continuous",
                       "levels": levels or "", "distinctLevels": len(np.unique(quantized)), "method": method,
                       "maxprob": maxprob, "beta": beta or "", "seconds": time.time() - start,
                       "trueQuality": float((true * x).sum()) / optimalTrue,
                       "observedQuality": float((observed * x).sum()) / defaultObserved,
                       **{k: v for k, v in pmCorrelates(x, ellp, ellr).items() if k in CORRELATES}}
                if rq1Instance is not None:
                    solveOn = lambda s: solve(method, maxprob, beta, s, ellp, ellr)  # noqa: E731
                    row.update(robustness(rq1Instance, x, maxprob, optimalTrue, solveOn, scheme, levels, args))
                writer.writerow({k: row.get(k, "") for k in FIELDS})
            print(f"{name} seed {seed} {scheme if levels else 'continuous'} k={levels or 'cont'} done", flush=True)


def fmt(value):
    return "–" if value == "" or not np.isfinite(float(value)) else f"{float(value):.3g}"


def buildReport(runDir):
    with open(runDir / "quantization.csv") as handle:
        rows = list(csv.DictReader(handle))
    groups = defaultdict(list)
    for row in rows:
        groups[row["dataset"], row["scheme"], row["levels"], row["method"], row["maxprob"]].append(row)
    sections = ["# PM quantization report",
                "Each value is averaged over seeds. Quality is measured on the original similarity: "
                "trueQuality vs. the best possible, observedQuality vs. Default on the unquantized input."]
    for dataset in sorted({r["dataset"] for r in rows}):
        columns = ["trueQuality", "observedQuality"] + list(CORRELATES) + (ROBUSTNESS if dataset == "adversarial" else [])
        keys = sorted({k for k in groups if k[0] == dataset},
                      key=lambda k: (k[3], float(k[4]), k[1] == "continuous", k[1], int(k[2] or 10**9)))
        body = []
        for key in keys:
            group = groups[key]
            label = "continuous" if key[1] == "continuous" else f"{key[1]} k={key[2]}"
            method = key[3] if key[3] == "Default" else f"PMQ Q={float(key[4]):g}"
            body.append([method, label, group[0]["distinctLevels"]]
                        + [fmt(np.mean([float(r[c]) for r in group])) for c in columns])
        header = ["method", "input", "distinct levels"] + columns
        sections += [f"## {dataset}", "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                                                + ["| " + " | ".join(map(str, b)) + " |" for b in body])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--datasets", nargs="+", default=["adversarial", "synthetic-text", "iclr2018"])
    parser.add_argument("--levels", type=int, nargs="+", default=[2, 3, 4, 8, 16, 32])
    parser.add_argument("--schemes", nargs="+", default=list(SCHEMES), choices=SCHEMES)
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.5, 1.0])
    parser.add_argument("--beta", type=float, default=0.5)
    parser.add_argument("--seeds", type=int, default=5, help="seeds for the synthetic datasets")
    parser.add_argument("--papers", type=int, default=100)
    parser.add_argument("--reviewers", type=int, default=60)
    parser.add_argument("--samples", type=int, default=200)
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.seeds, args.papers, args.reviewers = ["adversarial", "synthetic-text"], 1, 40, 24
        args.levels, args.samples, args.trials = [2, 4, 16], 30, 2
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    with open(args.out / "quantization.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for item in datasets(args):
            runDataset(args, item, writer)
            handle.flush()
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
