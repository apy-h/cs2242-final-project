"""
The two methods RQ5 knows only through draws, behind one interface, and their evaluation on the desiderata
of RQ3(a)'s frontier (frontier.py), so the rows sit next to RQ3(a)'s PLRA / PM-Q / PM-E rows.

- FirmDrawer: FIRM (shared/marginals.py Step 1 with an objective at cap Q0/c and derated capacity, then
  shared/firm.py Steps 2-4). Each call on a (manipulated) similarity re-solves Step 1, as frontier.py
  re-solves PM.
- PerturbedIlpDrawer: ILP* (ilpStar.RuleProgram, every rule hard, no cap) on the floored observed similarity
  plus sigma * scale * noise, a fresh noise matrix per draw. Noise is standard Gaussian, or a Gumbel
  standardized to mean 0 and variance 1; scale = the mean observed similarity of Default's assigned pairs
  (frontier.py's scale for lambda). One Gurobi model serves every draw and every manipulated similarity.
  Every draw is one branch-and-bound with lazy forbidden-pair rows (RuleProgram.solve(lazy=True)), started
  from the unperturbed ILP* assignment, which obeys every rule whatever the objective: a draw that hits the
  time limit returns its best rule-following incumbent instead of failing, and is counted (timedOut).

Manipulation follows frontier.py: the same trials (attackTrials.drawTrials with instanceRng(seed, name)),
attackers raise their score on the target paper to 1 and the method is re-run. A sampled method's gain is
a difference of two estimates, so the draws before and after share a random stream (common random
numbers): every call restarts the stream instanceRng(seed, name + "/draws"). For the perturbed ILP the two
runs then see identical noise; for FIRM the coupling is partial (a changed Step 1 changes how much of the
stream each paper's list consumes).
"""

import time

import numpy as np

from assignmentMetrics import isSenior
from evaluation import colluderMass
from firm import pivotalSample, runFirm
from ilpStar import RuleProgram
from instanceVariants import withSimilarity
from instances import instanceRng
from marginals import solveMarginals
from methods import feasibleSimilarity
from pmBridge import pmCorrelates
from sampledDraws import DrawStats, compact

EULER_GAMMA = 0.5772156649015329


class FirmDrawer:
    family = "FIRM"

    def __init__(self, instance, q0, c, rho, objective="PLRA", beta=0.5, sampler=pivotalSample, maxGraphs=50):
        self.instance, self.q0, self.c, self.rho = instance, q0, c, rho
        self.objective, self.beta, self.sampler, self.maxGraphs = objective, beta, sampler, maxGraphs
        self.graphs = []

    def draws(self, similarity, rng, n):
        view = withSimilarity(self.instance, similarity)
        x, _ = solveMarginals(view, self.objective, self.q0 / self.c, self.rho, beta=self.beta)
        out = []
        for _ in range(n):
            assignment, info = runFirm(view, x, self.c, rng, maxGraphs=self.maxGraphs, sampler=self.sampler)
            self.graphs.append(info["graphs"])
            out.append(compact(assignment, self.instance.ellp))
        return out


class PerturbedIlpDrawer:
    family = "perturbed-ILP"

    def __init__(self, instance, sigma, noise, scale, timeLimit=600):
        if noise not in ("gaussian", "gumbel"):
            raise ValueError(f"unknown noise {noise!r}")
        self.instance, self.sigma, self.noise, self.scale, self.timeLimit = instance, sigma, noise, scale, timeLimit
        self.program = RuleProgram(instance)
        self.family = f"perturbed-ILP-{noise}"
        star = self.program.solve(timeLimit=timeLimit, lazy=True)
        if star["x"] is None:
            raise RuntimeError(f"ILP*: no rule-following solution to start from (status {star['status']})")
        self.start = star["x"]
        self.solves, self.timedOut = 0, 0  # draws, and draws stopped by the time limit (best incumbent kept)
        self.retries = 0  # draws solved again because the first solve stopped with no solution at all

    def noiseMatrix(self, rng):
        shape = self.instance.similarity.shape
        if self.noise == "gaussian":
            return rng.standard_normal(shape)
        return (rng.gumbel(size=shape) - EULER_GAMMA) / (np.pi / np.sqrt(6))

    def draws(self, similarity, rng, n):
        base = feasibleSimilarity(withSimilarity(self.instance, similarity))
        out = []
        for _ in range(n):
            noisy = base + self.sigma * self.scale * self.noiseMatrix(rng)
            result = self.program.solve(noisy, self.timeLimit, lazy=True, start=self.start)
            if result["x"] is None:
                # The limit is wall-clock time: a machine asleep through it stops the solve before the start is
                # even loaded. Solve the same draw (same noise) once more.
                self.retries += 1
                result = self.program.solve(noisy, self.timeLimit, lazy=True, start=self.start)
            if result["x"] is None:
                raise RuntimeError(f"perturbed ILP*: no rule-following solution (status {result['status']})")
            self.solves += 1
            self.timedOut += not result["complete"]
            out.append(compact(result["x"], self.instance.ellp))
        return out


