"""
PM-Q with a per-pair perturbation strength: maximize sum_{p,r} s[p,r] (x[p,r] - beta[p,r] x[p,r]^2)
subject to PM's constraints (paper sums == ellp, reviewer loads <= ellr, 0 <= x <= maxprob).

With a scalar beta this is exactly PM/python/algorithms.py PMQ (tests check the two agree). PMQ only
takes a scalar, so the per-pair version (each pair gets its own concave perturbation function) needs
this restatement. It uses gurobipy's matrix API, so it is also faster than PM's per-entry loops.
"""

import gurobipy as gp
import numpy as np


def solvePmq(similarity, ellp, ellr, beta, maxprob=1.0):
    similarity = np.asarray(similarity, dtype=float)
    beta = np.broadcast_to(np.asarray(beta, dtype=float), similarity.shape)
    model = gp.Model()
    model.Params.OutputFlag = 0
    x = model.addMVar(similarity.shape, lb=0.0, ub=maxprob)
    model.addConstr(x.sum(axis=1) == ellp)
    model.addConstr(x.sum(axis=0) <= ellr)
    model.setObjective((similarity * x).sum() - ((similarity * beta) * x * x).sum(), gp.GRB.MAXIMIZE)
    model.optimize()
    if model.Status != gp.GRB.OPTIMAL:
        raise RuntimeError(f"PM-Q solve failed with Gurobi status {model.Status}")
    return np.clip(np.asarray(x.X), 0.0, maxprob)
