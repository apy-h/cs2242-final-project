"""
RQ5 experiment 1: where does FIRM's quality go? Three references on every instance of the suite:

- Default: PLRA at Q = 1 (no rules, no randomness);
- ILP*: Step 3's ILP over every non-conflicted pair (ilpStar.RuleProgram): every rule hard, deterministic;
- LP*_rules(Q0): the same rows relaxed, with every pair capped at Q0. An upper bound on the expected
  (observed) quality of any distribution over rule-following assignments whose pair probabilities are
  <= Q0, not an achievable optimum;

and FIRM with each Step-1 objective (PLRA, PM-Q, RAMP) at Q0 in --firm-Q0s, 20 seeded runs each (the
stream instanceRng(seed, name) restarted per objective and Q0, so at Q0 = 0.5 the runs are RQ4's). Then
  Default - ILP*            = the cost of the rules,
  ILP* - LP*_rules(Q0)      = the cost any cap-Q0 randomization must pay on top (by the bound),
  LP*_rules(Q0) - FIRM(Q0)  = FIRM's overhead (its Step-1 cap Q0/c and the shortlists).

Quality is reported two ways:
- trueQuality: on the true similarity, relative to the best conflict-free assignment (evaluation.py; on
  empirical data true = observed);
- share: observed quality relative to Default's (RQ4's measure).

FIRM runs first: its best draw (observed quality) is feasible for ILP*, so it is ILP*'s MIP start and
FIRM-best <= ILP* <= bound always holds. On --heavy-datasets (ICLR 2018) ILP* adds its forbidden-pair rows
lazily in one branch-and-bound (ilpStar, lazy=True) under --ilp-time-limit, and reports incumbent, bound,
gap and the lazy rows added. The upper-bound statements hold for this
  one, the objective the programs maximize; on the true similarity LP*_rules and ILP* are just the true
  quality of the observed-optimal solution.

Usage (repo root):
    .venv/bin/python experiments/rq5-fair-comparison/decomposition.py --quick
    .venv/bin/python experiments/rq5-fair-comparison/decomposition.py      # results/decomposition
"""

import argparse
import csv
import time
from collections import defaultdict
from pathlib import Path

import gurobipy as gp
import numpy as np

import experimentPaths  # noqa: F401
from evaluation import optimalTrueQuality
from figureStyle import dataRank, instanceDataset
from firm import runFirm
from ilpStar import RuleProgram
from instances import KINDS, instanceRng, suite
from marginals import OBJECTIVES, autoC, autoRho, solveMarginals
from methods import runDefault
from pmDatasets import EMPIRICAL_DATASETS
from reporting import fmt, fmtCi, meanCi, table, writeConfig
from rules import ruleViolations

HERE = Path(__file__).resolve().parent
Q0_GRID = (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0)  # experiment 4's grid
OBJECTIVE_NAMES = {"PLRA": "FIRM-PLRA", "PM": "FIRM-PM-Q", "RAMP": "FIRM-RAMP"}
FIELDS = ["instance", "kind", "similarityModel", "dataset", "method", "Q0", "c", "rho", "runs",
          "trueQuality", "trueQualityHalf", "share", "shareHalf", "boundShare", "gap", "status", "complete",
          "violations", "rounds", "forbiddenRows", "lazyRows", "firmBestShare", "fixedRows", "seconds"]


