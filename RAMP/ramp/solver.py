"""Section 3.1-3.2: the unified (linearized) program, solved with Gurobi."""

import time
from dataclasses import dataclass, field

import gurobipy as gp
import numpy as np
import scipy.sparse as sp
from gurobipy import GRB

from .pwl import QuadraticPerturbation, pwlSegments


@dataclass
class RampConfig:
    """
    q:            max marginal probability Q.
    perturbation: concave f, or None for linear f(x) = x (Default / PLRA).
    pwlStep:      Delta for the piecewise-linear surrogate.
    usePwl:       False solves the exact QP (needs QuadraticPerturbation); used for the ablation.
    lambdaDiv / lambdaCo / lambdaCyc: soft-constraint weights (0 disables the component).
    coauthorOnBidsOnly: apply O^co only on positive-bid pairs (the paper's sparsification).
    attributeAware: use attribute-aware BVN sampling (Sec. 3.3) instead of vanilla.
    kPaper / kRev: sparsification sizes (Sec. 3.4).
    """
    q: float = 0.9
    perturbation: object = field(default_factory=QuadraticPerturbation)
    pwlStep: float = 0.1
    usePwl: bool = True
    lambdaDiv: float = 0.0
    lambdaCo: float = 0.0
    lambdaCyc: float = 0.0
    coauthorOnBidsOnly: bool = True
    attributeAware: bool = True
    kPaper: int = 1000
    kRev: int = 1000
    gurobiParams: dict = field(default_factory=dict)
    verbose: bool = False


@dataclass
class FractionalSolution:
    x: np.ndarray          # marginal per support edge
    objective: float
    solveTime: float       # Gurobi optimize() only
    buildTime: float
    numVars: int
    numConstrs: int


def _groupMatrix(rowOfEdge, numRows, numEdges):
    """Sparse (numRows x numEdges) 0/1 matrix with a 1 at (rowOfEdge[e], e)."""
    return sp.csr_matrix((np.ones(numEdges), (rowOfEdge, np.arange(numEdges))), shape=(numRows, numEdges))


def _rowsToMatrix(rows, numEdges):
    """Sparse 0/1 matrix from a list of edge-index lists."""
    rowIdx = np.repeat(np.arange(len(rows)), [len(r) for r in rows])
    colIdx = np.fromiter((e for r in rows for e in r), dtype=np.int64, count=len(rowIdx))
    return sp.csr_matrix((np.ones(len(rowIdx)), (rowIdx, colIdx)), shape=(len(rows), numEdges))


def coauthorRows(instance, support, bidsOnly):
    """
    One row per (p, r) penalised by O^co: the support edges {(p, r') : r' in N(r)}.
    Rows with <= 1 edge are dropped: their sum is <= Q <= 1, so s^co = 1 is a constant.
    """
    neigh = instance.coauthorSets()
    edgeOf = [dict() for _ in range(support.numPapers)]
    for e, (p, r) in enumerate(zip(support.edgePaper, support.edgeRev)):
        edgeOf[p][r] = e

    if bidsOnly and len(instance.positiveBids):
        candidates = {(int(p), int(r)) for p, r in instance.positiveBids}
    else:
        candidates = {(int(p), int(r)) for p, r in zip(support.edgePaper, support.edgeRev)}

    rows = []
    for p, r in candidates:
        edges = [edgeOf[p][rr] for rr in neigh[r] if rr in edgeOf[p]]
        if len(edges) > 1:
            rows.append(edges)
    return rows


def cycleEdgePairs(instance, support):
    """2-cycles as (edgeA, edgeB); only cycles with both edges in the support can be violated."""
    index = support.edgeIndex()
    return [(index[a], index[b]) for a, b in instance.twoCycles() if a in index and b in index]


