"""
Manipulation trials on any instance: single reviewers and coordinated groups who raise their score on one
target paper to 1. Used by RQ1's sweep, RQ3(a)'s frontier, RQ3(c) and RQ3(d), on every kind of data.
Callers exclude conflicted pairs and, on adversarial instances, ring members (honest attackers only).
"""

import zlib

import numpy as np


def trialRng(seed, instance):
    """
    The random stream for one instance's trials, keyed on its name: an instance gets the same attacks
    whatever else is in the run (a partial rerun, another --data selection, another experiment).
    """
    return np.random.default_rng([seed, zlib.crc32(instance.name.encode())])


def _midRange(values, allowed):
    """Indices in `allowed` whose value is within the 25th-75th percentile of `values`."""
    low, high = np.quantile(values, [0.25, 0.75])
    return np.flatnonzero(allowed & (values >= low) & (values <= high))


def drawTrials(similarity, conflicts, numTrials, numGroupTrials, groupSize, rng):
    """
    Single trials: (paper, [reviewer]) with the paper mid-ranked (25th-75th percentile) in that reviewer's
    own row, so raising it to 1 is a meaningful bid rather than a no-op. Group trials: a target paper and
    groupSize reviewers whose scores on it are mid-ranked in the paper's column. Pairs marked in
    `conflicts` (the excluded pairs) are never chosen.
    """
    numPapers, numReviewers = similarity.shape
    allowed = ~conflicts
    single, group = [], []
    while len(single) < numTrials:
        reviewer = int(rng.integers(numReviewers))
        candidates = _midRange(similarity[:, reviewer], allowed[:, reviewer])
        if candidates.size:
            single.append((int(rng.choice(candidates)), [reviewer]))
    while len(group) < numGroupTrials:
        paper = int(rng.integers(numPapers))
        candidates = _midRange(similarity[paper], allowed[paper])
        if candidates.size >= groupSize:
            group.append((paper, sorted(int(r) for r in rng.choice(candidates, groupSize, replace=False))))
    return single, group
