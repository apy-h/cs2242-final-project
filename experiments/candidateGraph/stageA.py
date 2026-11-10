"""
Step 1 of the random candidate graph algorithm ("Hard Constraints and Worst-Case Joint-Probability
Guarantees for Randomized Paper Assignment via a Random Candidate Graph", Nov 2 2026, Section 3.2):
the Stage-A marginal matrix x, from PLRA's, PM's or RAMP's objective, with the document's extra rows

    sum_r x[p,r] = ellp                       (demand)
    sum_p x[p,r] <= rho * u_r                 (derated capacity)
    sum_{r in region g} x[p,r] <= 1           (expected reviewers from region g on p)
    sum_{r senior} x[p,r] >= 1                (expected seniors on p)
    0 <= x[p,r] <= q = Q0 / c,  x = 0 off the allowed pairs E0 (conflicts, optional top-K cut)

- PLRA: maximize sum s x (PM/python/algorithms.py PLRA's objective).
- PM:   maximize sum s (x - beta x^2) (PM/python/algorithms.py PMQ's objective).
  PM/'s functions build and solve their model internally, so they cannot take extra rows; these two
  objectives are restated here with the rows added.
- RAMP: RAMP/ramp/algorithm.py ramp(), unmodified, run with maxprob = q. The rows are added by wrapping
  the helper it calls just before solving (common.model._optimize_and_extract), so RAMP's own objective
  (piecewise-linear perturbation, region reward, coauthor and 2-cycle penalties) is untouched.

Similarity is experiments/rq2 feasibleSimilarity (observed similarity floored at 1e-4 on allowed pairs,
0 on conflicts), as in RQ2.
"""

import time

import gurobipy as gp
import numpy as np

import cgPaths  # noqa: F401
from methods import feasibleSimilarity, runRamp  # experiments/rq2

SENIOR = 2  # seniority >= 2 counts as senior (RQ2's metadata scale 0..3)
OBJECTIVES = ("PLRA", "PM", "RAMP")


def allowedPairs(instance, topK=None):
    """E0: non-conflicted pairs, optionally sparsified to each paper's top-K reviewers and each
    reviewer's top-K papers (Section 2)."""
    allowed = ~instance.conflicts()
    if topK:
        s = np.where(allowed, instance.similarity, -np.inf)
        keep = np.zeros_like(allowed)
        keep[np.arange(s.shape[0])[:, None], np.argsort(-s, axis=1)[:, :topK]] = True
        keep[np.argsort(-s, axis=0)[:topK], np.arange(s.shape[1])[None, :]] = True
        allowed &= keep
    return allowed


def autoC(instance, c, q0):
    """
    The requested oversampling factor c, lowered if some paper has too few eligible reviewers for the
    pair cap q = Q0 / c: demand ellp at cap q needs ellp / q = c * ellp / Q0 of them. The final cap Q0
    is unchanged (q = Q0 / c for any c); a smaller c only shortens the candidate lists (k = c * ellp).
    Only PrefLib 2 (24 reviewers, minus synthetic author conflicts) needs this at the document's c = 4.
    """
    eligible = int((~instance.conflicts()).sum(axis=1).min())
    return max(1, min(c, int(q0 * eligible / instance.ellp)))


def autoRho(instance, rho):
    """The requested rho, raised if the derated capacity could not cover total demand (x 1.1 slack)."""
    needed = instance.numPapers * instance.ellp / (instance.numReviewers * instance.ellr)
    return float(min(1.0, max(rho, 1.1 * needed)))


def _gurobiStageA(instance, objective, q, rho, beta, allowed):
    s = feasibleSimilarity(instance)
    model = gp.Model()
    model.Params.OutputFlag = 0
    x = model.addMVar(s.shape, lb=0.0, ub=np.where(allowed, q, 0.0))
    model.addConstr(x.sum(axis=1) == instance.ellp)
    model.addConstr(x.sum(axis=0) <= rho * instance.ellr)
    for g in range(instance.numRegions):
        model.addConstr(x[:, instance.region == g].sum(axis=1) <= 1)
    model.addConstr(x[:, instance.seniority >= SENIOR].sum(axis=1) >= 1)
    linear = (s * x).sum()
    model.setObjective(linear if objective == "PLRA" else linear - beta * (s * x * x).sum(), gp.GRB.MAXIMIZE)
    model.optimize()
    if model.Status != gp.GRB.OPTIMAL:
        raise RuntimeError(f"Stage-A {objective} LP status {model.Status} (infeasible rows or cap?)")
    return np.asarray(x.X)


def _rampStageA(instance, q, rho):
    """RAMP's own solve with the document's rows added right before Gurobi optimizes."""
    import ramp.algorithm as rampModule  # RAMP/ramp, verbatim upstream

    original = rampModule._optimize_and_extract

    def withRows(gpModule, solver, assignment, rampInstance, algorithmName, reviewerPool):
        papersOf = [[] for _ in range(rampInstance.nr)]
        for p in range(rampInstance.np):
            byRegion = {}
            seniors = []
            for r, value in assignment[p].items():
                byRegion.setdefault(rampInstance.region[r], []).append(value)
                if rampInstance.seniority[r] >= SENIOR:
                    seniors.append(value)
                papersOf[r].append(value)
            for values in byRegion.values():
                solver.addConstr(gp.quicksum(values) <= 1)
            solver.addConstr(gp.quicksum(seniors) >= 1)
        for r in range(rampInstance.nr):
            solver.addConstr(gp.quicksum(papersOf[r]) <= rho * rampInstance.ellr[r])
        return original(gpModule, solver, assignment, rampInstance, algorithmName, reviewerPool)

    rampModule._optimize_and_extract = withRows
    try:
        return runRamp(instance, q).x
    finally:
        rampModule._optimize_and_extract = original


def solveStageA(instance, objective, q, rho, beta=0.5, topK=None):
    """Return (x, seconds). x is the P x R Stage-A marginal matrix with every entry <= q."""
    if objective not in OBJECTIVES:
        raise ValueError(f"unknown objective {objective!r}; expected one of {OBJECTIVES}")
    start = time.time()
    if objective == "RAMP":
        if topK:
            raise ValueError("top-K sparsification is not wired into RAMP's loader")
        x = _rampStageA(instance, q, rho)
    else:
        x = _gurobiStageA(instance, objective, q, rho, beta, allowedPairs(instance, topK))
    return np.clip(x, 0.0, q), time.time() - start
