"""
RQ2 report: read <run>/benchmark.csv from benchmark.py and write <run>/report.md.

1. How each method's quality loss (1 - trueQuality) shifts across dataset groups.
2. One table per dataset group (each empirical dataset; each synthetic similarity model, averaged over
   seeds): every metric for every method and cap Q.

Usage: .venv/bin/python experiments/rq2-benchmark/report.py experiments/rq2-benchmark/results/all7
"""

import sys
from collections import defaultdict
from pathlib import Path


import experimentPaths  # noqa: F401
from evaluation import BENCHMARK_METRICS
from methods import METHODS, RANDOMIZED
from figureStyle import orderData
from reporting import directions, fmtCi, loadRows, meanCi, meanCiCell, table

TEXT_FIELDS = ("instance", "source", "similarityModel", "method")


def groupKey(row):
    return row["instance"] if row["source"] in ("empirical", "real") else f"benchmark {row['similarityModel']}"


def methodKey(row):
    return (row["method"], row["maxprob"])


def methodOrder(key):
    return (METHODS.index(key[0]), key[1])


def methodLabel(key):
    method, maxprob = key
    return f"{method} (Q={maxprob:g})" if method in RANDOMIZED else method


def groupTable(rows):
    byMethod = defaultdict(list)
    for row in rows:
        byMethod[methodKey(row)].append(row)
    # colluderMass / ringHitProb exist only on adversarial instances (and older runs lack them).
    columns = [c for c in [*BENCHMARK_METRICS, "seconds"] if all(r.get(c) not in ("", None) for r in rows)]
    body = [[methodLabel(k), str(len(byMethod[k]))] + [meanCiCell(byMethod[k], c) for c in columns]
            for k in sorted(byMethod, key=methodOrder)]
    return table(["method", "n"] + columns, body)


def qualityShiftTable(rows):
    groups = orderData(groupKey(r) for r in rows)
    cells = defaultdict(list)
    for row in rows:
        cells[methodKey(row), groupKey(row)].append(1 - row["trueQuality"])
    keys = sorted({methodKey(r) for r in rows}, key=methodOrder)
    body = [[methodLabel(k)] + [fmtCi(*meanCi(cells[k, g])) if cells[k, g] else "–" for g in groups]
            for k in keys]
    return table(["method"] + groups, body)


def buildReport(runDir):
    rows = loadRows(runDir / "benchmark.csv", TEXT_FIELDS)
    sections = [f"# RQ2 report: {runDir.name}", f"Directions: {directions(BENCHMARK_METRICS)}.",
                "Synthetic groups: mean ± 95% CI over seeds; empirical datasets (one run each): BvN-sampled metrics show "
                "their Monte Carlo 95% interval over draws.",
                "## Quality loss (1 - trueQuality) by dataset group",
                "How much true quality each method gives up relative to the best possible assignment.",
                qualityShiftTable(rows)]
    for group in orderData(groupKey(r) for r in rows):
        groupRows = [r for r in rows if groupKey(r) == group]
        shape = f"{int(groupRows[0]['numPapers'])} papers x {int(groupRows[0]['numReviewers'])} reviewers"
        sections += [f"## {group} ({shape})", groupTable(groupRows)]
    return "\n\n".join(sections) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    runDir = Path(argv[0]) if argv else Path(__file__).resolve().parent / "results" / "all7"
    report = buildReport(runDir)
    (runDir / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
