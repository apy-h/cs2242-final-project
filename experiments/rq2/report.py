"""
RQ2 report: read <run>/benchmark.csv from benchmark.py and write <run>/report.md.

1. One table per dataset group (each real dataset; each synthetic similarity model, averaged over
   seeds): every metric for every method and cap Q.
2. How each method's quality loss (1 - trueQuality) shifts across similarity models.

Usage: .venv/bin/python experiments/rq2/report.py experiments/rq2/results/main
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from benchMetrics import METRICS

TEXT_FIELDS = ("instance", "source", "similarityModel", "method")


def loadRows(path):
    with open(path) as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for key, value in row.items():
            if key not in TEXT_FIELDS:
                row[key] = float(value)
    return rows


def fmt(value):
    return "–" if not np.isfinite(value) else f"{value:.3g}"


def table(header, body):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                     + ["| " + " | ".join(cells) + " |" for cells in body])


def groupKey(row):
    return row["instance"] if row["source"] == "real" else f"synthetic {row['similarityModel']}"


def methodKey(row):
    return (row["method"], row["maxprob"])


def methodLabel(key):
    method, maxprob = key
    return method if method in ("Default", "MILP", "HotCRP") else f"{method} (Q={maxprob:g})"


METHOD_ORDER = {"Default": 0, "MILP": 1, "HotCRP": 2, "PLRA": 3, "PM": 4, "PM-Q": 4, "PM-E": 5, "RAMP": 6}


def groupTable(rows):
    byMethod = defaultdict(list)
    for row in rows:
        byMethod[methodKey(row)].append(row)
    keys = sorted(byMethod, key=lambda k: (METHOD_ORDER[k[0]], k[1]))
    columns = list(METRICS) + ["seconds"]
    body = [[methodLabel(k), str(len(byMethod[k]))] + [fmt(np.mean([r[c] for r in byMethod[k]])) for c in columns]
            for k in keys]
    return table(["method", "n"] + columns, body)


def qualityShiftTable(rows):
    groups = sorted({groupKey(r) for r in rows})
    cells = defaultdict(list)
    for row in rows:
        cells[methodKey(row), groupKey(row)].append(1 - row["trueQuality"])
    keys = sorted({methodKey(r) for r in rows}, key=lambda k: (METHOD_ORDER[k[0]], k[1]))
    body = [[methodLabel(k)] + [fmt(np.mean(cells[k, g])) if cells[k, g] else "–" for g in groups] for k in keys]
    return table(["method"] + groups, body)


def buildReport(runDir):
    rows = loadRows(runDir / "benchmark.csv")
    directions = ", ".join(f"{k} ({'higher' if s > 0 else 'lower'} = better)" for k, s in METRICS.items())
    sections = [f"# RQ2 report: {runDir.name}", f"Directions: {directions}.",
                "## Quality loss (1 - trueQuality) by dataset group",
                "How much true quality each method gives up relative to the best possible assignment.",
                qualityShiftTable(rows)]
    for group in sorted({groupKey(r) for r in rows}):
        groupRows = [r for r in rows if groupKey(r) == group]
        shape = f"{int(groupRows[0]['numPapers'])} papers x {int(groupRows[0]['numReviewers'])} reviewers"
        sections += [f"## {group} ({shape})", groupTable(groupRows)]
    return "\n\n".join(sections) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    runDir = Path(argv[0]) if argv else Path(__file__).resolve().parent / "results" / "main"
    report = buildReport(runDir)
    (runDir / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
