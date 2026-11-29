"""
RQ1 figure: the raw Spearman correlation matrix of PM's four structural correlates and the desiderata,
every metric against every other.

For each instance (synthetic) or dataset (real), the Spearman matrix is computed over the PM-paper
assignments (PLRA, PM-Q, PM-E at every Q; the same rows as analyze.py section 2) on the metrics' actual
values (no sign flipping), then averaged across instances or datasets.

Usage (repo root):
    .venv/bin/python experiments/rq1-correlates/correlationMatrix.py
Writes rq1CorrelationMatrix.{pdf,png} (synthetic and real side by side) and the mean and sd matrices as
CSV to --out.
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

import experimentPaths  # noqa: E402,F401
from pmBridge import PM_ALGORITHMS  # noqa: E402

CORRELATES = [("avgMaxProb", "AvgMaxProb"), ("supportSize", "Support size"), ("entropy", "Entropy"),
              ("l2Norm", "L2 norm")]
SYNTHETIC_DESIDERATA = [("trueQuality", "True quality"), ("colluderMass", "Colluder mass"),
                        ("ringHitProb", "Ring hit prob."), ("ringMajorityProb", "Ring majority prob."),
                        ("manipulationGain", "Manipulation gain"), ("regionDiversity", "Region diversity"),
                        ("seniorCoverage", "Senior coverage"),
                        ("reviewerSetCollision", "Reviewer-set collision")]
REAL_DESIDERATA = [("trueQuality", "Quality"), ("manipulationGain", "Manipulation gain"),
                   ("groupMass", "Group mass"), ("groupHitProb", "Group hit prob."),
                   ("groupMajorityProb", "Group majority prob."),
                   ("reviewerSetCollision", "Reviewer-set collision")]


def loadGroups(runDir, groupKey):
    groups = {}
    with open(Path(runDir) / "assignments.csv") as handle:
        for row in csv.DictReader(handle):
            if row["algorithm"] in PM_ALGORITHMS:
                groups.setdefault(row[groupKey], []).append(row)
    return groups


def meanCorrelation(groups, metrics):
    """Mean and sd over groups of the Spearman matrix of the raw metric values."""
    matrices = []
    for rows in groups.values():
        data = np.array([[float(r[k]) for k, _ in metrics] for r in rows])
        constant = data.std(axis=0) < 1e-12
        rho = spearmanr(data).statistic
        rho[constant, :] = np.nan
        rho[:, constant] = np.nan
        matrices.append(rho)
    stack = np.array(matrices)
    return np.nanmean(stack, axis=0), np.nanstd(stack, axis=0)


def drawMatrix(ax, mean, metrics, title):
    """One staircase (triangular) heatmap: y axis bottom-to-top in metric order, so only cells on or above
    the diagonal are drawn; lines separate the correlates from the desiderata."""
    labels = [label for _, label in metrics]
    n = len(labels)
    rows, cols = np.indices((n, n))
    shown = np.where(rows >= cols, mean, np.nan)
    im = ax.imshow(shown, vmin=-1, vmax=1, origin="lower")
    ax.set_xticks(range(n), labels=labels, rotation=45, ha="right", rotation_mode="anchor")
    ax.set_yticks(range(n), labels=labels)
    for i in range(n):
        for j in range(i + 1):
            ax.text(j, i, f"{mean[i, j]:.2f}", ha="center", va="center", fontsize=7,
                    color="k" if mean[i, j] > 0.5 else "w")
    split = len(CORRELATES) - 0.5
    ax.plot([-0.5, split], [split, split], color="k", linewidth=1.5)
    ax.plot([split, split], [split, n - 0.5], color="k", linewidth=1.5)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(title)
    return im


def plotMatrices(panels, path):
    widths = [len(metrics) for _, metrics, _ in panels]
    fig, axes = plt.subplots(1, len(panels), figsize=(17, 7.5), layout="constrained",
                             gridspec_kw={"width_ratios": widths, "wspace": 0.08})
    for ax, (mean, metrics, title) in zip(axes, panels):
        im = drawMatrix(ax, mean, metrics, title)
    fig.colorbar(im, ax=axes, label="Spearman correlation", shrink=0.8)
    for suffix in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{suffix}"), bbox_inches="tight")
    plt.close(fig)


def writeCsv(path, mean, sd, metrics):
    names = [k for k, _ in metrics]
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric"] + names + [f"{k}_sd" for k in names])
        for i, name in enumerate(names):
            writer.writerow([name] + [f"{v:.4f}" for v in mean[i]] + [f"{v:.4f}" for v in sd[i]])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--synthetic", type=Path, default=Path("experiments/rq1-correlates/results/main"))
    parser.add_argument("--real", type=Path, default=Path("experiments/rq1-correlates/results/real"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq1-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)

    panels = []
    for name, runDir, groupKey, desiderata, unit in [
            ("Synthetic", args.synthetic, "instance", SYNTHETIC_DESIDERATA, "instances"),
            ("Real", args.real, "dataset", REAL_DESIDERATA, "datasets")]:
        groups = loadGroups(runDir, groupKey)
        metrics = CORRELATES + desiderata
        mean, sd = meanCorrelation(groups, metrics)
        writeCsv(args.out / f"rq1Correlation{name}.csv", mean, sd, metrics)
        panels.append((mean, metrics, f"{name} data (mean over {len(groups)} {unit})"))
        print(f"{name}: {', '.join(sorted(groups))}")
    plotMatrices(panels, args.out / "rq1CorrelationMatrix")
    print(f"wrote {args.out / 'rq1CorrelationMatrix.pdf'}")


if __name__ == "__main__":
    main()
