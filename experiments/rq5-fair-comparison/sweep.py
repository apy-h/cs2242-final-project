"""
RQ5 experiments 2 and 4: quality-robustness frontiers of the two rule-following randomized methods, on
RQ3(a)'s axes, so they can be drawn with RQ3(a)'s PLRA / PM-Q / PM-E frontiers (read from its results).

- FIRM (PLRA objective in Step 1, as in the paper's Section 7.2), swept over the final cap Q0, with c = 4
  (3 on PrefLib 2: the c FIRM uses at Q0 = 0.5, marginals.autoC) and rho from marginals.autoRho. A Q0 at
  which that c is infeasible (some paper has fewer than c * ellp / Q0 eligible reviewers) is not run: its
  row has skipped = 1.
- Perturbed ILP* (drawers.PerturbedIlpDrawer), swept over sigma (relative to the mean observed similarity of
  Default's assigned pairs): Gaussian noise everywhere it runs, Gumbel noise on adversarial data only.
  Reduced on --reduced-datasets (AAMAS: --reduced-sigmas, --reduced-draws, no group trials) and not run on
  --skip-perturbed (ICLR 2018: every draw would be an ICLR-sized ILP).

Every row carries RQ3(a)'s frontier fields (trueQuality, manipulationGain, colluderMass / groupMass, ...),
from draws instead of exact marginals, plus the realized max pair probability (split-sample estimate with a
95% interval; sampledDraws.DrawStats). Attack trials are RQ3(a)'s (same seed, counts and protocol).
Perturbed rows also count their ILP solves and how many stopped at --ilp-time-limit (ilpSolves,
ilpTimedOut; such a draw keeps its best rule-following incumbent, drawers.PerturbedIlpDrawer).

--resume-from CSV copies that run's rows into the new frontier.csv and runs only the (instance, family,
param) points it lacks; the old file is only read. Use a new --out.

Usage (repo root):
    .venv/bin/python experiments/rq5-fair-comparison/sweep.py --data adversarial --quick
    .venv/bin/python experiments/rq5-fair-comparison/sweep.py --data adversarial     # results/sweep-adversarial
    .venv/bin/python experiments/rq5-fair-comparison/sweep.py --data adversarial \
        --resume-from experiments/rq5-fair-comparison/results/sweep-adversarial/frontier.csv \
        --out experiments/rq5-fair-comparison/results/sweep-adversarial-resumed
"""

import argparse
import csv
import time
from pathlib import Path

import gurobipy as gp
import numpy as np

import experimentPaths  # noqa: F401
from attackTrials import drawTrials
from decomposition import Q0_GRID
from drawers import FirmDrawer, PerturbedIlpDrawer, evaluate
from evaluation import optimalTrueQuality
from figureStyle import instanceDataset
from instances import KINDS, instanceRng, suite
from marginals import autoC, autoRho
from methods import runDefault
from pmDatasets import EMPIRICAL_DATASETS
from reporting import writeConfig

HERE = Path(__file__).resolve().parent
SIGMAS = (0.02, 0.05, 0.1, 0.2, 0.5, 1.0)
FIELDS = ["instance", "kind", "similarityModel", "dataset", "seed", "family", "param", "c", "rho", "skipped",
          "skipReason", "draws", "attackDraws", "trueQuality", "reportedQuality", "conflictMass",
          "avgMaxProb", "maxProb", "supportSize", "entropy", "l2Norm", "maxPairProb", "maxPairProbLow",
          "maxPairProbHigh", "maxPairProbNaive", "maxPairProbHalfA", "manipulationGain", "manipulationGainSe",
          "colluderMass", "ringHitProb", "ringMajorityProb", "groupMass", "groupHitProb", "groupMajorityProb",
          "reviewerSetCollision", "regionDiversity", "seniorCoverage", "meanGraphs", "ilpSolves", "ilpTimedOut", "ilpRetries",
          "seconds"]


def pointKey(instanceName, family, param):
    return instanceName, family, round(float(param), 6)


