"""
RQ1 analysis: read <run>/assignments.csv from sweepSynthetic.py and write <run>/report.md.

Every correlation and difference is oriented so that a POSITIVE number means "a better structural
correlate goes with a better desideratum" (or "the first method is better"), using the directions in
evaluation.CORRELATES and evaluation.RING_DESIDERATA.

1. Means of every metric per method and cap Q.
2. Spearman correlation between each correlate and each desideratum, computed within each instance
   over the PM-paper assignments (PLRA, PMQ, PME at every Q) and averaged over instances.
3. The same as a partial Spearman correlation, controlling for Q and reported quality: does a better
   correlate help beyond what the cap and the quality trade-off already explain?
4. PM vs PLRA at the same Q (same max probability): paired differences per (instance, Q).
5. Goodhart: correlate-targeted programs vs PMQ(goodhartBeta) at matched quality.

Usage: .venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/synthetic
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

import experimentPaths  # noqa: F401
from evaluation import ALL_DESIDERATA, CORRELATES
from goodhart import GOODHART_ALGORITHMS
from pmBridge import PM_ALGORITHMS
from reporting import directions, fmt, fmtCi, loadRows, meanCi, meanCiCell, table

TEXT_FIELDS = ("algorithm", "label", "param", "dataset")


def residualize(values, controls):
    """values minus their least-squares fit on the controls (and an intercept)."""
    design = np.column_stack([np.ones(len(values))] + controls)
    coef, *_ = np.linalg.lstsq(design, values, rcond=None)
    return values - design @ coef


def correlation(a, b):
    """Pearson correlation; NaN when either side is constant (up to float noise on residualized ranks)."""
    if np.std(a) < 1e-9 or np.std(b) < 1e-9:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def correlationTable(rows, partial, desiderata):
    """Mean ± 95% CI over instances of the oriented (partial) Spearman correlation."""
    byInstance = defaultdict(list)
    for row in rows:
        if row["algorithm"] in PM_ALGORITHMS:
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
                    a, b = residualize(a, controls), residualize(b, controls)
                perPair[c, d].append(cSign * dSign * correlation(a, b))
    body = []
    for d in desiderata:
        cells = [d]
        for c in CORRELATES:
            values = np.array(perPair[c, d])
            values = values[np.isfinite(values)]
            cells.append(fmtCi(*meanCi(values)) if values.size else "–")
        body.append(cells)
    return table(["desideratum \\ correlate"] + list(CORRELATES), body)


def meansTable(rows, metrics):
    groups = defaultdict(list)
    for row in rows:
        groups[row["label"], row["maxprob"]].append(row)
    order = sorted(groups, key=lambda k: (k[1], k[0]))
    keys = ["reportedQuality"] + list(metrics)
    body = [[label, fmt(q)] + [meanCiCell(groups[label, q], k) for k in keys] for label, q in order]
    return table(["method", "Q"] + keys, body)


def pairedTable(rows, isBaseline, isCandidate, metrics):
    """
    For each (instance, Q), compare every candidate row with the baseline row. Cells are the mean
    oriented difference ± its 95% CI (positive = candidate better) and, in brackets, the share of pairs
    where the candidate is strictly better (by more than 1e-6).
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
            cells.append(f"{fmtCi(*meanCi(values))} [{np.mean(values > 1e-6):.0%}]" if values.size else "–")
        body.append(cells)
    return table(["method"] + list(metrics), body)


def buildReport(runDir):
    rows = loadRows(runDir / "assignments.csv", TEXT_FIELDS)
    config = json.loads((runDir / "config.json").read_text())
    goodhartBeta = config.get("goodhartBeta", 0.5)
    numInstances = len({r["instance"] for r in rows})
    # Empirical-data runs (sweepEmpirical.py) measure a different set of desiderata; use whichever are present.
    desiderata = {k: v for k, v in ALL_DESIDERATA.items() if k in rows[0]}
    metrics = {**CORRELATES, **desiderata}
    c = config
    if "datasets" in c:
        present = dict.fromkeys(r["dataset"] for r in rows)  # a dataset whose run did not finish is absent
        setting = (f"{numInstances} empirical datasets ({', '.join(present)}), Q in {c['maxprobs']}, "
                   f"{c['samples']} BvN samples, {c['trials']} single and {c['groupTrials']} coordinated "
                   f"manipulation trials (groups of {c['groupSize']}) per assignment.")
    else:
        setting = (f"{numInstances} instances, {c['papers']} papers x {c['reviewers']} reviewers, "
                   f"{c['rings']} rings of {c['ringSize']}, Q in {c['maxprobs']}, "
                   f"{c['samples']} BvN samples and {c['trials']} manipulation trials per assignment.")
    sections = [
        f"# RQ1 report: {runDir.name}",
        setting,
        f"Directions: correlates {directions(CORRELATES)}; desiderata {directions(desiderata)}.",
        "## 1. Means per method and Q",
        "Mean ± 95% CI over instances; on an empirical dataset (one run), BvN-sampled metrics show their Monte Carlo "
        "95% interval over draws.",
    ]
    if "dataset" in rows[0]:  # sizes differ across empirical datasets, so show each one separately
        for name in dict.fromkeys(r["dataset"] for r in rows):
            sections += [f"### {name}", meansTable([r for r in rows if r["dataset"] == name], metrics)]
    else:
        sections.append(meansTable(rows, metrics))
    sections += [
        "## 2. Spearman correlation, correlate vs desideratum",
        "Within each instance over the PM-paper assignments; mean ± 95% CI over instances. "
        "Positive = a better correlate goes with a better desideratum.",
        correlationTable(rows, False, desiderata),
        "## 3. Partial Spearman correlation, controlling for Q and reported quality",
        "– = undefined: the controls explain that metric's ranking completely (e.g. trueQuality "
        "when it ranks exactly like reported quality, as on empirical data where they are the same).",
        correlationTable(rows, True, desiderata),
        "## 4. PM vs PLRA at the same Q",
        "Mean oriented difference ± 95% CI (positive = PM better) and [share of (instance, Q) pairs where "
        "PM is better].",
        pairedTable(rows, lambda r: r["algorithm"] == "PLRA", lambda r: r["algorithm"] in ("PMQ", "PME"),
                    metrics),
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
    runDir = Path(argv[0]) if argv else Path(__file__).resolve().parent / "results" / "synthetic"
    report = buildReport(runDir)
    (runDir / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
