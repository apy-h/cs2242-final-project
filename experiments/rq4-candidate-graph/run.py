"""
RQ4: FIRM (Feasible Independent Randomized Matching) against the status quo (the same method at cap Q0
followed by BvN sampling): quality, rule violations, and FIRM's measured quantities (list acceptance rate
gamma, redraw rate delta, the 2-cycle / coauthor masses X2 and Xco and constraint counts).

For each dataset and each Step-1 objective (PLRA, PM, RAMP):
- FIRM: Step-1 LP at cap q = Q0/c with the region/senior/derated-capacity rows, then `runs` independent
  executions of Steps 2-4. Per run: quality, rule violations, number of candidate graphs (redraws), list
  attempts per paper, MILP size and time.
- BvN baseline: the unmodified method at cap Q0 (experiments/shared/methods.py: PLRA and PM from PM/python,
  RAMP from RAMP/ramp), then `bvnDraws` BvN draws (RAMP's own sampling mode for RAMP).

Data: the canonical instances of every kind (shared/instances.suite): adversarial (planted collusion
rings; also scored on colluderMass and ringHitProb), benchmark (text, bids, mixed) and the six empirical
datasets. All carry synthetic metadata (8 regions, seniority 0..3 with >= 2 senior, authorship,
coauthors; ICLR keeps its real conflicts as authorship), which the rules need. rho is raised per instance
when needed to cover demand (marginals.autoRho), and c is lowered when a paper has too few eligible
reviewers for q = Q0/c (marginals.autoC).

Usage (repo root):
    .venv/bin/python experiments/rq4-candidate-graph/run.py --quick
    .venv/bin/python experiments/rq4-candidate-graph/run.py --out experiments/rq4-candidate-graph/results/main
"""

import argparse
import csv
import math
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

import experimentPaths  # noqa: F401
from instances import KINDS, instanceRng, suite
from pmDatasets import EMPIRICAL_DATASETS
from assignmentMetrics import coauthorPairArray
from evaluation import colluderMass
from bvnSampler import BvnSampler
from firm import runFirm
from methods import runDefault, runPlra, runPmq, runRamp
from figureStyle import dataRank, rowDataset
from reporting import fmt, fmtCi, meanCi, table, writeConfig
from rules import RULES, ruleViolations
from marginals import OBJECTIVES, autoC, autoRho, solveMarginals

HERE = Path(__file__).resolve().parent

FIELDS = (["instance", "kind", "similarityModel", "objective", "pipeline", "Q0", "c", "q", "rho", "runs",
           "step1Seconds", "expectedQuality", "meanQuality", "sdQuality", "minQuality", "X2", "Xco",
           "colluderMass", "ringHitProb",
           "gammaHat", "gammaBound", "deltaHat", "meanGraphs", "meanTimeouts", "maxListAttempts",
           "meanTwoCycleConstraints",
           "twoCycleConstraintBound", "meanCoauthorConstraints", "coauthorConstraintBound", "meanVariables",
           "meanMilpSeconds", "meanRunSeconds"] + [f"viol_{r}" for r in RULES])


def rejectionBound(c, ell, numRegions):
    """FIRM's theoretical bound: P[raw list rejected] <= e^-c + B(c, ell, Nreg), so gamma >= 1 - that."""
    b = sum(math.comb(ell, j) * math.comb(numRegions - ell, ell - 1 - j) * math.exp(-c * (ell - j))
            for j in range(ell))
    return 1 - math.exp(-c) - b


def pairMasses(instance, x):
    """FIRM's pair masses: X2 = sum over 2-cycle patterns of x[p2,r1] x[p1,r2]; Xco = sum_p sum_{r~r'} x[p,r] x[p,r']."""
    authorship = instance.authorship().astype(float)       # [p, r]: r wrote p
    toAuthorsOf = x @ authorship.T                         # [p2, p1] = sum_{r1 wrote p1} x[p2, r1]
    np.fill_diagonal(toAuthorsOf, 0.0)
    x2 = 0.5 * float((toAuthorsOf * toAuthorsOf.T).sum())  # each unordered pattern counted twice
    pairs = coauthorPairArray(instance.coauthorPairs)
    xco = float((x[:, pairs[:, 0]] * x[:, pairs[:, 1]]).sum())
    return x2, xco


def instances(args):
    for kind in args.data:
        yield from suite(kind, quick=args.quick, datasets=args.datasets)