def runInstance(args, instance, writer):
    base = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
            "dataset": instanceDataset(instance)}
    reported = np.where(instance.conflicts(), 0.0, instance.similarity)
    start = time.time()
    default = runDefault(instance).x
    defaultSeconds = time.time() - start
    defaultQuality = float((reported * default).sum())
    bestTrue = (defaultQuality if np.array_equal(instance.trueSimilarity, instance.similarity)
                else optimalTrueQuality(instance))
    trueOf = lambda x: float((instance.trueSimilarity * x).sum() / bestTrue)  # noqa: E731
    shareOf = lambda x: float((reported * x).sum() / defaultQuality)  # noqa: E731
    writer.writerow({**base, "method": "Default", "trueQuality": trueOf(default), "share": 1.0,
                     "violations": sum(ruleViolations(instance, default.round().astype(bool)).values()),
                     "seconds": defaultSeconds})

    def programRow(method, result, q0=""):
        x = result["x"]
        return {**base, "method": method, "Q0": q0, "trueQuality": trueOf(x) if x is not None else np.nan,
                "share": shareOf(x) if x is not None else np.nan,
                "boundShare": result["bound"] / defaultQuality, "gap": result["gap"], "status": result["status"],
                "complete": int(result["complete"]), "rounds": result["rounds"],
                "forbiddenRows": result["forbiddenRows"], "fixedRows": result["fixedRows"],
                "seconds": result["seconds"]}

    best = (-np.inf, None)  # FIRM's best draw (observed quality): feasible for ILP*, its MIP start
    rho = autoRho(instance, args.rho)
    for q0 in args.firmQ0s:
        c = autoC(instance, args.c, q0)
        for objective in args.objectives:
            rng = instanceRng(args.seed, instance.name)  # restarted per objective: RQ4's draws at Q0 = 0.5
            start = time.time()
            x, _ = solveMarginals(instance, objective, q0 / c, rho, beta=args.beta)
            trues, shares, violations = [], [], 0
            for _ in range(args.runs):
                assignment, _ = runFirm(instance, x, c, rng, maxGraphs=args.maxGraphs)
                trues.append(trueOf(assignment))
                shares.append(shareOf(assignment))
                if shares[-1] > best[0]:
                    best = (shares[-1], assignment)
                violations += sum(ruleViolations(instance, assignment).values())
            (tMean, tHalf), (sMean, sHalf) = meanCi(trues), meanCi(shares)
            writer.writerow({**base, "method": OBJECTIVE_NAMES[objective], "Q0": q0, "c": c, "rho": rho,
                             "runs": args.runs, "trueQuality": tMean, "trueQualityHalf": tHalf, "share": sMean,
                             "shareHalf": sHalf, "violations": violations / args.runs,
                             "seconds": (time.time() - start) / args.runs})
            print(f"  {OBJECTIVE_NAMES[objective]}({q0}): share {sMean:.3f}, true {tMean:.3f}", flush=True)
    heavy = instance.name in args.heavyDatasets
    star = RuleProgram(instance).solve(timeLimit=args.ilpTimeLimit, lazy=heavy, start=best[1])
    row = programRow("ILP*", star)
    row["firmBestShare"] = best[0]
    row["lazyRows"] = star["rowsAdded"] if heavy else ""
    if star["x"] is not None:
        row["violations"] = sum(ruleViolations(instance, star["x"]).values())
    writer.writerow(row)
    print(f"  ILP*: share {fmt(row['share'])} (bound {fmt(row['boundShare'])}, FIRM best {fmt(best[0])}), "
          f"{star['seconds']:.1f}s, {star['rounds']} rounds, {star['forbiddenRows']} forbidden rows", flush=True)

    for q0 in (args.heavyQ0s if heavy else args.lpQ0s):
        result = RuleProgram(instance, relax=True, cap=q0).solve(timeLimit=args.ilpTimeLimit)
        writer.writerow(programRow("LP*rules", result, q0))
        print(f"  LP*rules({q0}): share {fmt(shareOf(result['x']) if result['x'] is not None else np.nan)}, "
              f"{result['seconds']:.1f}s", flush=True)



# --- report ---------------------------------------------------------------------------------------------

