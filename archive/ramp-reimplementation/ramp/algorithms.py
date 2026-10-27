"""End-to-end RAMP pipeline and its preset. Baselines live in ../DEFAULT and ../PM."""

import time
from dataclasses import dataclass, replace

import numpy as np

from .metrics import checkFeasible, fractionalMetrics, integralMetrics
from .pwl import QuadraticPerturbation
from .sampling import sampleAssignment
from .solver import RampConfig, solveFractional
from .sparsify import buildSupport


def rampConfig(q=0.9, c=0.1, lambdaDiv=0.15, lambdaCo=0.15, lambdaCyc=0.2, **kw):
    """RAMP: PM objective + soft terms + attribute-aware sampling (defaults from Table 4)."""
    return replace(RampConfig(q=q, perturbation=QuadraticPerturbation(c), lambdaDiv=lambdaDiv,
                              lambdaCo=lambdaCo, lambdaCyc=lambdaCyc, attributeAware=True), **kw)


@dataclass
class RunResult:
    support: object
    x: np.ndarray          # marginals per support edge
    assign: np.ndarray     # sampled 0/1 per support edge
    metrics: dict


def run(instance, cfg, seed=None, support=None):
    """Sparsify -> solve LP -> sample. Pass a precomputed `support` to share it across algorithms."""
    t0 = time.perf_counter()
    if support is None:
        support = buildSupport(instance, cfg.kPaper, cfg.kRev)
    sol = solveFractional(instance, support, cfg)
    t1 = time.perf_counter()
    assign = sampleAssignment(instance, support, sol.x, cfg.attributeAware, seed)
    t2 = time.perf_counter()
    checkFeasible(instance, support, assign)

    metrics = {"runtime": t2 - t0, "lpTime": sol.solveTime, "sampleTime": t2 - t1,
               "objective": sol.objective, "numVars": sol.numVars, "numConstrs": sol.numConstrs}
    metrics.update(fractionalMetrics(support, sol.x))
    metrics.update(integralMetrics(instance, support, assign))
    return RunResult(support, sol.x, assign, metrics)

