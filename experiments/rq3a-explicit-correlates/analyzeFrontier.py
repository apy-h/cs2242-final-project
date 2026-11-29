"""
RQ3(a) frontier analysis: read <run>/frontier.csv from frontierSynthetic.py and write <run>/report.md.

Families trade quality for randomness differently, so they are compared at MATCHED TRUE QUALITY:
within each instance, each family's points are sorted by trueQuality and every metric is linearly
interpolated at target quality levels (only inside the family's own quality range). The values are
then averaged over instances. A family that never reaches a target level gets "–".

1. Each metric at each target quality, per family.
2. Per target and desideratum: which family is best, and whether the best explicit program beats
   the best PM variant (PM-Q / PM-E).

Runs from frontierEmpirical.py (empirical datasets, with a "dataset" column) are scored on RQ1's ATTACK_DESIDERATA
and reported per dataset, since datasets are not interchangeable instances.

Usage: .venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-synthetic
"""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from evaluation import ATTACK_DESIDERATA, CORRELATES, RING_DESIDERATA
from figureStyle import orderData
from reporting import directions, fmtCi, loadRows, meanCi, table

TARGETS = (0.85, 0.90, 0.95)
TEXT_FIELDS = ("family", "dataset")
FAMILY_ORDER = ["PLRA", "PMQ", "PME", "explicit-avgMaxProb", "explicit-l2", "explicit-entropy", "explicit-support"]


def metricsFor(desiderata):
    """PM's correlates plus the desiderata, without trueQuality (the axis everything is matched on)."""
    return {**CORRELATES, **{k: v for k, v in desiderata.items() if k != "trueQuality"}}


def interpolate(points, target):
    """points: (quality, value) pairs; linear interpolation at target, NaN outside their range."""
    points = sorted(points)
    qualities = np.array([q for q, _ in points])
    if target < qualities.min() or target > qualities.max():
        return np.nan
    return float(np.interp(target, qualities, [v for _, v in points]))


def matchedValues(rows, metrics):
    """
    ({(family, target, metric): mean over instances of the interpolated value}, {...: 95% CI half-width}).
    """
    perInstance = defaultdict(list)
    for row in rows:
        perInstance[row["instance"], row["family"]].append(row)
    collected = defaultdict(list)
    for (_, family), group in perInstance.items():
        for target in TARGETS:
            for metric in metrics:
                collected[family, target, metric].append(
                    interpolate([(r["trueQuality"], r[metric]) for r in group], target))
    means, halves = {}, {}
    for key, values in collected.items():
        values = np.array(values)
        # Only report a family at a target if it reaches it on at least half the instances.
        reached = np.isfinite(values).sum() * 2 >= len(values)
        mean, half = meanCi(values)
        means[key], halves[key] = (float(mean), float(half)) if reached else (np.nan, np.nan)
    return means, halves


def buildReport(runDir):
    rows = loadRows(runDir / "frontier.csv", TEXT_FIELDS)
    if "dataset" not in rows[0]:
        return reportSections(rows, f"# RQ3(a) frontier report: {runDir.name}", RING_DESIDERATA, "##")
    sections = [f"# RQ3(a) frontier report on empirical data: {runDir.name}",
                "trueQuality = quality on the real scores, relative to Default."]
    for dataset in orderData(r["dataset"] for r in rows):
        sections.append(reportSections([r for r in rows if r["dataset"] == dataset], f"## {dataset}",
                                       ATTACK_DESIDERATA, "###"))
    return "\n\n".join(sections) + "\n"


def reportSections(rows, title, desiderata, level):
    metrics = metricsFor(desiderata)
    families = [f for f in FAMILY_ORDER if any(r["family"] == f for r in rows)]
    values, halves = matchedValues(rows, metrics)
    numInstances = len({r["instance"] for r in rows})
    sections = [title,
                f"{numInstances} instances. Every value is interpolated at the given true quality; mean ± 95% CI "
                f"over instances. Directions: {directions(metrics)}."]

    winners = []
    for target in TARGETS:
        body = [[family] + [fmtCi(values[family, target, m], halves[family, target, m]) for m in metrics]
                for family in families]
        sections += [f"{level} At true quality {target:g}", table(["family"] + list(metrics), body)]
        for metric, sign in desiderata.items():
            if metric == "trueQuality":
                continue
            scored = {f: sign * values[f, target, metric] for f in families
                      if np.isfinite(values[f, target, metric])}
            if not scored:
                continue
            pmBest = max((v for f, v in scored.items() if f in ("PMQ", "PME")), default=np.nan)
            explicit = {f: v for f, v in scored.items() if f.startswith("explicit")}
            bestExplicit = max(explicit, key=explicit.get) if explicit else None
            winners.append([f"{target:g}", metric, max(scored, key=scored.get),
                            bestExplicit or "–",
                            "yes" if bestExplicit and explicit[bestExplicit] > pmBest else "no"])
    sections += [f"{level} Summary: best family per desideratum at matched quality",
                 "\"explicit beats PM\" compares the best explicit program with the better of PM-Q and PM-E.",
                 table(["true quality", "desideratum", "best family", "best explicit", "explicit beats PM"], winners)]
    return "\n\n".join(sections) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    runDir = Path(argv[0]) if argv else Path(__file__).resolve().parent / "results" / "frontier-synthetic"
    report = buildReport(runDir)
    (runDir / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
