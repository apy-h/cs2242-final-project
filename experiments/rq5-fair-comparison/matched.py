"""
RQ5 experiment 3: compare methods at matched *realized* robustness instead of the same nominal cap.

Reads, without changing them:
- RQ3(a)'s frontier runs (experiments/rq3a-explicit-correlates/results/frontier-<kind>/frontier.csv): PLRA
  swept over its cap Q, PM-Q over beta and PM-E over alpha. RQ3(a) ran PM-Q and PM-E (and the explicit
  correlates) uncapped (maxprob 1); their realized max pair probability is the exact max of x.
- RQ5's sweeps (results/sweep-<kind>/frontier.csv): FIRM over Q0, the perturbed ILP* over sigma; their max
  pair probability is the split-sample estimate (sampledDraws.DrawStats).

For each instance and method, the sweep is a piecewise-linear curve in (robustness, true quality), in
parameter order. The quality at a robustness level L is the best quality on that curve with robustness <= L
(points and the crossings of L between consecutive points); NaN if the method never gets that robust. Levels:
- maxPairProb (realized max pair probability), on every kind of data;
- manipulationGain;
- colluderMass (colluders per ring paper) on adversarial data, groupMass (members of a 3-reviewer group on
  their target paper) elsewhere.
Values are averaged over a dataset's instances (95% t-interval), only where every instance reaches the level.

Also: FIRM's realized max pair probability against its nominal cap Q0 (cap inflation from conditioning on
T_p and ILP feasibility; Theorem 1(a) allows up to Q0 / ((1 - eps)(1 - delta))).

Usage (repo root):
    .venv/bin/python experiments/rq5-fair-comparison/matched.py [--quick]   # results/matched
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from figureStyle import dataRank, rowDataset
from instances import KINDS
from reporting import fmt, fmtCi, loadRows, meanCi, table, writeConfig

HERE = Path(__file__).resolve().parent
RQ3A = HERE.parent / "rq3a-explicit-correlates" / "results"
RQ3A_FAMILIES = {"PLRA": "PLRA", "PMQ": "PM-Q", "PME": "PM-E"}
TEXT_FIELDS = ("instance", "kind", "similarityModel", "dataset", "family", "skipReason")
LEVELS = {"maxPairProb": (0.3, 0.5, 0.7, 0.9, 1.0), "manipulationGain": (0.2, 0.4, 0.6, 0.8),
          "colluderMass": (0.5, 0.75, 1.0, 1.25, 1.5), "groupMass": (0.75, 1.0, 1.25, 1.5, 2.0)}


def loadFrontiers(kind, sweepDir):
    """All rows of one kind of data: RQ3(a)'s PLRA / PM-Q / PM-E and RQ5's sweep, with a common schema."""
    rows = []
    rq3a = RQ3A / f"frontier-{kind}" / "frontier.csv"
    if rq3a.exists():
        for row in loadRows(rq3a, TEXT_FIELDS):
            if row["family"] in RQ3A_FAMILIES:
                rows.append({**row, "family": RQ3A_FAMILIES[row["family"]], "maxPairProb": row["maxProb"],
                             "dataset": rowDataset(row, kind), "skipped": 0.0, "source": "RQ3(a)"})
    else:
        print(f"no RQ3(a) frontier for {kind} ({rq3a})")
    sweep = sweepDir / "frontier.csv"
    if sweep.exists():
        rows += [{**row, "source": "RQ5"} for row in loadRows(sweep, TEXT_FIELDS)]
    else:
        print(f"no RQ5 sweep for {kind} ({sweep})")
    return [r for r in rows if not r.get("skipped")]


def bestQualityAt(points, level):
    """points: (param, robustness, quality) of one sweep; best quality with robustness <= level, or NaN."""
    points = sorted((p, r, q) for p, r, q in points if np.isfinite(r) and np.isfinite(q))
    best = -np.inf
    for i, (_, r, q) in enumerate(points):
        if r <= level:
            best = max(best, q)
        if i + 1 < len(points):
            _, r2, q2 = points[i + 1]
            if (r - level) * (r2 - level) < 0:  # the segment crosses the level
                best = max(best, q + (level - r) / (r2 - r) * (q2 - q))
    return best if np.isfinite(best) else np.nan


def matchedRows(rows, kind):
    attack = "colluderMass" if kind == "adversarial" else "groupMass"
    byCurve = defaultdict(list)
    for row in rows:
        byCurve[row["dataset"], row["instance"], row["family"]].append(row)
    out = []
    for (dataset, instance, family), curve in byCurve.items():
        for metric in ("maxPairProb", "manipulationGain", attack):
            for level in LEVELS[metric]:
                quality = bestQualityAt([(r["param"], r.get(metric, np.nan), r["trueQuality"]) for r in curve], level)
                out.append({"kind": kind, "dataset": dataset, "instance": instance, "family": family,
                            "metric": metric, "level": level, "trueQuality": quality})
    return out


def capInflation(rows):
    """FIRM rows: realized max pair probability (split-sample, 95% interval) against nominal Q0."""
    return [{"dataset": r["dataset"], "instance": r["instance"], "Q0": r["param"], "c": r["c"],
             "maxPairProb": r["maxPairProb"], "maxPairProbLow": r["maxPairProbLow"],
             "maxPairProbHigh": r["maxPairProbHigh"], "maxPairProbNaive": r["maxPairProbNaive"],
             "avgMaxProb": r["avgMaxProb"], "draws": r["draws"]}
            for r in rows if r["family"] == "FIRM"]


def buildReport(outDir, matched, inflation):
    sections = ["# RQ5 experiment 3: quality at matched realized robustness",
                "Best true quality each method reaches with robustness at or below the level (interpolated along "
                "its sweep), mean ± 95% CI over the dataset's instances; – where some instance never gets that "
                "robust. PLRA / PM-Q / PM-E: RQ3(a)'s sweeps (PM-Q and PM-E uncapped); FIRM: Q0 sweep; "
                "perturbed ILP: sigma sweep. Lower robustness values are better."]
    groups = defaultdict(list)
    for row in matched:
        groups[row["dataset"], row["metric"], row["level"], row["family"]].append(row["trueQuality"])
    families = sorted({r["family"] for r in matched})
    for metric in ("maxPairProb", "manipulationGain", "colluderMass", "groupMass"):
        body = []
        for dataset in sorted({r["dataset"] for r in matched}, key=dataRank):
            for level in LEVELS[metric]:
                cells = []
                for family in families:
                    values = groups.get((dataset, metric, level, family))
                    if not values:
                        cells.append("")
                    elif np.isnan(values).any():
                        cells.append("–")
                    else:
                        cells.append(fmtCi(*meanCi(values)) if len(values) > 1 else fmt(values[0]))
                if any(cells):
                    body.append([dataset, level] + cells)
        if body:
            sections += [f"## True quality at matched {metric}", table(["dataset", "level"] + families, body)]
    capGroups = defaultdict(list)
    for row in inflation:
        capGroups[row["dataset"], row["Q0"]].append(row)
    body = []
    for (dataset, q0), subset in sorted(capGroups.items(), key=lambda kv: (dataRank(kv[0][0]), kv[0][1])):
        realized = [r["maxPairProb"] for r in subset]
        body.append([dataset, fmt(q0), fmt(subset[0]["c"]),
                     fmtCi(*meanCi(realized)) if len(subset) > 1 else
                     f"{fmt(realized[0])} [{fmt(subset[0]['maxPairProbLow'])}, {fmt(subset[0]['maxPairProbHigh'])}]",
                     fmt(np.max([r["maxPairProbHigh"] for r in subset])),
                     fmt(np.mean([r["maxPairProbNaive"] for r in subset])),
                     fmt(np.mean([r["avgMaxProb"] for r in subset])), fmt(subset[0]["draws"])])
    sections += ["## FIRM: realized max pair probability vs nominal Q0",
                 "Split-sample estimate (top pair chosen on half the draws, estimated on the other half): mean ± 95% "
                 "CI over instances, or [95% Clopper-Pearson] for one instance; 'max upper' = the largest upper "
                 "limit over the instances; naive = max of all P x R estimated frequencies (biased upward).",
                 table(["dataset", "Q0", "c", "realized max pair prob", "max upper", "naive", "AvgMaxProb", "draws"],
                       body)]
    report = "\n\n".join(sections) + "\n"
    (outDir / "report.md").write_text(report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS)
    parser.add_argument("--quick", action="store_true", help="read the quick sweeps")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--sweep-suffix", dest="sweepSuffix", default="",
                        help="read results/sweep-<kind><suffix>, e.g. -resumed (sweep.py --resume-from)")
    args = parser.parse_args(argv)
    args.out = args.out or HERE / "results" / ("matched-quick" if args.quick else "matched")
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    matched, inflation = [], []
    for kind in args.data:
        rows = loadFrontiers(kind, HERE / "results" / (f"sweep-{kind}-quick" if args.quick else f"sweep-{kind}{args.sweepSuffix}"))
        matched += matchedRows(rows, kind)
        inflation += capInflation(rows)
    for name, data in (("matched.csv", matched), ("capInflation.csv", inflation)):
        if data:
            with open(args.out / name, "w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(data[0]))
                writer.writeheader()
                writer.writerows(data)
    print(buildReport(args.out, matched, inflation))


if __name__ == "__main__":
    main()
