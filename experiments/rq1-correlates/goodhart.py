"""
Goodhart stress test for RQ1: assignments that optimize one structural correlate directly, under the
same constraints PM/python/algorithms.py uses (paper sums == ellp, reviewer loads <= ellr,
0 <= x <= maxprob), plus a floor on reported quality matched to a PM run. Conflicted pairs are forbidden
(x = 0), as in RQ3(a)'s explicit programs.

If the correlates capture what matters, these should do at least as well as PM on the desiderata,
since they beat PM on the correlate at the same quality. The programs are introduced here; no prior
work defines them. Support size is not included: maximizing it is combinatorial.
"""

import gurobipy as gp
import numpy as np

GOODHART_ALGORITHMS = ("minL2", "minAvgMaxProb", "maxEntropy")
ENTROPY_BREAKPOINTS = 41


def _baseModel(similarity, ellp, ellr, maxprob, qualityFloor, conflicts):
    model = gp.Model()
    model.Params.OutputFlag = 0
    ub = np.full(similarity.shape, float(maxprob))
    if conflicts is not None:
        ub[conflicts] = 0.0
    x = model.addMVar(similarity.shape, lb=0.0, ub=ub)
    model.addConstr(x.sum(axis=1) == ellp)
    model.addConstr(x.sum(axis=0) <= ellr)
    model.addConstr((similarity * x).sum() >= qualityFloor)
    return model, x


def runGoodhart(algorithm, similarity, ellp, ellr, maxprob, qualityFloor, conflicts=None):
    """
    minL2:          minimize ||x||_2^2 (PM metrics.l2normloss squared).
    minAvgMaxProb:  minimize mean_p max_r x[p, r] (PM metrics.avgmaxprob).
    maxEntropy:     maximize -sum x log x (PM metrics.entropy), piecewise-linear on [0, maxprob].
    """
    similarity = np.asarray(similarity, dtype=float)
    model, x = _baseModel(similarity, ellp, ellr, maxprob, qualityFloor, conflicts)
    if algorithm == "minL2":
        model.setObjective((x * x).sum(), gp.GRB.MINIMIZE)
    elif algorithm == "minAvgMaxProb":
        paperMax = model.addMVar(similarity.shape[0], lb=0.0)
        model.addConstr(x <= paperMax[:, None])
        model.setObjective(paperMax.sum() / similarity.shape[0], gp.GRB.MINIMIZE)
    elif algorithm == "maxEntropy":
        points = np.linspace(0.0, maxprob, ENTROPY_BREAKPOINTS)
        values = -points * np.log(np.where(points > 0, points, 1.0))
        model.ModelSense = gp.GRB.MAXIMIZE
        for var in x.tolist():
            for v in var:
                model.setPWLObj(v, points.tolist(), values.tolist())
    else:
        raise ValueError(f"unknown Goodhart algorithm {algorithm!r}; "
                         f"expected one of {GOODHART_ALGORITHMS}")
    model.optimize()
    if model.Status != gp.GRB.OPTIMAL:
        raise RuntimeError(f"{algorithm} failed with Gurobi status {model.Status}")
    return np.asarray(x.X)
