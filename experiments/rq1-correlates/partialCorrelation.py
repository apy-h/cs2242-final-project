"""
RQ1 figure: partial Spearman correlation between PM's four structural correlates and each robustness /
diversity desideratum, controlling for the cap Q and reported quality, synthetic and real.

Partial correlation: within each instance or dataset, every metric is ranked, the ranks are regressed on
the ranks of Q and reported quality, and the residuals are correlated (as in analyze.py section 3). The
result is averaged across instances or datasets, with a 95% t-interval across them.

Oriented: every metric's sign is set so that higher = better, so a positive (blue) cell means "the better
correlate goes with the better outcome" (a good proxy) and a negative (red) cell means the opposite.
Quality is a control, so it is not shown. * = the 95% interval excludes 0.

Usage (repo root):
    .venv/bin/python experiments/rq1-correlates/partialCorrelation.py
Writes rq1PartialCorrelation.{pdf,png} (correlates x desiderata), rq1PartialCorrelationFull.{pdf,png}
(every metric x every metric, staircase like correlationMatrix.py) and the block matrices (mean, CI
half-width) as CSV to --out.
"""

import argparse
import csv
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

from correlationMatrix import CORRELATES, REAL_DESIDERATA, SYNTHETIC_DESIDERATA, loadGroups  # noqa: E402

CONTROLS = ("maxprob", "reportedQuality")
# +1 if higher is better, -1 if lower is better.
DIRECTION = {"avgMaxProb": -1, "supportSize": 1, "entropy": 1, "l2Norm": -1,
             "colluderMass": -1, "ringHitProb": -1, "ringMajorityProb": -1, "manipulationGain": -1,
             "regionDiversity": 1, "seniorCoverage": 1, "reviewerSetCollision": -1,
             "groupMass": -1, "groupHitProb": -1, "groupMajorityProb": -1}


def residualize(values, controls):
    design = np.column_stack([np.ones(len(values))] + controls)
    coef, *_ = np.linalg.lstsq(design, values, rcond=None)
    return values - design @ coef


