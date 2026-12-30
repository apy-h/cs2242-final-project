"""
RQ5 experiment 5: how often does FIRM redraw or fail, against the paper's bounds (firmTheory.py)?

FIRM runs unchanged, observed through firm.py's hooks (onList: every raw list and why T_p rejected it;
onGraph: every Step-3 ILP, feasible or not). Two samplers:
- pivotal: FIRM as run everywhere (exactly c*ell reviewers per list, so "too short" cannot happen);
- independent: the independent coins the proofs assume, with the full test T_p including
  |L_p| >= ceil(theta * c * ell), theta = 0.6 (Table 3's).

Two modes:
- log: the main setting on every dataset (Q0 = 0.5, c = 4 or autoC, rho = autoRho as the paper's runs),
  the three Step-1 objectives. With the pivotal sampler and the stream instanceRng(seed, name) restarted
  per objective, these are RQ4's runs, so the logged counts are those of the paper's experiments.
- stress: PLRA objective on adversarial seeds 0-2 and one benchmark seed per observation model, over
  c x rho (rho as given, not raised: a Step 1 that cannot cover demand is recorded as infeasible) x the
  share of reviewers kept (instanceVariants.dropReviewers: fewer reviewers = tighter capacity).

Per configuration: list failures by reason, the empirical list failure rate eps_hat (failed raw lists /
raw lists) and the worst paper's, draws per paper, the redraw rate delta_hat (infeasible ILPs / ILPs;
timeouts apart), attempts per run, runs that gave up (maxGraphs graphs or 10,000 draws of one list), ILP
variables and rows, solve time; and the bounds: Lemma 2's three terms and eps_UB, Lemma 3's delta_adm (inf
when rho >= theta (1 - eps_UB): the lemma is vacuous there), Proposition 3's variables and rows.

Usage (repo root):
    .venv/bin/python experiments/rq5-fair-comparison/failures.py --mode log --quick
    .venv/bin/python experiments/rq5-fair-comparison/failures.py --mode log       # results/failures-log
    .venv/bin/python experiments/rq5-fair-comparison/failures.py --mode stress    # results/failures-stress
"""

import argparse
import csv
import math
import time
from collections import Counter
from pathlib import Path

import gurobipy as gp
import numpy as np

import experimentPaths  # noqa: F401
from figureStyle import dataRank, instanceDataset
from firm import LIST_FAILURES, independentSample, pivotalSample, runFirm
from firmTheory import THETA, lemma2Terms, lemma3Bound, lemma3Threshold, pairMasses, proposition3
from instanceVariants import dropReviewers
from instances import KINDS, instanceRng, suite
from marginals import OBJECTIVES, autoC, autoRho, solveMarginals
from pmDatasets import EMPIRICAL_DATASETS
from reporting import fmt, table, writeConfig

HERE = Path(__file__).resolve().parent
SAMPLERS = {"pivotal": pivotalSample, "independent": independentSample}
FIELDS = (["instance", "kind", "similarityModel", "dataset", "objective", "sampler", "Q0", "c", "rho", "keep",
           "numPapers", "numReviewers", "ellp", "ellr", "numRegions", "runs", "status", "gaveUp",
           "listsDrawn", "epsHat", "epsHatWorstPaper"] + [f"fail_{r}" for r in LIST_FAILURES]
          + ["meanDrawsPerPaper", "maxDrawsPerPaper", "graphs", "infeasibleGraphs", "timeouts", "deltaHat",
             "meanAttempts", "maxAttempts", "meanVariables", "meanRows", "meanMilpSeconds", "meanRunSeconds",
             "X2", "Xco", "epsUB"] + [f"bound_{r}" for r in LIST_FAILURES]
          + ["deltaAdmUB", "rhoThreshold", "variablesUB", "rowsUB"])


