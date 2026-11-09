"""
Sampled-assignment quality: compare the concrete assignments that each method actually produces.

Default and MILP output one integral assignment. PLRA, PM and RAMP output a fractional probability
matrix x; a conference then BVN-samples one concrete assignment from it (Birkhoff-von Neumann /
dependent rounding). This script draws many such assignments per method and reports the distribution
of their quality, next to MILP's and Default's single assignment, on the RQ2 instances.

For every draw it also checks that the draw is a valid assignment and an exact subset of x's support:
every paper gets exactly ellp reviewers, no reviewer exceeds ellr, no conflicted pair is used, and every
chosen pair has x > 0. It also checks that the draws reproduce x on average (BVN preserves marginals).

- Instances: experiments/rq2 (AAMAS 2015, ICLR 2018 and synthetic text/bids/mixed, with RQ2's synthetic
  metadata attached so RAMP and MILP run as designed).
- Methods: Default and PLRA (PM/python PLRA), PM-Q (PM/python PMQ), RAMP (RAMP/ramp) and MILP (MILP/ on
  Gurobi), all through experiments/rq2/methods.py.
- Sampler: RAMP/common/cpp/bvn.cpp through experiments/rq1/bvnSampler.py; plain dependent rounding for
  PLRA and PM, RAMP's --optimize-sampling mode for RAMP (as in RQ2).

Usage (repo root; needs Gurobi, `make -C RAMP/common`, and .venv-milp for MILP):
    .venv/bin/python experiments/sampling/sampleQuality.py --quick
    .venv/bin/python experiments/sampling/sampleQuality.py --out experiments/sampling/results/main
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
sys.path.insert(0, str(HERE.parent / "rq2"))
import rq2Paths  # noqa: E402,F401  (puts experiments/rq1 and RAMP/ on sys.path)
from benchInstance import attachMetadata, loadPmDataset  # noqa: E402
from bvnSampler import BvnSampler  # noqa: E402
from methods import MethodResult, feasibleSimilarity, runDefault, runMilp, runPmq, runRamp  # noqa: E402
from pmBridge import runPm  # noqa: E402
from similarityModels import SIMILARITY_MODELS, generateBenchInstance  # noqa: E402

METHOD_ORDER = {"Default": 0, "MILP": 1, "PLRA": 2, "PM": 3, "RAMP": 4}
SUMMARY_FIELDS = ["instance", "similarityModel", "method", "maxprob", "draws", "expectedQuality", "meanQuality",
                  "stdQuality", "minQuality", "p05Quality", "maxQuality", "expectedTrueQuality", "meanTrueQuality",
                  "minTrueQuality", "probBelowMilp", "maxMarginalError", "invalidDraws", "seconds", "sampleSeconds"]


def runPlra(instance, maxprob):
    start = time.time()
    x = runPm("PLRA", feasibleSimilarity(instance), instance.ellp, instance.ellr, maxprob)
    return MethodResult("PLRA", maxprob, x, time.time() - start)


def instances(args):
    for model in args.syntheticModels:
        for seed in range(args.seed, args.seed + args.seeds):
            yield generateBenchInstance(model, numPapers=args.papers, numReviewers=args.reviewers, seed=seed), args.draws
    for name in args.datasets:
        yield attachMetadata(loadPmDataset(name), seed=args.seed), args.realDraws


def drawProblems(instance, draw, x):
    """Number of constraint violations in one integral draw (0 for a valid, exact-subset assignment)."""
    return int((draw.sum(axis=1) != instance.ellp).sum() + (draw.sum(axis=0) > instance.ellr).sum()
               + (draw & instance.conflicts()).sum() + (draw & (x <= 1e-9)).sum())


def runInstance(args, instance, numDraws, drawWriter, summaryWriter):
    observed, true = instance.similarity, instance.trueSimilarity
    default = runDefault(instance)
    defaultQuality = float((observed * default.x).sum())
    noConflicts = true.copy()
    noConflicts[instance.conflicts()] = 0.0
    optimalTrue = float((true * runPm("PLRA", noConflicts, instance.ellp, instance.ellr, 1.0)).sum())
    quality = lambda a: float((observed * a).sum()) / defaultQuality  # noqa: E731  (vs Default, observed scores)
    trueQuality = lambda a: float((true * a).sum()) / optimalTrue  # noqa: E731  (vs best possible, true scores)

    results = [default]
    if "MILP" in args.methods:
        results.append(runMilp(instance, maxIter=args.milpMaxIter))
    for maxprob in args.maxprobs:
        if "PLRA" in args.methods:
            results.append(runPlra(instance, maxprob))
        if "PM" in args.methods:
            results.append(runPmq(instance, maxprob, beta=args.beta))
        if "RAMP" in args.methods:
            results.append(runRamp(instance, maxprob))
    milpQuality = next((quality(r.x) for r in results if r.method == "MILP"), np.nan)

    for result in results:
        x = result.x
        deterministic = result.method in ("Default", "MILP")
        start = time.time()
        if deterministic:
            draws = [x > 0.5]
        else:
            sampler = BvnSampler(x, instance.ellr, result.maxprob, region=instance.region,
                                 coauthorPairs=instance.coauthorPairs, optimizeSampling=result.method == "RAMP")
            draws = (sampler.sample() for _ in range(numDraws))
        qualities, trueQualities, problems, total = [], [], 0, np.zeros(x.shape)
        for index, draw in enumerate(draws):
            qualities.append(quality(draw))
            trueQualities.append(trueQuality(draw))
            problems += drawProblems(instance, draw, x)
            total += draw
            drawWriter.writerow([instance.name, result.method, result.maxprob, index, qualities[-1], trueQualities[-1]])
        qualities, trueQualities = np.array(qualities), np.array(trueQualities)
        summaryWriter.writerow({
            "instance": instance.name, "similarityModel": instance.similarityModel, "method": result.method,
            "maxprob": result.maxprob, "draws": len(qualities), "expectedQuality": quality(x),
            "meanQuality": qualities.mean(), "stdQuality": qualities.std(), "minQuality": qualities.min(),
            "p05Quality": np.quantile(qualities, 0.05), "maxQuality": qualities.max(),
            "expectedTrueQuality": trueQuality(x), "meanTrueQuality": trueQualities.mean(),
            "minTrueQuality": trueQualities.min(), "probBelowMilp": float(np.mean(qualities < milpQuality - 1e-9)),
            "maxMarginalError": float(np.abs(total / len(qualities) - x).max()), "invalidDraws": problems,
            "seconds": result.seconds, "sampleSeconds": time.time() - start})
        print(f"  {instance.name}: {result.method} Q={result.maxprob:g}: {len(qualities)} draws, "
              f"quality mean {qualities.mean():.3f} (min {qualities.min():.3f}), problems {problems}", flush=True)


def fmt(value):
    value = float(value)
    return "–" if not np.isfinite(value) else f"{value:.3g}"


def buildReport(runDir):
    with open(runDir / "summary.csv") as handle:
        rows = list(csv.DictReader(handle))
    groups = defaultdict(list)
    for row in rows:
        group = row["instance"] if not row["instance"].startswith("synthetic") else f"synthetic {row['similarityModel']}"
        groups[group, row["method"], float(row["maxprob"])].append(row)
    columns = ["expectedQuality", "meanQuality", "stdQuality", "p05Quality", "minQuality", "meanTrueQuality",
               "minTrueQuality", "probBelowMilp", "maxMarginalError", "invalidDraws"]
    sections = ["# Sampled-assignment quality",
                "Quality = sum of observed similarity over the assigned pairs, relative to Default (1 = Default). "
                "trueQuality uses the latent similarity on synthetic data (= observed on real data), relative to "
                "the best possible. Default and MILP are single deterministic assignments. Synthetic rows are "
                "averaged over seeds; invalidDraws is summed."]
    for group in sorted({k[0] for k in groups}):
        keys = sorted((k for k in groups if k[0] == group), key=lambda k: (METHOD_ORDER[k[1]], k[2]))
        body = []
        for key in keys:
            subset = groups[key]
            label = key[1] if key[1] in ("Default", "MILP") else f"{key[1]} (Q={key[2]:g})"
            cells = [fmt(sum(float(r[c]) for r in subset)) if c == "invalidDraws"
                     else fmt(np.mean([float(r[c]) for r in subset])) for c in columns]
            body.append([label, subset[0]["draws"]] + cells)
        header = ["method", "draws"] + columns
        sections += [f"## {group}", "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                                              + ["| " + " | ".join(map(str, b)) + " |" for b in body])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--datasets", nargs="*", default=["aamas2015", "iclr2018"])
    parser.add_argument("--synthetic-models", dest="syntheticModels", nargs="*", default=list(SIMILARITY_MODELS),
                        choices=SIMILARITY_MODELS)
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=200)
    parser.add_argument("--reviewers", type=int, default=120)
    parser.add_argument("--methods", nargs="+", default=["MILP", "PLRA", "PM", "RAMP"],
                        choices=["MILP", "PLRA", "PM", "RAMP"], help="Default always runs (quality baseline)")
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.5, 0.9])
    parser.add_argument("--beta", type=float, default=0.5)
    parser.add_argument("--draws", type=int, default=1000, help="BVN draws per randomized synthetic run")
    parser.add_argument("--real-draws", dest="realDraws", type=int, default=300, help="draws on real datasets")
    parser.add_argument("--milp-max-iter", dest="milpMaxIter", type=int, default=10)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.seeds, args.papers, args.reviewers = [], 1, 60, 36
        args.draws, args.milpMaxIter = 100, 3
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    with open(args.out / "draws.csv", "w", newline="") as drawHandle, \
            open(args.out / "summary.csv", "w", newline="") as summaryHandle:
        drawWriter = csv.writer(drawHandle)
        drawWriter.writerow(["instance", "method", "maxprob", "draw", "quality", "trueQuality"])
        summaryWriter = csv.DictWriter(summaryHandle, fieldnames=SUMMARY_FIELDS)
        summaryWriter.writeheader()
        for instance, numDraws in instances(args):
            print(f"{instance.name} ({instance.numPapers} x {instance.numReviewers}, {instance.similarityModel})", flush=True)
            runInstance(args, instance, numDraws, drawWriter, summaryWriter)
            drawHandle.flush()
            summaryHandle.flush()
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
