"""
RQ3(c) figure: is hiding the random perturbation function worth anything? For random β and per-pair β, one
row per dataset with the attacker's worst-case expected gain when they do not see the draw (worstGain, hollow)
and when they do (awareWorstGain, filled); the gap is valueOfHidingF, the hashing benefit. Adversarial rows
average their seeds, and each benchmark observation model (benchmark text / bids / mixed) averages its seeds.

Usage (repo root, after randomPerturbation.py):
    .venv/bin/python experiments/rq3c-random-perturbation/hidingFigure.py [--run <run dir>]
Writes rq3cHiding.png to --out.
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from figureStyle import dataKey, dataLabel, methodColor, orderData, savePng  # noqa: E402

ARMS = [("random beta", "Random global β"), ("per-pair beta", "Per-pair random β")]


def loadGains(path):
    """{(dataset key, arm): (worstGain, awareWorstGain)}, averaged over instances ('synthetic' = adversarial)."""
    rows = {}
    with open(path) as handle:
        for row in csv.DictReader(handle):
            if row["arm"] in dict(ARMS):
                rows.setdefault((dataKey(row["dataset"]), row["arm"]), []).append(
                    (float(row["worstGain"]), float(row["awareWorstGain"])))
    return {key: tuple(np.mean(values, axis=0)) for key, values in rows.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, default=Path("experiments/rq3c-random-perturbation/results/main"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq3c-random-perturbation/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    gains = loadGains(args.run / "rq3c.csv")
    present = [d for d, _ in gains if all((d, arm) in gains for arm, _ in ARMS)]
    datasets = [(d, dataLabel(d)) for d in orderData(present)]  # the shared dataset order, top to bottom

    color = methodColor("PM-Q")  # both arms are PM-Q with a random β
    height = max(2.6, 0.25 * len(datasets) + 0.8)
    fig, axes = plt.subplots(1, len(ARMS), figsize=(6.5, height), sharey=True, sharex=True, layout="constrained")
    rows = np.arange(len(datasets))[::-1]  # first dataset on top
    for ax, (arm, title) in zip(axes, ARMS):
        hidden, seen = np.array([gains[d, arm] for d, _ in datasets]).T
        ax.hlines(rows, hidden, seen, color=color, linewidth=1.5)
        ax.scatter(hidden, rows, s=28, facecolors="white", edgecolors=color, zorder=3, label="$f$ hidden")
        ax.scatter(seen, rows, s=28, color=color, zorder=3, label="$f$ seen by attacker")
        ax.set_title(title, fontsize=9)
        ax.grid(axis="x", linewidth=0.4, alpha=0.5)
    axes[0].set_yticks(rows, [label for _, label in datasets], fontsize=8)
    fig.supxlabel("Worst-case expected gain (attackers on target)", fontsize=8)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncols=2, fontsize=7,
               frameon=False)
    savePng(fig, args.out / "rq3cHiding.png",
            caption="No error bars: gains are exact expectations over the drawn perturbation (no sampling); "
                    "adversarial and benchmark points\nare means over their instances, empirical points "
                    "single instances.")


if __name__ == "__main__":
    main()
