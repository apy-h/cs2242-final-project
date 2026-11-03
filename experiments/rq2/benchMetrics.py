"""
The metrics every RQ2 method is scored on, computed from its marginals x and integral draws from x.

Exact (from x):
- trueQuality: sum(trueSimilarity * x) / the same for Default run on trueSimilarity (the best possible).
- reportedQuality: sum(similarity * x) / the same for Default on the observed similarity (the
  "relative quality" RAMP and PM report).
- coverage: assigned reviews / (P * ellp). MILP may leave papers short (relax_paper_capacity).
- conflictMass: expected number of authors reviewing their own paper.
- PM's structural correlates (PM/python/metrics.py via pmBridge): avgMaxProb, supportSize, entropy, l2Norm.

Per draw, averaged over draws (the RAMP paper's desiderata, cf. RAMP/common/analyzer.py):
- regionDiversity: distinct reviewer regions per paper / min(ellp, #regions).
- seniorCoverage: share of papers with at least one senior reviewer (seniority >= 2).
- coauthorCoReviews: number of (paper, coauthor pair) where both coauthors review the paper.
- twoCycles: number of reviewer pairs (a, b) where a reviews a paper b wrote and b reviews a paper a wrote.
"""

import numpy as np

import rq2Paths  # noqa: F401
from pmBridge import pmCorrelates  # experiments/rq1

SENIOR = 2
# +1: higher is better, -1: lower is better.
METRICS = {
    "trueQuality": +1, "reportedQuality": +1, "coverage": +1, "conflictMass": -1,
    "avgMaxProb": -1, "supportSize": +1, "entropy": +1, "l2Norm": -1,
    "regionDiversity": +1, "seniorCoverage": +1, "coauthorCoReviews": -1, "twoCycles": -1,
}


def exactMetrics(instance, x, defaultReportedQuality, optimalTrueQuality):
    correlates = pmCorrelates(x, instance.ellp, instance.ellr)
    return {
        "trueQuality": float((instance.trueSimilarity * x).sum() / optimalTrueQuality),
        "reportedQuality": float((instance.similarity * x).sum() / defaultReportedQuality),
        "coverage": float(x.sum() / (instance.numPapers * instance.ellp)),
        "conflictMass": float(x[instance.conflicts()].sum()),
        **{k: correlates[k] for k in ("avgMaxProb", "supportSize", "entropy", "l2Norm")},
    }


class DrawMetrics:
    """Accumulates the per-draw metrics over integral (P x R) assignments."""

    def __init__(self, instance):
        self.instance = instance
        self.regionMasks = [instance.region == g for g in range(instance.numRegions)]
        self.senior = instance.seniority >= SENIOR
        pairs = np.array(instance.coauthorPairs, dtype=int).reshape(-1, 2)
        self.pairA, self.pairB = pairs[:, 0], pairs[:, 1]
        self.authorship = instance.conflicts().astype(np.int32)  # authorship[p, r]: r wrote p
        self.totals, self.count = {}, 0

    def add(self, assignment):
        inst = self.instance
        regions = sum(assignment[:, mask].any(axis=1).astype(int) for mask in self.regionMasks)
        reviewsAuthorOf = assignment.T.astype(np.int32) @ self.authorship  # [a, b]: a reviews a paper b wrote
        mutual = (reviewsAuthorOf > 0) & (reviewsAuthorOf.T > 0)
        values = {
            "regionDiversity": float(np.mean(regions / min(inst.ellp, inst.numRegions))),
            "seniorCoverage": float(np.mean(assignment[:, self.senior].any(axis=1))),
            "coauthorCoReviews": float((assignment[:, self.pairA] & assignment[:, self.pairB]).sum()),
            "twoCycles": float(np.triu(mutual, k=1).sum()),
        }
        for k, v in values.items():
            self.totals[k] = self.totals.get(k, 0.0) + v
        self.count += 1

    def means(self):
        return {k: v / self.count for k, v in self.totals.items()}