def runConfig(args, instance, objective, samplerName, q0, c, rho, keep, rng):
    row = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
           "dataset": instanceDataset(instance), "objective": objective, "sampler": samplerName, "Q0": q0,
           "c": c, "rho": rho, "keep": keep, "numPapers": instance.numPapers,
           "numReviewers": instance.numReviewers, "ellp": instance.ellp, "ellr": instance.ellr,
           "numRegions": instance.numRegions, "runs": args.runs}
    bounds = lemma2Terms(c, instance.ellp, instance.numRegions, THETA)
    eps = bounds["epsUB"]
    row.update(epsUB=eps, deltaAdmUB=lemma3Bound(c, rho, instance.ellr, instance.numReviewers, eps, THETA),
               rhoThreshold=lemma3Threshold(eps, THETA), **{f"bound_{r}": bounds[r] for r in LIST_FAILURES})
    try:
        x, _ = solveMarginals(instance, objective, q0 / c, rho, beta=args.beta)
    except RuntimeError:
        return {**row, "status": "step1Infeasible"}
    x2, xco = pairMasses(instance, x)
    row.update(X2=x2, Xco=xco, **{k: v for k, v in proposition3(
        instance.numPapers, instance.numReviewers, instance.numRegions, c, instance.ellp,
        min(eps, 0.999), x2 + xco).items() if k in ("variablesUB", "rowsUB")})

    reasons, perPaperDraws, perPaperFails, graphs = Counter(), [], [], []
    drawsThisRun = np.zeros(instance.numPapers, dtype=int)
    failsThisRun = np.zeros(instance.numPapers, dtype=int)

    def onList(paper, reviewers, reason):
        drawsThisRun[paper] += 1
        if reason is not None:
            reasons[reason] += 1
            failsThisRun[paper] += 1

    minLength = math.ceil(THETA * c * instance.ellp) if samplerName == "independent" else None
    attempts, runSeconds, gaveUp = [], [], 0
    for _ in range(args.runs):
        drawsThisRun[:] = 0
        failsThisRun[:] = 0
        before = len(graphs)
        start = time.time()
        try:
            runFirm(instance, x, c, rng, maxGraphs=args.maxGraphs, sampler=SAMPLERS[samplerName],
                    minLength=minLength, onList=onList, onGraph=graphs.append)
        except RuntimeError:
            gaveUp += 1
        runSeconds.append(time.time() - start)
        attempts.append(len(graphs) - before)
        perPaperDraws.append(drawsThisRun.copy())
        perPaperFails.append(failsThisRun.copy())
    draws, fails = np.sum(perPaperDraws, axis=0), np.sum(perPaperFails, axis=0)
    infeasible = sum(g["status"] in (gp.GRB.INFEASIBLE, gp.GRB.INF_OR_UNBD) for g in graphs)
    timeouts = sum(g["timedOut"] for g in graphs)
    return {**row, "status": "ok", "gaveUp": gaveUp, "listsDrawn": int(draws.sum()),
            "epsHat": float(fails.sum() / draws.sum()), "epsHatWorstPaper": float(np.max(fails / np.maximum(draws, 1))),
            **{f"fail_{r}": reasons[r] for r in LIST_FAILURES},
            "meanDrawsPerPaper": float(np.mean(perPaperDraws)), "maxDrawsPerPaper": int(np.max(perPaperDraws)),
            "graphs": len(graphs), "infeasibleGraphs": infeasible, "timeouts": timeouts,
            "deltaHat": infeasible / len(graphs) if graphs else np.nan,
            "meanAttempts": float(np.mean(attempts)), "maxAttempts": int(np.max(attempts)),
            "meanVariables": float(np.mean([g["variables"] for g in graphs])) if graphs else np.nan,
            "meanRows": float(np.mean([g["constraints"] for g in graphs])) if graphs else np.nan,
            "meanMilpSeconds": float(np.mean([g["milpSeconds"] for g in graphs])) if graphs else np.nan,
            "meanRunSeconds": float(np.mean(runSeconds))}


def logConfigs(args):
    for kind in args.data:
        for instance in suite(kind, quick=args.quick, datasets=args.datasets):
            c, rho = autoC(instance, args.c, args.Q0), autoRho(instance, args.rho)
            for samplerName in args.samplers:
                for objective in args.objectives:
                    # RQ4's stream: restarted per objective (and per sampler, so both face the same luck).
                    yield instance, objective, samplerName, c, rho, 1.0, instanceRng(args.seed, instance.name)


def stressConfigs(args):
    bases = [*suite("adversarial", quick=args.quick, seeds=None if args.quick else args.stressSeeds),
             *suite("benchmark", quick=args.quick, seeds=None if args.quick else 1)]
    for base in bases:
        for keep in args.keeps:
            instance = dropReviewers(base, keep, instanceRng(args.seed, f"{base.name}/drop"))
            for c in args.cs:
                for rho in args.rhos:
                    for samplerName in args.samplers:
                        yield (instance, "PLRA", samplerName, c, rho, keep,
                               instanceRng(args.seed, instance.name))


