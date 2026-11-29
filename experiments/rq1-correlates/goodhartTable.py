"""
RQ1 table: the Goodhart test as a LaTeX table. Each correlate-targeted program in goodhart.py (max entropy,
min L2, min AvgMaxProb) is compared with PM-Q(beta = goodhartBeta) at the same Q and the same reported
quality, one pair per (instance, Q) on synthetic data and per (dataset, Q) on empirical data.

A cell is "wins/losses": in how many pairs the program is strictly better / strictly worse than PM-Q
(by more than 1e-6); the remaining pairs are ties. The correlate each program targets is not a column (it
should always win there); those counts go to the CSV and stdout.

The chart shows the same counts as shares of pairs: wins to the right in blue, losses to the left in red
(figureStyle's color meanings), one row per program and outcome, synthetic and empirical side by side.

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

PROGRAMS = [("maxEntropy", "Max entropy", "entropy"), ("minL2", "Min L2 norm", "l2Norm"),
            ("minAvgMaxProb", "Min AvgMaxProb", "avgMaxProb")]
# In figureStyle's metric order. Short labels so the table fits a 5.5in text width; the group headers say
# ring vs coordinated group.
SYNTHETIC_COLUMNS = [("manipulationGain", "Manip."), ("colluderMass", "Mass"), ("ringHitProb", "Hit"),
                     ("ringMajorityProb", "Majority")]
EMPIRICAL_COLUMNS = [("manipulationGain", "Manip."), ("groupMass", "Mass"), ("groupHitProb", "Hit"),
                ("groupMajorityProb", "Majority")]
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
        for metric in [m for m, _ in SYNTHETIC_COLUMNS + EMPIRICAL_COLUMNS] + [c for _, _, c in PROGRAMS]:
            if metric not in rows[0]:
                continue
            diffs = [DIRECTIONS[metric]
                     * (float(r[metric]) - float(baseline[r["instance"], r["maxprob"]][metric]))
                     for r in candidates]
            counts[program, metric] = (sum(d > TOLERANCE for d in diffs), sum(d < -TOLERANCE for d in diffs),
                                       len(diffs))
    return counts


def drawChart(panels, path):
    """panels: [(title, counts, columns)]. Wins (blue, right) and losses (red, left) as shares of pairs."""
    fig, axes = plt.subplots(1, len(panels), figsize=(10, 4.2), layout="constrained")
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
    savePng(fig, path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--synthetic", type=Path, default=Path("experiments/rq1-correlates/results/synthetic"))
    parser.add_argument("--empirical", type=Path, default=Path("experiments/rq1-correlates/results/empirical"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq1-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    synthetic, empirical = winLoss(args.synthetic), winLoss(args.empirical)
    nSynthetic = synthetic[PROGRAMS[0][0], SYNTHETIC_COLUMNS[0][0]][2]
    nEmpirical = empirical[PROGRAMS[0][0], EMPIRICAL_COLUMNS[0][0]][2]

    def cell(counts):
        wins, losses, _ = counts
        return f"{wins}/{losses}"

    with open(args.out / "rq1Goodhart.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["program", "data", "metric", "wins", "losses", "pairs"])
        for program, _, _ in PROGRAMS:
            for data, counts in (("synthetic", synthetic), ("empirical", empirical)):
                for (p, metric), (wins, losses, pairs) in counts.items():
                    if p == program:
                        writer.writerow([program, data, metric, wins, losses, pairs])

    lines = [
        r"\begin{tabular}{l cccc cccc}",
        r"\toprule",
        rf"& \multicolumn{{4}}{{c}}{{Synthetic: collusion ring ({nSynthetic} pairs)}} "
        rf"& \multicolumn{{4}}{{c}}{{Empirical: coordinated group ({nEmpirical} pairs)}} \\",
        r"\cmidrule(lr){2-5} \cmidrule(lr){6-9}",
        "Program & " + " & ".join(label for _, label in SYNTHETIC_COLUMNS + EMPIRICAL_COLUMNS) + r" \\",
        r"\midrule",
    ]
    for program, label, _ in PROGRAMS:
        cells = [cell(synthetic[program, m]) for m, _ in SYNTHETIC_COLUMNS]
        cells += [cell(empirical[program, m]) for m, _ in EMPIRICAL_COLUMNS]
        lines.append(f"{label} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    for program, label, own in PROGRAMS:
        print(f"{label} on its own correlate ({own}): synthetic {cell(synthetic[program, own])}, "
              f"empirical {cell(empirical[program, own])}")
    (args.out / "rq1Goodhart.tex").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    drawChart([(f"Synthetic: collusion ring ({nSynthetic} pairs)", synthetic, SYNTHETIC_COLUMNS),
               (f"Empirical: coordinated group ({nEmpirical} pairs)", empirical, EMPIRICAL_COLUMNS)], args.out / "rq1Goodhart.png")


if __name__ == "__main__":
    main()
