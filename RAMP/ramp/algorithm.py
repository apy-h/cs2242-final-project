"""RAMP as implemented by the paper's authors.

Verbatim from upstream/python/algorithms.py::ramp (lines 205-end).
"""

from collections import defaultdict

from common.model import (
    REVIEWER_POOLS,
    _add_assignment_and_load_constraints,
    _assignment_upper_bound,
    _is_nonzero_term,
    _log_paper_progress,
    _optimize_and_extract,
    _paper_loads,
    _pwl_grid,
    _reviewer_is_eligible,
    logger,
)


def ramp(
    instance,
    beta=0.5,
    maxprob=1.0,
    dynamic_maxprob=None,
    reward_region=0.1,
    pen_coauthor=0.2,
    pen_2cycle=0.1,
    reviewer_pool="all",
):
    # Our-Algorithm Gurobi implementation
    # Inputs arguments:
    #   instance: the input instance
    #   beta:     the parameter used in the perturbation function as in PMQ
    #   maxprob:  maximum allowed assignment probability
    #   reward_region: region diversity reward
    #   pen_coauthor: coauthor violation penalty
    #   pen_2cycle: 2-cycle violation penalty
    # Output: an assignment matrix
    # Initialize Gurobi solver

    import gurobipy as gp

    solver = gp.Model()
    solver.setParam("OutputFlag", 0)

    # Scale objectives to reduce numerical precision issues.
    obj_scalar = 1000

    if reviewer_pool not in REVIEWER_POOLS:
        raise ValueError(f"Unknown reviewer pool: {reviewer_pool}")
    ellp = _paper_loads(instance, reviewer_pool)

    # Create variables
    assignment = [defaultdict(float) for _ in range(instance.np)]
    logger.info("Building RAMP assignment variables")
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
            assignment[p][r] = solver.addVar(
                lb=0,
                ub=_assignment_upper_bound(instance, p, r, maxprob, dynamic_maxprob),
            )
        _log_paper_progress("Building RAMP variables", p, instance.np)
    objective = 0

    # Region diversity and within-paper coauthorship are constant when a paper
    # receives at most one reviewer in this stage.
    has_reviewer_pairs = any(load > 1 for load in ellp)

    # Set region reward
    if reward_region > 0 and has_reviewer_pairs:
        logger.info("Adding RAMP region-diversity terms")
        for p in range(instance.np):
            reg_sum = defaultdict(float)
            for r in instance.remained_r_for_p[p]:
                value = assignment[p].get(r, 0.0)
                if not _is_nonzero_term(value):
                    continue
                reg_sum[instance.region[r]] += value
            for value in reg_sum.values():
                reg_var = solver.addVar(ub=1)
                solver.addConstr(reg_var <= value)
                objective -= obj_scalar * reward_region * reg_var
            _log_paper_progress("Adding RAMP region terms", p, instance.np)
    elif reward_region <= 0:
        logger.info("Skipping RAMP region-diversity terms (reward_region=0)")
    else:
        logger.info(
            "Skipping RAMP region-diversity terms "
            "(at most one reviewer per paper in this stage)"
        )

    # Set coauthor penalty
    if pen_coauthor > 0 and has_reviewer_pairs:
        logger.info("Adding RAMP coauthor terms")
        for r in range(instance.nr):
            neighboring_reviewers = instance.coauthorlist[r].copy()
            neighboring_reviewers.append(r)
            for p in instance.bidlist[r]:
                coauthor_sum = sum(
                    assignment[p].get(r2, 0.0) for r2 in neighboring_reviewers
                )
                if not _is_nonzero_term(coauthor_sum):
                    continue
                coauthor_var = solver.addVar(lb=1)
                solver.addConstr(coauthor_var >= coauthor_sum)
                objective += obj_scalar * pen_coauthor * coauthor_var
    elif pen_coauthor <= 0:
        logger.info("Skipping RAMP coauthor terms (pen_coauthor=0)")
    else:
        logger.info(
            "Skipping RAMP coauthor terms "
            "(at most one reviewer per paper in this stage)"
        )

    # Set linear objective
    # Gurobi needs to first set linear objectives, then set piecewise-linear objectives
    solver.setObjective(objective)

    # Set 2cycle penalty
    cycle_grids = {}

    def cycle_assignment(paper, reviewer):
        value = assignment[paper].get(reviewer, 0.0)
        if isinstance(value, gp.Var):
            upper_bound = _assignment_upper_bound(
                instance,
                paper,
                reviewer,
                maxprob,
                dynamic_maxprob,
            )
        else:
            upper_bound = float(value)
        return value, upper_bound

    if pen_2cycle > 0:
        logger.info("Adding RAMP strong 2-cycle terms")
        for r1 in range(instance.nr):
            for r2 in instance.bidpaper_authorlist[r1]:
                if r2 > r1 and r1 in instance.bidpaper_author[r2]:
                    for p1 in instance.paperlist[r1]:
                        for p2 in instance.paperlist[r2]:
                            if r1 in instance.bid[p2] and r2 in instance.bid[p1]:
                                if (
                                    instance.constraint_for(p2, r1) == 1
                                    and instance.constraint_for(p1, r2) == 1
                                ):
                                    continue
                                first_assignment, first_upper_bound = cycle_assignment(
                                    p2, r1
                                )
                                second_assignment, second_upper_bound = cycle_assignment(
                                    p1, r2
                                )
                                cycle_upper_bound = (
                                    first_upper_bound + second_upper_bound
                                )
                                if cycle_upper_bound == 0:
                                    continue
                                sum_2cycle = solver.addVar(
                                    lb=0, ub=cycle_upper_bound
                                )
                                solver.addConstr(
                                    sum_2cycle
                                    >= first_assignment + second_assignment
                                )
                                if cycle_upper_bound not in cycle_grids:
                                    xpts = _pwl_grid(cycle_upper_bound)
                                    ypts = [
                                        obj_scalar * pen_2cycle * point * point
                                        for point in xpts
                                    ]
                                    cycle_grids[cycle_upper_bound] = (xpts, ypts)
                                xpts, ypts = cycle_grids[cycle_upper_bound]
                                solver.setPWLObj(sum_2cycle, xpts, ypts)
    else:
        logger.info("Skipping RAMP strong 2-cycle terms (pen_2cycle=0)")

    # Add piecewise-linear objectives
    logger.info("Adding RAMP piecewise-linear assignment objectives")
    assignment_grids = {}
    for p in range(instance.np):
        for r, variable in assignment[p].items():
            if isinstance(variable, gp.Var):
                upper_bound = _assignment_upper_bound(
                    instance, p, r, maxprob, dynamic_maxprob
                )
                if upper_bound not in assignment_grids:
                    xpts = _pwl_grid(upper_bound)
                    shape = [
                        obj_scalar * (-point + beta * point * point)
                        for point in xpts
                    ]
                    assignment_grids[upper_bound] = (xpts, shape)
                xpts, shape = assignment_grids[upper_bound]
                val = instance.s[p][r]
                ypts = [value * val for value in shape]
                solver.setPWLObj(variable, xpts, ypts)
        _log_paper_progress("Adding RAMP PWL objectives", p, instance.np)

    logger.info("Adding RAMP paper and reviewer load constraints")
    _add_assignment_and_load_constraints(
        instance, solver, assignment, ellp, reviewer_pool
    )
    logger.info("Finished adding RAMP assignment and load constraints")

    # Use dual simplex
    solver.params.Method = 1
    return _optimize_and_extract(
        gp, solver, assignment, instance, "RAMP", reviewer_pool
    )