def solveFractional(instance, support, cfg):
    """Build and solve Eq. (1)-(4) on the sparsified support. Returns the marginals x."""
    t0 = time.perf_counter()
    numEdges, numPapers, numRevs = support.numEdges, support.numPapers, support.numReviewers
    sim = support.edgeSim

    # Demand must be reachable inside the support.
    paperCapacity = np.bincount(support.edgePaper, minlength=numPapers) * cfg.q
    if np.any(paperCapacity < instance.paperDemand - 1e-9):
        bad = np.flatnonzero(paperCapacity < instance.paperDemand - 1e-9)
        raise ValueError(f"{len(bad)} papers cannot meet demand within the support (e.g. paper {bad[0]}); "
                         "increase kPaper/kRev or q.")

    model = gp.Model("ramp")
    model.Params.OutputFlag = int(cfg.verbose)
    for key, val in cfg.gurobiParams.items():
        model.setParam(key, val)

    x = model.addMVar(numEdges, lb=0.0, ub=cfg.q, name="x")
    obj = 0.0

    # Hard constraints (2) and (3).
    paperMat = _groupMatrix(support.edgePaper, numPapers, numEdges)
    revMat = _groupMatrix(support.edgeRev, numRevs, numEdges)
    model.addConstr(paperMat @ x == instance.paperDemand, name="demand")
    model.addConstr(revMat @ x <= instance.reviewerCap, name="capacity")

    # Similarity term: sum S f(x).
    f = cfg.perturbation
    if f is None:
        obj = obj + sim @ x
    elif cfg.usePwl:
        # Epigraph t <= a_j x + b_j; skip S = 0 edges (term is 0 anyway).
        pos = np.flatnonzero(sim > 0)
        tVar = model.addMVar(len(pos), lb=-GRB.INFINITY, name="t")
        xPos = x[pos]
        for a, b in zip(*pwlSegments(f, cfg.q, cfg.pwlStep)):
            model.addConstr(tVar <= a * xPos + b)
        obj = obj + sim[pos] @ tVar
    else:
        if not isinstance(f, QuadraticPerturbation):
            raise ValueError("usePwl=False requires a QuadraticPerturbation")
        obj = obj + sim @ x - x @ sp.diags(f.c * sim) @ x

    # O^div (5)-(7): s_pg <= sum of x over region g, s_pg in [0, 1].
    if cfg.lambdaDiv > 0:
        if instance.regions is None:
            raise ValueError("lambdaDiv > 0 requires instance.regions")
        numRegions = int(instance.regions.max()) + 1
        groupKey = support.edgePaper * numRegions + instance.regions[support.edgeRev]
        uniqKeys, groupOfEdge = np.unique(groupKey, return_inverse=True)
        divMat = _groupMatrix(groupOfEdge, len(uniqKeys), numEdges)
        sDiv = model.addMVar(len(uniqKeys), lb=0.0, ub=1.0, name="sDiv")
        model.addConstr(sDiv <= divMat @ x)
        obj = obj + cfg.lambdaDiv * sDiv.sum()

    # O^co (8)-(10): s_pr >= 1, s_pr >= sum of x over N(r).
    if cfg.lambdaCo > 0:
        rows = coauthorRows(instance, support, cfg.coauthorOnBidsOnly)
        if rows:
            coMat = _rowsToMatrix(rows, numEdges)
            sCo = model.addMVar(len(rows), lb=1.0, name="sCo")
            model.addConstr(sCo >= coMat @ x)
            obj = obj - cfg.lambdaCo * sCo.sum()

    # O^cyc (11): -lambda (x_a + x_b)^2 via aux z = x_a + x_b.
    if cfg.lambdaCyc > 0:
        pairs = cycleEdgePairs(instance, support)
        if pairs:
            cycMat = _rowsToMatrix(pairs, numEdges)
            z = model.addMVar(len(pairs), lb=0.0, ub=2 * cfg.q, name="z")
            model.addConstr(z == cycMat @ x)
            if cfg.usePwl:
                # Epigraph of the concave h(z) = -z^2 on [0, 2Q].
                w = model.addMVar(len(pairs), lb=-GRB.INFINITY, ub=0.0, name="w")
                for a, b in zip(*pwlSegments(lambda v: -np.square(v), 2 * cfg.q, cfg.pwlStep)):
                    model.addConstr(w <= a * z + b)
                obj = obj + cfg.lambdaCyc * w.sum()
            else:
                obj = obj - cfg.lambdaCyc * (z @ z)

    model.setObjective(obj, GRB.MAXIMIZE)
    model.update()
    buildTime = time.perf_counter() - t0

    t1 = time.perf_counter()
    model.optimize()
    solveTime = time.perf_counter() - t1
    if model.Status != GRB.OPTIMAL:
        raise RuntimeError(f"Gurobi status {model.Status} (2 = optimal, 3 = infeasible)")

    # Clean solver noise.
    xVal = np.clip(x.X, 0.0, cfg.q)
    xVal[xVal < 1e-7] = 0.0
    return FractionalSolution(xVal, model.ObjVal, solveTime, buildTime, model.NumVars, model.NumConstrs)
