"""
Check an integral assignment against every rule of the Nov 2 2026 document: the feasibility constraints
(demand, capacity, conflicts) and the four admissibility rules (Section 1.2): coauthor, 2-cycle, region,
seniority. Used on both the candidate-graph outputs (which should never violate) and BvN draws.
"""

import numpy as np

from stageA import SENIOR


def ruleViolations(instance, assignment):
    """Counts of each kind of violation in one P x R bool assignment (all 0 = valid)."""
    assignment = np.asarray(assignment, dtype=bool)
    regionCounts = np.stack([assignment[:, instance.region == g].sum(axis=1) for g in range(instance.numRegions)])
    pairs = np.array(instance.coauthorPairs, dtype=int).reshape(-1, 2)
    authorship = instance.conflicts().astype(np.int32)  # authorship[p, r]: r wrote p
    reviewsAuthorOf = assignment.T.astype(np.int32) @ authorship  # [a, b]: a reviews a paper b wrote
    mutual = (reviewsAuthorOf > 0) & (reviewsAuthorOf.T > 0)
    return {
        "demand": int((assignment.sum(axis=1) != instance.ellp).sum()),
        "capacity": int((assignment.sum(axis=0) > instance.ellr).sum()),
        "conflict": int((assignment & instance.conflicts()).sum()),
        "region": int((regionCounts > 1).any(axis=0).sum()),           # papers with 2+ reviewers from one region
        "seniority": int((~assignment[:, instance.seniority >= SENIOR].any(axis=1)).sum()),  # papers with no senior
        "coauthor": int((assignment[:, pairs[:, 0]] & assignment[:, pairs[:, 1]]).sum()),     # coauthor pairs on a paper
        "twoCycle": int(np.triu(mutual, k=1).sum()),                    # pairs of authors reviewing each other
    }


RULES = ("demand", "capacity", "conflict", "region", "seniority", "coauthor", "twoCycle")
