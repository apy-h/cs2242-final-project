"""
What every experiment measures, and in which direction it is better (+1 higher, -1 lower).

Two families of measures, applied wherever they make sense:

- Robustness desiderata (RQ1, RQ3), from an assignment's marginals x and BvN draws:
  - RING_DESIDERATA on adversarial instances, which have planted collusion rings (ground truth):
    trueQuality (vs the best achievable), colluderMass (expected colluders on a ring paper), ringHitProb /
    ringMajorityProb (P(a ring paper gets >= 1 / a majority of colluders)), manipulationGain (an honest
    reviewer's gain from raising one score to 1, computed by the experiment since it re-solves),
    regionDiversity, seniorCoverage and reviewerSetCollision (P(two draws give a paper the same reviewer
    set); lower = harder to predict).
  - ATTACK_DESIDERATA on benchmark and empirical instances, which have no rings: simulated attacks on the
    data instead. groupMass / groupHitProb / groupMajorityProb: after groupSize reviewers all raise their
    score on one target paper to 1 and the assignment is re-solved, the expected number of them on the
    paper and P(>= 1 / a majority of its reviewers come from the group); plus quality, single-reviewer
    manipulation gain and reviewer-set collision.
  - conflictMass: expected number of authors on their own paper (PM cannot forbid pairs).
- BENCHMARK_METRICS (RQ2, RQ4), the RAMP paper's desiderata: quality (true and as reported), coverage,
  conflict mass, PM's structural correlates, and per draw regionDiversity, seniorCoverage,
  coauthorCoReviews and twoCycles; on adversarial instances also colluderMass and ringHitProb.

CORRELATES are PM's four structural correlates (PM/python/metrics.py via pmBridge). The per-assignment
building blocks and Monte Carlo errors are in assignmentMetrics.py.
"""

import numpy as np
from scipy import sparse

from assignmentMetrics import (coauthorCoReviews, coauthorPairArray, groupHitProbabilities, regionDiversity,
                               reviewerSetCollision, seniorCoverage, twoCycles)
from pmBridge import pmCorrelates, runPm

CORRELATES = {"avgMaxProb": -1, "supportSize": +1, "entropy": +1, "l2Norm": -1}
RING_DESIDERATA = {
    "trueQuality": +1, "colluderMass": -1, "ringHitProb": -1, "ringMajorityProb": -1, "manipulationGain": -1,
    "regionDiversity": +1, "seniorCoverage": +1, "reviewerSetCollision": -1,
}
ATTACK_DESIDERATA = {
    "trueQuality": +1, "manipulationGain": -1, "groupMass": -1, "groupHitProb": -1, "groupMajorityProb": -1,
    "reviewerSetCollision": -1,
}
ALL_DESIDERATA = {**RING_DESIDERATA, **ATTACK_DESIDERATA}
# The desiderata estimated from BvN draws; runs also record each one's Monte Carlo standard error (<key>Se).
RING_SAMPLED = ("ringHitProb", "ringMajorityProb", "regionDiversity", "seniorCoverage", "reviewerSetCollision")
ATTACK_SAMPLED = ("groupHitProb", "groupMajorityProb", "reviewerSetCollision")
ALL_SAMPLED = tuple(dict.fromkeys(RING_SAMPLED + ATTACK_SAMPLED))

DRAW_METRICS = ("regionDiversity", "seniorCoverage", "coauthorCoReviews", "twoCycles", "ringHitProb")
BENCHMARK_METRICS = {
    "trueQuality": +1, "reportedQuality": +1, "coverage": +1, "conflictMass": -1,
    "avgMaxProb": -1, "supportSize": +1, "entropy": +1, "l2Norm": -1,
    "regionDiversity": +1, "seniorCoverage": +1, "coauthorCoReviews": -1, "twoCycles": -1,
    "colluderMass": -1, "ringHitProb": -1,  # adversarial instances only
}
DIRECTIONS = {**CORRELATES, **ALL_DESIDERATA, **BENCHMARK_METRICS}  # for orienting comparisons


def optimalTrueQuality(instance):
    """Best achievable true quality: Default (PLRA at Q = 1) on the true similarity, conflicts excluded."""
    noConflicts = instance.trueSimilarity.copy()
    noConflicts[instance.conflicts()] = 0.0
    best = runPm("PLRA", noConflicts, instance.ellp, instance.ellr, 1.0)
    return float((instance.trueSimilarity * best).sum())


