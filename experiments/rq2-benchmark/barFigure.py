"""
RQ2 figures: one bar chart per desideratum, comparing the seven methods and FIRM, one figure per kind of
data (rq2BarsAdversarial.png, rq2BarsBenchmark.png, rq2BarsEmpirical.png). One bar color per dataset
(figureStyle's dataset order and colors). The randomized methods (PLRA, PM-Q, PM-E, RAMP) and FIRM are shown
at one cap Q (FIRM: final cap Q0 = Q, with PLRA as its Step 1; its PM and RAMP variants are within about
0.01 of it). Rule violations are per 100 papers, so datasets of different sizes share an axis. Adversarial
figures add the two collusion-ring panels. With --timing, every figure adds a runtime panel: seconds to
produce one assignment (the solve plus one BvN draw or one FIRM run; the solve alone for deterministic
methods), the median over timing.py's repeats, on log scale, with no error bars; it covers only the
instances timing.py timed (seed 0 of each synthetic kind, AAMAS 2015 and ICLR 2018).

Error bars:
- synthetic kinds (adversarial, benchmark): 95% t-interval of the mean over instances (seeds);
- empirical datasets (one instance each): the randomized methods' 95% CI over drawIntervalsEmpirical.py's
  draws, FIRM's mean +- 1.96 SE over its draws, and none for the deterministic methods (Default, MILP,
  HotCRP) or for FIRM's quality (computed from its mean assignment).

Usage (repo root, after benchmark.py, the FIRM run, drawIntervalsEmpirical.py and, for --timing, timing.py):
    .venv/bin/python experiments/rq2-benchmark/barFigure.py [--data adversarial benchmark empirical] [--maxprob 0.9]
        [--timing experiments/rq2-benchmark/results/timing/timing.csv]
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from figureStyle import dataColor, dataLabel, orderData, rowDataset, savePng  # noqa: E402
from instances import KINDS  # noqa: E402
from methods import METHODS, RANDOMIZED  # noqa: E402
from reporting import meanCi  # noqa: E402

FIRM = "FIRM"
BAR_METHODS = list(METHODS) + [FIRM]
# The desiderata only; PM's structural correlates (AvgMaxProb etc.) are not desiderata. Coverage and conflict
# mass are left out because every method gets them exactly right.
PANELS = [("trueQuality", "Quality (higher = better)"),
          ("regionDiversity", "Region diversity (higher = better)"),
          ("seniorCoverage", "Senior coverage (higher = better)"),
          ("coauthorCoReviews", "Coauthors co-reviewing\nper 100 papers (lower = better)"),
          ("twoCycles", "2-cycles per 100 papers (lower = better)")]
RING_PANELS = [("colluderMass", "Colluders per ring paper\n(lower = better)"),
               ("ringHitProb", "P(ring paper gets ≥ 1 colluder)\n(lower = better)")]
PER_PAPER = ("coauthorCoReviews", "twoCycles")
RUNTIME_PANEL = ("runtime", "Seconds per assignment\n(log scale, lower = better)")
LOG_SCALE = ("runtime",)
# The share-valued panels start just below their smallest bar (rounded down to 0.05) so differences show;
# the counts and ring measures start at 0.
ZOOMED = ("trueQuality", "regionDiversity", "seniorCoverage")


def readRows(path):
    with open(path) as handle:
        return list(csv.DictReader(handle))


def methodOf(row, firmMethod):
    """The bar a row belongs to: a METHODS name, FIRM (its chosen Step-1 variant), or None to skip."""
    if row["method"] == firmMethod:
        return FIRM
    return row["method"] if row["method"] in METHODS else None


def selected(row, method, maxprob):
    """Deterministic methods have one row per instance; randomized ones and FIRM are taken at maxprob."""
    return method not in RANDOMIZED and method != FIRM or float(row["maxprob"]) == maxprob


def syntheticValues(rows, kind, panels, maxprob, firmMethod):
    """{(dataset, method, metric): (mean, ciLow, ciHigh)} over the kind's instances (seeds)."""
    perInstance = defaultdict(list)
    for row in rows:
        method = methodOf(row, firmMethod)
        if row.get("kind") != kind or method is None or not selected(row, method, maxprob):
            continue
        scale = 100 / int(row["numPapers"])
        for metric, _ in panels:
            if row.get(metric) not in ("", None):
                v = float(row[metric]) * (scale if metric in PER_PAPER else 1)
                perInstance[rowDataset(row), method, metric].append(v)
    out = {}
    for key, values in perInstance.items():
        mean, half = meanCi(values)
        half = 0.0 if not np.isfinite(half) else half
        out[key] = (mean, mean - half, mean + half)
    return out


