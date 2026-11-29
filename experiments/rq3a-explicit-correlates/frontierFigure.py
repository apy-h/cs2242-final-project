"""
RQ3(a) figure: each family's frontier of true quality vs two robustness outcomes, one row of panels per
kind of data whose frontier.py run exists (adversarial, benchmark, empirical, in the shared order):
- manipulation gain (one honest reviewer raises one score);
- attackers on their target paper: colluders per ring paper on adversarial instances (colluderMass),
  elsewhere the expected members of a 3-reviewer group on the paper they all bid up (groupMass; the
  same slot in figureStyle.METRIC_SLOTS).
Lower = more robust in both.

Within each instance (an empirical dataset is one instance), every family's points are sorted by true
quality and each outcome is linearly interpolated on a quality grid (as analyzeFrontier.py does at
0.85 / 0.90 / 0.95). A family is drawn at a grid point only where every instance of the row reaches that
quality, so the mean is always over the same instances. The line is the mean over instances, the band
+-1 standard error.

Usage (repo root):
    .venv/bin/python experiments/rq3a-explicit-correlates/frontierFigure.py [--data adversarial]
Writes rq3Frontier.png to --out.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from analyzeFrontier import FAMILY_ORDER, TEXT_FIELDS, interpolate, runKind  # noqa: E402
from figureStyle import LABELS, methodColor, methodLabel, orderData, savePng  # noqa: E402
from instances import KINDS  # noqa: E402
from reporting import loadRows  # noqa: E402

# P(ring / group hits its paper) is left out: it shows the same ordering as the attackers' mass.
PANELS = {"adversarial": [("manipulationGain", "Manipulation gain"), ("colluderMass", "Colluders per ring paper")]}
DEFAULT_PANELS = [("manipulationGain", "Manipulation gain"), ("groupMass", "Group members on target paper")]
# Every family in figureStyle's color; only explicit AvgMaxProb is drawn thicker.
FAMILIES = [(f, "PLRA (cap $Q$)" if f == "PLRA" else methodLabel(f)) for f in FAMILY_ORDER]
HIGHLIGHT = "explicit-avgMaxProb"
GRID = np.round(np.arange(0.80, 0.9801, 0.005), 3)


def frontiers(rows, panels):
    """{(family, metric): (mean, standard error)} over instances on GRID; NaN where some instance
    does not reach that quality."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["family"], row["instance"]].append(row)
    instances = sorted({r["instance"] for r in rows})
    out = {}
    for family, _ in FAMILIES:
        for metric, _ in panels:
            values = np.array([[interpolate([(r["trueQuality"], r[metric]) for r in groups[family, i]], q)
                                if groups[family, i] else np.nan for q in GRID] for i in instances])
            complete = np.isfinite(values).all(axis=0)
            with np.errstate(invalid="ignore"):
                mean = np.where(complete, values.mean(axis=0), np.nan)
                se = np.where(complete, values.std(axis=0, ddof=1) / np.sqrt(len(instances)), np.nan)
            out[family, metric] = (mean, se)
    return out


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

    fig, axes = plt.subplots(len(data), 2, figsize=(9, 0.6 + 3.4 * len(data)), layout="constrained",
                             sharex=True, squeeze=False)
    for row, (kind, rows) in zip(axes, data):
        panels = PANELS.get(kind, DEFAULT_PANELS)
        curves = frontiers(rows, panels)
        numInstances = len({r["instance"] for r in rows})
        for ax, (metric, label) in zip(row, panels):
            for family, name in FAMILIES:
                mean, se = curves[family, metric]
                ax.fill_between(GRID, mean - se, mean + se, color=methodColor(family), alpha=0.2, linewidth=0)
                ax.plot(GRID, mean, color=methodColor(family), label=name,
                        linewidth=3 if family == HIGHLIGHT else None)
            ax.set_title(f"{kind.capitalize()}: {label}" if len(data) > 1 else label)
            ax.set_ylim(bottom=0)
        unit = "datasets" if kind == "empirical" else "instances"
        row[0].set_ylabel(f"Mean over {numInstances} {unit}\n(lower = more robust)")
    for ax in axes[-1]:
        ax.set_xlabel(LABELS["trueQuality"])
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=4)
    savePng(fig, args.out / "rq3Frontier.png")


if __name__ == "__main__":
    main()
