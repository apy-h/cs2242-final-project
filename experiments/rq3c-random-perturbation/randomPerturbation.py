"""
RQ3(c): does randomizing PM's concave perturbation function help, the way a random hash function does?

Hashing: a fixed public hash lets an adversary pick colliding keys; drawing the hash at random after the
keys are fixed gives every input good expected cost. Here: PM's f(x) = x - beta x^2 is public, so a
manipulator can compute PM's output and pick the most profitable score inflation. Drawing f at random
after bids are in means they must commit without knowing f.

Arms (all on the reported similarity, conflicts zeroed, cap Q = 1):
- fixed beta       PM-Q at each beta in BETAS; the attacker knows beta (today's PM).
- PLRA             PLRA at each cap Q in QS; reference frontier.
- random beta      beta drawn uniformly from BETAS after bids; the attacker knows the family, not the draw.
- A_mix            the deterministic average of the fixed-beta matrices. It has the same marginals as
                   random beta (expected probabilities are linear in the draw), but BvN-rounding one
                   averaged matrix gives different JOINT behavior than rounding each drawn matrix.
- per-pair beta    every pair gets its own beta ~ U[BETA_LOW, BETA_HIGH]; M draws.

Attacks (each a target paper and the reviewers who raise their score on it to 1): single-reviewer
inflation (mid-ranked pairs, as RQ1) and 3-reviewer coordinated inflation (shared/attackTrials.drawTrials).
Attacks never use conflicted pairs or, where the instance has planted rings, ring members. Per attack:
gain = expected number of attackers on the target after re-solving minus before. Per arm:
- worstGain:      max over attacks of the expected gain over the draw. The attacker best-responds to the
                  family (for fixed arms, to the known function).
- awareWorstGain: expected over draws of the max over attacks. The attacker sees the draw first, an
                  upper bound; awareWorstGain - worstGain = the value of hiding f.
- groupHitProb:   max over coordinated attacks of P(>= 1 attacker on the target), from BvN draws.
- ringHitProb, colluderMass (instances with planted rings only): RQ1's collusion rings.
Each random arm is compared with the fixed-beta and PLRA frontiers interpolated at its own quality.

Data: the canonical instances of every kind in --data (shared/instances.suite): adversarial (planted
collusion rings), benchmark (text, bids, mixed) and the six empirical datasets. Quality is total reported
similarity relative to Default. The CSV's dataset column is the shared dataset key ("adversarial",
"benchmark <observation>", or the empirical dataset's name; figureStyle.DATA_ORDER).

Usage (repo root):
    .venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py [--quick] [--data KIND ...] [--out DIR]
    .venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --report RUN_DIR   # rebuild report.md
"""

import argparse
import csv
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import experimentPaths  # noqa: F401
from bvnSampler import BvnSampler
from evaluation import CORRELATES
from perturbation import solvePmq
from methods import pmInput
from pmBridge import pmCorrelates, runPm
from instances import KINDS, instanceRng, suite
from pmDatasets import EMPIRICAL_DATASETS
from attackTrials import drawTrials
from figureStyle import dataKey, dataLabel, instanceDataset, orderData
from reporting import fmt, fmtCi, meanCi, table, writeConfig

HERE = Path(__file__).resolve().parent
BETAS = (0.1, 0.25, 0.5, 0.75, 1.0)
BETA_LOW, BETA_HIGH = 0.1, 1.0
QS = (0.3, 0.4, 0.5, 0.7, 1.0)
GROUP_SIZE = 3
METRICS = {"worstGain": -1, "meanGain": -1, "groupHitProb": -1, "ringHitProb": -1, "colluderMass": -1,
           **CORRELATES}
FIELDS = (["dataset", "kind", "instance", "arm", "param", "quality", "awareWorstGain", "valueOfHidingF",
           "conflictMass", "solveSeconds"] + list(METRICS))


@dataclass
class Dataset:
    """Reported similarity (conflicts zeroed), loads, attacks, and planted rings when there are any."""
    name: str                       # dataset key: "adversarial", "benchmark <observation>" or empirical name
    kind: str                       # "adversarial", "benchmark" or "empirical"
    instance: str                   # the instance's name (one per seed on synthetic data)
    similarity: np.ndarray
    conflicts: np.ndarray           # (P x R) bool
    ellp: int
    ellr: int
    attacks: list                   # (target paper, [attacking reviewers])
    ringPapers: list                # (paper, colluders); empty without planted rings


