"""
RQ3(a) figures: each family's frontier of true quality vs two robustness outcomes (rows), in three figures,
each with one kind of interval (the 95% t-interval of a mean over the column's units, or none):
- rq3aFrontierSynthetic.png: one column per synthetic dataset (adversarial, 10 seeds; benchmark text, bids
  and mixed, 3 seeds each); the units are the seeds.
- rq3aFrontierEmpirical.png: the six empirical datasets averaged in one column; the units are the datasets
  (each a single instance whose outcomes are exact: re-solves, no sampling).
- rq3aFrontierEmpiricalByDataset.png: the six empirical datasets unaveraged, PrefLib 1-3 on top and AAMAS
  2016, AAMAS 2015, ICLR 2018 below (4 rows x 3 columns); no bands (one exact instance per dataset).
Rows: manipulation gain (one honest reviewer raises one score); attackers on their target paper:
colluders per ring paper on adversarial instances (colluderMass), elsewhere the expected members of a
3-reviewer group on the paper they all bid up (groupMass). Lower = more robust in both.

Within each instance, every family's points are sorted by true quality and each outcome is linearly
interpolated on a quality grid (as analyzeFrontier.py does at 0.85 / 0.90 / 0.95). A family is drawn at a
grid point only where every instance of the column reaches that quality, so the mean is always over the
same instances.

Usage (repo root):
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierFigure.py
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

import experimentPaths  # noqa: E402,F401
from analyzeFrontier import FAMILY_ORDER, TEXT_FIELDS, interpolate  # noqa: E402
from figureStyle import LABELS, dataLabel, methodColor, methodLabel, orderData, rowDataset, savePng  # noqa: E402
from instances import KINDS  # noqa: E402
from reporting import loadRows, runKind  # noqa: E402

# P(ring / group hits its paper) is left out: it shows the same ordering as the attackers' mass.
PANELS = {"adversarial": [("manipulationGain", "Manipulation gain"), ("colluderMass", "Colluders per ring paper")]}
DEFAULT_PANELS = [("manipulationGain", "Manipulation gain"), ("groupMass", "Group members on target paper")]
# Every family in figureStyle's color; only explicit AvgMaxProb is drawn thicker.
FAMILIES = [(f, "PLRA (cap $Q$)" if f == "PLRA" else methodLabel(f)) for f in FAMILY_ORDER]
HIGHLIGHT = "explicit-avgMaxProb"
GRID = np.round(np.arange(0.80, 0.9801, 0.005), 3)


def frontiers(rows, panels):
    """
    {(family, metric): (mean, half)} over instances on GRID: the mean and the half-width of its 95%
    t-interval (NaN with a single instance); NaN where some instance does not reach that quality.
    """
    groups = defaultdict(list)
    for row in rows:
        groups[row["family"], row["instance"]].append(row)
    instances = sorted({r["instance"] for r in rows})
    n = len(instances)
    tValue = stats.t.ppf(0.975, n - 1) if n > 1 else np.nan
    out = {}
    for family, _ in FAMILIES:
        for metric, _ in panels:
            values = np.array([[interpolate([(r["trueQuality"], r[metric]) for r in groups[family, i]], q)
                                if groups[family, i] else np.nan for q in GRID] for i in instances])
            complete = np.isfinite(values).all(axis=0)
            with np.errstate(invalid="ignore"):
                mean = np.where(complete, values.mean(axis=0), np.nan)
                half = (np.where(complete, tValue * values.std(axis=0, ddof=1) / np.sqrt(n), np.nan)
                        if n > 1 else np.full(len(GRID), np.nan))
            out[family, metric] = (mean, half)
    return out


def columns(data):
    """[(dataset, rows, panels)] in the shared data order: one column per dataset."""
    out = []
    for kind, rows in data:
        panels = PANELS.get(kind, DEFAULT_PANELS)
        for dataset in orderData(rowDataset(r, kind) for r in rows):
            out.append((dataset, [r for r in rows if rowDataset(r, kind) == dataset], panels))
    return out


def drawFigure(cols, path, caption, perRow=None):
    """
    Two rows (the outcomes) by one column per dataset; a single dataset gets its two panels side by side,
    so the legend fits under them. perRow wraps the datasets into blocks of that many columns, each block
    two rows tall (e.g. six datasets, perRow = 3: 4 rows x 3 columns).
    """
    single = len(cols) == 1
    if single:
        fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.0), layout="constrained", sharex=True, squeeze=False)
        columnAxes, leftAxes = [axes[0, :]], axes[0, :1]
    else:
        width = min(perRow or len(cols), len(cols))
        blocks = -(-len(cols) // width)
        fig, axes = plt.subplots(2 * blocks, width, figsize=(0.6 + 3.6 * width, 0.6 + 3.4 * 2 * blocks),
                                 layout="constrained", sharex=True, squeeze=False)
        columnAxes = [axes[2 * (i // width):2 * (i // width) + 2, i % width] for i in range(len(cols))]
        leftAxes = axes[:, 0]
    for column, (dataset, rows, panels) in zip(columnAxes, cols):
        curves = frontiers(rows, panels)
        n = len({r["instance"] for r in rows})
        for ax, (metric, label) in zip(column, panels):
            for family, name in FAMILIES:
                mean, half = curves[family, metric]
                if np.isfinite(half).any():
                    ax.fill_between(GRID, mean - half, mean + half, color=methodColor(family), alpha=0.2,
                                    linewidth=0)
                ax.plot(GRID, mean, color=methodColor(family), label=name,
                        linewidth=3 if family == HIGHLIGHT else None)
            ax.set_title(label, fontsize=9)
            ax.set_ylim(bottom=0)
        name = "Empirical datasets" if dataset == "empirical" else dataLabel(dataset)
        suffix = f" (n = {n})" if n > 1 else ""
        if single:  # one dataset: its name centered over both panels
            fig.suptitle(f"{name}{suffix}", fontsize=10)
            for ax in column:
                ax.set_xlabel(LABELS["trueQuality"])
        else:
            column[0].set_title(f"{name}{suffix}\n{panels[0][1]}", fontsize=9)
            column[-1].set_xlabel(LABELS["trueQuality"])
            column[-1].tick_params(labelbottom=True)
    for ax in leftAxes:
        ax.set_ylabel("lower = more robust")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    # The caption takes the bottom; a single dataset's centered title takes the top, so its legend goes right.
    if single:
        fig.legend(handles, labels, loc="outside right upper", ncol=1)
    else:
        fig.legend(handles, labels, loc="outside upper center", ncol=4)
    savePng(fig, path, caption=caption)


def loadRuns(runs, kinds):
    """[(kind, rows)] for each requested kind whose run exists, in the shared data order."""
    data = []
    for kind in orderData(kinds):
        runDir = runs / f"frontier-{kind}"
        if (runDir / "frontier.csv").exists():
            assert runKind(json.loads((runDir / "config.json").read_text())) == kind, runDir
            data.append((kind, loadRows(runDir / "frontier.csv", TEXT_FIELDS)))
    if not data:
        raise SystemExit(f"no frontier.py runs under {runs} (expected frontier-<kind> for {', '.join(kinds)})")
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=Path, default=Path("experiments/rq3a-explicit-correlates/results"),
                        help="folder holding the frontier.py runs (frontier-<kind>)")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS, help="kinds to draw, if run")
    parser.add_argument("--out", type=Path, default=Path("experiments/rq3a-explicit-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    data = loadRuns(args.runs, args.data)
    # Three figures, each with one kind of interval (95% CI over the column's units, or none):
    # synthetic: one column per synthetic dataset (adversarial; benchmark text, bids, mixed), units = seeds;
    # empirical: the six datasets averaged in one column, units = datasets;
    # empirical by dataset: one column per dataset, no bands.
    synthetic = columns([(k, rows) for k, rows in data if k != "empirical"])
    if synthetic:
        drawFigure(synthetic, args.out / "rq3aFrontierSynthetic.png",
                   r"Bands: 95% CI of the mean over the column's $n$ instances, "
                   r"$\bar{x} \pm t_{0.975,\,n-1}\, s/\sqrt{n}$, at each true quality." "\n"
                   "The spread is between instances (seeds); within an instance both outcomes are exact "
                   "(re-solves, no sampling).")
    empirical = [rows for k, rows in data if k == "empirical"]
    if empirical:
        rows = empirical[0]
        drawFigure([("empirical", rows, DEFAULT_PANELS)], args.out / "rq3aFrontierEmpirical.png",
                   r"Bands: 95% CI of the mean over the $n$ datasets, "
                   r"$\bar{x} \pm t_{0.975,\,n-1}\, s/\sqrt{n}$, at each true quality." "\n"
                   "Each dataset is one instance with exact outcomes (re-solves, no sampling), so the spread "
                   "is between datasets.")
        drawFigure(columns([("empirical", rows)]), args.out / "rq3aFrontierEmpiricalByDataset.png",
                   "Each empirical dataset unaveraged, a single instance with exact outcomes (re-solves, "
                   "no sampling), so there are no bands." "\n"
                   "A line stops where the family's sweep does not reach that true quality on the dataset.",
                   perRow=3)


if __name__ == "__main__":
    main()