def empiricalValues(rows, intervalsPath, panels, maxprob, firmMethod):
    """
    {(dataset, method, metric): (mean, ciLow, ciHigh)} on the empirical datasets: deterministic methods from
    benchmark.csv (no interval), randomized ones from intervals.csv, FIRM with +- 1.96 SE over its draws.
    """
    out = {}
    for row in rows:
        method = methodOf(row, firmMethod)
        if row.get("kind") != "empirical" or method is None or not selected(row, method, maxprob):
            continue
        if method in RANDOMIZED:
            continue  # from intervals.csv below
        scale = 100 / int(row["numPapers"])
        for metric, _ in panels:
            if row.get(metric) in ("", None):
                continue
            factor = scale if metric in PER_PAPER else 1
            v = float(row[metric]) * factor
            se = row.get(f"{metric}Se")
            half = 1.959964 * float(se) * factor if method == FIRM and se not in ("", None) else 0.0
            out[row["instance"], method, metric] = (v, v - half, v + half)
    for row in readRows(intervalsPath):
        if float(row["maxprob"]) == maxprob and row["method"] in RANDOMIZED:
            scale = 100 / int(row["numPapers"]) if row["metric"] in PER_PAPER else 1
            out[row["instance"], row["method"], row["metric"]] = tuple(
                float(row[k]) * scale for k in ("mean", "ciLow", "ciHigh"))
    return out


def runtimeValues(timingPath, firmMethod):
    """
    {(dataset, method, "runtime"): (seconds, seconds, seconds)}: the median over repeats of the solve plus
    one assignment (drawSeconds, blank for deterministic methods) from timing.py's timing.csv.
    """
    perRepeat = defaultdict(list)
    for row in readRows(timingPath):
        method = FIRM if row["method"] == firmMethod else row["method"] if row["method"] in METHODS else None
        if method is None:
            continue
        seconds = float(row["solveSeconds"]) + (float(row["drawSeconds"]) if row["drawSeconds"] else 0.0)
        perRepeat[row["dataset"], method].append(seconds)
    return {(d, m, "runtime"): (float(np.median(v)),) * 3 for (d, m), v in perRepeat.items()}


