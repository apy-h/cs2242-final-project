"""Re-implementation of RAMP (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402)."""

from .algorithms import (RunResult, defaultConfig, normalizeQuality, plraConfig, pmConfig,
                         rampConfig, run)
from .instance import Instance
from .metrics import fractionalMetrics, integralMetrics
from .pwl import QuadraticPerturbation
from .sampling import sampleAssignment
from .solver import RampConfig, solveFractional
from .sparsify import Support, buildSupport
