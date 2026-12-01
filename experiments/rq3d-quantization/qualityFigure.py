"""
RQ3(d) figure: what quantizing similarities to k levels costs PM-Q (Q = 1, β = 0.5). True quality (share of
the best possible on the original similarity) against k, for every dataset in the run (in the shared
order, figureStyle.DATA_ORDER), with equal-width (uniform, solid) and equal-mass (quantile, dashed) bins.
The x-axis runs from the continuous input (square, left) to the coarsest k (right), so quality falls left
to right as quantizing gets coarser.
Synthetic data is the mean ± 95% CI over seeds.

Usage (repo root, after quantization.py):
    .venv/bin/python experiments/rq3d-quantization/qualityFigure.py [--run <run dir>]
Writes rq3dQuality.png to --out.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from figureStyle import dataColor, dataKey, dataLabel, orderData, savePng  # noqa: E402
from quantization import SCHEMES  # noqa: E402
from reporting import meanCi  # noqa: E402

# figureStyle colors only the empirical datasets; the synthetic kinds are drawn in grays.
LINESTYLES = {"uniform": "-", "quantile": "--"}
CONTINUOUS = 0  # the levels key of the unquantized input


def loadQuality(path, maxprob=1.0):
    """{(dataset, scheme, levels): [trueQuality per seed]} for PM-Q at maxprob; the continuous input under
    every scheme with levels CONTINUOUS."""
    quality = defaultdict(list)
    with open(path) as handle:
        for row in csv.DictReader(handle):
            if row["method"] == "PMQ" and float(row["maxprob"]) == maxprob:
                schemes = SCHEMES if row["scheme"] == "continuous" else (row["scheme"],)
                dataset = dataKey(row["dataset"])
                for scheme in schemes:
                    quality[dataset, scheme, int(row["levels"] or CONTINUOUS)].append(float(row["trueQuality"]))
    return quality


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, default=Path("experiments/rq3d-quantization/results/main"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq3d-quantization/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    quality = loadQuality(args.run / "quantization.csv")
    levels = sorted({k for (_, _, k) in quality if k != CONTINUOUS})
    datasets = [(d, dataLabel(d), dataColor(d))
                for d in orderData(d for (d, _, _) in quality)]
    xs = np.log2(levels + [levels[-1] * 2])  # continuous sits one octave past the largest k

    fig, ax = plt.subplots(figsize=(3.4, 2.6), layout="constrained")
    for dataset, label, color in datasets:
        for scheme in SCHEMES:
            mean, half = np.array([meanCi(quality[dataset, scheme, k]) for k in levels + [CONTINUOUS]]).T
            # The continuous point is drawn on its own: a line into it would suggest values between k = 32 and it.
            ax.plot(xs[:-1], mean[:-1], LINESTYLES[scheme], color=color, marker="o", markersize=3)
            ax.errorbar(xs[-1], mean[-1], np.nan_to_num(half[-1]), color=color, marker="s", markersize=4,
                        capsize=2)
            ax.fill_between(xs[:-1], (mean - np.nan_to_num(half))[:-1], (mean + np.nan_to_num(half))[:-1],
                            color=color, alpha=0.15, linewidth=0)
    ax.axvline((xs[-2] + xs[-1]) / 2, color="k", linewidth=0.5, linestyle=":")
    ax.set_xticks(xs, [str(k) for k in levels] + ["cont."], fontsize=8)
    ax.invert_xaxis()  # continuous first: quantizing gets coarser left to right
    ax.set_xlabel("Similarity levels k (coarser →)", fontsize=8)
    ax.set_ylabel("True quality (PM-Q)", fontsize=8)
    ax.tick_params(labelsize=8)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    # Color = dataset, line style = binning, square = the unquantized input; markerless handles show the dashes.
    handles = ([Line2D([], [], color=color, linewidth=2, label=label) for _, label, color in datasets]
               + [Line2D([], [], color="k", linestyle=LINESTYLES[s], label=f"{s} bins") for s in SCHEMES]
               + [Line2D([], [], color="k", marker="s", linestyle="", markersize=4,
                         label="continuous (unquantized)")])
    fig.legend(handles=handles, fontsize=6.5, frameon=False, loc="outside upper center", ncols=3, handlelength=2.5)
    savePng(fig, args.out / "rq3dQuality.png",
            caption=r"Bands and bars: 95% CI of the mean over the dataset's $n$ instances, "
                    r"$\bar{x} \pm t_{0.975,\,n-1}\, s/\sqrt{n}$ (adversarial $n = 10$, benchmark text $n = 3$)." "\n"
                    "True quality is exact within an instance, so the spread is between instances (seeds).")


if __name__ == "__main__":
    main()