def drawFigure(values, panels, path, legendTitle, caption, legendOutside=False):
    """One bar chart per panel (methods on the x-axis, one bar per dataset) plus a legend panel."""
    datasets = orderData(key[0] for key in values)
    methods = [m for m in BAR_METHODS if any((d, m, panels[0][0]) in values for d in datasets)]
    columns = (len(panels) + 1) // 2 if legendOutside else (3 if len(panels) < 6 else 4)
    fig, axes = plt.subplots(2, columns, figsize=(4.4 * columns, 7), layout="constrained")
    positions = np.arange(len(methods))
    width = 0.8 / len(datasets)
    for ax, (metric, title) in zip(axes.flat, panels):
        for k, dataset in enumerate(datasets):
            cells = [values.get((dataset, m, metric), (np.nan,) * 3) for m in methods]
            mean, low, high = np.array(cells).T
            x = positions + (k - (len(datasets) - 1) / 2) * width
            ax.bar(x, mean, width, label=dataLabel(dataset), color=dataColor(dataset))
            # Error bars only where there is an interval: deterministic methods have none to show.
            withInterval = high > low
            if withInterval.any():
                ax.errorbar(x[withInterval], mean[withInterval],
                            yerr=[(mean - low)[withInterval], (high - mean)[withInterval]],
                            fmt="none", ecolor="k", elinewidth=0.8, capsize=1.5)
        if metric in LOG_SCALE:
            ax.set_yscale("log")
        if metric in ZOOMED:
            lowest = np.nanmin([values[key][1] for key in values if key[2] == metric])
            ax.set_ylim(np.floor(lowest * 20) / 20 - 0.05, 1.0)
        ax.set_title(title)
        ax.set_xticks(positions, methods, rotation=45, ha="right", rotation_mode="anchor")
    for ax in axes.flat[len(panels):]:
        ax.axis("off")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    if legendOutside:
        fig.legend(handles, labels, loc="outside upper center", ncol=len(labels), title=legendTitle)
    else:
        axes.flat[len(panels)].legend(handles, labels, loc="center", title=legendTitle)
    savePng(fig, path, caption=caption)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    results = Path("experiments/rq2-benchmark/results")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS, help="one figure per kind")
    parser.add_argument("--run", type=Path, default=results / "all7", help="the seven methods' run")
    parser.add_argument("--firm", type=Path, default=results / "firm", help="FIRM's run (skipped if missing)")
    parser.add_argument("--draws", type=Path, default=results / "draws-empirical",
                        help="drawIntervalsEmpirical.py's output (empirical figure)")
    parser.add_argument("--firm-method", dest="firmMethod", default="FIRM-PLRA",
                        help="which FIRM variant the FIRM bar shows")
    parser.add_argument("--maxprob", type=float, default=0.9, help="cap Q of the randomized methods and FIRM")
    parser.add_argument("--timing", type=Path, default=None,
                        help="timing.py's timing.csv: adds a runtime panel to every figure")
    parser.add_argument("--out", type=Path, default=results / "figures")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = readRows(args.run / "benchmark.csv")
    if (args.firm / "benchmark.csv").exists():
        rows += readRows(args.firm / "benchmark.csv")
    for kind in args.data:
        panels = PANELS + (RING_PANELS if kind == "adversarial" else [])
        panels += [RUNTIME_PANEL] if args.timing else []
        if kind == "empirical":
            values = empiricalValues(rows, args.draws / "intervals.csv", panels, args.maxprob, args.firmMethod)
            caption = (r"Error bars: 95% CI of the mean over $m$ draws of one fixed dataset, "
                       r"$\bar{x} \pm 1.96\, s/\sqrt{m}$ ($m = 10^4$ BvN draws; FIRM: $m = 30$)." "\n"
                       "Each dataset is a single instance, so only sampling error exists; deterministic "
                       "methods (Default, MILP, HotCRP) have none.")
        else:
            values = syntheticValues(rows, kind, panels, args.maxprob, args.firmMethod)
            n = len({r["instance"] for r in rows if r.get("kind") == kind
                     and rowDataset(r, kind) == orderData(k[0] for k in values)[0]}) if values else 0
            caption = (r"Error bars: 95% CI of the mean over the dataset's $n$ instances, "
                       rf"$\bar{{x}} \pm t_{{0.975,\,n-1}}\, s/\sqrt{{n}}$ ($n = {n}$)." "\n"
                       "The spread is between instances (seeds), which dominates the sampling error within each.")
        if args.timing:
            caption += ("\nSeconds per assignment: the solve plus one BvN draw or FIRM run (the solve alone for "
                        "deterministic methods), median of 3 timed repeats on one instance per dataset "
                        + ("(AAMAS 2015 and ICLR 2018 only)" if kind == "empirical" else "(seed 0)")
                        + ", no error bars.")
            values.update({k: v for k, v in runtimeValues(args.timing, args.firmMethod).items()
                           if k[0] in {key[0] for key in values}})
        if not values:
            print(f"{kind}: no rows, skipped")
            continue
        title = f"Randomized methods and FIRM at $Q = {args.maxprob:g}$"
        drawFigure(values, panels, args.out / f"rq2Bars{kind.capitalize()}.png", title, caption,
                   legendOutside=bool(args.timing))


if __name__ == "__main__":
    main()
