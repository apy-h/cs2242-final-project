"""
Quantization as a lever for PM: PM's Theorem 3 assumes few distinct similarity levels. The PM paper's
experiments compare naturally discrete data (AAMAS bids: 1, 1/2, 1/4, 0) with naturally continuous data
(ICLR text scores) but never quantize continuous scores, so the effect is untested. Here continuous
similarities are quantized to k levels before running PM, and everything is scored on the original
(unquantized) similarity.

- quantize(): k bins, either equal-mass ("quantile") or equal-width ("uniform") over the score
  range; each entry is replaced by its bin's mean, so the average similarity is preserved.
- Data (--data, shared/instances.suite), restricted to continuous scores, since bids are already discrete:
  - adversarial: planted collusion rings, continuous noisy scores; quality on the latent similarity, plus
    the ring desiderata.
  - benchmark: the text observation model only ("benchmark text"); quality on the latent similarity.
  - empirical: ICLR 2018 only (the one empirical dataset with continuous text scores); quality on its
    scores.
- Every instance gets the robustness desiderata of shared/evaluation.py (BvN draws): single-reviewer
  manipulation gain, coordinated group attacks (groupMass / groupHitProb / groupMajorityProb), region
  diversity, senior coverage and reviewer-set collision; the ring desiderata appear only on adversarial
  rows. Attacks re-quantize the manipulated input, never use conflicted pairs or ring members, and are
  fewer on --heavy-datasets (ICLR 2018).
- Methods: Default (PLRA, Q = 1) and PM-Q (PM/python/algorithms.py), all on the quantized input. PM cannot
  forbid pairs, so conflicted pairs (authors' own papers) get similarity 0 after quantizing.

Usage (repo root):
    .venv/bin/python experiments/rq3d-quantization/quantization.py --quick
    .venv/bin/python experiments/rq3d-quantization/quantization.py --out experiments/rq3d-quantization/results/main
    .venv/bin/python experiments/rq3d-quantization/quantization.py --report experiments/rq3d-quantization/results/main
"""

import argparse
import csv
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from assignmentMetrics import groupHitProbabilities, meanOfProportionsSe, withMonteCarloSe
from attackTrials import drawTrials
from bvnSampler import BvnSampler
from evaluation import (ALL_DESIDERATA, ALL_SAMPLED, CORRELATES, exactDesiderata, optimalTrueQuality,
                        sampledDesiderata)
from figureStyle import dataKey, dataLabel, instanceDataset, orderData
from instances import KINDS, instanceRng, suite
from pmBridge import pmCorrelates, runPm
from reporting import fmtCi, meanCi, table, writeConfig

HERE = Path(__file__).resolve().parent
SCHEMES = ("quantile", "uniform")
# The continuous-score instances of each kind (suite filters).
CONTINUOUS_SUITE = {"adversarial": {}, "benchmark": {"observations": ("text",)},
                    "empirical": {"datasets": ("iclr2018",)}}
ROBUSTNESS = [k for k in ALL_DESIDERATA if k != "trueQuality"]
ROBUSTNESS_SE = [f"{k}Se" for k in ALL_SAMPLED]
FIELDS = (["dataset", "kind", "seed", "scheme", "levels", "distinctLevels", "method", "maxprob", "beta",
           "trueQuality", "observedQuality", "conflictMass", "seconds"] + list(CORRELATES) + ROBUSTNESS
          + ROBUSTNESS_SE)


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


def instances(args):
    """The continuous-score instances of every kind in args.data (shared/instances.suite)."""
    for kind in args.data:
        yield from suite(kind, quick=args.quick, **CONTINUOUS_SUITE[kind])


def methods(args):
    yield "Default", 1.0, None
    for maxprob in args.maxprobs:
        yield "PMQ", maxprob, args.beta


def solve(method, maxprob, beta, similarity, ellp, ellr):
    return runPm("PLRA" if method == "Default" else "PMQ", similarity, ellp, ellr, maxprob, beta)


