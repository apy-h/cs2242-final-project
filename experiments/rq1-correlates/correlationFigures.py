"""
RQ1 figures: Spearman correlations between PM's four structural correlates and the desiderata, synthetic
and empirical side by side. Plain correlations and partial ones (controlling for the cap Q and reported
quality), each drawn twice:
- raw: the correlation itself (RAW_CMAP: orange = negative, purple = positive; not good or bad);
- oriented: every metric's sign set so that higher = better, so blue = the two improve together (the
  correlate tracks the desideratum) and red = one improves while the other worsens.
Plus the oriented partial block (correlates x desiderata), the compact summary.

Within each synthetic instance or empirical dataset, over the PM-paper assignments (PLRA, PM-Q, PM-E at every
Q; the rows of analyze.py sections 2-3), every metric is ranked; partial correlations first regress the
ranks on the ranks of Q and reported quality. The matrices are averaged across instances or datasets with
a 95% t-interval; * = the interval excludes 0. The empirical panel uses the synthetic panel's order (its
group-attack metrics take the ring metrics' places; it has no region or seniority measures). Quality is a
control of the partial correlations, so it is left out of those.

Usage (repo root):
    .venv/bin/python experiments/rq1-correlates/correlationFigures.py
Writes rq1Correlation{Raw,Oriented}.png, rq1PartialCorrelation{Raw,Oriented}.png, rq1PartialCorrelation.png
and the matrices (mean and 95% CI half-width) as CSV to --out.
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

import experimentPaths  # noqa: E402,F401
from analyze import correlation, residualize  # noqa: E402
from evaluation import ATTACK_DESIDERATA, CORRELATES, DIRECTIONS, RING_DESIDERATA
from figureStyle import (LABELS, ORIENTED_CMAP, RAW_CMAP, orderMetrics, savePng,  # noqa: E402
                         staircase)
from pmBridge import PM_ALGORITHMS  # noqa: E402
from reporting import meanCi  # noqa: E402

CONTROLS = ("maxprob", "reportedQuality")
CORRELATE_LIST = orderMetrics(CORRELATES)


def loadGroups(runDir, groupKey):
    """{instance or dataset: [rows of the PM-paper assignments]}."""
    groups = {}
    with open(Path(runDir) / "assignments.csv") as handle:
        for row in csv.DictReader(handle):
            if row["algorithm"] in PM_ALGORITHMS:
                groups.setdefault(row[groupKey], []).append(row)
    return groups


def correlationMatrices(groups, keys, partial):
    """(groups x k x k) Spearman (partial) correlations of keys, one matrix per instance or dataset."""
    matrices = []
    for rows in groups.values():
        ranks = {k: rankdata([float(r[k]) for r in rows]) for k in list(keys) + list(CONTROLS)}
        if partial:
            controls = [ranks[k] for k in CONTROLS]
            ranks = {k: residualize(ranks[k], controls) for k in keys}
        matrices.append([[1.0 if a == b else correlation(ranks[a], ranks[b]) for b in keys] for a in keys])
    return np.array(matrices)


def panels(args):
    """(name, groups, metric keys, unit) for the synthetic and empirical runs, in the shared metric order."""
    return [("Synthetic", loadGroups(args.synthetic, "instance"), orderMetrics({**CORRELATES, **RING_DESIDERATA}),
             "instances"),
            ("Empirical", loadGroups(args.empirical, "dataset"), orderMetrics({**CORRELATES, **ATTACK_DESIDERATA}),
             "datasets")]


def drawPair(data, partial, oriented, path):
    """One figure: synthetic and empirical staircases of the (partial) correlation, raw or oriented."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), layout="constrained",
                             gridspec_kw={"width_ratios": [len(keys) for _, _, keys, _ in data], "wspace": 0.08})
    for ax, (name, groups, keys, unit) in zip(axes, data):
        stack = correlationMatrices(groups, keys, partial)
        if oriented:
            signs = np.array([DIRECTIONS[k] for k in keys])
            stack = stack * np.outer(signs, signs)
        mean, half = meanCi(stack)
        im = staircase(ax, mean, [LABELS[k] for k in keys], ORIENTED_CMAP if oriented else RAW_CMAP,
                       stars=np.abs(mean) > half, split=1 + max(keys.index(c) for c in CORRELATES),
                       title=f"{name} data (mean over {len(groups)} {unit})")
    kind = "Partial Spearman correlation" if partial else "Spearman correlation"
    meaning = "oriented: + = both better together" if oriented else "raw"
    bar = fig.colorbar(im, ax=axes, shrink=0.7, aspect=25)
    bar.set_label(f"{kind}\n({meaning})", fontsize=6.5)
    bar.ax.tick_params(labelsize=6)
    savePng(fig, path)