def correlation(a, b):
    if np.std(a) < 1e-9 or np.std(b) < 1e-9:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def partialBlock(groups, desiderata):
    """Oriented partial Spearman correlation, rows = correlates, columns = desiderata:
    mean over groups and 95% t-interval half-width."""
    matrices = []
    for rows in groups.values():
        ranks = {k: rankdata([float(r[k]) for r in rows])
                 for k in [c for c, _ in CORRELATES] + [d for d, _ in desiderata] + list(CONTROLS)}
        controls = [ranks[k] for k in CONTROLS]
        ranks = {k: residualize(v, controls) for k, v in ranks.items()}
        matrices.append([[DIRECTION[c] * DIRECTION[d] * correlation(ranks[c], ranks[d]) for d, _ in desiderata]
                         for c, _ in CORRELATES])
    stack = np.array(matrices)
    n = stack.shape[0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(stack, axis=0)
        half = stats.t.ppf(0.975, n - 1) * np.nanstd(stack, axis=0, ddof=1) / np.sqrt(n)
    return mean, half


def drawBlock(ax, mean, half, desiderata, title):
    im = ax.imshow(mean, cmap="RdBu", vmin=-1, vmax=1, origin="lower")
    ax.set_xticks(range(len(desiderata)), labels=[label for _, label in desiderata], rotation=45, ha="right",
                  rotation_mode="anchor")
    ax.set_yticks(range(len(CORRELATES)), labels=[label for _, label in CORRELATES])
    for i in range(len(CORRELATES)):
        for j in range(len(desiderata)):
            star = "*" if abs(mean[i, j]) > half[i, j] else ""
            ax.text(j, i, f"{mean[i, j]:.2f}{star}", ha="center", va="center", fontsize=8,
                    color="w" if abs(mean[i, j]) > 0.6 else "k")
    ax.set_title(title, fontsize=10)
    return im


def partialMatrix(groups, metrics):
    """Oriented partial Spearman correlation of every metric with every other: mean over groups and
    95% t-interval half-width."""
    keys = [k for k, _ in metrics]
    sign = np.array([DIRECTION[k] for k in keys])
    matrices = []
    for rows in groups.values():
        ranks = {k: rankdata([float(r[k]) for r in rows]) for k in keys + list(CONTROLS)}
        controls = [ranks[k] for k in CONTROLS]
        residuals = [residualize(ranks[k], controls) for k in keys]
        rho = np.array([[correlation(a, b) for b in residuals] for a in residuals])
        matrices.append(rho * np.outer(sign, sign))
    stack = np.array(matrices)
    n = stack.shape[0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(stack, axis=0)
        half = stats.t.ppf(0.975, n - 1) * np.nanstd(stack, axis=0, ddof=1) / np.sqrt(n)
    return mean, half


def shortText(value):
    """Two decimals without the leading zero (".43", "-.47"), so a cell fits at print size."""
    text = f"{abs(value):.2f}"
    text = "1" if text == "1.00" else text.lstrip("0")
    return ("-" if value < 0 and text != ".00" else "") + text


def drawFull(ax, mean, half, metrics, title):
    """Staircase heatmap like correlationMatrix.drawMatrix, red/blue, * where the 95% CI excludes 0."""
    labels = [label for _, label in metrics]
    n = len(labels)
    rows, cols = np.indices((n, n))
    im = ax.imshow(np.where(rows >= cols, mean, np.nan), cmap="RdBu", vmin=-1, vmax=1, origin="lower")
    ax.set_xticks(range(n), labels=labels, rotation=45, ha="right", rotation_mode="anchor", fontsize=6.5)
    ax.set_yticks(range(n), labels=labels, fontsize=6.5)
    ax.tick_params(length=2, pad=1.5)
    for i in range(n):
        for j in range(i + 1):
            star = "*" if i != j and abs(mean[i, j]) > half[i, j] else ""
            ax.text(j, i, shortText(mean[i, j]) + star, ha="center", va="center", fontsize=5,
                    color="w" if abs(mean[i, j]) > 0.6 else "k")
    split = len(CORRELATES) - 0.5
    ax.plot([-0.5, split], [split, split], color="k", linewidth=1)
    ax.plot([split, split], [split, n - 0.5], color="k", linewidth=1)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(title, fontsize=8)
    return im


def writeCsv(path, mean, half, desiderata):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["correlate"] + [d for d, _ in desiderata] + [f"{d}_ci95" for d, _ in desiderata])
        for i, (c, _) in enumerate(CORRELATES):
            writer.writerow([c] + [f"{v:.4f}" for v in mean[i]] + [f"{v:.4f}" for v in half[i]])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--synthetic", type=Path, default=Path("experiments/rq1-correlates/results/main"))
    parser.add_argument("--real", type=Path, default=Path("experiments/rq1-correlates/results/real"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq1-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)

    noQuality = lambda desiderata: [(k, label) for k, label in desiderata if k != "trueQuality"]  # noqa: E731
    datasets = [("Synthetic", loadGroups(args.synthetic, "instance"), noQuality(SYNTHETIC_DESIDERATA), "instances"),
                ("Real", loadGroups(args.real, "dataset"), noQuality(REAL_DESIDERATA), "datasets")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), layout="constrained",
                             gridspec_kw={"width_ratios": [len(d) for _, _, d, _ in datasets]})
    for ax, (name, groups, desiderata, unit) in zip(axes, datasets):
        mean, half = partialBlock(groups, desiderata)
        writeCsv(args.out / f"rq1Partial{name}.csv", mean, half, desiderata)
        im = drawBlock(ax, mean, half, desiderata, f"{name} data (mean over {len(groups)} {unit})")
    fig.colorbar(im, ax=axes, label="Partial Spearman correlation\n(+ = better correlate, better outcome)",
                 shrink=0.9)
    for suffix in ("pdf", "png"):
        fig.savefig(args.out / f"rq1PartialCorrelation.{suffix}", bbox_inches="tight")
    print(f"wrote {args.out / 'rq1PartialCorrelation.pdf'}")

    # Sized for a 5.5in NeurIPS text width, so fonts print at their set sizes.
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.05), layout="constrained",
                             gridspec_kw={"width_ratios": [len(CORRELATES) + len(d) for _, _, d, _ in datasets],
                                          "wspace": 0.08})
    for ax, (name, groups, desiderata, unit) in zip(axes, datasets):
        metrics = CORRELATES + desiderata
        mean, half = partialMatrix(groups, metrics)
        im = drawFull(ax, mean, half, metrics, f"{name} data (mean over {len(groups)} {unit})")
    bar = fig.colorbar(im, ax=axes, shrink=0.7, aspect=25)
    bar.set_label("Partial Spearman correlation\n(+ = both improve together)", fontsize=6.5)
    bar.ax.tick_params(labelsize=6)
    for suffix in ("pdf", "png"):
        fig.savefig(args.out / f"rq1PartialCorrelationFull.{suffix}", bbox_inches="tight")
    print(f"wrote {args.out / 'rq1PartialCorrelationFull.pdf'}")


if __name__ == "__main__":
    main()
