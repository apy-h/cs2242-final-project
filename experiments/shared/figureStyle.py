"""
Figure conventions shared by every experiment, so a variable, dataset or method looks the same in every
figure. Figures are PNG only (savePng).

- METRIC_SLOTS: one display order for every metric, grouped as quality, PM's structural correlates,
  robustness, predictability, diversity and rules, then feasibility. A synthetic metric and its empirical-data
  counterpart (colluderMass / groupMass, ...) share a slot, so empirical-data panels line up with synthetic ones.
- DATASETS and METHODS: one order, display label and color each.
- Color meanings: on ORIENTED_CMAP (red-white-blue), blue (GOOD) = in the expected direction (e.g. a better
  correlate goes with a better desideratum, or a program wins) and red (BAD) = against it. Raw, un-oriented
  values use RAW_CMAP (orange-white-purple), so a raw correlation is never read as good or bad. Blue and red
  mean nothing else in any figure.
"""

import numpy as np

from pmDatasets import EMPIRICAL_DATASETS

METRIC_SLOTS = [
    ("trueQuality",), ("reportedQuality",),
    ("avgMaxProb",), ("supportSize",), ("entropy",), ("l2Norm",),
    ("manipulationGain",), ("colluderMass", "groupMass"), ("ringHitProb", "groupHitProb"),
    ("ringMajorityProb", "groupMajorityProb"), ("reviewerSetCollision",),
    ("regionDiversity",), ("seniorCoverage",), ("coauthorCoReviews",), ("twoCycles",),
    ("coverage",), ("conflictMass",),
]
SLOT = {key: index for index, keys in enumerate(METRIC_SLOTS) for key in keys}
LABELS = {
    "trueQuality": "True quality", "reportedQuality": "Reported quality",
    "avgMaxProb": "AvgMaxProb", "supportSize": "Support size", "entropy": "Entropy", "l2Norm": "L2 norm",
    "manipulationGain": "Manipulation gain",
    "colluderMass": "Colluder mass", "groupMass": "Group mass",
    "ringHitProb": "Ring hit prob.", "groupHitProb": "Group hit prob.",
    "ringMajorityProb": "Ring majority prob.", "groupMajorityProb": "Group majority prob.",
    "reviewerSetCollision": "Reviewer-set collision",
    "regionDiversity": "Region diversity", "seniorCoverage": "Senior coverage",
    "coauthorCoReviews": "Coauthor co-reviews", "twoCycles": "2-cycles",
    "coverage": "Coverage", "conflictMass": "Conflict mass",
}
CORRELATE_KEYS = ("avgMaxProb", "supportSize", "entropy", "l2Norm")

DATASET_LABELS = {"preflib1": "PrefLib 1", "preflib2": "PrefLib 2", "preflib3": "PrefLib 3",
                  "aamas2016": "AAMAS 2016", "aamas2015": "AAMAS 2015", "iclr2018": "ICLR 2018"}
DATASET_KIND = {name: "text" if name == "iclr2018" else "bids" for name in EMPIRICAL_DATASETS}
DATASET_COLORS = dict(zip(EMPIRICAL_DATASETS, ["#1b9e77", "#66a61e", "#e6ab02", "#7570b3", "#a6761d", "#e7298a"]))

METHODS = ("Default", "MILP", "HotCRP", "PLRA", "PM-Q", "PM-E", "RAMP",
           "explicit-avgMaxProb", "explicit-l2", "explicit-entropy", "explicit-support")
METHOD_ALIASES = {"PMQ": "PM-Q", "PME": "PM-E"}  # RQ1 / RQ3 CSV names
METHOD_LABELS = {"explicit-avgMaxProb": "Explicit AvgMaxProb", "explicit-l2": "Explicit L2",
                 "explicit-entropy": "Explicit entropy", "explicit-support": "Explicit support"}
METHOD_COLORS = dict(zip(METHODS, ["#7f7f7f", "#8c564b", "#bcbd22", "#1f77b4", "#ff7f0e", "#2ca02c",
                                   "#9467bd", "#d62728", "#e377c2", "#17becf", "#393b79"]))

GOOD, BAD = "#2166ac", "#b2182b"
ORIENTED_CMAP, RAW_CMAP = "RdBu", "PuOr"


def orderMetrics(keys):
    """keys in the shared display order."""
    unknown = [k for k in keys if k not in SLOT]
    if unknown:
        raise KeyError(f"no display slot for {unknown}; add them to figureStyle.METRIC_SLOTS")
    return sorted(keys, key=SLOT.get)


def datasetLabel(name):
    """'ICLR 2018 (text)', 'AAMAS 2015 (bids)', ..."""
    return f"{DATASET_LABELS[name]} ({DATASET_KIND[name]})"


def method(name):
    """The shared method name for an experiment's family name (PMQ -> PM-Q, ...)."""
    return METHOD_ALIASES.get(name, name)


def methodLabel(name):
    name = method(name)
    return METHOD_LABELS.get(name, name)


def methodColor(name):
    return METHOD_COLORS[method(name)]


def shortNumber(value):
    """Two decimals without the leading zero (".43", "-.47"), so a heatmap cell fits at print size."""
    text = f"{abs(value):.2f}"
    text = "1" if text == "1.00" else text.lstrip("0")
    return ("-" if value < 0 and text != ".00" else "") + text


def staircase(ax, mean, labels, cmap, stars=None, split=None, title=None, fontsize=5):
    """
    Lower-triangle heatmap of a symmetric matrix (y axis bottom-to-top in label order). stars marks
    cells (e.g. where a confidence interval excludes 0); split draws a line after the first `split` labels
    (e.g. after the last structural correlate).
    """
    n = len(labels)
    rows, cols = np.indices((n, n))
    im = ax.imshow(np.where(rows >= cols, mean, np.nan), cmap=cmap, vmin=-1, vmax=1, origin="lower")
    ax.set_xticks(range(n), labels=labels, rotation=45, ha="right", rotation_mode="anchor", fontsize=6.5)
    ax.set_yticks(range(n), labels=labels, fontsize=6.5)
    ax.tick_params(length=2, pad=1.5)
    for i in range(n):
        for j in range(i + 1):
            star = "*" if stars is not None and i != j and stars[i, j] else ""
            ax.text(j, i, shortNumber(mean[i, j]) + star, ha="center", va="center", fontsize=fontsize,
                    color="w" if abs(mean[i, j]) > 0.6 else "k")
    if split:
        edge = split - 0.5
        ax.plot([-0.5, edge], [edge, edge], color="k", linewidth=1)
        ax.plot([edge, edge], [edge, n - 0.5], color="k", linewidth=1)
    for spine in ax.spines.values():
        spine.set_visible(False)
    if title:
        ax.set_title(title, fontsize=8)
    return im


def savePng(fig, path, dpi=200):
    import matplotlib.pyplot as plt

    fig.savefig(path, bbox_inches="tight", dpi=dpi)
    plt.close(fig)
    print(f"wrote {path}")
