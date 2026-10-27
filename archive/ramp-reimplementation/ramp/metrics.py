"""Section 4.1 metrics, plus the proposal's AvgMaxProb and L2 norm."""

import numpy as np


def fractionalMetrics(support, x, tol=1e-6):
    """Randomness metrics on the marginals x."""
    pos = x[x > tol]
    maxPerPaper = np.zeros(support.numPapers)
    np.maximum.at(maxPerPaper, support.edgePaper, x)
    return {
        "expectedQuality": float(support.edgeSim @ x),
        "support": int(len(pos)),
        "entropy": float(-(pos * np.log(pos)).sum()) + 0.0,  # avoid -0.0
        "avgMaxProb": float(maxPerPaper.mean()),
        "l2Norm": float(np.sqrt((x * x).sum())),
    }


def assignedLists(support, assign):
    """Per-paper list of assigned reviewers."""
    lists = [[] for _ in range(support.numPapers)]
    for e in np.flatnonzero(assign):
        lists[support.edgePaper[e]].append(int(support.edgeRev[e]))
    return lists


def integralMetrics(instance, support, assign):
    """Quality / diversity / collusion metrics on a sampled 0/1 assignment."""
    lists = assignedLists(support, assign)
    out = {"quality": float(support.edgeSim @ assign)}

    # Diversity: distinct regions per paper / min(l_p, #regions), averaged over papers.
    if instance.regions is not None:
        numRegions = int(instance.regions.max()) + 1
        scores = [len({instance.regions[r] for r in revs}) / max(1, min(len(revs), numRegions))
                  for revs in lists if revs]
        out["diversity"] = float(np.mean(scores)) if scores else 0.0

    # Coauthor pairs assigned to the same paper.
    neigh = instance.coauthorSets()
    out["coauthorPairs"] = int(sum(
        1 for revs in lists for i, a in enumerate(revs) for b in revs[i + 1:] if b in neigh[a]))

    # 2-cycles with both directions assigned.
    assigned = {(int(p), int(r)) for p, r in zip(support.edgePaper[assign > 0], support.edgeRev[assign > 0])}
    out["twoCycles"] = int(sum(1 for a, b in instance.twoCycles() if a in assigned and b in assigned))

    # Fraction of papers with at least one senior reviewer.
    if instance.senior is not None:
        out["seniority"] = float(np.mean([any(instance.senior[r] for r in revs) for revs in lists]))
    return out


def checkFeasible(instance, support, assign, tol=1e-6):
    """Raise if a sampled assignment violates demand or capacity."""
    paperLoad = np.bincount(support.edgePaper, weights=assign, minlength=support.numPapers)
    revLoad = np.bincount(support.edgeRev, weights=assign, minlength=support.numReviewers)
    if np.any(np.abs(paperLoad - instance.paperDemand) > tol):
        raise AssertionError("paper demand violated")
    if np.any(revLoad > instance.reviewerCap + tol):
        raise AssertionError("reviewer capacity violated")
