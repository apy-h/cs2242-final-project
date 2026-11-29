"""
Random candidate graph experiment (Nov 2 2026 document): run the algorithm up to and including the
exact MILP (Way A), measure the quantities the document leaves open (Section 7, "Next steps": gamma,
rho, X2, Xco, delta), and compare its quality and rule violations with the status quo (the same method
at cap Q0 followed by BvN sampling).

For each dataset and each Stage-A objective (PLRA, PM, RAMP):
- candidate graph: Stage-A LP at cap q = Q0/c with the region/senior/derated-capacity rows, then
  `runs` independent executions of Steps 2-4. Per run: quality, rule violations, number of graphs
  (redraws), list attempts per paper, MILP size and time.
- BvN baseline: the unmodified method at cap Q0 (experiments/rq2-benchmark/methods.py: PLRA and PM from PM/python,
  RAMP from RAMP/ramp), then `bvnDraws` BvN draws (RAMP's own sampling mode for RAMP).

Data: one synthetic instance at the document's simulation size (400 papers x 440 reviewers, l = 3,
u = 6), with similarity from bids and text (experiments/rq2-benchmark "mixed" model; the document's Section 1.1
similarity), plus the real AAMAS 2015, ICLR 2018 and PrefLib 1-3 matrices ("measure ... on real
similarity data", Section 7). All carry RQ2's synthetic metadata (8 regions, seniority 0..3 with >= 2
senior, authorship, coauthors), which the rules need and the real datasets lack. rho is raised per
instance when needed to cover demand (stageA.autoRho), and c is lowered when a paper has too few
eligible reviewers for q = Q0/c (stageA.autoC; only PrefLib 2).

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
from benchInstance import NUM_REGIONS, realInstance
from pmDatasets import REAL_DATASETS
from assignmentMetrics import coauthorPairArray
from bvnSampler import BvnSampler
from candidateGraph import runPipeline
from methods import runDefault, runPlra, runPmq, runRamp
from reporting import fmt, fmtCi, table, writeConfig
from rules import RULES, ruleViolations
from similarityModelsSynthetic import SIMILARITY_MODELS, generateBenchInstance
from stageA import OBJECTIVES, autoC, autoRho, solveStageA

HERE = Path(__file__).resolve().parent

FIELDS = (["instance", "similarityModel", "objective", "pipeline", "Q0", "c", "q", "rho", "runs",
           "stageASeconds", "expectedQuality", "meanQuality", "sdQuality", "minQuality", "X2", "Xco",
           "gammaHat", "gammaBound", "deltaHat", "meanGraphs", "maxListAttempts", "meanTwoCycleConstraints",
           "twoCycleConstraintBound", "meanCoauthorConstraints", "coauthorConstraintBound", "meanVariables",
           "meanMilpSeconds", "meanRunSeconds"] + [f"viol_{r}" for r in RULES])


def rejectionBound(c, ell, numRegions):
    """Theorem 2: P[raw list rejected] <= e^-c + B(c, ell, Nreg), so gamma >= 1 - that."""
    b = sum(math.comb(ell, j) * math.comb(numRegions - ell, ell - 1 - j) * math.exp(-c * (ell - j))
            for j in range(ell))
    return 1 - math.exp(-c) - b


def pairMasses(instance, x):
    """Lemma 4: X2 = sum over 2-cycle patterns of x[p2,r1] x[p1,r2]; Xco = sum_p sum_{r~r'} x[p,r] x[p,r']."""
    authorship = instance.conflicts().astype(float)       # [p, r]: r wrote p
    toAuthorsOf = x @ authorship.T                         # [p2, p1] = sum_{r1 wrote p1} x[p2, r1]
    np.fill_diagonal(toAuthorsOf, 0.0)
    x2 = 0.5 * float((toAuthorsOf * toAuthorsOf.T).sum())  # each unordered pattern counted twice
    pairs = coauthorPairArray(instance.coauthorPairs)
    xco = float((x[:, pairs[:, 0]] * x[:, pairs[:, 1]]).sum())
    return x2, xco


def instances(args):
    for model in args.syntheticModels:
        for seed in range(args.seed, args.seed + args.seeds):
            yield generateBenchInstance(model, numPapers=args.papers, numReviewers=args.reviewers, seed=seed,
                                        numRegions=args.regions)
    for name in args.datasets:
        yield realInstance(name, seed=args.seed, numRegions=args.regions)


def statusQuo(instance, objective, q0, beta):
    """The unmodified method at cap Q0 (RQ2's runners; PM with the same beta as Stage A)."""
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
    base = {"instance": instance.name, "similarityModel": instance.similarityModel, "Q0": args.Q0, "c": c,
            "q": q, "rho": rho}
    gammaBound = rejectionBound(c, instance.ellp, instance.numRegions)

    for objective in args.objectives:
        rng = np.random.default_rng(args.seed)
        # Candidate graph: Stage A at cap q, then `runs` independent executions of Steps 2-4.
        x, stageASeconds = solveStageA(instance, objective, q, rho, beta=args.beta)
        x2, xco = pairMasses(instance, x)
        runs, violations = [], defaultdict(int)
        for _ in range(args.runs):
            assignment, info = runPipeline(instance, x, c, rng, maxGraphs=args.maxGraphs)
            for rule, count in ruleViolations(instance, assignment).items():
                violations[rule] += count
            runs.append({"quality": quality(assignment), **info})
        attempts = np.concatenate([r["listAttempts"] for r in runs])
        graphs = np.array([r["graphs"] for r in runs])
        gammaHat = len(attempts) / attempts.sum()  # accepted lists / raw lists drawn
        writer.writerow({**base, "objective": objective, "pipeline": "candidateGraph", "runs": args.runs,
                         "stageASeconds": stageASeconds, "expectedQuality": quality(x),
                         "meanQuality": np.mean([r["quality"] for r in runs]),
                         "sdQuality": np.std([r["quality"] for r in runs], ddof=1),
                         "minQuality": np.min([r["quality"] for r in runs]), "X2": x2, "Xco": xco,
                         "gammaHat": gammaHat, "gammaBound": gammaBound,
                         "deltaHat": float((graphs - 1).sum() / graphs.sum()), "meanGraphs": graphs.mean(),
                         "maxListAttempts": int(attempts.max()),
                         "meanTwoCycleConstraints": np.mean([r["twoCycleConstraints"] for r in runs]),
                         "twoCycleConstraintBound": (c / gammaHat) ** 2 * x2,
                         "meanCoauthorConstraints": np.mean([r["coauthorConstraints"] for r in runs]),
                         "coauthorConstraintBound": (c / gammaHat) ** 2 * xco,
                         "meanVariables": np.mean([r["variables"] for r in runs]),
                         "meanMilpSeconds": np.mean([r["milpSeconds"] for r in runs]),
                         "meanRunSeconds": np.mean([r["seconds"] for r in runs]),
                         **{f"viol_{rule}": violations[rule] / args.runs for rule in RULES}})
        print(f"  {instance.name} {objective} candidate graph: quality {np.mean([r['quality'] for r in runs]):.3f}, "
              f"violations {sum(violations.values())}, graphs/run {graphs.mean():.2f}", flush=True)

        # Status quo: the unmodified method at cap Q0, then BvN draws.
        result = statusQuo(instance, objective, args.Q0, args.beta)
        sampler = BvnSampler(result.x, instance.ellr, args.Q0, region=instance.region,
                             coauthorPairs=instance.coauthorPairs, optimizeSampling=objective == "RAMP")
        qualities, violations = [], defaultdict(int)
        start = time.time()
        for _ in range(args.bvnDraws):
            draw = sampler.sample()
            qualities.append(quality(draw))
            for rule, count in ruleViolations(instance, draw).items():
                violations[rule] += count
        x2, xco = pairMasses(instance, result.x)
        writer.writerow({**base, "objective": objective, "pipeline": "BvN", "q": args.Q0, "rho": 1.0,
                         "runs": args.bvnDraws, "stageASeconds": result.seconds,
                         "expectedQuality": quality(result.x), "meanQuality": np.mean(qualities),
                         "sdQuality": np.std(qualities, ddof=1),
                         "minQuality": np.min(qualities), "X2": x2, "Xco": xco,
                         "meanRunSeconds": (time.time() - start) / args.bvnDraws,
                         **{f"viol_{rule}": violations[rule] / args.bvnDraws for rule in RULES}})
        print(f"  {instance.name} {objective} BvN: quality {np.mean(qualities):.3f}, "
              f"violations/draw {sum(violations.values()) / args.bvnDraws:.1f}", flush=True)


def buildReport(runDir):
    with open(runDir / "summary.csv") as handle:
        rows = list(csv.DictReader(handle))
    groups = defaultdict(list)
    for row in rows:
        dataset = f"synthetic {row['similarityModel']}" if row["instance"].startswith("synthetic") else row["instance"]
        groups[dataset, row["objective"], row["pipeline"]].append(row)

    def mean(key, subset):
        values = [float(r[key]) for r in subset if r.get(key) not in ("", None)]
        return np.mean(values) if values else np.nan

    def qualityCi(subset):
        """Mean quality ± 95% CI over the runs / draws (runs before sdQuality existed: mean only)."""
        values = [(float(r["meanQuality"]), float(r["sdQuality"]), int(r["runs"])) for r in subset
                  if r.get("sdQuality") not in ("", None)]
        if len(values) != 1:
            return fmt(mean("meanQuality", subset))
        m, sd, n = values[0]
        return fmtCi(m, stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n))

    sections = ["# Random candidate graph vs BvN",
                "Quality = total similarity of the assignment relative to Default (1 = Default). "
                "Mean quality ± 95% CI over the runs (candidate graph) or draws (BvN), where the run recorded "
                "its spread. Violations are per assignment, averaged over runs/draws."]
    quality = [["dataset", "objective", "candidate graph quality (mean / min)", "BvN quality (mean / min)",
                "candidate graph violations", "BvN violations"]]
    for key in sorted({(k[0], k[1]) for k in groups}):
        cg, bvn = groups.get((*key, "candidateGraph"), []), groups.get((*key, "BvN"), [])
        if not cg or not bvn:
            continue
        quality.append([key[0], key[1], f"{qualityCi(cg)} / {fmt(mean('minQuality', cg))}",
                        f"{qualityCi(bvn)} / {fmt(mean('minQuality', bvn))}",
                        fmt(sum(mean(f"viol_{r}", cg) for r in RULES)), fmt(sum(mean(f"viol_{r}", bvn) for r in RULES))])
    sections += ["## 1. Quality and rule violations", table(quality[0], quality[1:])]

    violation = [["dataset", "objective", "pipeline"] + list(RULES)]
    for key in sorted(groups):
        violation.append(list(key) + [fmt(mean(f"viol_{r}", groups[key])) for r in RULES])
    sections += ["## 2. Violations per assignment, by rule",
                 "region = papers with two reviewers from one region; seniority = papers with no senior; "
                 "coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.",
                 table(violation[0], violation[1:])]

    measured = [["dataset", "objective", "gamma (measured / Thm 2 bound)", "delta (measured)", "graphs per run",
                 "2-cycle constraints (mean / Lemma 4 bound)", "coauthor constraints (mean / bound)", "X2", "Xco",
                 "MILP variables", "Stage A s", "MILP s", "run s"]]
    for key in sorted(k for k in groups if k[2] == "candidateGraph"):
        subset = groups[key]
        measured.append([key[0], key[1], f"{fmt(mean('gammaHat', subset))} / {fmt(mean('gammaBound', subset))}",
                         fmt(mean("deltaHat", subset)), fmt(mean("meanGraphs", subset)),
                         f"{fmt(mean('meanTwoCycleConstraints', subset))} / {fmt(mean('twoCycleConstraintBound', subset))}",
                         f"{fmt(mean('meanCoauthorConstraints', subset))} / {fmt(mean('coauthorConstraintBound', subset))}",
                         fmt(mean("X2", subset)), fmt(mean("Xco", subset)), fmt(mean("meanVariables", subset)),
                         fmt(mean("stageASeconds", subset)), fmt(mean("meanMilpSeconds", subset)),
                         fmt(mean("meanRunSeconds", subset))])
    sections += ["## 3. The document's open quantities (Section 7, next steps)", table(measured[0], measured[1:])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--datasets", nargs="*", default=list(REAL_DATASETS), choices=REAL_DATASETS)
    parser.add_argument("--synthetic-models", dest="syntheticModels", nargs="*", default=["mixed"],
                        choices=SIMILARITY_MODELS,
                        help="mixed = bids + text, the document's notion of similarity (Section 1.1)")
    parser.add_argument("--seeds", type=int, default=1)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=400, help="document's synthetic size: 400 x 440")
    parser.add_argument("--reviewers", type=int, default=440)
    parser.add_argument("--regions", type=int, default=NUM_REGIONS, help="Nreg (Table 1 uses 8)")
    parser.add_argument("--objectives", nargs="+", default=list(OBJECTIVES), choices=OBJECTIVES)
    parser.add_argument("--Q0", type=float, default=0.5, help="cap on the final per-pair probability")
    parser.add_argument("--c", type=int, default=4, help="oversampling factor (document: c = 4 worked)")
    parser.add_argument("--rho", type=float, default=0.5, help="capacity derating (raised if demand needs it)")
    parser.add_argument("--beta", type=float, default=0.5, help="PM-Q beta for the PM objective")
    parser.add_argument("--runs", type=int, default=20, help="independent candidate-graph runs per objective")
    parser.add_argument("--bvn-draws", dest="bvnDraws", type=int, default=100)
    parser.add_argument("--max-graphs", dest="maxGraphs", type=int, default=50)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.papers, args.reviewers = [], 120, 132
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
