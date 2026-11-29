"""
RQ3(a): optimize PM's structural correlates explicitly, instead of through PM's perturbation f.

    maximize  sum_{p,r} s[p,r] x[p,r]  +  lam * G(x)
    s.t.      sum_r x[p,r] = ellp,  sum_p x[p,r] <= ellr,  0 <= x <= maxprob,  x = 0 on conflicts

G is the correlate, oriented so that larger is better, with the definitions of PM/python/metrics.py:
- avgMaxProb: G = -sum_p max_r x[p,r]           (paper-averaged max probability, times P)
- l2:         G = -sum x^2                       (squared L2 norm)
- entropy:    G =  sum -x log x
- support:    G =  sum min(x, eps) / eps         (support size, counting a pair fully once x >= eps
                                                  and fractionally below; eps = 0.1 = one PWL step)

Three ways to solve it (`method`):
- "exact":   avgMaxProb is an LP (epigraph t_p >= x[p,r]); l2 is a concave QP; support is a MIP
             (z[p,r] <= x[p,r] / eps, z binary: the true count of pairs with x >= eps); entropy has no
             exact LP/QP form, so "exact" is a fine piecewise-linear grid (step FINE_STEP).
- "pwl":     RAMP's linearization: each variable's whole objective term put in Gurobi setPWLObj on
             RAMP's grid (RAMP/common/model.py _pwl_grid, step 0.1), as in RAMP/ramp/algorithm.py.
- "flow":    PM's network-flow approximation (cpp/correlateFlow.cpp, adapted from PM/cpp): x in
             multiples of 1/w (w = 10), max-cost flow.
avgMaxProb is not separable across a paper's reviewers, so it has only the exact LP.
"""

import subprocess
import time
from pathlib import Path

import gurobipy as gp
import numpy as np

from common.model import _pwl_grid  # RAMP/common/model.py (RAMP/ is on sys.path via repoPaths)

CORRELATES = ("avgMaxProb", "l2", "entropy", "support")
METHODS = {"avgMaxProb": ("exact",), "l2": ("exact", "pwl", "flow"), "entropy": ("exact", "pwl", "flow"),
           "support": ("exact", "pwl", "flow")}
SUPPORT_EPS = 0.1
FINE_STEP = 0.01
FLOW_PRECISION = 10  # PM's w (PM/cpp/speed.cpp Precision)
FLOW_BINARY = Path(__file__).resolve().parents[1] / "build" / "correlateFlow"  # make -C <experiment>


def _negEntropy(v):
    v = np.asarray(v, dtype=float)
    return -v * np.log(np.where(v > 0, v, 1.0))


def correlateValue(correlate, x):
    """G(x), oriented so that larger is better (support uses the eps surrogate)."""
    if correlate == "avgMaxProb":
        return -float(x.max(axis=1).sum())
    if correlate == "l2":
        return -float((x * x).sum())
    if correlate == "entropy":
        return float(_negEntropy(x).sum())
    if correlate == "support":
        return float(np.minimum(x, SUPPORT_EPS).sum() / SUPPORT_EPS)
    raise ValueError(f"unknown correlate {correlate!r}; expected one of {CORRELATES}")


def objectiveValue(correlate, similarity, x, lam):
    return float((similarity * x).sum()) + lam * correlateValue(correlate, x)


def _termFunction(correlate):
    """Per-variable g with G = sum g(x) (separable correlates only)."""
    return {"l2": lambda v: -np.square(v), "entropy": _negEntropy,
            "support": lambda v: np.minimum(v, SUPPORT_EPS) / SUPPORT_EPS}[correlate]


def _upperBounds(shape, maxprob, conflicts):
    ub = np.full(shape, float(maxprob))
    if conflicts is not None:
        ub[conflicts] = 0.0
    return ub