def solveQuantized(method, maxprob, beta, similarity, levels, scheme, conflicts, ellp, ellr):
    """Quantize, put conflicted pairs back to 0 (quantizing gives them a bin mean again), solve."""
    quantized = np.where(conflicts, 0.0, quantize(similarity, levels, scheme))
    return solve(method, maxprob, beta, quantized, ellp, ellr), quantized


def drawSamples(x, ellr, maxprob, numSamples):
    """
    (samples, deterministic): numSamples BvN draws of x, or, when x is already integral (Default at Q = 1),
    two identical draws (reviewerSetCollision needs at least two; it is then 1).
    """
    if maxprob >= 1.0 and np.allclose(x, np.round(x)):
        return np.repeat((x > 0.5)[None], 2, axis=0), True
    return BvnSampler(x, ellr, maxprob).sampleMany(numSamples), False


def robustness(instance, x, maxprob, optimalTrue, single, group, solveOn, args):
    """
    The robustness desiderata (minus trueQuality) of one assignment: manipulation gain over the single
    trials, the coordinated-attack measures over the group trials, the sampled desiderata, and the ring
    ones where there are rings. A deterministic assignment has no sampling noise: its standard errors are 0.
    """
    out = exactDesiderata(instance, x, optimalTrue)
    samples, deterministic = drawSamples(x, instance.ellr, maxprob, args.samples)
    sampled = withMonteCarloSe(samples, lambda s: sampledDesiderata(instance, s))
    out.update({k: 0.0 if deterministic and k.endswith("Se") else v for k, v in sampled.items()})

    def attacked(paper, reviewers):
        manipulated = instance.similarity.copy()
        manipulated[paper, reviewers] = 1.0  # the attackers report maximal similarity on the target paper
        return solveOn(manipulated)

    out["manipulationGain"] = float(np.mean([attacked(p, rs)[p, rs[0]] - x[p, rs[0]] for p, rs in single]))
    masses, hits, majorities = [], [], []
    for paper, reviewers in group:
        y = attacked(paper, reviewers)
        draws, _ = drawSamples(y, instance.ellr, maxprob, args.groupSamples)
        hit, majority = groupHitProbabilities(draws, paper, reviewers, instance.ellp)
        masses.append(float(y[paper, reviewers].sum()))
        hits.append(hit)
        majorities.append(majority)
    if group:
        out.update({"groupMass": float(np.mean(masses)), "groupHitProb": float(np.mean(hits)),
                    "groupMajorityProb": float(np.mean(majorities)),
                    "groupHitProbSe": meanOfProportionsSe(hits, args.groupSamples),
                    "groupMajorityProbSe": meanOfProportionsSe(majorities, args.groupSamples)})
    return {k: out[k] for k in ROBUSTNESS + ROBUSTNESS_SE if k in out}


def evaluateInstance(args, instance):
    """Yield one CSV row per (scheme, levels, method) on one instance."""
    conflicts, ellp, ellr = instance.conflicts(), instance.ellp, instance.ellr
    observed = np.where(conflicts, 0.0, instance.similarity)
    true = np.where(conflicts, 0.0, instance.trueSimilarity)
    optimalTrue = optimalTrueQuality(instance)
    defaultObserved = float((observed * runPm("PLRA", observed, ellp, ellr, 1.0)).sum())
    excluded = conflicts.copy()
    excluded[:, sorted(instance.ringReviewers())] = True  # manipulators are honest reviewers
    heavy = instance.name in args.heavyDatasets
    numTrials, numGroupTrials = (args.heavyTrials, args.heavyTrials) if heavy else (args.trials, args.groupTrials)
    single, group = drawTrials(observed, excluded, numTrials, numGroupTrials, args.groupSize,
                               instanceRng(0, instance.name))
    name = instanceDataset(instance)
    for scheme in args.schemes:
        for levels in list(args.levels) + [None]:
            if levels is None and scheme != args.schemes[0]:
                continue  # the continuous baseline is the same for every scheme
            for method, maxprob, beta in methods(args):
                start = time.time()
                x, quantized = solveQuantized(method, maxprob, beta, observed, levels, scheme, conflicts,
                                              ellp, ellr)
                row = {"dataset": name, "kind": instance.kind, "seed": instance.seed,
                       "scheme": scheme if levels else "continuous", "levels": levels or "",
                       "distinctLevels": len(np.unique(quantized)), "method": method,
                       "maxprob": maxprob, "beta": beta or "", "seconds": time.time() - start,
                       "trueQuality": float((true * x).sum()) / optimalTrue,
                       "observedQuality": float((observed * x).sum()) / defaultObserved,
                       "conflictMass": float(x[conflicts].sum()),
                       **{k: v for k, v in pmCorrelates(x, ellp, ellr).items() if k in CORRELATES}}

                def solveOn(s, method=method, maxprob=maxprob, beta=beta, levels=levels, scheme=scheme):
                    return solveQuantized(method, maxprob, beta, s, levels, scheme, conflicts, ellp, ellr)[0]

                row.update(robustness(instance, x, maxprob, optimalTrue, single, group, solveOn, args))
                yield {k: row.get(k, "") for k in FIELDS}
            print(f"{name} seed {instance.seed} {scheme if levels else 'continuous'} k={levels or 'cont'} done",
                  flush=True)