def buildReport(runDir, mode):
    with open(runDir / "failures.csv") as handle:
        rows = list(csv.DictReader(handle))
    rows.sort(key=lambda r: (dataRank(r["dataset"]), r["instance"]))
    sections = [f"# RQ5 experiment 5: FIRM's failures and redraws ({mode})",
                f"theta = {THETA} for the bounds (Table 3); the pivotal sampler (FIRM as run) always draws exactly "
                "c*ell reviewers, so its lists are never too short and the bounds, which assume independent "
                "coins, are a reference only. eps_hat = failed raw lists / raw lists; delta_hat = infeasible "
                "ILPs / ILPs; deltaAdmUB = inf means Lemma 3 is vacuous (rho >= theta(1 - eps_UB) = rhoThreshold)."]
    header = ["instance", "objective", "sampler", "c", "rho", "keep", "status", "eps_hat (worst paper)", "eps_UB",
              "no senior / few regions / short", "delta_hat", "delta_adm UB", "rho threshold", "attempts (max)",
              "gave up", "ILP vars (UB)", "ILP rows (UB)", "run s"]
    body = []
    for r in rows:
        if r["status"] != "ok":
            body.append([r["instance"], r["objective"], r["sampler"], r["c"], fmt(r["rho"]), r["keep"], r["status"]]
                        + ["–"] * (len(header) - 7))
            continue
        body.append([r["instance"], r["objective"], r["sampler"], r["c"], fmt(r["rho"]), r["keep"], r["status"],
                     f"{fmt(r['epsHat'])} ({fmt(r['epsHatWorstPaper'])})", fmt(r["epsUB"]),
                     f"{r['fail_noSenior']} / {r['fail_tooFewRegions']} / {r['fail_tooShort']}",
                     fmt(r["deltaHat"]), "inf (vacuous)" if r["deltaAdmUB"] == "inf" else fmt(r["deltaAdmUB"]),
                     fmt(r["rhoThreshold"]), f"{fmt(r['meanAttempts'])} ({r['maxAttempts']})", r["gaveUp"],
                     f"{fmt(r['meanVariables'])} ({fmt(r['variablesUB'])})",
                     f"{fmt(r['meanRows'])} ({fmt(r['rowsUB'])})", fmt(r["meanRunSeconds"])])
    sections.append(table(header, body))
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mode", required=True, choices=["log", "stress"])
    parser.add_argument("--out", type=Path, help="default: results/failures-<mode>")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS, help="log mode")
    parser.add_argument("--datasets", nargs="*", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS)
    parser.add_argument("--objectives", nargs="+", default=list(OBJECTIVES), choices=OBJECTIVES)
    parser.add_argument("--samplers", nargs="+", default=list(SAMPLERS), choices=list(SAMPLERS))
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--Q0", type=float, default=0.5)
    parser.add_argument("--c", type=int, default=4, help="log mode (lowered by autoC where needed)")
    parser.add_argument("--rho", type=float, default=0.5, help="log mode (raised by autoRho where needed)")
    parser.add_argument("--beta", type=float, default=0.5)
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--max-graphs", dest="maxGraphs", type=int, default=50)
    parser.add_argument("--cs", type=int, nargs="+", default=[2, 3, 4, 6, 8], help="stress mode")
    parser.add_argument("--rhos", type=float, nargs="+", default=[0.3, 0.5, 0.7, 0.9, 1.0], help="stress mode")
    parser.add_argument("--keeps", type=float, nargs="+", default=[1.0, 0.9, 0.85], help="stress mode")
    parser.add_argument("--stress-seeds", dest="stressSeeds", type=int, default=3)
    parser.add_argument("--stress-runs", dest="stressRuns", type=int, default=10)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--threads", type=int, default=0,
                        help="Gurobi threads for every model of the run (0 = Gurobi's default: all cores)")
    args = parser.parse_args(argv)
    if args.mode == "stress":
        args.runs, args.objectives = args.stressRuns, ["PLRA"]
    if args.out is None:
        args.out = HERE / "results" / (f"failures-{args.mode}-quick" if args.quick else f"failures-{args.mode}")
    if args.quick:
        args.runs = 3
        if args.mode == "stress":
            args.cs, args.rhos, args.keeps = [2, 3], [0.5, 1.0], [1.0, 0.9]
    return args


def main(argv=None):
    args = parseArgs(argv)
    gp.setParam("Threads", args.threads)  # every model below, including PM's and RAMP's, inherits it
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    configs = logConfigs(args) if args.mode == "log" else stressConfigs(args)
    with open(args.out / "failures.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        writer.writeheader()
        for instance, objective, samplerName, c, rho, keep, rng in configs:
            start = time.time()
            row = runConfig(args, instance, objective, samplerName, args.Q0, c, rho, keep, rng)
            writer.writerow(row)
            handle.flush()
            print(f"{instance.name} {objective} {samplerName} c={c} rho={rho:.2f} keep={keep}: {row['status']}, "
                  f"eps_hat {fmt(row.get('epsHat'))}, delta_hat {fmt(row.get('deltaHat'))}, "
                  f"gave up {row.get('gaveUp', '–')}, {time.time() - start:.1f}s", flush=True)
    print(buildReport(args.out, args.mode))


if __name__ == "__main__":
    main()