def runInstance(args, instance, writer, done=frozenset()):
    conflicts = instance.conflicts()
    heavy = instance.name in args.heavyDatasets
    reduced = instance.name in args.reducedDatasets
    numTrials, numGroupTrials = (args.heavyTrials, args.heavyTrials) if heavy else (args.trials, args.groupTrials)
    reported = np.where(conflicts, 0.0, instance.similarity)
    excluded = conflicts.copy()
    excluded[:, sorted(instance.ringReviewers())] = True  # attackers are honest reviewers
    # RQ3(a)'s trials: same function, arguments and stream, so the same attacks.
    single, group = drawTrials(reported, excluded, numTrials, numGroupTrials, args.groupSize,
                               instanceRng(args.seed, instance.name))
    default = runDefault(instance).x
    defaultQuality = float((reported * default).sum())
    scale = defaultQuality / default.sum()
    bestTrue = (defaultQuality if np.array_equal(instance.trueSimilarity, instance.similarity)
                else optimalTrueQuality(instance))
    base = {"instance": instance.name, "kind": instance.kind, "similarityModel": instance.similarityModel,
            "dataset": instanceDataset(instance), "seed": instance.seed}
    common = dict(instance=instance, reported=reported, seed=args.seed, defaultQuality=defaultQuality,
                  bestTrueQuality=bestTrue)

    if "FIRM" in args.methods:
        rho = autoRho(instance, args.rho)
        cBase = autoC(instance, args.c, 0.5)
        for q0 in args.Q0s:
            if pointKey(instance.name, "FIRM", q0) in done:
                continue
            row = {**base, "family": "FIRM", "param": q0, "c": cBase, "rho": rho}
            if autoC(instance, cBase, q0) < cBase:
                need = int(np.ceil(cBase * instance.ellp / q0))
                writer.writerow({**row, "skipped": 1, "skipReason": f"c={cBase} needs >= {need} eligible "
                                                                  f"reviewers per paper at Q0={q0}"})
                print(f"  FIRM Q0={q0}: skipped (below the c={cBase} floor)", flush=True)
                continue
            drawer = FirmDrawer(instance, q0, cBase, rho)
            start = time.time()
            metrics = evaluate(drawer, single=single, group=group, numDraws=args.firmDraws,
                               numAttackDraws=args.firmAttackDraws, **common)
            writer.writerow({**row, "skipped": 0, **metrics, "maxProb": metrics["maxPairProb"],
                             "meanGraphs": float(np.mean(drawer.graphs))})
            print(f"  FIRM Q0={q0}: true {metrics['trueQuality']:.3f}, maxPair {metrics['maxPairProb']:.3f}, "
                  f"gain {metrics['manipulationGain']:.3f}, {time.time() - start:.0f}s", flush=True)

    if instance.name in args.skipPerturbed:
        return
    for noise in [m.split("-")[-1] for m in args.methods if m.startswith("perturbed")]:
        if noise == "gumbel" and instance.kind not in args.gumbelKinds:
            continue
        sigmas = args.reducedSigmas if reduced else args.sigmas
        numDraws = args.reducedDraws if reduced else args.ilpDraws
        for sigma in sigmas:
            if pointKey(instance.name, f"perturbed-ILP-{noise}", sigma) in done:
                continue
            drawer = PerturbedIlpDrawer(instance, sigma, noise, scale, timeLimit=args.ilpTimeLimit)
            start = time.time()
            metrics = evaluate(drawer, single=single, group=[] if reduced else group, numDraws=numDraws,
                               numAttackDraws=args.ilpAttackDraws, **common)
            writer.writerow({**base, "family": drawer.family, "param": sigma, "skipped": 0, **metrics,
                             "maxProb": metrics["maxPairProb"], "ilpSolves": drawer.solves,
                             "ilpTimedOut": drawer.timedOut, "ilpRetries": drawer.retries})
            print(f"  {drawer.family} sigma={sigma}: true {metrics['trueQuality']:.3f}, "
                  f"maxPair {metrics['maxPairProb']:.3f}, gain {metrics['manipulationGain']:.3f}, "
                  f"{drawer.timedOut}/{drawer.solves} draws at the time limit, {time.time() - start:.0f}s",
                  flush=True)


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data", required=True, choices=KINDS)
    parser.add_argument("--out", type=Path, help="default: results/sweep-<data>")
    parser.add_argument("--datasets", nargs="+", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS)
    parser.add_argument("--methods", nargs="+", default=["FIRM", "perturbed-gaussian", "perturbed-gumbel"],
                        choices=["FIRM", "perturbed-gaussian", "perturbed-gumbel"])
    parser.add_argument("--seed", type=int, default=0, help="seed of the attack trials and the draws")
    parser.add_argument("--Q0s", type=float, nargs="+", default=list(Q0_GRID))
    parser.add_argument("--c", type=int, default=4)
    parser.add_argument("--rho", type=float, default=0.5)
    parser.add_argument("--sigmas", type=float, nargs="+", default=list(SIGMAS))
    parser.add_argument("--gumbel-kinds", dest="gumbelKinds", nargs="+", default=["adversarial"])
    parser.add_argument("--firm-draws", dest="firmDraws", type=int, default=1000)
    parser.add_argument("--firm-attack-draws", dest="firmAttackDraws", type=int, default=200)
    parser.add_argument("--ilp-draws", dest="ilpDraws", type=int, default=500)
    parser.add_argument("--ilp-attack-draws", dest="ilpAttackDraws", type=int, default=100)
    parser.add_argument("--ilp-time-limit", dest="ilpTimeLimit", type=float, default=600)
    parser.add_argument("--trials", type=int, default=5, help="single-reviewer trials (RQ3(a)'s)")
    parser.add_argument("--group-trials", dest="groupTrials", type=int, default=5)
    parser.add_argument("--group-size", dest="groupSize", type=int, default=3)
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"])
    parser.add_argument("--heavy-trials", dest="heavyTrials", type=int, default=3)
    parser.add_argument("--reduced-datasets", dest="reducedDatasets", nargs="*", default=["aamas2016", "aamas2015"])
    parser.add_argument("--reduced-sigmas", dest="reducedSigmas", type=float, nargs="+", default=[0.05, 0.1, 0.2, 0.5])
    parser.add_argument("--reduced-draws", dest="reducedDraws", type=int, default=200)
    parser.add_argument("--skip-perturbed", dest="skipPerturbed", nargs="*", default=["iclr2018"])
    parser.add_argument("--resume-from", dest="resumeFrom", type=Path,
                        help="an earlier frontier.csv: copy its rows, run only the points it lacks")
    parser.add_argument("--quick", action="store_true", help="quick suite, few draws and trials")
    parser.add_argument("--threads", type=int, default=0,
                        help="Gurobi threads for every model of the run (0 = Gurobi's default: all cores)")
    args = parser.parse_args(argv)
    if args.out is None:
        args.out = HERE / "results" / (f"sweep-{args.data}-quick" if args.quick else f"sweep-{args.data}")
    if args.quick:
        args.firmDraws, args.firmAttackDraws, args.ilpDraws, args.ilpAttackDraws = 40, 20, 20, 10
        args.trials, args.groupTrials, args.heavyTrials = 2, 2, 1
        args.Q0s, args.sigmas = [0.3, 0.5, 0.9], [0.05, 0.2, 1.0]
        args.reducedSigmas, args.reducedDraws = [0.1], 10
    return args


