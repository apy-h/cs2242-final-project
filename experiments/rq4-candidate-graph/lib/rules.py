"""
Check an integral assignment against every rule of the Nov 2 2026 document: the feasibility constraints
(demand, capacity, conflicts) and the four admissibility rules (Section 1.2): coauthor, 2-cycle, region,
seniority. Used on both the candidate-graph outputs (which should never violate) and BvN draws.
"""

import numpy as np

import experimentPaths  # noqa: F401
from assignmentMetrics import coauthorCoReviews, coauthorPairArray, isSenior, twoCycles

RULES = ("demand", "capacity", "conflict", "region", "seniority", "coauthor", "twoCycle")


def ruleViolations(instance, assignment):
    """Counts of each kind of violation in one P x R bool assignment (all 0 = valid)."""
    assignment = np.asarray(assignment, dtype=bool)
    conflicts = instance.conflicts()
    regionCounts = np.stack([assignment[:, instance.region == g].sum(axis=1) for g in range(instance.numRegions)])
    return {
        "demand": int((assignment.sum(axis=1) != instance.ellp).sum()),
        "capacity": int((assignment.sum(axis=0) > instance.ellr).sum()),
        "conflict": int((assignment & conflicts).sum()),
        "region": int((regionCounts > 1).any(axis=0).sum()),        # papers with 2+ reviewers from one region
        "seniority": int((~assignment[:, isSenior(instance.seniority)].any(axis=1)).sum()),  # papers with no senior
        "coauthor": coauthorCoReviews(assignment, coauthorPairArray(instance.coauthorPairs)),  # coauthor pairs on a paper
        "twoCycle": twoCycles(assignment, conflicts.astype(np.int32)),            # authors reviewing each other
    }
