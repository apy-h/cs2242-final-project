"""
Figure conventions shared by every experiment, so a variable, dataset or method looks the same in every
figure. Figures are PNG only (savePng).

- METRIC_SLOTS: one display order for every metric, grouped as quality, PM's structural correlates,
  robustness, predictability, diversity and rules, then feasibility. A synthetic metric and its empirical-data
  counterpart (colluderMass / groupMass, ...) share a slot, so empirical-data panels line up with synthetic ones.
- DATA_ORDER: one order for every dataset row, panel and report section: the synthetic kinds first
  (adversarial, then benchmark text / bids / mixed), then the empirical datasets smallest first
  (pmDatasets.EMPIRICAL_DATASETS). orderData sorts any collection of dataset names into it and dataLabel
  names each one.
- METHODS: one order, display label and color each.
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
# One color per dataset, one hue family per kind of data, so a dataset's kind reads from its color:
# - adversarial: purple;
# - benchmark: oranges, dark -> light (text, bids, mixed);
# - empirical: greens for PrefLib 1-3 (dark -> light), teals for AAMAS 2016 / 2015 (dark, light), and a
#   deep teal-blue for ICLR 2018, the one text-score dataset.
# Red and blue stay reserved for GOOD / BAD. Built in OKLCH (lightness 0.47-0.78, chroma >= 0.10) and
# checked: every pair adjacent in DATA_ORDER is >= 14 OKLab dE apart under protan/deutan simulation and
# >= 15 for normal vision.
DATASET_COLORS = {"adversarial": "#863ca4",
                  "benchmark text": "#933d08", "benchmark bids": "#c76b00", "benchmark mixed": "#eaa82b",
                  "preflib1": "#0e6d2c", "preflib2": "#4a9c42", "preflib3": "#89c963",
                  "aamas2016": "#0f9485", "aamas2015": "#4fccc5", "iclr2018": "#036b9a"}
# Adversarial and benchmark instances are synthetic by definition, so their labels need not say so.
SYNTHETIC_LABELS = {"adversarial": "Adversarial", "benchmark text": "Benchmark text",
                    "benchmark bids": "Benchmark bids", "benchmark mixed": "Benchmark mixed"}
DATA_ORDER = (*SYNTHETIC_LABELS, *EMPIRICAL_DATASETS)
# Names used by runs made before the adversarial / benchmark split.
DATA_ALIASES = {"synthetic": "adversarial", **{f"synthetic{sep}{o}": f"benchmark {o}"
                                                 for o in ("text", "bids", "mixed") for sep in (" ", "-")}}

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
    """'ICLR 2018 (text)', 'AAMAS 2015 (bids)', ... (empirical datasets)."""
    return f"{DATASET_LABELS[name]} ({DATASET_KIND[name]})"


def dataKey(name):
    """The DATA_ORDER name of a dataset ('synthetic' in older runs = 'adversarial', ...)."""
    return DATA_ALIASES.get(name, name)


def datasetOf(kind, similarityModel, name):
    """The DATA_ORDER key of an instance: 'adversarial', 'benchmark <model>', or the empirical dataset's name."""
    if kind == "adversarial":
        return "adversarial"
    if kind == "benchmark":
        return f"benchmark {similarityModel}"
    return name


def instanceDataset(instance):
    """The DATA_ORDER key of an instances.Instance."""
    return datasetOf(instance.kind, instance.similarityModel, instance.name)


def rowDataset(row, kind=None):
    """
    The DATA_ORDER key of a result row (a CSV dict with instance, kind, similarityModel and possibly
    dataset). kind is the fallback for rows written before the kind column existed.
    """
    return datasetOf(row.get("kind") or kind, row.get("similarityModel"), row.get("dataset") or row["instance"])


def dataColor(name):
    """The color of any dataset (DATASET_COLORS)."""
    return DATASET_COLORS[dataKey(name)]


def dataLabel(name):
    """Display label of any dataset: 'Adversarial', 'ICLR 2018 (text)', ..."""
    key = dataKey(name)
    if key in SYNTHETIC_LABELS:
        return SYNTHETIC_LABELS[key]
    return datasetLabel(key) if key in DATASET_LABELS else name


def dataRank(name):
    """Sort key in DATA_ORDER; unknown names go last (a stable sort keeps their order)."""
    key = dataKey(name)
    return DATA_ORDER.index(key) if key in DATA_ORDER else len(DATA_ORDER)


def orderData(names):
    """The distinct names, in DATA_ORDER."""
    return sorted(dict.fromkeys(names), key=dataRank)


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


def savePng(fig, path, dpi=200, caption=None):
    """
    Save as PNG. caption: a short note set in the bottom-left corner, below everything else, stating
    what the figure's error bars or bands are (one kind per figure) and why.
    """
    import matplotlib.pyplot as plt

    if caption:
        # Below the lowest artist (legends placed outside the axes can sit below the figure's edge).
        fig.set_dpi(dpi)  # lay out at the saving resolution, so positions match the saved file
        fig.canvas.draw()  # place everything (constrained layout ignores the caption, so nothing moves)
        bottom = fig.get_tightbbox(fig.canvas.get_renderer()).y0 / fig.get_figheight()
        fig.text(0.0, bottom - 0.01, caption, ha="left", va="top", fontsize=7, color="0.25",
                 transform=fig.transFigure)
    fig.savefig(path, bbox_inches="tight", dpi=dpi)
    plt.close(fig)
    print(f"wrote {path}")