def ringScores(instance, x, assignments):
    """colluderMass of the marginals x and the mean ringHitProb over the integral assignments (adversarial)."""
    if not instance.rings:
        return {}
    ringPapers = instance.ringPapers()
    hits = [np.mean([a[p, colluders].any() for p, colluders in ringPapers]) for a in assignments]
    return {"colluderMass": colluderMass(instance, x), "ringHitProb": float(np.mean(hits))}


def statusQuo(instance, objective, q0, beta):
    """The unmodified method at cap Q0 (RQ2's runners; PM with the same beta as Step 1)."""
    if objective == "PM":
        return runPmq(instance, q0, beta=beta)
    return {"PLRA": runPlra, "RAMP": runRamp}[objective](instance, q0)


def runInstance(args, instance, writer):
    observed = instance.similarity
    defaultQuality = float((observed * runDefault(instance).x).sum())
    quality = lambda a: float((observed * a).sum()) / defaultQuality  # noqa: E731  (total similarity vs Default)
    rho = autoRho(instance, args.rho)
    c = autoC(instance, args.c, args.Q0)
    if c != args.c:
        print(f"  {instance.name}: c lowered from {args.c} to {c} (too few eligible reviewers for q = Q0/c)")
    q = args.Q0 / c
    base = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
            "Q0": args.Q0, "c": c,
            "q": q, "rho": rho}
    gammaBound = rejectionBound(c, instance.ellp, instance.numRegions)

    for objective in args.objectives:
        # This instance's own random stream, restarted per objective: the three objectives face the same luck.
        rng = instanceRng(args.seed, instance.name)
        # FIRM: Step 1 at cap q, then `runs` independent executions of Steps 2-4.
        x, step1Seconds = solveMarginals(instance, objective, q, rho, beta=args.beta)
        x2, xco = pairMasses(instance, x)
        runs, assignments, violations = [], [], defaultdict(int)
        for _ in range(args.runs):
            assignment, info = runFirm(instance, x, c, rng, maxGraphs=args.maxGraphs)
            for rule, count in ruleViolations(instance, assignment).items():
                violations[rule] += count
            runs.append({"quality": quality(assignment), **info})
            assignments.append(assignment)
        attempts = np.concatenate([r["listAttempts"] for r in runs])
        graphs = np.array([r["graphs"] for r in runs])
        timeouts = np.array([r["timeouts"] for r in runs])  # graphs abandoned at the MILP time limit
        gammaHat = len(attempts) / attempts.sum()  # accepted lists / raw lists drawn
        writer.writerow({**base, "objective": objective, "pipeline": "FIRM", "runs": args.runs,
                         "step1Seconds": step1Seconds, "expectedQuality": quality(x),
                         "meanQuality": np.mean([r["quality"] for r in runs]),
                         "sdQuality": np.std([r["quality"] for r in runs], ddof=1),
                         "minQuality": np.min([r["quality"] for r in runs]), "X2": x2, "Xco": xco,
                         **ringScores(instance, x, assignments), "gammaHat": gammaHat, "gammaBound": gammaBound,
                         # delta: share of candidate graphs with no valid assignment (timeouts excluded)
                         "deltaHat": float((graphs - 1 - timeouts).sum() / graphs.sum()),
                         "meanGraphs": graphs.mean(), "meanTimeouts": timeouts.mean(),
                         "maxListAttempts": int(attempts.max()),
                         "meanTwoCycleConstraints": np.mean([r["twoCycleConstraints"] for r in runs]),
                         "twoCycleConstraintBound": (c / gammaHat) ** 2 * x2,
                         "meanCoauthorConstraints": np.mean([r["coauthorConstraints"] for r in runs]),
                         "coauthorConstraintBound": (c / gammaHat) ** 2 * xco,
                         "meanVariables": np.mean([r["variables"] for r in runs]),
                         "meanMilpSeconds": np.mean([r["milpSeconds"] for r in runs]),
                         "meanRunSeconds": np.mean([r["seconds"] for r in runs]),
                         **{f"viol_{rule}": violations[rule] / args.runs for rule in RULES}})
        print(f"  {instance.name} {objective} FIRM: quality {np.mean([r['quality'] for r in runs]):.3f}, "
              f"violations {sum(violations.values())}, graphs/run {graphs.mean():.2f}", flush=True)

        # Status quo: the unmodified method at cap Q0, then BvN draws.
        result = statusQuo(instance, objective, args.Q0, args.beta)
        sampler = BvnSampler(result.x, instance.ellr, args.Q0, region=instance.region,
                             coauthorPairs=instance.coauthorPairs, optimizeSampling=objective == "RAMP")
        qualities, draws, violations = [], [], defaultdict(int)
        start = time.time()
        for _ in range(args.bvnDraws):
            draw = sampler.sample()
            qualities.append(quality(draw))
            draws.append(draw)
            for rule, count in ruleViolations(instance, draw).items():
                violations[rule] += count
        x2, xco = pairMasses(instance, result.x)
        writer.writerow({**base, "objective": objective, "pipeline": "BvN", "q": args.Q0, "rho": 1.0,
                         "runs": args.bvnDraws, "step1Seconds": result.seconds,
                         "expectedQuality": quality(result.x), "meanQuality": np.mean(qualities),
                         "sdQuality": np.std(qualities, ddof=1),
                         "minQuality": np.min(qualities), "X2": x2, "Xco": xco,
                         **ringScores(instance, result.x, draws),
                         "meanRunSeconds": (time.time() - start) / args.bvnDraws,
                         **{f"viol_{rule}": violations[rule] / args.bvnDraws for rule in RULES}})
        print(f"  {instance.name} {objective} BvN: quality {np.mean(qualities):.3f}, "
              f"violations/draw {sum(violations.values()) / args.bvnDraws:.1f}", flush=True)


