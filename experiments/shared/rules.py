"""
Check an integral assignment against every rule FIRM enforces: the feasibility constraints (demand,
capacity, conflicts) and the four admissibility rules (coauthor, 2-cycle, region, seniority). Used on both
FIRM's outputs (which should never violate) and BvN draws.
"""

import numpy as np

from assignmentMetrics import coauthorCoReviews, coauthorPairArray, isSenior, twoCycles

RULES = ("demand", "capacity", "conflict", "region", "seniority", "coauthor", "twoCycle")


def ruleViolations(instance, assignment):
    """Counts of each kind of violation in one P x R bool assignment (all 0 = valid)."""
    assignment = np.asarray(assignment, dtype=bool)
    conflicts = instance.conflicts()
    regionCounts = np.stack([assignment[:, instance.region == g].sum(axis=1)
                             for g in range(instance.numRegions)])
    return {
        "demand": int((assignment.sum(axis=1) != instance.ellp).sum()),
        "capacity": int((assignment.sum(axis=0) > instance.ellr).sum()),
        "conflict": int((assignment & conflicts).sum()),
        "region": int((regionCounts > 1).any(axis=0).sum()),        # papers with 2+ reviewers from one region
        # papers with no senior; coauthor pairs on one paper; pairs of authors reviewing each other
        "seniority": int((~assignment[:, isSenior(instance.seniority)].any(axis=1)).sum()),
        "coauthor": coauthorCoReviews(assignment, coauthorPairArray(instance.coauthorPairs)),
        "twoCycle": twoCycles(assignment, instance.authorship().astype(np.int32)),
    }
