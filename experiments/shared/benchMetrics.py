"""
The metrics every RQ2 method is scored on, computed from its marginals x and integral draws from x.

Exact (from x):
- trueQuality: sum(trueSimilarity * x) / optimalTrueQuality (Default run on the true similarity).
- reportedQuality: sum(similarity * x) / the same for Default on the observed similarity (the
  "relative quality" RAMP and PM report).
- coverage: assigned reviews / (P * ellp). MILP may leave papers short (relax_paper_capacity).
- conflictMass: expected number of authors reviewing their own paper.
- PM's structural correlates (PM/python/metrics.py via pmBridge): avgMaxProb, supportSize, entropy,
  l2Norm.

Per draw, averaged over draws (the RAMP paper's desiderata, cf. RAMP/common/analyzer.py; defined in
experiments/shared/assignmentMetrics.py):
- regionDiversity: distinct reviewer regions per paper / min(ellp, #regions).
- seniorCoverage: share of papers with at least one senior reviewer (seniority >= 2).
- coauthorCoReviews: number of (paper, coauthor pair) where both coauthors review the paper.
- twoCycles: number of reviewer pairs (a, b) where a reviews a paper b wrote and b reviews a paper a
  wrote.
"""

import numpy as np
from scipy import sparse

import experimentPaths  # noqa: F401
from assignmentMetrics import (coauthorCoReviews, coauthorPairArray, regionDiversity, seniorCoverage,
                               twoCycles)
from pmBridge import pmCorrelates, runPm
# +1: higher is better, -1: lower is better.
METRICS = {
    "trueQuality": +1, "reportedQuality": +1, "coverage": +1, "conflictMass": -1,
    "avgMaxProb": -1, "supportSize": +1, "entropy": +1, "l2Norm": -1,
    "regionDiversity": +1, "seniorCoverage": +1, "coauthorCoReviews": -1, "twoCycles": -1,
}


def optimalTrueQuality(instance):
    """Best achievable true quality: Default (PLRA at Q = 1) on the true similarity, conflicts excluded."""
    noConflicts = instance.trueSimilarity.copy()
    noConflicts[instance.conflicts()] = 0.0
    best = runPm("PLRA", noConflicts, instance.ellp, instance.ellr, 1.0)
    return float((instance.trueSimilarity * best).sum())


def exactMetrics(instance, x, defaultReportedQuality, optimalTrueQuality):
    correlates = pmCorrelates(x, instance.ellp, instance.ellr)
    return {
        "trueQuality": float((instance.trueSimilarity * x).sum() / optimalTrueQuality),
        "reportedQuality": float((instance.similarity * x).sum() / defaultReportedQuality),
        "coverage": float(x.sum() / (instance.numPapers * instance.ellp)),
        "conflictMass": float(x[instance.conflicts()].sum()),
        **{k: correlates[k] for k in ("avgMaxProb", "supportSize", "entropy", "l2Norm")},
    }


DRAW_METRICS = ("regionDiversity", "seniorCoverage", "coauthorCoReviews", "twoCycles")


class DrawMetrics:
    """
    Accumulates the per-draw metrics over integral (P x R) assignments. The draws are independent, so
    each mean's Monte Carlo standard error is sd / sqrt(draws) (standardErrors).
    """

    def __init__(self, instance):
        self.instance = instance
        self.pairs = coauthorPairArray(instance.coauthorPairs)
        self.authorship = sparse.csr_matrix(instance.conflicts().astype(np.int32))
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
