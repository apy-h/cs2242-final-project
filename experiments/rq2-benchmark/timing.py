"""
RQ2 timing run: wall-clock seconds of every method and FIRM on a few representative instances, repeated,
for runtime claims. The benchmark's own `seconds` column is only order-of-magnitude valid (parallel runs,
unequal thread caps); run this alone on an idle machine, with no gurobi.env, so every solver uses its
default thread count.

Instances (shared/instances.suite): adversarial seed 0, benchmark text / bids / mixed seed 0, AAMAS 2015
and ICLR 2018. Per (repeat, instance, method), at cap Q = --maxprob:
- solveSeconds: computing the marginals (Default, PLRA, PM-Q, PM-E, RAMP), the matching (MILP, HotCRP),
  or FIRM's Step 1;
- drawSeconds: the mean time of one integral assignment after that: one BvN draw (randomized methods,
  RAMP with its sampler mode, as in benchmark.py) or one FIRM run of Steps 2-4; blank for deterministic
  methods.
Writes <out>/timing.csv (one row per repeat) and <out>/report.md (the median over repeats).

Usage (repo root; needs Gurobi, `make -C RAMP/common` and .venv-milp):
    .venv/bin/python experiments/rq2-benchmark/timing.py [--repeats 3] [--quick]
"""

import argparse
import csv
import os
import platform
import time
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from bvnSampler import BvnSampler
from figureStyle import dataLabel, instanceDataset
from instances import instanceRng, suite
from methods import (ALL_METHODS, FIRM_METHODS, RANDOMIZED, runDefault, runFirmMethod, runHotcrp, runMilp,
                     runPlra, runPme, runPmq, runRamp)
from reporting import writeConfig

HERE = Path(__file__).resolve().parent
FIELDS = ["repeat", "instance", "dataset", "numPapers", "numReviewers", "method", "maxprob", "solveSeconds",
          "drawSeconds", "draws"]
TIMING_DATASETS = ("aamas2015", "iclr2018")


def instances(quick):
    """The representative instances: the first seed of each synthetic setting, then AAMAS 2015 and ICLR."""
    yield from suite("adversarial", quick=quick, seeds=1)
    yield from suite("benchmark", quick=quick, seeds=1)
    yield from suite("empirical", quick=quick, datasets=("preflib1",) if quick else TIMING_DATASETS)


def timeMethod(instance, method, args):
    """(solveSeconds, drawSeconds or None) for one method on one instance."""
    if method in FIRM_METHODS:
        result = runFirmMethod(instance, method, args.maxprob, args.draws, instanceRng(args.seed, instance.name))
        step1 = result.info["step1Seconds"]
        return step1, (result.seconds - step1) / args.draws
    runners = {"Default": runDefault, "MILP": runMilp, "HotCRP": runHotcrp,
               "PLRA": lambda i: runPlra(i, args.maxprob), "PM-Q": lambda i: runPmq(i, args.maxprob),
               "PM-E": lambda i: runPme(i, args.maxprob), "RAMP": lambda i: runRamp(i, args.maxprob)}
    result = runners[method](instance)
    if method not in RANDOMIZED:
        return result.seconds, None
    sampler = BvnSampler(result.x, instance.ellr, result.maxprob, region=instance.region,
                         coauthorPairs=instance.coauthorPairs, optimizeSampling=method == "RAMP")
    start = time.time()
    for _ in range(args.draws):
        sampler.sample()
    return result.seconds, (time.time() - start) / args.draws


def writeReport(rows, path):
    """Median solve and draw seconds over repeats, one table per measure (methods x instances)."""
    names = list(dict.fromkeys(r["instance"] for r in rows))
    methods = [m for m in ALL_METHODS if any(r["method"] == m for r in rows)]
    labels = {r["instance"]: dataLabel(r["dataset"]) for r in rows}
    repeats = len({r["repeat"] for r in rows})
    lines = [f"# RQ2 timing (median of {repeats} repeats, seconds)", "",
             f"Machine: {platform.platform()}, {os.cpu_count()} logical cores; every solver at its default "
             "thread count.", ""]
    for field, title in (("solveSeconds", "Solve (marginals, matching, or FIRM's Step 1)"),
                         ("drawSeconds", "One assignment after the solve (BvN draw or FIRM run)")):
        lines += [f"## {title}", "", "| method | " + " | ".join(labels[n] for n in names) + " |",
                  "|---" * (len(names) + 1) + "|"]
        for method in methods:
            cells = []
            for name in names:
                values = [r[field] for r in rows if r["method"] == method and r["instance"] == name
                          and r[field] != ""]
                cells.append(f"{np.median(values):.3g}" if values else "")
            if any(cells):  # deterministic methods have no draw row
                    lines.append(f"| {method} | " + " | ".join(cells) + " |")
        lines.append("")
    path.write_text("\n".join(lines))
    print(f"wrote {path}")


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "timing")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--maxprob", type=float, default=0.9, help="cap Q for the randomized methods and FIRM")
    parser.add_argument("--draws", type=int, default=10, help="assignments timed per randomized method")
    parser.add_argument("--methods", nargs="+", default=list(ALL_METHODS), choices=ALL_METHODS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--quick", action="store_true", help="small instances and PrefLib 1 only (a smoke test)")
    return parser.parse_args(argv)


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    rows = []
    with open(args.out / "timing.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for repeat in range(args.repeats):
            for instance in instances(args.quick):
                for method in args.methods:
                    solveSeconds, drawSeconds = timeMethod(instance, method, args)
                    row = {"repeat": repeat, "instance": instance.name, "dataset": instanceDataset(instance),
                           "numPapers": instance.numPapers, "numReviewers": instance.numReviewers,
                           "method": method, "maxprob": args.maxprob, "solveSeconds": solveSeconds,
                           "drawSeconds": "" if drawSeconds is None else drawSeconds,
                           "draws": "" if drawSeconds is None else args.draws}
                    writer.writerow(row)
                    handle.flush()
                    rows.append(row)
                    print(f"repeat {repeat} {instance.name} {method}: solve {solveSeconds:.2f}s"
                          + ("" if drawSeconds is None else f", draw {drawSeconds:.3f}s"), flush=True)
    writeReport(rows, args.out / "report.md")


if __name__ == "__main__":
    main()