def main(argv=None):
    args = parseArgs(argv)
    gp.setParam("Threads", args.threads)  # every model below, including PM's and RAMP's, inherits it
    if args.resumeFrom is not None and (args.out / "frontier.csv").exists():
        raise SystemExit(f"{args.out / 'frontier.csv'} exists; resume into a new --out")
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "frontier.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, restval="", extrasaction="ignore")
        writer.writeheader()
        done = set()
        if args.resumeFrom is not None:
            if args.resumeFrom.resolve() == (args.out / "frontier.csv").resolve():
                raise SystemExit("--resume-from must not be the new --out's frontier.csv")
            with open(args.resumeFrom, newline="") as old:
                for row in csv.DictReader(old):
                    writer.writerow(row)
                    done.add(pointKey(row["instance"], row["family"], row["param"]))
            handle.flush()
            print(f"resumed {len(done)} points from {args.resumeFrom}", flush=True)
        for instance in suite(args.data, quick=args.quick, datasets=args.datasets):
            start = time.time()
            print(f"{instance.name} ({instance.numPapers} x {instance.numReviewers})", flush=True)
            runInstance(args, instance, writer, done)
            handle.flush()
            print(f"  {instance.name} done in {time.time() - start:.0f}s", flush=True)
    print(f"wrote {args.out / 'frontier.csv'}")


if __name__ == "__main__":
    main()
