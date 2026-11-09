"""
Ground-truth desiderata for RQ1, measured on a SyntheticInstance whose adversaries are known.

Exact (from the marginals x):
- trueQuality: sum(trueSimilarity * x) / the best achievable true quality.
- colluderMass: expected number of colluders on a ring paper (mean over ring papers).
- conflictMass: expected number of authors reviewing their own paper (PM/ has no COI constraint).

Monte Carlo (from BVN samples, because they depend on the joint distribution, not just x):
- ringHitProb: P(a ring paper gets >= 1 colluder).
- ringMajorityProb: P(a ring paper gets a majority of its ellp reviewers from its ring).
- regionDiversity: distinct regions among a paper's reviewers / min(ellp, numRegions).
- seniorCoverage: P(a paper gets >= 1 senior reviewer).
- reviewerSetCollision: P(two independent draws give a paper the same reviewer set); lower means
  the assignment is harder to predict.

manipulationGain is computed in sweep.py, since it re-solves on manipulated input.
"""

from collections import Counter

import numpy as np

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
# Real datasets (realSweep.py) have no planted rings, regions or seniority, so they get the desiderata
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
CORRELATES = {
    "avgMaxProb": -1,
    "supportSize": +1,
    "entropy": +1,
    "l2Norm": -1,
}


def exactDesiderata(instance, x, optimalTrueQuality):
    ringPapers = instance.ringPapers()
    papers = np.flatnonzero(instance.authorOf >= 0)
    return {
        "trueQuality": float((instance.trueSimilarity * x).sum() / optimalTrueQuality),
        "colluderMass": float(np.mean([x[p, colluders].sum() for p, colluders in ringPapers])),
        "conflictMass": float(x[papers, instance.authorOf[papers]].sum()),
    }


def sampledDesiderata(instance, samples):
    """samples: (numSamples x P x R) bool array of integral assignments."""
    numSamples = samples.shape[0]
    majority = instance.ellp // 2 + 1
    hits, majorities = [], []
    for paper, colluders in instance.ringPapers():
        onPaper = samples[:, paper, colluders].sum(axis=1)
        hits.append(np.mean(onPaper >= 1))
        majorities.append(np.mean(onPaper >= majority))

    regionsPresent = np.stack([samples[:, :, instance.region == g].any(axis=2)
                               for g in range(instance.numRegions)], axis=-1)
    regionDiversity = regionsPresent.sum(axis=-1) / min(instance.ellp, instance.numRegions)
    seniorCoverage = samples[:, :, instance.senior].any(axis=2)

    collisions = []
    for paper in range(instance.numPapers):
        counts = Counter(row.tobytes() for row in np.packbits(samples[:, paper, :], axis=1))
        collisions.append(sum(c * (c - 1) for c in counts.values()) / (numSamples * (numSamples - 1)))

    return {
        "ringHitProb": float(np.mean(hits)),
        "ringMajorityProb": float(np.mean(majorities)),
        "regionDiversity": float(regionDiversity.mean()),
        "seniorCoverage": float(seniorCoverage.mean()),
        "reviewerSetCollision": float(np.mean(collisions)),
    }