def buildReport(runDir):
    with open(runDir / "quantization.csv") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:  # runs made before the shared suite: other dataset names, no robustness off adversarial
        row["dataset"] = dataKey(row["dataset"])
    groups = defaultdict(list)
    for row in rows:
        groups[row["dataset"], row["scheme"], row["levels"], row["method"], row["maxprob"]].append(row)
    sections = ["# PM quantization report",
                "Each value is the mean ± 95% CI over seeds (one value for ICLR 2018). Quality is measured on "
                "the original similarity: trueQuality vs. the best possible, observedQuality vs. Default on the "
                "unquantized input."]
    for dataset in orderData(r["dataset"] for r in rows):
        recorded = [r for r in rows if r["dataset"] == dataset]
        columns = (["trueQuality", "observedQuality"] + list(CORRELATES)
                   + [k for k in ROBUSTNESS if any(r.get(k) not in (None, "") for r in recorded)])
        keys = sorted({k for k in groups if k[0] == dataset},
                      key=lambda k: (k[3], float(k[4]), k[1] == "continuous", k[1], int(k[2] or 10**9)))
        body = []
        for key in keys:
            group = groups[key]
            label = "continuous" if key[1] == "continuous" else f"{key[1]} k={key[2]}"
            method = key[3] if key[3] == "Default" else f"PMQ Q={float(key[4]):g}"
            body.append([method, label, group[0]["distinctLevels"]]
                        + [fmtCi(*meanCi([float(r[c]) for r in group])) for c in columns])
        sections += [f"## {dataLabel(dataset)}", table(["method", "input", "distinct levels"] + columns, body)]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report, encoding="utf-8")
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS,
                        help="instance kinds (continuous-score instances only); a quick run has no empirical "
                             "instance, since ICLR is the only continuous one")
    parser.add_argument("--levels", type=int, nargs="+", default=[2, 3, 4, 8, 16, 32])
    parser.add_argument("--schemes", nargs="+", default=list(SCHEMES), choices=SCHEMES)
    parser.add_argument("--maxprobs", type=float, nargs="+", default=[0.5, 1.0])
    parser.add_argument("--beta", type=float, default=0.5)
    parser.add_argument("--samples", type=int, default=200, help="BvN draws per assignment")
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer manipulation trials")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5, help="coordinated trials")
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--group-samples", dest="groupSamples", type=int, default=100,
                        help="BvN draws per coordinated trial")
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"],
                        help="datasets run with --heavy-trials single and group trials (as in RQ1)")
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--quick", action="store_true", help="the quick suite (40 x 24, one seed), few draws")
    parser.add_argument("--report", type=Path, metavar="RUN_DIR",
                        help="only rebuild <RUN_DIR>/report.md from its quantization.csv")
    args = parser.parse_args(argv)
    if args.quick:
        args.levels, args.samples, args.trials, args.groupTrials, args.groupSamples = [2, 4, 16], 30, 2, 2, 20
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    if args.report:
        print(buildReport(args.report))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "quantization.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for instance in instances(args):
            for row in evaluateInstance(args, instance):
                writer.writerow(row)
            handle.flush()
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
