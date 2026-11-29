"""
RQ3(a) figure: each family's frontier of true quality vs two robustness outcomes on RQ1's synthetic
instances (manipulation gain and colluders per ring paper; lower = more robust).

Within each instance, every family's points are sorted by true quality and each outcome is linearly
interpolated on a quality grid (as analyzeFrontier.py does at 0.85 / 0.90 / 0.95). A family is drawn at
a grid point only where every instance reaches that quality, so the mean is always over the same
instances. The line is the mean over instances, the band +-1 standard error.

Usage (repo root):
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierFigureSynthetic.py
Writes rq3Frontier.png to --out.
"""

import argparse
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from analyzeFrontier import FAMILY_ORDER, TEXT_FIELDS, interpolate  # noqa: E402
from figureStyle import methodColor, methodLabel, savePng  # noqa: E402
from reporting import loadRows  # noqa: E402

# P(ring hits its paper) is left out: it shows the same ordering as colluders per ring paper.
PANELS = [("manipulationGain", "Manipulation gain"), ("colluderMass", "Colluders per ring paper")]
# Every family in figureStyle's color; only explicit AvgMaxProb is drawn thicker.
FAMILIES = [(f, "PLRA (cap $Q$)" if f == "PLRA" else methodLabel(f)) for f in FAMILY_ORDER]
HIGHLIGHT = "explicit-avgMaxProb"
GRID = np.round(np.arange(0.80, 0.9801, 0.005), 3)


def frontiers(rows):
    """{(family, metric): (mean, standard error)} over instances on GRID; NaN where some instance
    does not reach that quality."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["family"], row["instance"]].append(row)
    instances = sorted({r["instance"] for r in rows})
    out = {}
    for family, _ in FAMILIES:
        for metric, _ in PANELS:
            values = np.array([[interpolate([(r["trueQuality"], r[metric]) for r in groups[family, i]], q)
                                for q in GRID] for i in instances])
            complete = np.isfinite(values).all(axis=0)
            mean = np.where(complete, values.mean(axis=0), np.nan)
            se = np.where(complete, values.std(axis=0, ddof=1) / np.sqrt(len(instances)), np.nan)
            out[family, metric] = (mean, se)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, default=Path("experiments/rq3a-explicit-correlates/results/frontier-synthetic"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq3a-explicit-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = loadRows(args.run / "frontier.csv", TEXT_FIELDS)
    curves = frontiers(rows)
    numInstances = len({r["instance"] for r in rows})

    fig, axes = plt.subplots(1, len(PANELS), figsize=(9, 4), layout="constrained", sharex=True)
    for ax, (metric, label) in zip(axes, PANELS):
        for family, name in FAMILIES:
            mean, se = curves[family, metric]
            ax.fill_between(GRID, mean - se, mean + se, color=methodColor(family), alpha=0.2, linewidth=0)
            ax.plot(GRID, mean, color=methodColor(family), label=name,
                    linewidth=3 if family == HIGHLIGHT else None)
        ax.set_title(label)
        ax.set_xlabel("True quality")
        ax.set_ylim(bottom=0)
    axes[0].set_ylabel(f"Mean over {numInstances} instances (lower = more robust)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=4)
    savePng(fig, args.out / "rq3Frontier.png")


if __name__ == "__main__":
    main()
