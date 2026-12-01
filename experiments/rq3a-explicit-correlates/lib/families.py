"""
The method families frontier.py sweeps, and how each configuration is solved: PLRA over the cap Q, PM-Q over
beta, PM-E over alpha (PM/python), and the explicit-correlate programs over lambda (explicitCorrelates.py).
"""

from explicitCorrelates import CORRELATES, solveExplicit
from methods import pmInput
from pmBridge import runPm

LAMBDA_GRIDS = {
    "avgMaxProb": [0.1, 0.3, 0.6, 1.0, 1.5, 2.0, 3.0],
    "l2": [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.25],
    "entropy": [0.03, 0.06, 0.1, 0.15, 0.2, 0.25, 0.3],
    "support": [0.005, 0.01, 0.02, 0.03, 0.045, 0.06, 0.08],
}
# Default solver per correlate: exact where it is an LP/QP, RAMP's linearization otherwise (the
# network flow reaches the same optimum, see approximation.py).
DEFAULT_METHOD = {"avgMaxProb": "exact", "l2": "exact", "entropy": "pwl", "support": "pwl"}


def configs(args):
    out = [("PLRA", q) for q in args.plraMaxprobs]
    out += [("PMQ", b) for b in args.betas] + [("PME", a) for a in args.alphas]
    out += [(f"explicit-{c}", s) for c in args.correlates for s in LAMBDA_GRIDS[c]]
    return out


def solve(family, param, similarity, instance, args, scale, conflicts):
    """(x, maxprob) for one configuration on the given (possibly manipulated) similarity."""
    if family in ("PLRA", "PMQ", "PME"):  # PM's solvers: floored allowed pairs (methods.pmInput)
        pmSimilarity = pmInput(similarity, conflicts)
        if family == "PLRA":
            return runPm("PLRA", pmSimilarity, instance.ellp, instance.ellr, param), param
        return runPm(family, pmSimilarity, instance.ellp, instance.ellr, args.maxprob, param), args.maxprob
    correlate = family.split("-", 1)[1]
    x, _ = solveExplicit(correlate, similarity, instance.ellp, instance.ellr, args.maxprob, param * scale,
                         DEFAULT_METHOD[correlate], conflicts)
    return x, args.maxprob


def addFamilyArguments(parser):
    """The family grids `configs` sweeps."""
    parser.add_argument("--maxprob", type=float, default=1.0,
                        help="cap for PM and the explicit programs (PLRA sweeps its own caps)")
    parser.add_argument("--plra-maxprobs", dest="plraMaxprobs", type=float, nargs="+",
                        default=[0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0])
    parser.add_argument("--betas", type=float, nargs="+", default=[0.1, 0.25, 0.5, 0.75, 1.0, 1.5])
    parser.add_argument("--alphas", type=float, nargs="+", default=[0.5, 1.0, 2.0, 3.0, 5.0])
    parser.add_argument("--correlates", nargs="+", default=list(CORRELATES), choices=CORRELATES)
