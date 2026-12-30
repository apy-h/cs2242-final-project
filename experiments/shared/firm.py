"""
FIRM (Feasible Independent Randomized Matching), Steps 2-4: from the Step-1 marginals x (marginals.py), draw
an independent random candidate list per paper, then choose the assignment among the listed pairs only.

Step 2  drawLists: for each paper independently, a raw list of k = c * ellp reviewers by pivotal
        sampling (Deville-Tille), reviewer r included with probability exactly pi = c * x[p, r];
        accept the list only if it has >= 1 senior and >= ellp distinct regions, else redraw it.
Step 3  solveInGraph: an exact MILP over the listed pairs only, with every rule hard: demand, capacity,
        <= 1 reviewer per region per paper, >= 1 senior per paper, no two coauthors on a paper, and no
        2-cycle (two authors reviewing each other's papers).
Step 4  runFirm: if the MILP finds no valid assignment, discard the lists and redraw (Step 2). A MILP
        stopped by its time limit before finding any solution is redrawn too, but counted apart
        (timeouts), so the redraw rate delta measures infeasible graphs only.

Optional hooks, for experiments that study FIRM itself (RQ5); their defaults are FIRM as run everywhere else:
- sampler: Step 2's list sampler (default pivotalSample; independentSample = the independent coins the
  paper's proofs assume);
- minLength: also reject lists shorter than this (the paper's |L_p| >= theta*c*ellp test; pivotal sampling
  always draws exactly c*ellp, so FIRM leaves it out);
- onList(paper, reviewers, reason): called for every raw list drawn, reason = listRejection's;
- onGraph(info): called after every MILP, feasible or not, with solveInGraph's info.
"""

import itertools
import time

import gurobipy as gp
import numpy as np

from assignmentMetrics import isSenior
from methods import feasibleSimilarity

EPS = 1e-9


def pivotalSample(pi, rng):
    """
    Deville-Tille pivotal sampling: carry one fractional ticket i; for the next
    fractional ticket j with a = pi_i, b = pi_j:
      a + b < 1:  with probability a/(a+b) set (pi_i, pi_j) = (a+b, 0), otherwise (0, a+b);
      a + b >= 1: with probability (1-b)/(2-a-b) set (pi_i, pi_j) = (1, a+b-1), otherwise (a+b-1, 1).
    Returns the indices whose ticket ends at 1. Each index is included with probability exactly pi, and
    exactly sum(pi) indices are included when sum(pi) is an integer. Tickets are visited in random order.
    """
    pi = np.asarray(pi, dtype=float).copy()
    carry = None
    for j in rng.permutation(np.flatnonzero((pi > EPS) & (pi < 1 - EPS))):
        if carry is None:
            carry = j
            continue
        a, b = pi[carry], pi[j]
        if a + b < 1:
            pi[carry], pi[j] = (a + b, 0.0) if rng.random() < a / (a + b) else (0.0, a + b)
        else:
            pi[carry], pi[j] = (1.0, a + b - 1) if rng.random() < (1 - b) / (2 - a - b) else (a + b - 1, 1.0)
        fractional = [t for t in (carry, j) if EPS < pi[t] < 1 - EPS]
        carry = fractional[0] if fractional else None
    if carry is not None:  # sum(pi) is an integer up to float error, so the last carry is ~0 or ~1
        pi[carry] = float(pi[carry] > 0.5)
    return np.flatnonzero(pi > 0.5)


def independentSample(pi, rng):
    """Independent coins: index i is included with probability pi[i], independently of the others."""
    pi = np.asarray(pi, dtype=float)
    return np.flatnonzero(rng.random(len(pi)) < pi)


LIST_FAILURES = ("tooShort", "noSenior", "tooFewRegions")


def listRejection(instance, reviewers, minLength=None):
    """Why a raw list fails the test T_p (the first failing condition of LIST_FAILURES), or None if it passes."""
    if minLength is not None and len(reviewers) < minLength:
        return "tooShort"
    if not isSenior(instance.seniority[reviewers]).any():
        return "noSenior"
    if len(np.unique(instance.region[reviewers])) < instance.ellp:
        return "tooFewRegions"
    return None


def listAccepted(instance, reviewers):
    return listRejection(instance, reviewers) is None


def drawLists(instance, x, c, rng, maxAttempts=10_000, sampler=pivotalSample, minLength=None, onList=None):
    """Step 2. Returns (lists, attempts): lists[p] = accepted reviewer indices, attempts[p] = raw draws."""
    lists, attempts = [], np.zeros(instance.numPapers, dtype=int)
    for p in range(instance.numPapers):
        support = np.flatnonzero(x[p] > EPS)
        while True:
            attempts[p] += 1
            reviewers = support[sampler(c * x[p, support], rng)]
            reason = listRejection(instance, reviewers, minLength)
            if onList is not None:
                onList(p, reviewers, reason)
            if reason is None:
                lists.append(reviewers)
                break
            if attempts[p] >= maxAttempts:
                raise RuntimeError(f"paper {p}: no acceptable list in {maxAttempts} draws (gamma_p ~ 0)")
    return lists, attempts


