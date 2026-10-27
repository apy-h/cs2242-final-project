"""Shared Gurobi model helpers for the RAMP-paper algorithms.

Split verbatim from upstream/python/algorithms.py (lines 3-104).
"""

import logging
from collections import defaultdict

logger = logging.getLogger(__name__)
PROGRESS_PAPER_INTERVAL = 5_000
PWL_STEP = 0.1
REVIEWER_POOLS = {"all", "senior"}


def _log_paper_progress(stage, paper, total_papers):
    completed = paper + 1
    if completed % PROGRESS_PAPER_INTERVAL == 0 or completed == total_papers:
        logger.info(
            "%s: %s / %s papers",
            stage,
            f"{completed:,}",
            f"{total_papers:,}",
        )


def _pwl_grid(upper_bound):
    """Return a stable PWL grid that includes the exact upper bound."""
    step_count = int(upper_bound / PWL_STEP + 1e-9)
    points = [round(step * PWL_STEP, 10) for step in range(step_count + 1)]
    if points[-1] < upper_bound - 1e-9:
        points.append(float(upper_bound))
    return points


def _reviewer_is_eligible(instance, reviewer, reviewer_pool):
    if reviewer_pool == "all":
        return True
    return instance.seniority[reviewer] >= 1


def _paper_loads(instance, reviewer_pool):
    if reviewer_pool == "senior":
        return instance.ellp_sen.copy()
    return instance.ellp.copy()


def _is_nonzero_term(value):
    return not isinstance(value, (int, float)) or value != 0


def _add_assignment_and_load_constraints(
    instance, solver, assignment, ellp, reviewer_pool
):
    # Keep the assignment and load constraints aligned across all algorithms.
    for p in range(instance.np):
        assigned = sum(assignment[p].values())
        solver.addConstr(assigned == ellp[p])

    for r in range(instance.nr):
        load = 0
        for p in instance.remained_p_for_r[r]:
            load += assignment[p].get(r, 0.0)
        solver.addConstr(load <= instance.ellr[r])
        if _reviewer_is_eligible(instance, r, reviewer_pool):
            solver.addConstr(load >= instance.min_ellr[r])


def _assignment_upper_bound(instance, paper, reviewer, maxprob, dynamic_maxprob):
    """Return the probability upper bound for a paper-reviewer pair.

    dynamic_maxprob is now an optional float cap for reviewers who bid on a paper.
    When it is None, we use the global maxprob for every pair.
    """
    if dynamic_maxprob is None:
        return maxprob
    if not (0 < float(dynamic_maxprob) <= 1):
        raise ValueError(f"dynamic_maxprob must be in (0, 1]; got {dynamic_maxprob}")
    if reviewer in instance.bid[paper]:
        return float(dynamic_maxprob)
    return 1.0


def _optimize_and_extract(
    gp, solver, assignment, instance, algorithm_name, reviewer_pool
):
    logger.info("%s model constructed; starting Gurobi optimization", algorithm_name)
    solver.optimize()
    if solver.status == gp.GRB.Status.INFEASIBLE:
        raise RuntimeError(
            f"{algorithm_name} infeasible; reviewer_pool={reviewer_pool}"
        )
    if solver.status != gp.GRB.Status.OPTIMAL:
        raise RuntimeError(
            f"{algorithm_name} stopped with Gurobi status {solver.status}; "
            f"reviewer_pool={reviewer_pool}"
        )
    logger.info("%s optimization objective: %.6f", algorithm_name, solver.ObjVal)

    for p in range(instance.np):
        for r, value in assignment[p].items():
            assignment[p][r] = value.X if isinstance(value, gp.Var) else value
        _log_paper_progress(
            f"Extracting {algorithm_name} solution", p, instance.np
        )
    return assignment
