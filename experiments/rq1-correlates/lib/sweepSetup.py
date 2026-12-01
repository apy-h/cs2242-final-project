"""
The RQ1 sweep's configurations (PLRA, PM-Q over beta, PM-E over alpha, the Goodhart programs), how each
is solved, and the Goodhart programs' quality floor.
"""

from goodhart import runGoodhart
from methods import pmInput
from pmBridge import PM_ALGORITHMS, runPm

# A Goodhart program's quality floor sits this fraction below PM-Q's quality, so solver tolerance cannot
# make the matched program infeasible.
FLOOR_SLACK = 1e-7


def quality(similarity, x):
    return float((similarity * x).sum())


def configLabel(algorithm, param):
    if algorithm == "PMQ":
        return f"PMQ(beta={param:g})"
    if algorithm == "PME":
        return f"PME(alpha={param:g})"
    return algorithm


def sweepConfigs(args, skipPme=False, skipGoodhart=()):
    """(algorithm, param) for PLRA, PM-Q over the betas, PM-E over the alphas, then the Goodhart programs."""
    return ([("PLRA", None)] + [("PMQ", b) for b in args.betas]
            + ([] if skipPme else [("PME", a) for a in args.alphas])
            + [(g, None) for g in args.goodhart if g not in skipGoodhart])


def goodhartFloor(ratio, plraQuality):
    """
    Quality floor matching PM-Q(goodhartBeta): its quality as a fraction of PLRA's at the same Q (ratio),
    applied to PLRA's quality on the same input.
    """
    return ratio * plraQuality * (1 - FLOOR_SLACK)


def solveConfig(algorithm, param, similarity, instance, maxprob, qualityFloor=None):
    """
    PM's algorithms cannot forbid pairs, so conflicted pairs only have similarity 0 there; the Goodhart
    programs forbid them (instance.conflicts()).
    """
    if algorithm in PM_ALGORITHMS:
        # floored allowed pairs, so PM never mistakes a missing score for a conflict (methods.pmInput)
        return runPm(algorithm, pmInput(similarity, instance.conflicts()), instance.ellp, instance.ellr,
                     maxprob, param)
    return runGoodhart(algorithm, similarity, instance.ellp, instance.ellr, maxprob, qualityFloor,
                       instance.conflicts())
