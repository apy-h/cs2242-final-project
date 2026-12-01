"""
RQ4 figure: what FIRM's hard rules cost. One row per dataset and one color per Step-1 objective (PLRA, PM-Q,
RAMP). Left: rule violations per assignment under BvN sampling (log scale); FIRM has none in any run, which
the figure checks. Right: quality (share of Default's), BvN (hollow) against FIRM (filled). Rows with several
instances (synthetic seeds) are averaged.

Usage (repo root, after run.py):
    .venv/bin/python experiments/rq4-candidate-graph/firmFigure.py [--runs <run dir> ...]
Writes rq4Firm.png to --out.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import NullFormatter  # noqa: E402

import experimentPaths  # noqa: E402,F401
from figureStyle import dataLabel, methodColor, orderData, savePng  # noqa: E402
from rules import RULES  # noqa: E402
from run import datasetOfRow  # noqa: E402

OBJECTIVES = [("PLRA", "PLRA"), ("PM", "PM-Q"), ("RAMP", "RAMP")]  # summary.csv name, shared method name
OFFSETS = np.linspace(-0.22, 0.22, len(OBJECTIVES))  # objectives side by side within a dataset's row


def loadSummary(runDirs):
    """{(dataset, objective, pipeline): (meanQuality, violations per assignment)}, averaged over instances."""
    groups = defaultdict(list)
    for runDir in runDirs:
        if not (runDir / "summary.csv").exists():  # e.g. results/preflib, folded into results/main by the rerun
            print(f"skipping {runDir}: no summary.csv")
            continue
        with open(runDir / "summary.csv") as handle:
            for row in csv.DictReader(handle):
                pipeline = {"candidateGraph": "FIRM"}.get(row["pipeline"], row["pipeline"])  # pre-FIRM name
                groups[datasetOfRow(row), row["objective"], pipeline].append(
                    (float(row["meanQuality"]), sum(float(row[f"viol_{r}"]) for r in RULES)))
    return {key: tuple(np.mean(values, axis=0)) for key, values in groups.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    results = Path("experiments/rq4-candidate-graph/results")
    parser.add_argument("--runs", type=Path, nargs="+", default=[results / "main", results / "preflib"],
                        help="run folders to combine; missing ones are skipped")
    parser.add_argument("--out", type=Path, default=Path("experiments/rq4-candidate-graph/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    summary = loadSummary(args.runs)
    datasets = [(d, dataLabel(d)) for d in orderData(key[0] for key in summary)
                if all((d, o, p) in summary for o, _ in OBJECTIVES for p in ("FIRM", "BvN"))]
    firmViolations = max(summary[d, o, "FIRM"][1] for d, _ in datasets for o, _ in OBJECTIVES)
    assert firmViolations == 0, f"FIRM broke a rule ({firmViolations} per assignment)"

    fig, (violAx, qualAx) = plt.subplots(1, 2, figsize=(6.5, 0.3 * len(datasets) + 1.2), sharey=True,
                                         layout="constrained")
    rows = np.arange(len(datasets))[::-1]  # first dataset on top
    for offset, (objective, name) in zip(OFFSETS, OBJECTIVES):
        color, y = methodColor(name), rows + offset
        bvn, firm = (np.array([summary[d, objective, p] for d, _ in datasets]).T for p in ("BvN", "FIRM"))
        violAx.scatter(bvn[1], y, s=20, color=color, label=name)
        qualAx.hlines(y, firm[0], bvn[0], color=color, linewidth=1.2)
        qualAx.scatter(bvn[0], y, s=20, facecolors="white", edgecolors=color, zorder=3)
        qualAx.scatter(firm[0], y, s=20, color=color, zorder=3)
    violAx.set_xscale("log")
    violAx.xaxis.set_minor_formatter(NullFormatter())  # label decades only; minor labels overlap
    violAx.set_title("Rule violations per assignment\n(BvN; FIRM: 0 in every run)", fontsize=9)
    qualAx.set_title("Quality (share of Default's)\n○ BvN   ● FIRM", fontsize=9)
    for ax in (violAx, qualAx):
        ax.grid(axis="x", linewidth=0.4, alpha=0.5)
        ax.tick_params(labelsize=8)
    violAx.set_yticks(rows, [label for _, label in datasets], fontsize=8)
    fig.legend(*violAx.get_legend_handles_labels(), loc="outside upper center", ncols=len(OBJECTIVES),
               fontsize=7, frameon=False, title="Step-1 objective", title_fontsize=7)
    savePng(fig, args.out / "rq4Firm.png",
            caption="No error bars: each point is a mean over FIRM's runs or BvN's draws (and over instances "
                    "for adversarial and benchmark).")


if __name__ == "__main__":
    main()
