"""
Bridge to the PM paper's unmodified code in PM/python (Xu et al. 2023, github.com/YixuanEvenXu/
perturbed-maximization @ 73c38bc). PM/ is vendored and must not be edited, so it is wrapped here.

PM/python/classes.py InputInstance only reads datasets/<name>.in relative to the working directory
and hardcodes ellp/ellr, but algorithms.py and metrics.py only read the attributes np, nr, ellp, ellr
and s. PmInstance supplies exactly those.
"""

import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
PM_PYTHON = REPO_ROOT / "PM" / "python"
if str(PM_PYTHON) not in sys.path:
    sys.path.insert(0, str(PM_PYTHON))

import algorithms as pmAlgorithms  # noqa: E402  (PM/python/algorithms.py)
import metrics as pmMetrics  # noqa: E402  (PM/python/metrics.py)

PM_ALGORITHMS = ("PLRA", "PMQ", "PME")


class PmInstance:
    """Stand-in for PM/python/classes.py InputInstance, built in memory from a similarity matrix."""

    def __init__(self, similarity, ellp, ellr):
        similarity = np.asarray(similarity, dtype=float)
        self.np, self.nr = similarity.shape
        self.ellp = ellp
        self.ellr = ellr
        self.s = similarity.tolist()  # PM indexes s[paper][reviewer]


def runPm(algorithm, similarity, ellp, ellr, maxprob, param=None):
    """
    Run one of PM/python/algorithms.py's PLRA(instance, maxprob), PMQ(instance, beta, maxprob) or
    PME(instance, alpha, maxprob). Returns the (P x R) marginal assignment matrix.
    """
    instance = PmInstance(similarity, ellp, ellr)
    if algorithm == "PLRA":
        assignment = pmAlgorithms.PLRA(instance, maxprob=maxprob)
    elif algorithm == "PMQ":
        assignment = pmAlgorithms.PMQ(instance, beta=param, maxprob=maxprob)
    elif algorithm == "PME":
        assignment = pmAlgorithms.PME(instance, alpha=param, maxprob=maxprob)
    else:
        raise ValueError(f"unknown PM algorithm {algorithm!r}; expected one of {PM_ALGORITHMS}")
    return np.asarray(assignment, dtype=float)


def pmCorrelates(x, ellp, ellr):
    """
    The structural correlates exactly as the PM paper computes them (PM/python/metrics.py):
    maxprob, avgmaxprob, supportsize (entries >= 1e-6), entropy and l2normloss (Frobenius norm).
    """
    instance = PmInstance(np.zeros_like(x), ellp, ellr)
    assignment = np.asarray(x, dtype=float).tolist()
    return {
        "maxProb": float(pmMetrics.maxprob(instance, assignment)),
        "avgMaxProb": float(pmMetrics.avgmaxprob(instance, assignment)),
        "supportSize": int(pmMetrics.supportsize(instance, assignment)),
        "entropy": float(pmMetrics.entropy(instance, assignment)),
        "l2Norm": float(pmMetrics.l2normloss(instance, assignment)),
    }
