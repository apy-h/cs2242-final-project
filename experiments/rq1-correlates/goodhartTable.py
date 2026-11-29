"""
RQ1 table: the Goodhart test as a LaTeX table. Each correlate-targeted program in goodhart.py (max entropy,
min L2, min AvgMaxProb) is compared with PM-Q(beta = goodhartBeta) at the same Q and the same reported
quality, one pair per (instance, Q) on synthetic data and per (dataset, Q) on real data.

A cell is "wins/losses": in how many pairs the program is strictly better / strictly worse than PM-Q
(by more than 1e-6); the remaining pairs are ties. The first column is the correlate the program targets,
so it should always win there; those counts go to the CSV and stdout, not the table.

Usage (repo root):
    .venv/bin/python experiments/rq1-correlates/goodhartTable.py
Writes rq1Goodhart.tex and rq1Goodhart.csv to --out.
"""

import argparse
import csv
import json
from pathlib import Path

import experimentPaths  # noqa: F401
from desiderata import DIRECTIONS

PROGRAMS = [("maxEntropy", "Max entropy", "entropy"), ("minL2", "Min L2 norm", "l2Norm"),
            ("minAvgMaxProb", "Min AvgMaxProb", "avgMaxProb")]
# Short labels so the table fits a 5.5in text width; the group headers say ring vs coordinated group.
SYNTHETIC_COLUMNS = [("colluderMass", "Mass"), ("ringHitProb", "Hit"), ("ringMajorityProb", "Majority"),
                     ("manipulationGain", "Manip.")]
REAL_COLUMNS = [("groupMass", "Mass"), ("groupHitProb", "Hit"), ("groupMajorityProb", "Majority"),
                ("manipulationGain", "Manip.")]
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
        for metric in [m for m, _ in SYNTHETIC_COLUMNS + REAL_COLUMNS] + [c for _, _, c in PROGRAMS]:
            if metric not in rows[0]:
                continue
            diffs = [DIRECTIONS[metric]
                     * (float(r[metric]) - float(baseline[r["instance"], r["maxprob"]][metric]))
                     for r in candidates]
            counts[program, metric] = (sum(d > TOLERANCE for d in diffs), sum(d < -TOLERANCE for d in diffs),
                                       len(diffs))
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--synthetic", type=Path, default=Path("experiments/rq1-correlates/results/main"))
    parser.add_argument("--real", type=Path, default=Path("experiments/rq1-correlates/results/real"))
    parser.add_argument("--out", type=Path, default=Path("experiments/rq1-correlates/results/figures"))
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    synthetic, real = winLoss(args.synthetic), winLoss(args.real)
    nSynthetic = synthetic[PROGRAMS[0][0], SYNTHETIC_COLUMNS[0][0]][2]
    nReal = real[PROGRAMS[0][0], REAL_COLUMNS[0][0]][2]

    def cell(counts):
        wins, losses, _ = counts
        return f"{wins}/{losses}"

    with open(args.out / "rq1Goodhart.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["program", "data", "metric", "wins", "losses", "pairs"])
        for program, _, _ in PROGRAMS:
            for data, counts in (("synthetic", synthetic), ("real", real)):
                for (p, metric), (wins, losses, pairs) in counts.items():
                    if p == program:
                        writer.writerow([program, data, metric, wins, losses, pairs])

    lines = [
        r"\begin{tabular}{l cccc cccc}",
        r"\toprule",
        rf"& \multicolumn{{4}}{{c}}{{Synthetic: collusion ring ({nSynthetic} pairs)}} "
        rf"& \multicolumn{{4}}{{c}}{{Real: coordinated group ({nReal} pairs)}} \\",
        r"\cmidrule(lr){2-5} \cmidrule(lr){6-9}",
        "Program & " + " & ".join(label for _, label in SYNTHETIC_COLUMNS + REAL_COLUMNS) + r" \\",
        r"\midrule",
    ]
    for program, label, _ in PROGRAMS:
        cells = [cell(synthetic[program, m]) for m, _ in SYNTHETIC_COLUMNS]
        cells += [cell(real[program, m]) for m, _ in REAL_COLUMNS]
        lines.append(f"{label} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    for program, label, own in PROGRAMS:
        print(f"{label} on its own correlate ({own}): synthetic {cell(synthetic[program, own])}, "
              f"real {cell(real[program, own])}")
    (args.out / "rq1Goodhart.tex").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