def drawBlock(data, path, csvDir):
    """Oriented partial correlations, correlates (rows) x desiderata (columns); also written as CSV."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), layout="constrained",
                             gridspec_kw={"width_ratios": [len(keys) - len(CORRELATE_LIST) for _, _, keys, _ in data]})
    for ax, (name, groups, keys, unit) in zip(axes, data):
        desiderata = [k for k in keys if k not in CORRELATES]
        stack = correlationMatrices(groups, keys, partial=True)
        signs = np.array([DIRECTIONS[k] for k in keys])
        mean, half = meanCi(stack * np.outer(signs, signs))
        rows, cols = [keys.index(c) for c in CORRELATE_LIST], [keys.index(d) for d in desiderata]
        block, blockHalf = mean[np.ix_(rows, cols)], half[np.ix_(rows, cols)]
        im = ax.imshow(block, cmap=ORIENTED_CMAP, vmin=-1, vmax=1, origin="lower")
        ax.set_xticks(range(len(cols)), labels=[LABELS[d] for d in desiderata], rotation=45, ha="right",
                      rotation_mode="anchor")
        ax.set_yticks(range(len(rows)), labels=[LABELS[c] for c in CORRELATE_LIST])
        for i in range(len(rows)):
            for j in range(len(cols)):
                star = "*" if abs(block[i, j]) > blockHalf[i, j] else ""
                ax.text(j, i, f"{block[i, j]:.2f}{star}", ha="center", va="center", fontsize=8,
                        color="w" if abs(block[i, j]) > 0.6 else "k")
        ax.set_title(f"{name} data (mean over {len(groups)} {unit})", fontsize=10)
        with open(csvDir / f"rq1Partial{name}.csv", "w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["correlate"] + desiderata + [f"{d}_ci95" for d in desiderata])
            for i, c in enumerate(CORRELATE_LIST):
                writer.writerow([c] + [f"{v:.4f}" for v in block[i]] + [f"{v:.4f}" for v in blockHalf[i]])
    fig.colorbar(im, ax=axes, label="Partial Spearman correlation\n(oriented: + = both better together)",
                 shrink=0.9)
    savePng(fig, path)


def writeRawCsv(data, csvDir):
    """The plain (raw) correlation matrices: mean and 95% CI half-width."""
    for name, groups, keys, _ in data:
        mean, half = meanCi(correlationMatrices(groups, keys, partial=False))
        with open(csvDir / f"rq1Correlation{name}.csv", "w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["metric"] + list(keys) + [f"{k}_ci95" for k in keys])
            for i, k in enumerate(keys):
                writer.writerow([k] + [f"{v:.4f}" for v in mean[i]] + [f"{v:.4f}" for v in half[i]])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--synthetic", type=Path, default=Path("experiments/rq1-correlates/results/synthetic"))
    parser.add_argument("--empirical", type=Path, default=Path("experiments/rq1-correlates/results/empirical"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq1-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    data = panels(args)
    partialData = [(name, groups, [k for k in keys if k != "trueQuality"], unit) for name, groups, keys, unit in data]
    for oriented, suffix in ((False, "Raw"), (True, "Oriented")):
        drawPair(data, False, oriented, args.out / f"rq1Correlation{suffix}.png")
        drawPair(partialData, True, oriented, args.out / f"rq1PartialCorrelation{suffix}.png")
    drawBlock(partialData, args.out / "rq1PartialCorrelation.png", args.out)
    writeRawCsv(data, args.out)


if __name__ == "__main__":
    main()
