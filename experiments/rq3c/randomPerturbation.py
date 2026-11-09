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
inflation (mid-ranked pairs, as RQ1) and 3-reviewer coordinated inflation. Per attack:
gain = expected number of attackers on the target after re-solving minus before. Per arm:
- worstGain:      max over attacks of the expected gain over the draw. The attacker best-responds to the
                  family (for fixed arms, to the known function).
- awareWorstGain: expected over draws of the max over attacks. The attacker sees the draw first, an
                  upper bound; awareWorstGain - worstGain = the value of hiding f.
- groupHitProb:   max over coordinated attacks of P(>= 1 attacker on the target), from BvN draws.
- ringHitProb, colluderMass (synthetic only): RQ1's planted collusion rings.
Each random arm is compared with the fixed-beta and PLRA frontiers interpolated at its own quality.

Data: RQ1's synthetic adversarial instances (experiments/rq1/syntheticInstance.py) and every real dataset
of experiments/rq1/realSweep.py (PrefLib 1-3, AAMAS 2016, AAMAS 2015, ICLR 2018 with PLRA's conflicts).

Usage (repo root): .venv/bin/python experiments/rq3c/randomPerturbation.py [--quick] [--out DIR]
"""

import argparse
import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rq1"))
from bvnSampler import BvnSampler  # noqa: E402  (experiments/rq1)
from pmBridge import pmCorrelates, runPm  # noqa: E402
from realSweep import REAL_DATASETS, drawTrials, loadRealDataset  # noqa: E402
from syntheticInstance import generateInstance, manipulationTrials  # noqa: E402

sys.path.insert(0, str(HERE))
from perturbation import solvePmq  # noqa: E402

BETAS = (0.1, 0.25, 0.5, 0.75, 1.0)
BETA_LOW, BETA_HIGH = 0.1, 1.0
QS = (0.3, 0.4, 0.5, 0.7, 1.0)
METRICS = {"worstGain": -1, "meanGain": -1, "groupHitProb": -1, "ringHitProb": -1, "colluderMass": -1,
           "avgMaxProb": -1, "supportSize": +1, "entropy": +1, "l2Norm": -1}
FIELDS = (["dataset", "instance", "arm", "param", "quality", "awareWorstGain", "valueOfHidingF", "solveSeconds"]
          + list(METRICS))


class Dataset:
    """Reported similarity (conflicts zeroed), loads, attacks, and planted rings when there are any."""

    def __init__(self, name, instance, similarity, conflicts, ellp, ellr, attacks, ringPapers):
        self.name, self.instance = name, instance
        self.similarity, self.conflicts, self.ellp, self.ellr = similarity, conflicts, ellp, ellr
        self.attacks, self.ringPapers = attacks, ringPapers


def datasets(args):
    for seed in range(args.seed, args.seed + args.syntheticSeeds):
        inst = generateInstance(numPapers=args.papers, numReviewers=args.reviewers, seed=seed)
        conflicts = np.zeros(inst.reportedSimilarity.shape, dtype=bool)
        papers = np.flatnonzero(inst.authorOf >= 0)
        conflicts[papers, inst.authorOf[papers]] = True
        rng = np.random.default_rng(seed + 10_000)
        single = [(p, [r]) for p, r in manipulationTrials(inst, args.singleAttacks, rng)]
        _, group = drawTrials(inst.reportedSimilarity, conflicts, 0, args.groupAttacks, 3, rng)
        yield Dataset("synthetic", seed, inst.reportedSimilarity, conflicts, inst.ellp, inst.ellr, single + group,
                      inst.ringPapers())
    for name in args.datasets:
        similarity, conflicts, ellp, ellr = loadRealDataset(name)
        if conflicts is None:
            conflicts = np.zeros(similarity.shape, dtype=bool)
        similarity = np.where(conflicts, 0.0, similarity)
        heavy = name in args.heavyDatasets
        single, group = drawTrials(similarity, conflicts, args.heavySingle if heavy else args.singleAttacks,
                                   args.heavyGroup if heavy else args.groupAttacks, 3,
                                   np.random.default_rng(args.seed))
        yield Dataset(name, 0, similarity, conflicts, ellp, ellr, single + group, [])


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
        self.gains = np.array([y[p, rs].sum() - self.x[p, rs].sum() for (p, rs), y in zip(data.attacks, self.afterAttack)])
        self.groupHits = np.array([hitProbability(y, data.ellr, maxprob, p, rs, args.groupDraws) if len(rs) > 1 else np.nan
                                   for (p, rs), y in zip(data.attacks, self.afterAttack)])
        self.ringHitProb, self.colluderMass = ringHit(self.x, data, maxprob, args.ringDraws)


def defaultQuality(data):
    return float((data.similarity * runPm("PLRA", data.similarity, data.ellp, data.ellr, 1.0)).sum())


def row(data, arm, param, x, quality, gainsByDraw, groupHitsByDraw, ringHitProb, colluderMass, seconds):
    """gainsByDraw: (draws x attacks). One row for the arm, with the attacker best-responding to the family."""
    gainsByDraw = np.atleast_2d(gainsByDraw)
    expectedGains = gainsByDraw.mean(axis=0)
    groupHits = np.atleast_2d(groupHitsByDraw).mean(axis=0)
    correlates = pmCorrelates(x, data.ellp, data.ellr)
    out = {"dataset": data.name, "instance": data.instance, "arm": arm, "param": param, "quality": quality,
           "worstGain": float(expectedGains.max()), "meanGain": float(expectedGains.mean()),
           "awareWorstGain": float(gainsByDraw.max(axis=1).mean()),
           "groupHitProb": float(np.nanmax(groupHits)) if np.isfinite(groupHits).any() else np.nan,
           "ringHitProb": ringHitProb, "colluderMass": colluderMass, "solveSeconds": seconds,
           **{k: correlates[k] for k in ("avgMaxProb", "supportSize", "entropy", "l2Norm")}}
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
        atom = Atom(data, lambda s: runPm("PLRA", s, data.ellp, data.ellr, q), q, args)
        emit(row(data, "PLRA", q, atom.x, quality(atom.x), atom.gains, atom.groupHits, atom.ringHitProb,
                 atom.colluderMass, atom.seconds))

    # Fixed beta (today's PM): one deterministic atom per beta.
    fixed = []
    for beta in args.betas:
        atom = Atom(data, lambda s: solvePmq(s, data.ellp, data.ellr, beta, maxprob), maxprob, args)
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
    rng = np.random.default_rng(args.seed + 7)
    draws = []
    for _ in range(args.perPairDraws):
        betaMatrix = rng.uniform(args.betaLow, args.betaHigh, data.similarity.shape)
        draws.append(Atom(data, lambda s: solvePmq(s, data.ellp, data.ellr, betaMatrix, maxprob), maxprob, args))
    xPair = np.mean([a.x for a in draws], axis=0)
    emit(row(data, "per-pair beta", f"U[{args.betaLow:g},{args.betaHigh:g}]", xPair,
             float(np.mean([quality(a.x) for a in draws])), np.stack([a.gains for a in draws]),
             np.stack([a.groupHits for a in draws]), float(np.mean([a.ringHitProb for a in draws])),
             float(np.mean([a.colluderMass for a in draws])), float(np.mean([a.seconds for a in draws]))))
    print(f"{data.name} {data.instance}: done", flush=True)


def fmt(value):
    if value in ("", None):
        return "–"
    value = float(value)
    return "–" if not np.isfinite(value) else f"{value:.3g}"


def table(header, body):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                     + ["| " + " | ".join(map(str, cells)) + " |" for cells in body])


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
        for k in ["quality", "awareWorstGain", "valueOfHidingF", "solveSeconds"] + list(METRICS):
            r[k] = float(r[k]) if r[k] not in ("", "nan") else np.nan
    sections = ["# RQ3(c): randomized perturbation functions",
                "Gains = expected number of attackers on the target after the attack minus before (lower = more "
                "robust). worstGain: the attacker best-responds to the family without seeing the draw. "
                "valueOfHidingF = (attacker who sees the draw) - (attacker who does not). Synthetic rows "
                "average over seeds."]
    compare = [["dataset", "random arm", "quality", "metric", "random arm", "fixed beta at same quality",
                "PLRA at same quality", "A_mix"]]
    for dataset in dict.fromkeys(r["dataset"] for r in rows):
        subset = [r for r in rows if r["dataset"] == dataset]
        byArm = defaultdict(list)
        for r in subset:
            byArm[r["arm"], r["param"]].append(r)
        body = [[arm, param] + [fmt(np.nanmean([r[k] for r in group])) for k in
                                ["quality", "worstGain", "awareWorstGain", "valueOfHidingF", "groupHitProb",
                                 "ringHitProb", "avgMaxProb", "solveSeconds"]]
                for (arm, param), group in byArm.items()]
        sections += [f"## {dataset}", table(["arm", "param", "quality", "worstGain", "awareWorstGain",
                                             "valueOfHidingF", "groupHitProb", "ringHitProb", "avgMaxProb",
                                             "solve s"], body)]
        for arm in ("random beta", "per-pair beta"):
            for metric in ("worstGain", "groupHitProb", "ringHitProb"):
                values = {"arm": [], "fixed": [], "plra": [], "mix": []}
                for instance in dict.fromkeys(r["instance"] for r in subset):
                    inst = [r for r in subset if r["instance"] == instance]
                    target = next(r for r in inst if r["arm"] == arm)
                    values["arm"].append(target[metric])
                    values["fixed"].append(frontierAt([(r["quality"], r[metric]) for r in inst if r["arm"] == "fixed beta"], target["quality"]))
                    values["plra"].append(frontierAt([(r["quality"], r[metric]) for r in inst if r["arm"] == "PLRA"], target["quality"]))
                    values["mix"].append(next(r for r in inst if r["arm"] == "A_mix")[metric])
                if not np.isfinite(values["arm"]).any():
                    continue
                q = np.mean([next(r for r in subset if r["arm"] == arm and r["instance"] == i)["quality"]
                             for i in dict.fromkeys(r["instance"] for r in subset)])
                compare.append([dataset, arm, fmt(q), metric, fmt(np.nanmean(values["arm"])),
                                fmt(np.nanmean(values["fixed"]) if np.isfinite(values["fixed"]).any() else np.nan),
                                fmt(np.nanmean(values["plra"]) if np.isfinite(values["plra"]).any() else np.nan),
                                fmt(np.nanmean(values["mix"])) if arm == "random beta" else "–"])
    sections += ["## Random arms vs the deterministic frontiers at the same quality",
                 "Lower is better for every metric here. '–' = the frontier does not reach that quality.",
                 table(compare[0], compare[1:])]
    report = "\n\n".join(sections) + "\n"
    (runDir / "report.md").write_text(report)
    return report


def parseArgs(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=HERE / "results" / "main")
    parser.add_argument("--datasets", nargs="*", default=list(REAL_DATASETS), choices=REAL_DATASETS)
    parser.add_argument("--synthetic-seeds", dest="syntheticSeeds", type=int, default=5)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--papers", type=int, default=100)
    parser.add_argument("--reviewers", type=int, default=60)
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
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args(argv)
    if args.quick:
        args.datasets, args.syntheticSeeds, args.papers, args.reviewers = ["preflib1"], 1, 40, 24
        args.perPairDraws, args.singleAttacks, args.groupAttacks, args.groupDraws, args.ringDraws = 2, 3, 2, 30, 50
        if args.out == parser.get_default("out"):
            args.out = HERE / "results" / "quick"
    return args


def main(argv=None):
    args = parseArgs(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "config.json").write_text(json.dumps({k: (str(v) if isinstance(v, Path) else v)
                                                      for k, v in vars(args).items()}, indent=2) + "\n")
    with open(args.out / "rq3c.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for data in datasets(args):
            runDataset(args, data, writer)
            handle.flush()
    print(buildReport(args.out))


if __name__ == "__main__":
    main()