def prepare(args, instance):
    """
    The Dataset of one instance: reported similarity with conflicts zeroed, and its attacks. Attackers
    never use conflicted pairs, and never are planted ring members (honest reviewers only).
    """
    conflicts = instance.conflicts()
    similarity = np.where(conflicts, 0.0, instance.similarity)
    excluded = conflicts.copy()
    excluded[:, sorted(instance.ringReviewers())] = True
    heavy = instance.name in args.heavyDatasets
    single, group = drawTrials(similarity, excluded, args.heavySingle if heavy else args.singleAttacks,
                               args.heavyGroup if heavy else args.groupAttacks, GROUP_SIZE,
                               instanceRng(args.seed, instance.name))
    return Dataset(instanceDataset(instance), instance.kind, instance.name, similarity, conflicts, instance.ellp,
                   instance.ellr, single + group, instance.ringPapers())


def datasets(args):
    for kind in args.data:
        for instance in suite(kind, quick=args.quick, datasets=args.datasets):
            yield prepare(args, instance)


def attacked(data, attack):
    paper, reviewers = attack
    s = data.similarity.copy()
    s[paper, reviewers] = 1.0
    return s


def hitProbability(x, ellr, maxprob, paper, reviewers, draws):
    """P(>= 1 of `reviewers` lands on `paper`) under BvN rounding of x."""
    sampler = BvnSampler(x, ellr, maxprob)
    return float(np.mean([sampler.sample()[paper, reviewers].any() for _ in range(draws)]))


def ringHit(x, data, maxprob, draws):
    if not data.ringPapers:
        return np.nan, np.nan
    samples = BvnSampler(x, data.ellr, maxprob).sampleMany(draws)
    hit = np.mean([samples[:, p, colluders].any(axis=1).mean() for p, colluders in data.ringPapers])
    mass = np.mean([x[p, colluders].sum() for p, colluders in data.ringPapers])
    return float(hit), float(mass)


class Atom:
    """One deterministic configuration (a known function): x, its re-solves under every attack, and metrics."""

    def __init__(self, data, solve, maxprob, args):
        start = time.time()
        self.x = solve(data.similarity)
        self.afterAttack = [solve(attacked(data, a)) for a in data.attacks]
        self.seconds = (time.time() - start) / (1 + len(data.attacks))
        outcomes = list(zip(data.attacks, self.afterAttack))  # (attack, x after it)
        self.gains = np.array([y[p, rs].sum() - self.x[p, rs].sum() for (p, rs), y in outcomes])
        self.groupHits = np.array([hitProbability(y, data.ellr, maxprob, p, rs, args.groupDraws)
                                   if len(rs) > 1 else np.nan for (p, rs), y in outcomes])
        self.ringHitProb, self.colluderMass = ringHit(self.x, data, maxprob, args.ringDraws)


def defaultQuality(data):
    return float((data.similarity * runPm("PLRA", data.similarity, data.ellp, data.ellr, 1.0)).sum())


def row(data, arm, param, x, quality, gainsByDraw, groupHitsByDraw, ringHitProb, colluderMass, seconds):
    """gainsByDraw: (draws x attacks). One row for the arm, with the attacker best-responding to the family."""
    gainsByDraw = np.atleast_2d(gainsByDraw)
    expectedGains = gainsByDraw.mean(axis=0)
    groupHits = np.atleast_2d(groupHitsByDraw).mean(axis=0)
    correlates = pmCorrelates(x, data.ellp, data.ellr)
    out = {"dataset": data.name, "kind": data.kind, "instance": data.instance, "arm": arm, "param": param,
           "quality": quality,
           "worstGain": float(expectedGains.max()), "meanGain": float(expectedGains.mean()),
           "awareWorstGain": float(gainsByDraw.max(axis=1).mean()),
           "groupHitProb": float(np.nanmax(groupHits)) if np.isfinite(groupHits).any() else np.nan,
           "ringHitProb": ringHitProb, "colluderMass": colluderMass, "solveSeconds": seconds,
           "conflictMass": float(x[data.conflicts].sum()),  # expected reviewers on conflicted pairs
           **{k: correlates[k] for k in CORRELATES}}
    out["valueOfHidingF"] = out["awareWorstGain"] - out["worstGain"]
    return out