def drawStream(seed, instance):
    """The common random stream of every draw call on this instance (restarted per call)."""
    return instanceRng(seed, f"{instance.name}/draws")


def evaluate(drawer, instance, reported, single, group, numDraws, numAttackDraws, seed, defaultQuality,
             bestTrueQuality):
    """
    One frontier row (RQ3(a)'s fields) for a sampled method: marginals and draw metrics from numDraws draws,
    manipulation gain and the coordinated attack from numAttackDraws draws per trial.
    reported: the observed similarity with conflicts at 0 (frontier.py's `reported`).
    """
    start = time.time()
    baseDraws = drawer.draws(reported, drawStream(seed, instance), numDraws)
    seconds = (time.time() - start) / numDraws
    stats = DrawStats(instance.numPapers, instance.numReviewers, instance.ellp)
    for d in baseDraws:
        stats.add(d)
    x = stats.marginals()
    before = DrawStats(instance.numPapers, instance.numReviewers, instance.ellp)
    for d in baseDraws[:numAttackDraws]:
        before.add(d)

    def attacked(paper, reviewers):
        s = reported.copy()
        s[paper, reviewers] = 1.0
        return s

    gains, gainVariances = [], []
    for paper, reviewers in single:
        after = DrawStats(instance.numPapers, instance.numReviewers, instance.ellp)
        for d in drawer.draws(attacked(paper, reviewers), drawStream(seed, instance), numAttackDraws):
            after.add(d)
        hitsAfter = np.array([reviewers[0] in d[paper] for d in after.draws], dtype=float)
        hitsBefore = np.array([reviewers[0] in d[paper] for d in before.draws], dtype=float)
        gains.append(hitsAfter.mean() - hitsBefore.mean())
        gainVariances.append(np.var(hitsAfter - hitsBefore, ddof=1) / len(hitsAfter))
    masses, hits, majorities = [], [], []
    for paper, reviewers in group:
        after = DrawStats(instance.numPapers, instance.numReviewers, instance.ellp)
        for d in drawer.draws(attacked(paper, reviewers), drawStream(seed, instance), numAttackDraws):
            after.add(d)
        mass, hit, majority = after.groupProbabilities(paper, reviewers)
        masses.append(mass)
        hits.append(hit)
        majorities.append(majority)

    row = {"trueQuality": float((instance.trueSimilarity * x).sum() / bestTrueQuality),
           "reportedQuality": float((reported * x).sum() / defaultQuality),
           "conflictMass": float(x[instance.conflicts()].sum()),
           **{k: v for k, v in pmCorrelates(x, instance.ellp, instance.ellr).items() if k != "avgMaxProb"},
           "avgMaxProb": stats.avgMaxProb(), **stats.maxPairProbability(),
           "manipulationGain": float(np.mean(gains)) if gains else np.nan,
           "manipulationGainSe": float(np.sqrt(np.sum(gainVariances)) / len(gains)) if gains else np.nan,
           "groupMass": float(np.mean(masses)) if masses else np.nan,
           "groupHitProb": float(np.mean(hits)) if hits else np.nan,
           "groupMajorityProb": float(np.mean(majorities)) if majorities else np.nan,
           "reviewerSetCollision": stats.reviewerSetCollision(),
           **drawRules(instance, stats.draws), "seconds": seconds, "draws": numDraws,
           "attackDraws": numAttackDraws}
    if instance.rings:
        ring = [stats.groupProbabilities(p, colluders) for p, colluders in instance.ringPapers()]
        row.update(colluderMass=colluderMass(instance, x), ringHitProb=float(np.mean([r[1] for r in ring])),
                   ringMajorityProb=float(np.mean([r[2] for r in ring])))
    return row


def drawRules(instance, draws):
    """Region diversity and senior coverage averaged over compact draws (assignmentMetrics' definitions)."""
    stack = np.stack(draws)  # draws x P x ellp
    regions = instance.region[stack]
    distinct = np.array([[len(np.unique(paper)) for paper in draw] for draw in regions])
    return {"regionDiversity": float(np.mean(distinct / min(instance.ellp, instance.numRegions))),
            "seniorCoverage": float(np.mean(isSenior(instance.seniority)[stack].any(axis=2)))}