def buildReport(runDir):
    with open(runDir / "decomposition.csv") as handle:
        rows = list(csv.DictReader(handle))
    byKey = defaultdict(list)
    for row in rows:
        byKey[row["dataset"], row["method"], row["Q0"]].append(row)
    datasets = sorted({r["dataset"] for r in rows}, key=dataRank)

    def cell(dataset, method, q0, key):
        subset = [float(r[key]) for r in byKey.get((dataset, method, q0), []) if r[key] not in ("", "nan")]
        if not subset:
            return "–", np.nan
        mean, half = meanCi(subset) if len(subset) > 1 else (subset[0], np.nan)
        return fmtCi(mean, half), float(mean)

    sections = ["# RQ5 experiment 1: decomposing FIRM's quality loss",
                "Mean ± 95% CI over instances (synthetic seeds); empirical datasets are single instances. "
                "trueQuality: true similarity relative to the best conflict-free assignment (true = observed on "
                "empirical data). share: observed quality relative to Default's. LP*rules(Q0) is an upper bound "
                "on the expected *observed* quality (share) of any rule-following distribution with pair "
                "probabilities <= Q0; it is not achievable in general, and its trueQuality is not a bound."]
    firmQ0s = sorted({r["Q0"] for r in rows if r["method"].startswith("FIRM")}, key=float)
    for key, label in (("share", "share of Default (observed)"), ("trueQuality", "true quality")):
        for q0 in firmQ0s:
            header = ["dataset", "Default", "ILP*", f"LP*rules({q0})"] + [m for m in OBJECTIVE_NAMES.values()] + [
                "rules (Default − ILP*)", "cap (ILP* − LP*)", "FIRM overhead (LP* − FIRM-PLRA)"]
            body = []
            for dataset in datasets:
                cells = [cell(dataset, "Default", "", key), cell(dataset, "ILP*", "", key),
                         cell(dataset, "LP*rules", q0, key)]
                cells += [cell(dataset, m, q0, key) for m in OBJECTIVE_NAMES.values()]
                d, ilp, lp, firm = cells[0][1], cells[1][1], cells[2][1], cells[3][1]
                body.append([dataset] + [c[0] for c in cells] + [fmt(d - ilp), fmt(ilp - lp), fmt(lp - firm)])
            sections += [f"## {label}, Q0 = {q0}", table(header, body)]
    solve = [["dataset", "ILP* seconds", "ILP* rounds", "ILP* forbidden rows (lazy)", "FIRM best share",
              "ILP* share", "ILP* bound share", "ILP* gap", "ILP* complete", "ILP* violations", "FIRM violations"]]
    for dataset in datasets:
        star = byKey.get((dataset, "ILP*", ""), [])
        firm = [r for k, v in byKey.items() if k[0] == dataset and k[1].startswith("FIRM") for r in v]
        mean = lambda subset, k: np.mean([float(r[k]) for r in subset if r[k] not in ("", "nan")]) if subset else np.nan  # noqa: E731
        solve.append([dataset, fmt(mean(star, "seconds")), fmt(mean(star, "rounds")),
                      f"{fmt(mean(star, 'forbiddenRows'))} ({fmt(mean(star, 'lazyRows'))})",
                      fmt(mean(star, "firmBestShare")), fmt(mean(star, "share")), fmt(mean(star, "boundShare")),
                      fmt(mean(star, "gap")), fmt(mean(star, "complete")), fmt(mean(star, "violations")),
                      fmt(mean(firm, "violations"))])
    sections += ["## ILP* solves", table(solve[0], solve[1:])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "decomposition")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS)
    parser.add_argument("--datasets", nargs="*", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--objectives", nargs="+", default=list(OBJECTIVES), choices=OBJECTIVES)
    parser.add_argument("--firm-Q0s", dest="firmQ0s", type=float, nargs="+", default=[0.5, 0.9])
    parser.add_argument("--lp-Q0s", dest="lpQ0s", type=float, nargs="+", default=sorted({*Q0_GRID, 0.9}))
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"])
    parser.add_argument("--heavy-Q0s", dest="heavyQ0s", type=float, nargs="+", default=[0.5, 0.9],
                        help="LP*rules caps on the heavy datasets")
    parser.add_argument("--ilp-time-limit", dest="ilpTimeLimit", type=float, default=3600)
    parser.add_argument("--c", type=int, default=4)
    parser.add_argument("--rho", type=float, default=0.5)
    parser.add_argument("--beta", type=float, default=0.5)
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--max-graphs", dest="maxGraphs", type=int, default=50)
    parser.add_argument("--quick", action="store_true", help="quick suite, 3 runs")
    parser.add_argument("--threads", type=int, default=0,
                        help="Gurobi threads for every model of the run (0 = Gurobi's default: all cores)")
    args = parser.parse_args(argv)
    if args.quick:
        args.runs = 3
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "decomposition-quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    gp.setParam("Threads", args.threads)  # every model below, including PM's and RAMP's, inherits it
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "decomposition.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        writer.writeheader()
        for kind in args.data:
            for instance in suite(kind, quick=args.quick, datasets=args.datasets):
                start = time.time()
                print(f"{instance.name} ({instance.numPapers} x {instance.numReviewers})", flush=True)
                runInstance(args, instance, writer)
                handle.flush()
                print(f"  {instance.name} done in {time.time() - start:.1f}s", flush=True)
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