def datasetOfRow(row):
    """figureStyle.rowDataset; runs before the kind column named benchmark instances 'synthetic-*'."""
    legacyKind = "benchmark" if row["instance"].startswith(("synthetic", "benchmark")) else "empirical"
    return rowDataset(row, legacyKind)


def inDataOrder(key):
    """Sort key for (dataset, objective, ...) tuples: datasets in the shared order (figureStyle.DATA_ORDER)."""
    return (dataRank(key[0]), *key[1:])


def buildReport(runDir):
    with open(runDir / "summary.csv") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:  # older runs: before the algorithm was named FIRM / Step 1 was called Stage A
        row["pipeline"] = {"candidateGraph": "FIRM"}.get(row["pipeline"], row["pipeline"])
        row.setdefault("step1Seconds", row.get("stageASeconds", ""))
    groups = defaultdict(list)
    for row in rows:
        groups[datasetOfRow(row), row["objective"], row["pipeline"]].append(row)

    def mean(key, subset):
        values = [float(r[key]) for r in subset if r.get(key) not in ("", None)]
        return np.mean(values) if values else np.nan

    def qualityCi(subset):
        """
        Mean quality ± 95% CI: over instances (seeds) when there are several, else over the one
        instance's runs / draws (runs before sdQuality existed: mean only).
        """
        if len(subset) > 1:
            return fmtCi(*meanCi([float(r["meanQuality"]) for r in subset]))
        if subset[0].get("sdQuality") in ("", None):
            return fmt(mean("meanQuality", subset))
        m, sd, n = float(subset[0]["meanQuality"]), float(subset[0]["sdQuality"]), int(subset[0]["runs"])
        return fmtCi(m, stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n))

    sections = ["# FIRM vs BvN",
                "Quality = total similarity of the assignment relative to Default (1 = Default). "
                "Mean quality ± 95% CI over instances (synthetic seeds), or over the runs (FIRM) / draws "
                "(BvN) of a single instance. Violations are per assignment, averaged over runs/draws "
                "and instances."]
    quality = [["dataset", "objective", "FIRM quality (mean / min)", "BvN quality (mean / min)",
                "FIRM violations", "BvN violations"]]
    for key in sorted({(k[0], k[1]) for k in groups}, key=inDataOrder):
        cg, bvn = groups.get((*key, "FIRM"), []), groups.get((*key, "BvN"), [])
        if not cg or not bvn:
            continue
        quality.append([key[0], key[1], f"{qualityCi(cg)} / {fmt(mean('minQuality', cg))}",
                        f"{qualityCi(bvn)} / {fmt(mean('minQuality', bvn))}",
                        fmt(sum(mean(f"viol_{r}", cg) for r in RULES)),
                        fmt(sum(mean(f"viol_{r}", bvn) for r in RULES))])
    sections += ["## 1. Quality and rule violations", table(quality[0], quality[1:])]

    violation = [["dataset", "objective", "pipeline"] + list(RULES)]
    for key in sorted(groups, key=inDataOrder):
        violation.append(list(key) + [fmt(mean(f"viol_{r}", groups[key])) for r in RULES])
    sections += ["## 2. Violations per assignment, by rule",
                 "region = papers with two reviewers from one region; seniority = papers with no senior; "
                 "coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.",
                 table(violation[0], violation[1:])]

    measured = [["dataset", "objective", "gamma (measured / theoretical lower bound)", "delta (measured)", "graphs per run",
                 "MILP timeouts per run",
                 "2-cycle constraints (mean / bound)", "coauthor constraints (mean / bound)", "X2", "Xco",
                 "MILP variables", "Step 1 s", "MILP s", "run s"]]
    for key in sorted((k for k in groups if k[2] == "FIRM"), key=inDataOrder):
        subset = groups[key]
        measured.append([key[0], key[1], f"{fmt(mean('gammaHat', subset))} / {fmt(mean('gammaBound', subset))}",
                         fmt(mean("deltaHat", subset)), fmt(mean("meanGraphs", subset)),
                         fmt(mean("meanTimeouts", subset)),
                         f"{fmt(mean('meanTwoCycleConstraints', subset))} / "
                         f"{fmt(mean('twoCycleConstraintBound', subset))}",
                         f"{fmt(mean('meanCoauthorConstraints', subset))} / "
                         f"{fmt(mean('coauthorConstraintBound', subset))}",
                         fmt(mean("X2", subset)), fmt(mean("Xco", subset)), fmt(mean("meanVariables", subset)),
                         fmt(mean("step1Seconds", subset)), fmt(mean("meanMilpSeconds", subset)),
                         fmt(mean("meanRunSeconds", subset))])
    sections += ["## 3. FIRM's measured quantities", table(measured[0], measured[1:])]

    ring = [["dataset", "objective", "FIRM colluderMass", "BvN colluderMass", "FIRM ringHitProb",
             "BvN ringHitProb"]]
    for key in sorted({(k[0], k[1]) for k in groups}, key=inDataOrder):
        cg, bvn = groups.get((*key, "FIRM"), []), groups.get((*key, "BvN"), [])
        if cg and bvn and cg[0].get("colluderMass") not in ("", None):
            ring.append([key[0], key[1]] + [fmtCi(*meanCi([float(r[m]) for r in subset]))
                                            for m in ("colluderMass", "ringHitProb") for subset in (cg, bvn)])
    if len(ring) > 1:
        sections += ["## 4. Collusion rings (adversarial instances)",
                     "colluderMass = expected colluders on a ring paper (from the marginals); ringHitProb = "
                     "share of ring papers that get >= 1 colluder, averaged over runs/draws. Lower = better.",
                     table(ring[0], ring[1:])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS,
                        help="instance kinds (shared/instances.suite)")
    parser.add_argument("--datasets", nargs="*", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS,
                        help="which empirical datasets")
    parser.add_argument("--seed", type=int, default=0, help="seed of FIRM's list draws")
    parser.add_argument("--objectives", nargs="+", default=list(OBJECTIVES), choices=OBJECTIVES)
    parser.add_argument("--Q0", type=float, default=0.5, help="cap on the final per-pair probability")
    parser.add_argument("--c", type=int, default=4, help="oversampling factor (list length k = c * ellp)")
    parser.add_argument("--rho", type=float, default=0.5, help="capacity derating (raised if demand needs it)")
    parser.add_argument("--beta", type=float, default=0.5, help="PM-Q beta for the PM objective")
    parser.add_argument("--runs", type=int, default=20, help="independent candidate-graph runs per objective")
    parser.add_argument("--bvn-draws", dest="bvnDraws", type=int, default=100)
    parser.add_argument("--max-graphs", dest="maxGraphs", type=int, default=50)
    parser.add_argument("--quick", action="store_true", help="the quick suite, 3 runs, 20 draws")
    args = parser.parse_args(argv)
    if args.quick:
        args.runs, args.bvnDraws = 3, 20
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "summary.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="")
        writer.writeheader()
        for instance in instances(args):
            print(f"{instance.name} ({instance.numPapers} x {instance.numReviewers})", flush=True)
            runInstance(args, instance, writer)
            handle.flush()
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
