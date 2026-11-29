"""
RQ2 figure: one bar chart per desideratum, comparing the seven methods on the six real datasets
(AAMAS 2015/2016 and PrefLib 1-3 are bids, ICLR 2018 is text). The randomized methods (PLRA, PM-Q, PM-E, RAMP) are shown at
one cap Q, as the mean over drawIntervals.py's draws with a 95% confidence interval of that mean; the
deterministic ones (Default, MILP, HotCRP) have no cap and come from benchmark.csv. Rule violations are
per 100 papers, so datasets of different sizes share an axis.

Usage (repo root, after drawIntervals.py):
    .venv/bin/python experiments/rq2-benchmark/barFigure.py [--maxprob 0.9]
Writes rq2Bars.png to --out.
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from methods import METHODS, RANDOMIZED  # noqa: E402

DATASETS = [("preflib1", "PrefLib 1 (bids)"), ("preflib2", "PrefLib 2 (bids)"),
            ("preflib3", "PrefLib 3 (bids)"), ("aamas2016", "AAMAS 2016 (bids)"), ("aamas2015", "AAMAS 2015 (bids)"),
            ("iclr2018", "ICLR 2018 (text)")]
# The desiderata only; PM's structural correlates (AvgMaxProb etc.) are not desiderata. Coverage and conflict
# mass are left out because every method gets them exactly right.
# Top row: the share-valued desiderata; bottom row: the rule-violation counts.
PANELS = [("trueQuality", "Quality (higher = better)"),
          ("regionDiversity", "Region diversity (higher = better)"),
          ("seniorCoverage", "Senior coverage (higher = better)"),
          ("coauthorCoReviews", "Coauthors co-reviewing\nper 100 papers (lower = better)"),
          ("twoCycles", "2-cycles per 100 papers (lower = better)")]
PER_PAPER = ("coauthorCoReviews", "twoCycles")
# The share-valued panels start just below their smallest bar (rounded down to 0.05) so differences show;
# the counts start at 0.
ZOOMED = ("trueQuality", "regionDiversity", "seniorCoverage")


def loadValues(benchmarkPath, intervalsPath, maxprob):
    """{(dataset, method, metric): (value, ciLow, ciHigh)}: deterministic methods from benchmark.csv (no
    interval), randomized ones at maxprob from intervals.csv. Rule counts are scaled to per 100 papers."""
    values = {}
    with open(benchmarkPath) as handle:
        for row in csv.DictReader(handle):
            if row["instance"] in dict(DATASETS) and row["method"] not in RANDOMIZED:
                scale = 100 / int(row["numPapers"])
                for metric, _ in PANELS:
                    v = float(row[metric]) * (scale if metric in PER_PAPER else 1)
                    values[row["instance"], row["method"], metric] = (v, v, v)
    with open(intervalsPath) as handle:
        for row in csv.DictReader(handle):
            if row["instance"] in dict(DATASETS) and float(row["maxprob"]) == maxprob:
                scale = 100 / int(row["numPapers"]) if row["metric"] in PER_PAPER else 1
                values[row["instance"], row["method"], row["metric"]] = tuple(
                    float(row[k]) * scale for k in ("mean", "ciLow", "ciHigh"))
    return values


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, default=Path("experiments/rq2-benchmark/results/all7"))
    parser.add_argument("--draws", type=Path, default=Path("experiments/rq2-benchmark/results/draws"))
    parser.add_argument("--maxprob", type=float, default=0.9)
    parser.add_argument("--out", type=Path, default=Path("experiments/rq2-benchmark/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    values = loadValues(args.run / "benchmark.csv", args.draws / "intervals.csv", args.maxprob)
    # Draw the datasets the runs contain (every method and metric present), in DATASETS order.
    datasets = [(d, label) for d, label in DATASETS
                if all((d, m, metric) in values for m in METHODS for metric, _ in PANELS)]
    print(f"datasets: {', '.join(d for d, _ in datasets)}")

    fig, axes = plt.subplots(2, 3, figsize=(13, 7), layout="constrained")
    positions = np.arange(len(METHODS))
    width = 0.8 / len(datasets)
    for ax, (metric, title) in zip(axes.flat, PANELS):
        for k, (dataset, label) in enumerate(datasets):
            mean, low, high = np.array([values[dataset, method, metric] for method in METHODS]).T
            ax.bar(positions + (k - (len(datasets) - 1) / 2) * width, mean, width, label=label,
                   yerr=[mean - low, high - mean], capsize=1.5, error_kw={"elinewidth": 0.8})
        if metric in ZOOMED:
            lowest = min(values[d, m, metric][1] for d, _ in datasets for m in METHODS)
            ax.set_ylim(np.floor(lowest * 20) / 20 - 0.05, 1.0)
        ax.set_title(title)
        ax.set_xticks(positions, METHODS, rotation=45, ha="right", rotation_mode="anchor")
    # The sixth slot holds the legend.
    legendAx = axes.flat[len(PANELS)]
    legendAx.axis("off")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    legendAx.legend(handles, labels, loc="center", title=f"Randomized methods at $Q = {args.maxprob:g}$;\n"
                    "error bars: 95% CI of the mean over draws")
    fig.savefig(args.out / "rq2Bars.png", bbox_inches="tight", dpi=200)
    print(f"wrote {args.out / 'rq2Bars.png'}")


if __name__ == "__main__":
    main()
