"""
RQ1 analysis: read <run>/assignments.csv from sweep.py and write <run>/report.md.

Every correlation and difference is oriented so that a POSITIVE number means "a better structural
correlate goes with a better desideratum" (or "the first method is better"), using the directions in
desiderata.CORRELATES and desiderata.DESIDERATA.

1. Means of every metric per method and cap Q.
2. Spearman correlation between each correlate and each desideratum, computed within each instance
   over the PM-paper assignments (PLRA, PMQ, PME at every Q) and averaged over instances.
3. The same as a partial Spearman correlation, controlling for Q and reported quality: does a better
   correlate help beyond what the cap and the quality trade-off already explain?
4. PM vs PLRA at the same Q (same max probability): paired differences per (instance, Q).
5. Goodhart: correlate-targeted programs vs PMQ(goodhartBeta) at matched quality.

Usage: .venv/bin/python experiments/rq1/analyze.py experiments/rq1/results/main
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from desiderata import ALL_DESIDERATA, CORRELATES
from goodhart import GOODHART_ALGORITHMS

PM_FAMILY = ("PLRA", "PMQ", "PME")


def loadRows(path):
    rows = []
    with open(path) as handle:
        for row in csv.DictReader(handle):
            for key, value in row.items():
                if key not in ("algorithm", "label", "param", "dataset"):
                    row[key] = float(value)
            rows.append(row)
    return rows


def fmt(value):
    return "–" if value is None or not np.isfinite(value) else f"{value:.3g}"


def table(header, body):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(cells) + " |" for cells in body]
    return "\n".join(lines)


def _residualize(values, controls):
    design = np.column_stack([np.ones(len(values))] + controls)
    coef, *_ = np.linalg.lstsq(design, values, rcond=None)
    return values - design @ coef


def _corr(a, b):
    if np.std(a) < 1e-12 or np.std(b) < 1e-12:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def correlationTable(rows, partial, desiderata):
    """Mean (sd) over instances of the oriented (partial) Spearman correlation."""
    byInstance = defaultdict(list)
    for row in rows:
        if row["algorithm"] in PM_FAMILY:
            byInstance[row["instance"]].append(row)
    perPair = defaultdict(list)
    for group in byInstance.values():
        ranks = {k: rankdata([r[k] for r in group]) for k in list(CORRELATES) + list(desiderata)
                 + ["maxprob", "reportedQuality"]}
        controls = [ranks["maxprob"], ranks["reportedQuality"]]
        for c, cSign in CORRELATES.items():
            for d, dSign in desiderata.items():
                a, b = ranks[c], ranks[d]
                if partial:
                    a, b = _residualize(a, controls), _residualize(b, controls)
                perPair[c, d].append(cSign * dSign * _corr(a, b))
    body = []
    for d in desiderata:
        cells = [d]
        for c in CORRELATES:
            values = np.array(perPair[c, d])
            values = values[np.isfinite(values)]
            cells.append(f"{fmt(values.mean())} ({fmt(values.std())})" if values.size else "–")
        body.append(cells)
    return table(["desideratum \\ correlate"] + list(CORRELATES), body)


def meansTable(rows, metrics):
    groups = defaultdict(list)
    for row in rows:
        groups[row["label"], row["maxprob"]].append(row)
    order = sorted(groups, key=lambda k: (k[1], k[0]))
    keys = ["reportedQuality"] + list(metrics)
    body = [[label, fmt(q)] + [fmt(np.nanmean([r[k] for r in groups[label, q]])) for k in keys]
            for label, q in order]
    return table(["method", "Q"] + keys, body)


def pairedTable(rows, isBaseline, isCandidate, metrics):
    """
    For each (instance, Q), compare every candidate row with the baseline row. Cells are the mean
    oriented difference (positive = candidate better) and, in brackets, the share of pairs where the
    candidate is strictly better (by more than 1e-6).
    """
    baseline = {(r["instance"], r["maxprob"]): r for r in rows if isBaseline(r)}
    diffs = defaultdict(lambda: defaultdict(list))
    for row in rows:
        base = baseline.get((row["instance"], row["maxprob"]))
        if base is None or not isCandidate(row):
            continue
        for k, sign in metrics.items():
            diffs[row["label"]][k].append(sign * (row[k] - base[k]))
    body = []
    for label in sorted(diffs):
        cells = [label]
        for k in metrics:
            values = np.array(diffs[label][k])
            values = values[np.isfinite(values)]
            cells.append(f"{fmt(values.mean())} [{np.mean(values > 1e-6):.0%}]" if values.size else "–")
        body.append(cells)
    return table(["method"] + list(metrics), body)


def buildReport(runDir):
    rows = loadRows(runDir / "assignments.csv")
    config = json.loads((runDir / "config.json").read_text())
    goodhartBeta = config.get("goodhartBeta", 0.5)
    numInstances = len({r["instance"] for r in rows})
    # Real-data runs (realSweep.py) measure a different set of desiderata; use whichever are present.
    desiderata = {k: v for k, v in ALL_DESIDERATA.items() if k in rows[0]}
    metrics = {**CORRELATES, **desiderata}
    if "datasets" in config:
        setting = (f"{numInstances} real datasets ({', '.join(config['datasets'])}), Q in {config['maxprobs']}, "
                   f"{config['samples']} BVN samples, {config['trials']} single and {config['groupTrials']} "
                   f"coordinated manipulation trials (groups of {config['groupSize']}) per assignment.")
    else:
        setting = (f"{numInstances} instances, {config['papers']} papers x {config['reviewers']} reviewers, "
                   f"{config['rings']} rings of {config['ringSize']}, Q in {config['maxprobs']}, "
                   f"{config['samples']} BVN samples and {config['trials']} manipulation trials per assignment.")
    sections = [
        f"# RQ1 report: {runDir.name}",
        setting,
        "Directions: correlates " + ", ".join(f"{k} ({'higher' if s > 0 else 'lower'} = better)" for k, s in CORRELATES.items())
        + "; desiderata " + ", ".join(f"{k} ({'higher' if s > 0 else 'lower'} = better)" for k, s in desiderata.items()) + ".",
        "## 1. Means per method and Q",
    ]
    if "dataset" in rows[0]:  # sizes differ across real datasets, so show each one separately
        for name in dict.fromkeys(r["dataset"] for r in rows):
            sections += [f"### {name}", meansTable([r for r in rows if r["dataset"] == name], metrics)]
    else:
        sections.append(meansTable(rows, metrics))
    sections += [
        "## 2. Spearman correlation, correlate vs desideratum",
        "Within each instance over the PM-paper assignments; mean (sd) over instances. "
        "Positive = a better correlate goes with a better desideratum.",
        correlationTable(rows, False, desiderata),
        "## 3. Partial Spearman correlation, controlling for Q and reported quality",
        "– = undefined: the controls explain that metric's ranking completely (e.g. trueQuality "
        "when it ranks exactly like reported quality, as on real data where they are the same).",
        correlationTable(rows, True, desiderata),
        "## 4. PM vs PLRA at the same Q",
        "Mean oriented difference (positive = PM better) and [share of (instance, Q) pairs where PM is better].",
        pairedTable(rows, lambda r: r["algorithm"] == "PLRA", lambda r: r["algorithm"] in ("PMQ", "PME"), metrics),
    ]
    if any(r["algorithm"] in GOODHART_ALGORITHMS for r in rows):
        sections += [
            f"## 5. Goodhart: correlate-targeted programs vs PMQ(beta={goodhartBeta:g}) at matched quality",
            "Positive = the correlate-targeted program is better.",
            pairedTable(rows, lambda r: r["algorithm"] == "PMQ" and float(r["param"]) == goodhartBeta,
                        lambda r: r["algorithm"] in GOODHART_ALGORITHMS, metrics),
        ]
    return "\n\n".join(sections) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    runDir = Path(argv[0]) if argv else Path(__file__).resolve().parent / "results" / "main"
    report = buildReport(runDir)
    (runDir / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