def runDataset(args, data, writer):
    base = defaultQuality(data)
    quality = lambda x: float((data.similarity * x).sum()) / base  # noqa: E731
    maxprob = 1.0

    def emit(r):
        writer.writerow({k: r.get(k, "") for k in FIELDS})

    # Reference frontier: PLRA over the cap Q (deterministic; the attacker knows Q).
    for q in args.qs:
        atom = Atom(data, lambda s: runPm("PLRA", pmInput(s, data.conflicts), data.ellp, data.ellr, q), q, args)
        emit(row(data, "PLRA", q, atom.x, quality(atom.x), atom.gains, atom.groupHits, atom.ringHitProb,
                 atom.colluderMass, atom.seconds))

    # Fixed beta (today's PM): one deterministic atom per beta.
    fixed = []
    for beta in args.betas:
        atom = Atom(data, lambda s: solvePmq(pmInput(s, data.conflicts), data.ellp, data.ellr, beta, maxprob),
                    maxprob, args)
        fixed.append(atom)
        emit(row(data, "fixed beta", beta, atom.x, quality(atom.x), atom.gains, atom.groupHits, atom.ringHitProb,
                 atom.colluderMass, atom.seconds))

    # Random beta: uniform over the fixed betas, drawn after bids. Exact expectation over the draw.
    xMix = np.mean([a.x for a in fixed], axis=0)
    emit(row(data, "random beta", "U{" + ",".join(f"{b:g}" for b in args.betas) + "}", xMix, quality(xMix),
             np.stack([a.gains for a in fixed]), np.stack([a.groupHits for a in fixed]),
             float(np.mean([a.ringHitProb for a in fixed])), float(np.mean([a.colluderMass for a in fixed])),
             float(np.mean([a.seconds for a in fixed]))))

    # A_mix: the deterministic averaged matrix (same marginals as random beta, rounded once by BvN).
    afterMix = [np.mean([a.afterAttack[t] for a in fixed], axis=0) for t in range(len(data.attacks))]
    mixGains = np.array([y[p, rs].sum() - xMix[p, rs].sum() for (p, rs), y in zip(data.attacks, afterMix)])
    mixHits = np.array([hitProbability(y, data.ellr, maxprob, p, rs, args.groupDraws) if len(rs) > 1 else np.nan
                        for (p, rs), y in zip(data.attacks, afterMix)])
    mixRing, mixMass = ringHit(xMix, data, maxprob, args.ringDraws)
    emit(row(data, "A_mix", "average of fixed", xMix, quality(xMix), mixGains, mixHits, mixRing, mixMass, np.nan))

    # Per-pair beta: each pair its own concave function; M independent draws.
    rng = instanceRng(args.seed + 7, data.instance)  # this instance's own beta draws
    draws = []
    for _ in range(args.perPairDraws):
        betaMatrix = rng.uniform(args.betaLow, args.betaHigh, data.similarity.shape)
        draws.append(Atom(data, lambda s: solvePmq(pmInput(s, data.conflicts), data.ellp, data.ellr, betaMatrix,
                                                   maxprob), maxprob, args))
    xPair = np.mean([a.x for a in draws], axis=0)
    emit(row(data, "per-pair beta", f"U[{args.betaLow:g},{args.betaHigh:g}]", xPair,
             float(np.mean([quality(a.x) for a in draws])), np.stack([a.gains for a in draws]),
             np.stack([a.groupHits for a in draws]), float(np.mean([a.ringHitProb for a in draws])),
             float(np.mean([a.colluderMass for a in draws])), float(np.mean([a.seconds for a in draws]))))
    print(f"{data.instance}: done", flush=True)


def frontierAt(points, quality):
    """Linear interpolation of (quality, value) points at `quality`; NaN outside their range."""
    points = sorted((q, v) for q, v in points if np.isfinite(v))
    if len(points) < 2 or not points[0][0] <= quality <= points[-1][0]:
        return np.nan
    return float(np.interp(quality, [q for q, _ in points], [v for _, v in points]))


