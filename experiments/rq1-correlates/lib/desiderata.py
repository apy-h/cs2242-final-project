"""
Ground-truth desiderata for RQ1, measured on a SyntheticInstance whose adversaries are known.

Exact (from the marginals x):
- trueQuality: sum(trueSimilarity * x) / the best achievable true quality.
- colluderMass: expected number of colluders on a ring paper (mean over ring papers).
- conflictMass: expected number of authors reviewing their own paper (PM/ has no COI constraint).

Monte Carlo (from BvN samples, because they depend on the joint distribution, not just x):
- ringHitProb: P(a ring paper gets >= 1 colluder).
- ringMajorityProb: P(a ring paper gets a majority of its ellp reviewers from its ring).
- regionDiversity: distinct regions among a paper's reviewers / min(ellp, numRegions).
- seniorCoverage: P(a paper gets >= 1 senior reviewer).
- reviewerSetCollision: P(two independent draws give a paper the same reviewer set); lower means
  the assignment is harder to predict.

manipulationGain is computed in sweepSynthetic.py, since it re-solves on manipulated input. The per-assignment
metrics shared with other experiments (region diversity, senior coverage, reviewer-set collision, group
hit probabilities) are defined once in experiments/shared/assignmentMetrics.py.
"""

import numpy as np

from assignmentMetrics import groupHitProbabilities, regionDiversity, reviewerSetCollision, seniorCoverage

# +1: higher is better, -1: lower is better.
DESIDERATA = {
    "trueQuality": +1,
    "colluderMass": -1,
    "ringHitProb": -1,
    "ringMajorityProb": -1,
    "manipulationGain": -1,
    "regionDiversity": +1,
    "seniorCoverage": +1,
    "reviewerSetCollision": -1,
}
# Real datasets (sweepEmpirical.py) have no planted rings, regions or seniority, so they get the desiderata
# that need only the similarity matrix: attacks on the data itself, and the assignment's predictability.
# groupMass / groupHitProb / groupMajorityProb: after groupSize reviewers all raise their score on one
# target paper to 1 and the assignment is re-solved, the expected number of them on the paper, and the
# probability that at least one / a majority of the paper's reviewers come from the group.
REAL_DESIDERATA = {
    "trueQuality": +1,
    "manipulationGain": -1,
    "groupMass": -1,
    "groupHitProb": -1,
    "groupMajorityProb": -1,
    "reviewerSetCollision": -1,
}
ALL_DESIDERATA = {**DESIDERATA, **REAL_DESIDERATA}
# The desiderata estimated from BvN draws; runs also record each one's Monte Carlo standard error (<key>Se).
SAMPLED = ("ringHitProb", "ringMajorityProb", "regionDiversity", "seniorCoverage", "reviewerSetCollision")
REAL_SAMPLED = ("groupHitProb", "groupMajorityProb", "reviewerSetCollision")
CORRELATES = {
    "avgMaxProb": -1,
    "supportSize": +1,
    "entropy": +1,
    "l2Norm": -1,
}
DIRECTIONS = {**CORRELATES, **ALL_DESIDERATA}  # every metric's direction, for orienting comparisons


def exactDesiderata(instance, x, optimalTrueQuality):
    return {
        "trueQuality": float((instance.trueSimilarity * x).sum() / optimalTrueQuality),
        "colluderMass": float(np.mean([x[p, colluders].sum() for p, colluders in instance.ringPapers()])),
        "conflictMass": float(x[instance.conflicts()].sum()),
    }


def sampledDesiderata(instance, samples):
    """samples: (numSamples x P x R) bool array of integral assignments."""
    ringProbabilities = [groupHitProbabilities(samples, paper, colluders, instance.ellp)
                         for paper, colluders in instance.ringPapers()]
    return {
        "ringHitProb": float(np.mean([hit for hit, _ in ringProbabilities])),
        "ringMajorityProb": float(np.mean([majority for _, majority in ringProbabilities])),
        "regionDiversity": regionDiversity(samples, instance.region, instance.ellp),
        "seniorCoverage": seniorCoverage(samples, instance.seniority),
        "reviewerSetCollision": reviewerSetCollision(samples),
    }