def colluderMass(instance, x):
    """Expected number of colluders on a ring paper (mean over ring papers)."""
    return float(np.mean([x[p, colluders].sum() for p, colluders in instance.ringPapers()]))


# --- robustness desiderata ------------------------------------------------------------------------------

def exactDesiderata(instance, x, bestTrueQuality):
    """trueQuality and conflictMass computed exactly from x; plus colluderMass where there are rings."""
    out = {
        "trueQuality": float((instance.trueSimilarity * x).sum() / bestTrueQuality),
        "conflictMass": float(x[instance.conflicts()].sum()),
    }
    if instance.rings:
        out["colluderMass"] = colluderMass(instance, x)
    return out


def sampledDesiderata(instance, samples):
    """
    regionDiversity, seniorCoverage and reviewerSetCollision estimated from samples (numSamples x P x R
    bool); plus ringHitProb and ringMajorityProb where there are rings.
    """
    out = {
        "regionDiversity": regionDiversity(samples, instance.region, instance.ellp),
        "seniorCoverage": seniorCoverage(samples, instance.seniority),
        "reviewerSetCollision": reviewerSetCollision(samples),
    }
    if instance.rings:
        ringProbabilities = [groupHitProbabilities(samples, paper, colluders, instance.ellp)
                             for paper, colluders in instance.ringPapers()]
        out["ringHitProb"] = float(np.mean([hit for hit, _ in ringProbabilities]))
        out["ringMajorityProb"] = float(np.mean([majority for _, majority in ringProbabilities]))
    return out


# --- benchmark metrics -----------------------------------------------------------------------------------

def exactMetrics(instance, x, defaultReportedQuality, bestTrueQuality):
    """The benchmark metrics computed exactly from x."""
    correlates = pmCorrelates(x, instance.ellp, instance.ellr)
    out = {
        "trueQuality": float((instance.trueSimilarity * x).sum() / bestTrueQuality),
        "reportedQuality": float((instance.similarity * x).sum() / defaultReportedQuality),
        "coverage": float(x.sum() / (instance.numPapers * instance.ellp)),
        "conflictMass": float(x[instance.conflicts()].sum()),
        **{k: correlates[k] for k in CORRELATES},
    }
    if instance.rings:
        out["colluderMass"] = colluderMass(instance, x)
    return out


class DrawMetrics:
    """
    Accumulates the per-draw benchmark metrics over integral (P x R) assignments. The draws are
    independent, so each mean's Monte Carlo standard error is sd / sqrt(draws) (standardErrors).
    """

    def __init__(self, instance):
        self.instance = instance
        self.pairs = coauthorPairArray(instance.coauthorPairs)
        self.authorship = sparse.csr_matrix(instance.authorship().astype(np.int32))
        self.ringPapers = instance.ringPapers()
        self.totals, self.squares, self.count = {}, {}, 0

    def add(self, assignment):
        for k, v in self.values(assignment).items():
            self.totals[k] = self.totals.get(k, 0.0) + v
            self.squares[k] = self.squares.get(k, 0.0) + v * v
        self.count += 1

    def values(self, assignment):
        """The per-draw metrics of one integral (P x R) assignment."""
        inst = self.instance
        values = {
            "regionDiversity": regionDiversity(assignment, inst.region, inst.ellp),
            "seniorCoverage": seniorCoverage(assignment, inst.seniority),
            "coauthorCoReviews": float(coauthorCoReviews(assignment, self.pairs)),
            "twoCycles": float(twoCycles(assignment, self.authorship)),
        }
        if self.ringPapers:  # share of ring papers with >= 1 colluder in this draw
            values["ringHitProb"] = float(np.mean([assignment[p, colluders].any()
                                                   for p, colluders in self.ringPapers]))
        return values

    def means(self):
        return {k: v / self.count for k, v in self.totals.items()}

    def standardErrors(self):
        """{metric + "Se": sd over draws / sqrt(draws)}; NaN with fewer than two draws."""
        n = self.count
        if n < 2:
            return {f"{k}Se": float("nan") for k in self.totals}
        out = {}
        for k, total in self.totals.items():
            variance = max(self.squares[k] - total * total / n, 0.0) / (n - 1)
            out[f"{k}Se"] = float(np.sqrt(variance / n))
        return out
