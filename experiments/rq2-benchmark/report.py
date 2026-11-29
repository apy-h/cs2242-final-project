"""
RQ2 report: read <run>/benchmark.csv from benchmark.py and write <run>/report.md.

1. How each method's quality loss (1 - trueQuality) shifts across datasets.
2. One table per dataset, in the shared order (figureStyle.DATA_ORDER): adversarial and each benchmark
   similarity model (averaged over seeds), then each empirical dataset. Every metric for every method and
   cap Q; the ring metrics (colluderMass, ringHitProb) only where the run recorded them (adversarial).

Reads runs made before the shared suite too: their rows have `source` ("synthetic" = benchmark, "real" or
"empirical") instead of `kind`.

Usage: .venv/bin/python experiments/rq2-benchmark/report.py experiments/rq2-benchmark/results/all7
"""

import argparse
import math
from collections import defaultdict
from pathlib import Path

import experimentPaths  # noqa: F401
from evaluation import BENCHMARK_METRICS
from methods import METHODS, RANDOMIZED
from figureStyle import orderData
from reporting import directions, fmtCi, loadRows, meanCi, meanCiCell, table

TEXT_FIELDS = ("instance", "kind", "source", "similarityModel", "method")
SOURCE_KINDS = {"synthetic": "benchmark", "real": "empirical", "empirical": "empirical"}  # older runs


def kindOf(row):
    """The row's kind of data; older runs record `source` instead."""
    return row.get("kind") or SOURCE_KINDS[row["source"]]


def groupKey(row):
    """The dataset a row belongs to: 'adversarial', 'benchmark <model>', or the empirical dataset's name."""
    kind = kindOf(row)
    if kind == "adversarial":
        return "adversarial"
    if kind == "benchmark":
        return f"benchmark {row['similarityModel']}"
    return row["instance"]


def methodKey(row):
    return (row["method"], row["maxprob"])


def methodOrder(key):
    return (METHODS.index(key[0]), key[1])


def methodLabel(key):
    method, maxprob = key
    return f"{method} (Q={maxprob:g})" if method in RANDOMIZED else method


def recorded(rows, column):
    """
    Whether any row has a value for column (ring metrics: adversarial rows only; older runs lack them).
    'any', not 'all': one failed run (all NaN) must not hide a column for the whole group.
    """
    return any(isinstance(r.get(column), float) and not math.isnan(r[column]) for r in rows)


def groupTable(rows):
    byMethod = defaultdict(list)
    for row in rows:
        byMethod[methodKey(row)].append(row)
    columns = [c for c in [*BENCHMARK_METRICS, "seconds"] if recorded(rows, c)]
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
                "Synthetic datasets (adversarial, benchmark): mean ± 95% CI over seeds; empirical datasets "
                "(one run each): BvN-sampled metrics show their Monte Carlo 95% interval over draws.",
                "## Quality loss (1 - trueQuality) by dataset",
                "How much true quality each method gives up relative to the best possible assignment.",
                qualityShiftTable(rows)]
    for group in orderData(groupKey(r) for r in rows):
        groupRows = [r for r in rows if groupKey(r) == group]
        shape = f"{int(groupRows[0]['numPapers'])} papers x {int(groupRows[0]['numReviewers'])} reviewers"
        sections += [f"## {group} ({shape})", groupTable(groupRows)]
    return "\n\n".join(sections) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("runDir", type=Path, help="a benchmark.py output directory, e.g. results/all7")
    args = parser.parse_args(argv)
    report = buildReport(args.runDir)
    (args.runDir / "report.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
