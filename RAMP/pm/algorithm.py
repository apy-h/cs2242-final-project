"""PM-Quadratic as implemented for the RAMP paper.

Verbatim from upstream/python/algorithms.py::PMQ (lines 153-204).
"""

from collections import defaultdict

from common.model import (
    REVIEWER_POOLS,
    _add_assignment_and_load_constraints,
    _assignment_upper_bound,
    _log_paper_progress,
    _optimize_and_extract,
    _paper_loads,
    _reviewer_is_eligible,
    logger,
)


def PMQ(
    instance, beta=0.5, maxprob=1.0, dynamic_maxprob=None, reviewer_pool="all"
):
    # PM-Quadratic Gurobi implementation
    #   The perturbation function used is f(x) = x - beta * x ^ 2
    # Inputs arguments:
    #   instance: the input instance
    #   beta:     the parameter used in the perturbation function
    #   maxprob:  maximum allowed assignment probability
    # Output: an assignment matrix
    # Initialize Gurobi solver
    import gurobipy as gp

    solver = gp.Model()
    solver.setParam("OutputFlag", 0)
    # Initialize assignment matrix and objective function
    objective = 0.0
    assignment = [defaultdict(float) for _ in range(instance.np)]
    if reviewer_pool not in REVIEWER_POOLS:
        raise ValueError(f"Unknown reviewer pool: {reviewer_pool}")
    ellp = _paper_loads(instance, reviewer_pool)
    logger.info("Building PMQ assignment variables and objective")
    for p in range(instance.np):
        for r in instance.remained_r_for_p[p]:
            if instance.constraint_for(p, r) == 1:
                ellp[p] += 1
                assignment[p][r] = 1
                continue
            if instance.constraint_for(p, r) == -1:
                continue
            if not _reviewer_is_eligible(instance, r, reviewer_pool):
                continue
            x = solver.addVar(
                lb=0,
                ub=_assignment_upper_bound(instance, p, r, maxprob, dynamic_maxprob),
            )
            assignment[p][r] = x
            objective += (-x + beta * x * x) * instance.s[p][r]
        _log_paper_progress("Building PMQ variables", p, instance.np)
    solver.setObjective(objective)
    logger.info("Adding PMQ paper and reviewer load constraints")
    _add_assignment_and_load_constraints(
        instance, solver, assignment, ellp, reviewer_pool
    )
    logger.info("Finished adding PMQ assignment and load constraints")
    # Use barrier method
    solver.params.Method = 2
    return _optimize_and_extract(
        gp, solver, assignment, instance, "PMQ", reviewer_pool
    )