def twoCyclePairs(instance, listed):
    """
    All 2-cycle patterns with both pairs in H: authors r1 of p1 and r2 of p2 (p1 != p2) such that
    (p2, r1) and (p1, r2) are both listed. Returned as a set of frozensets of the two pairs.
    """
    authoredBy = instance.authoredBy()
    patterns = set()
    for p2, r1 in listed:
        for p1 in authoredBy[r1]:
            if p1 == p2:
                continue
            for r2 in instance.authors[p2]:
                if (p1, r2) in listed:
                    patterns.add(frozenset({(p2, r1), (p1, r2)}))
    return patterns


def coauthorPairsOnPapers(instance, lists):
    coauthors = set(map(tuple, instance.coauthorPairs))
    return [(p, a, b) for p, reviewers in enumerate(lists)
            for a, b in itertools.combinations(sorted(int(r) for r in reviewers), 2) if (a, b) in coauthors]


def solveInGraph(instance, lists, timeLimit=120):
    """Step 3. Returns (assignment P x R bool or None if no valid assignment, info)."""
    s = feasibleSimilarity(instance)
    listed = {(p, int(r)) for p, reviewers in enumerate(lists) for r in reviewers}
    model = gp.Model()
    model.Params.OutputFlag = 0
    model.Params.TimeLimit = timeLimit
    a = {pair: model.addVar(vtype=gp.GRB.BINARY, obj=float(s[pair])) for pair in sorted(listed)}
    model.ModelSense = gp.GRB.MAXIMIZE
    byReviewer = {}
    for p, reviewers in enumerate(lists):
        vars_ = [a[p, int(r)] for r in reviewers]
        model.addConstr(gp.quicksum(vars_) == instance.ellp)
        for g in np.unique(instance.region[reviewers]):
            inRegion = [a[p, int(r)] for r in reviewers if instance.region[r] == g]
            if len(inRegion) > 1:
                model.addConstr(gp.quicksum(inRegion) <= 1)
        model.addConstr(gp.quicksum(a[p, int(r)] for r in reviewers if isSenior(instance.seniority[r])) >= 1)
        for r in reviewers:
            byReviewer.setdefault(int(r), []).append(a[p, int(r)])
    for r, vars_ in byReviewer.items():
        if len(vars_) > instance.ellr:
            model.addConstr(gp.quicksum(vars_) <= instance.ellr)
    coauthor = coauthorPairsOnPapers(instance, lists)
    for p, r1, r2 in coauthor:
        model.addConstr(a[p, r1] + a[p, r2] <= 1)
    cycles = twoCyclePairs(instance, listed)
    for pattern in cycles:
        first, second = tuple(pattern)
        model.addConstr(a[first] + a[second] <= 1)
    start = time.time()
    model.optimize()
    info = {"milpSeconds": time.time() - start, "status": model.Status, "variables": len(a),
            "constraints": model.NumConstrs,
            "coauthorConstraints": len(coauthor), "twoCycleConstraints": len(cycles),
            "timedOut": model.Status == gp.GRB.TIME_LIMIT and model.SolCount == 0}
    if model.Status == gp.GRB.INFEASIBLE or model.SolCount == 0:
        return None, info
    assignment = np.zeros(s.shape, dtype=bool)
    for pair, var in a.items():
        if var.X > 0.5:
            assignment[pair] = True
    info["mipGap"] = model.MIPGap
    return assignment, info


def runFirm(instance, x, c, rng, maxGraphs=50, timeLimit=120, sampler=pivotalSample, minLength=None,
            onList=None, onGraph=None):
    """Steps 2-4: redraw the whole candidate graph until the MILP finds a valid assignment."""
    listAttempts, graphs, timeouts, milpSeconds = [], 0, 0, 0.0
    start = time.time()
    while graphs < maxGraphs:
        graphs += 1
        lists, attempts = drawLists(instance, x, c, rng, sampler=sampler, minLength=minLength, onList=onList)
        listAttempts.append(attempts)
        assignment, info = solveInGraph(instance, lists, timeLimit)
        if onGraph is not None:
            onGraph(info)
        milpSeconds += info["milpSeconds"]
        timeouts += info["timedOut"]
        if assignment is not None:
            info.update(graphs=graphs, timeouts=timeouts, listAttempts=np.concatenate(listAttempts),
                        milpSeconds=milpSeconds, seconds=time.time() - start, lists=lists)
            return assignment, info
    raise RuntimeError(f"no valid assignment in {maxGraphs} candidate graphs ({timeouts} MILP timeouts)")
