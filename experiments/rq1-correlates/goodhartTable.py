"""
RQ1 table: the Goodhart test as a LaTeX table. Each correlate-targeted program in goodhart.py (max entropy,
min L2, min AvgMaxProb) is compared with PM-Q(beta = goodhartBeta) at the same Q and the same reported
quality, one pair per (instance, Q), for each kind of data whose sweep.py run exists (adversarial,
benchmark, empirical). Adversarial instances are scored on their collusion rings, the others on
coordinated group attacks.

A cell is "wins/losses": in how many pairs the program is strictly better / strictly worse than PM-Q
(by more than 1e-6); the remaining pairs are ties. The correlate each program targets is not a column (it
should always win there); those counts go to the CSV and stdout.

The chart shows the same counts as shares of pairs: wins to the right in blue, losses to the left in red
(figureStyle's color meanings), one row per program and outcome, one panel per kind.

Usage (repo root):
    .venv/bin/python experiments/rq1-correlates/goodhartTable.py
Writes rq1Goodhart.tex, rq1Goodhart.png and rq1Goodhart.csv to --out.
"""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from evaluation import DIRECTIONS
from figureStyle import BAD, GOOD, LABELS, savePng  # noqa: E402
from instances import KINDS  # noqa: E402

PROGRAMS = [("maxEntropy", "Max entropy", "entropy"), ("minL2", "Min L2 norm", "l2Norm"),
            ("minAvgMaxProb", "Min AvgMaxProb", "avgMaxProb")]
# In figureStyle's metric order. Short labels so the table fits a 5.5in text width; the group headers say
# ring vs coordinated group.
RING_COLUMNS = [("manipulationGain", "Manip."), ("colluderMass", "Mass"), ("ringHitProb", "Hit"),
                ("ringMajorityProb", "Majority")]
GROUP_COLUMNS = [("manipulationGain", "Manip."), ("groupMass", "Mass"), ("groupHitProb", "Hit"),
                 ("groupMajorityProb", "Majority")]
COLUMNS = {"adversarial": (RING_COLUMNS, "collusion ring"), "benchmark": (GROUP_COLUMNS, "coordinated group"),
           "empirical": (GROUP_COLUMNS, "coordinated group")}
TOLERANCE = 1e-6


def winLoss(runDir):
    """{(program, metric): (wins, losses, pairs)} against PM-Q(goodhartBeta) at the same instance and Q."""
    beta = json.loads((Path(runDir) / "config.json").read_text()).get("goodhartBeta", 0.5)
    with open(Path(runDir) / "assignments.csv") as handle:
        rows = list(csv.DictReader(handle))
    baseline = {(r["instance"], r["maxprob"]): r for r in rows
                if r["algorithm"] == "PMQ" and float(r["param"]) == beta}
    counts = {}
    for program, _, _ in PROGRAMS:
        candidates = [r for r in rows if r["algorithm"] == program]
        for metric in [m for m, _ in RING_COLUMNS + GROUP_COLUMNS] + [c for _, _, c in PROGRAMS]:
            if any(r.get(metric) in ("", None) for r in rows):
                continue
            diffs = [DIRECTIONS[metric]
                     * (float(r[metric]) - float(baseline[r["instance"], r["maxprob"]][metric]))
                     for r in candidates]
            counts[program, metric] = (sum(d > TOLERANCE for d in diffs), sum(d < -TOLERANCE for d in diffs),
                                       len(diffs))
    return counts


def drawChart(panels, path):
    """panels: [(title, counts, columns)]. Wins (blue, right) and losses (red, left) as shares of pairs."""
    fig, axes = plt.subplots(1, len(panels), figsize=(5 * len(panels), 4.2), layout="constrained", squeeze=False)
    axes = axes[0]
    for ax, (title, counts, columns) in zip(axes, panels):
        labels, wins, losses = [], [], []
        for program, programLabel, _ in PROGRAMS:
            for metric, _ in columns:
                won, lost, pairs = counts[program, metric]
                labels.append(f"{programLabel}: {LABELS[metric]}")
                wins.append(won / pairs)
                losses.append(lost / pairs)
        y = np.arange(len(labels))[::-1]
        ax.barh(y, wins, color=GOOD, label="better than PM-Q")
        ax.barh(y, -np.array(losses), color=BAD, label="worse than PM-Q")
        ax.axvline(0, color="k", linewidth=0.8)
        for boundary in range(len(columns), len(labels), len(columns)):  # separate the programs
            ax.axhline(len(labels) - boundary - 0.5, color="0.8", linewidth=0.6)
        ax.set_xlim(-1, 1)
        ax.set_xticks([-1, -0.5, 0, 0.5, 1], ["100%", "50%", "0", "50%", "100%"])
        ax.set_yticks(y, labels, fontsize=7)
        ax.set_xlabel("share of pairs (losses left, wins right; the rest are ties)")
        ax.set_title(title, fontsize=9)
    axes[0].legend(loc="lower left", fontsize=7)
    savePng(fig, path, caption="No error bars: bars are shares of (instance, Q) pairs where the program is "
            "strictly better or worse than PM-Q (|difference| > $10^{-6}$), counts rather than estimates.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=Path, default=Path("experiments/rq1-correlates/results"),
                        help="folder holding the sweep.py runs, one subfolder per kind")
    parser.add_argument("--out", type=Path, default=Path("experiments/rq1-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    # (kind, counts, columns, title) for each kind whose run exists, in the shared data order.
    panels = []
    for kind in KINDS:
        if (args.runs / kind / "assignments.csv").exists():
            counts = winLoss(args.runs / kind)
            columns, attack = COLUMNS[kind]
            pairs = counts[PROGRAMS[0][0], columns[0][0]][2]
            panels.append((kind, counts, columns, f"{kind.capitalize()}: {attack} ({pairs} pairs)"))
    if not panels:
        raise SystemExit(f"no sweep.py runs under {args.runs} (expected {', '.join(KINDS)})")

    def cell(counts):
        wins, losses, _ = counts
        return f"{wins}/{losses}"

    with open(args.out / "rq1Goodhart.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["program", "data", "metric", "wins", "losses", "pairs"])
        for program, _, _ in PROGRAMS:
            for kind, counts, _, _ in panels:
                for (p, metric), (wins, losses, pairs) in counts.items():
                    if p == program:
                        writer.writerow([program, kind, metric, wins, losses, pairs])

    lines = [
        r"\begin{tabular}{l " + " ".join("cccc" for _ in panels) + "}",
        r"\toprule",
        " ".join(rf"& \multicolumn{{4}}{{c}}{{{title}}}" for _, _, _, title in panels) + r" \\",
        " ".join(rf"\cmidrule(lr){{{2 + 4 * i}-{5 + 4 * i}}}" for i in range(len(panels))),
        "Program & " + " & ".join(label for _, _, columns, _ in panels for _, label in columns) + r" \\",
        r"\midrule",
    ]
    for program, label, _ in PROGRAMS:
        cells = [cell(counts[program, m]) for _, counts, columns, _ in panels for m, _ in columns]
        lines.append(f"{label} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    for program, label, own in PROGRAMS:
        print(f"{label} on its own correlate ({own}): "
              + ", ".join(f"{kind} {cell(counts[program, own])}" for kind, counts, _, _ in panels))
    (args.out / "rq1Goodhart.tex").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    drawChart([(title, counts, columns) for _, counts, columns, title in panels], args.out / "rq1Goodhart.png")


if __name__ == "__main__":
    main()