def buildReport(runDir):
    with open(runDir / "rq3c.csv") as handle:
        rows = list(csv.DictReader(handle))
    for r in rows:
        r["dataset"] = dataKey(r["dataset"])  # runs before the suite called adversarial data "synthetic"
        for k in ["quality", "awareWorstGain", "valueOfHidingF", "solveSeconds"] + list(METRICS):
            r[k] = float(r[k]) if r[k] not in ("", "nan") else np.nan
    sections = ["# RQ3(c): randomized perturbation functions",
                "Gains = expected number of attackers on the target after the attack minus before (lower = more "
                "robust). worstGain: the attacker best-responds to the family without seeing the draw. "
                "valueOfHidingF = (attacker who sees the draw) - (attacker who does not). Adversarial and "
                "benchmark rows average over seeds (mean ± 95% CI)."]
    compare = [["dataset", "random arm", "quality", "metric", "random arm", "fixed beta at same quality",
                "PLRA at same quality", "A_mix"]]
    for dataset in orderData(r["dataset"] for r in rows):
        subset = [r for r in rows if r["dataset"] == dataset]
        byArm = defaultdict(list)
        for r in subset:
            byArm[r["arm"], r["param"]].append(r)
        body = [[arm, param] + [fmtCi(*meanCi([r[k] for r in group])) for k in
                                ["quality", "worstGain", "awareWorstGain", "valueOfHidingF", "groupHitProb",
                                 "ringHitProb", "avgMaxProb", "solveSeconds"]]
                for (arm, param), group in byArm.items()]
        sections += [f"## {dataLabel(dataset)}", table(["arm", "param", "quality", "worstGain", "awareWorstGain",
                                             "valueOfHidingF", "groupHitProb", "ringHitProb", "avgMaxProb",
                                             "solve s"], body)]
        for arm in ("random beta", "per-pair beta"):
            for metric in ("worstGain", "groupHitProb", "ringHitProb"):
                values = {"arm": [], "fixed": [], "plra": [], "mix": []}
                for instance in dict.fromkeys(r["instance"] for r in subset):
                    inst = [r for r in subset if r["instance"] == instance]
                    target = next(r for r in inst if r["arm"] == arm)
                    values["arm"].append(target[metric])
                    for key, frontierArm in (("fixed", "fixed beta"), ("plra", "PLRA")):
                        points = [(r["quality"], r[metric]) for r in inst if r["arm"] == frontierArm]
                        values[key].append(frontierAt(points, target["quality"]))
                    values["mix"].append(next(r for r in inst if r["arm"] == "A_mix")[metric])
                if not np.isfinite(values["arm"]).any():
                    continue
                q = np.mean([next(r for r in subset if r["arm"] == arm and r["instance"] == i)["quality"]
                             for i in dict.fromkeys(r["instance"] for r in subset)])
                compare.append([dataLabel(dataset), arm, fmt(q), metric, fmtCi(*meanCi(values["arm"])),
                                fmtCi(*meanCi(values["fixed"])), fmtCi(*meanCi(values["plra"])),
                                fmtCi(*meanCi(values["mix"])) if arm == "random beta" else "–"])
    sections += ["## Random arms vs the deterministic frontiers at the same quality",
                 "Lower is better for every metric here. '–' = the frontier does not reach that quality.",
                 table(compare[0], compare[1:])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--report", type=Path, metavar="RUN_DIR",
                        help="only rebuild RUN_DIR/report.md from its rq3c.csv")
    parser.add_argument("--data", nargs="+", default=list(KINDS), choices=KINDS,
                        help="instance kinds (shared/instances.suite)")
    parser.add_argument("--datasets", nargs="*", default=list(EMPIRICAL_DATASETS), choices=EMPIRICAL_DATASETS,
                        help="which empirical datasets")
    parser.add_argument("--seed", type=int, default=0, help="seed of the attacks and per-pair beta draws")
    parser.add_argument("--betas", type=float, nargs="+", default=list(BETAS))
    parser.add_argument("--qs", type=float, nargs="+", default=list(QS))
    parser.add_argument("--beta-low", dest="betaLow", type=float, default=BETA_LOW)
    parser.add_argument("--beta-high", dest="betaHigh", type=float, default=BETA_HIGH)
    parser.add_argument("--per-pair-draws", dest="perPairDraws", type=int, default=5)
    parser.add_argument("--single-attacks", dest="singleAttacks", type=int, default=8)
    parser.add_argument("--group-attacks", dest="groupAttacks", type=int, default=4)
    parser.add_argument("--heavy-datasets", dest="heavyDatasets", nargs="*", default=["iclr2018"])
    parser.add_argument("--heavy-single", dest="heavySingle", type=int, default=4)
    parser.add_argument("--heavy-group", dest="heavyGroup", type=int, default=2)
    parser.add_argument("--group-draws", dest="groupDraws", type=int, default=100)
    parser.add_argument("--ring-draws", dest="ringDraws", type=int, default=200)
    parser.add_argument("--quick", action="store_true", help="the quick suite, few draws and attacks")
    args = parser.parse_args(argv)
    if args.quick:
        args.perPairDraws, args.singleAttacks, args.groupAttacks, args.groupDraws, args.ringDraws = 2, 3, 2, 30, 50
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    if args.report:
        print(buildReport(args.report))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    writeConfig(args)
    with open(args.out / "rq3c.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for data in datasets(args):
            runDataset(args, data, writer)
            handle.flush()
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