def _gurobi(correlate, method, similarity, ellp, ellr, maxprob, lam, conflicts, timeLimit):
    model = gp.Model()
    model.Params.OutputFlag = 0
    if timeLimit:
        model.Params.TimeLimit = timeLimit
    numPapers, numReviewers = similarity.shape
    ub = _upperBounds(similarity.shape, maxprob, conflicts)
    x = model.addMVar((numPapers, numReviewers), lb=0.0, ub=ub)
    model.addConstr(x.sum(axis=1) == ellp)
    model.addConstr(x.sum(axis=0) <= ellr)
    model.ModelSense = gp.GRB.MAXIMIZE
    linear = (similarity * x).sum()

    if correlate == "avgMaxProb":
        paperMax = model.addMVar(numPapers, lb=0.0)
        model.addConstr(x <= paperMax[:, None])
        model.setObjective(linear - lam * paperMax.sum())
    elif method == "exact" and correlate == "l2":
        model.setObjective(linear - lam * (x * x).sum())
    elif method == "exact" and correlate == "support":
        z = model.addMVar((numPapers, numReviewers), vtype=gp.GRB.BINARY, ub=(ub > 0).astype(float))
        model.addConstr(SUPPORT_EPS * z <= x)
        model.setObjective(linear + lam * z.sum())
    else:  # piecewise-linear: RAMP's grid for "pwl", a fine grid as entropy's "exact" reference
        g = _termFunction(correlate)
        grids = {}
        for p in range(numPapers):
            for r in range(numReviewers):
                if ub[p, r] <= 0:
                    continue
                if ub[p, r] not in grids:
                    grids[ub[p, r]] = (np.array(_pwl_grid(ub[p, r])) if method == "pwl"
                                       else np.unique(np.append(np.arange(0.0, ub[p, r], FINE_STEP), ub[p, r])))
                points = grids[ub[p, r]]
                values = similarity[p, r] * points + lam * g(points)
                model.setPWLObj(x[p, r].item(), points.tolist(), values.tolist())
    model.optimize()
    if model.SolCount == 0:
        raise RuntimeError(f"{correlate}/{method}: Gurobi status {model.Status}, no solution")
    return np.asarray(x.X), {"status": model.Status, "mipGap": model.MIPGap if model.IsMIP else 0.0}


def _flow(correlate, similarity, ellp, ellr, maxprob, lam, conflicts):
    if not FLOW_BINARY.is_file():
        raise RuntimeError(f"{FLOW_BINARY} missing; run `make -C experiments/rq3a-explicit-correlates`")
    w = FLOW_PRECISION
    numPapers, numReviewers = similarity.shape
    g = _termFunction(correlate)
    increments = lam * np.diff(g(np.arange(w + 1) / w))
    caps = np.floor(_upperBounds(similarity.shape, maxprob, conflicts) * w + 1e-9).astype(int)
    lines = [f"{numPapers} {numReviewers} {w}", " ".join([str(ellp)] * numPapers),
             " ".join([str(ellr)] * numReviewers), " ".join(repr(float(v)) for v in increments)]
    lines += [" ".join(f"{v:.10g}" for v in row) for row in similarity]
    lines += [" ".join(map(str, row)) for row in caps]
    result = subprocess.run([str(FLOW_BINARY)], input="\n".join(lines) + "\n", text=True,
                            capture_output=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"correlateFlow failed: {result.stderr.strip() or result.returncode}")
    out = result.stdout.split("\n")
    x = np.zeros(similarity.shape)
    for line in out[1:]:
        if line.strip():
            p, r, units = map(int, line.split())
            x[p, r] = units / w
    return x, {"status": out[0]}


def solveExplicit(correlate, similarity, ellp, ellr, maxprob=1.0, lam=1.0, method="exact", conflicts=None,
                  timeLimit=None):
    """Return (x, info) with info: seconds, objective (exact G), and solver details."""
    if method not in METHODS.get(correlate, ()):
        raise ValueError(f"{correlate} supports methods {METHODS.get(correlate)}, not {method!r}")
    similarity = np.asarray(similarity, dtype=float)
    start = time.time()
    if method == "flow":
        x, info = _flow(correlate, similarity, ellp, ellr, maxprob, lam, conflicts)
    else:
        x, info = _gurobi(correlate, method, similarity, ellp, ellr, maxprob, lam, conflicts, timeLimit)
    info["seconds"] = time.time() - start
    info["objective"] = objectiveValue(correlate, similarity, x, lam)
    return x, info
