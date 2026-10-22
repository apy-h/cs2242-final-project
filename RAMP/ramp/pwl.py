"""Section 3.2: piecewise-linear approximation of concave functions."""

import numpy as np


class QuadraticPerturbation:
    """f(x) = x - c x^2 (PM / NeurIPS 2024-25 default uses c = 0.1)."""

    def __init__(self, c=0.1):
        self.c = c

    def __call__(self, x):
        return x - self.c * np.square(x)


def breakpoints(hi, step):
    """Grid {0, step, 2*step, ...} on [0, hi], always including hi itself."""
    numSteps = int(np.floor(hi / step + 1e-9))  # tolerance: 0.9 / 0.1 = 8.999...
    pts = np.arange(numSteps + 1) * step
    if hi - pts[-1] > 1e-9:
        pts = np.append(pts, hi)
    return pts


def pwlSegments(func, hi, step):
    """
    Affine pieces (slopes a_j, intercepts b_j) of the linear interpolation of a concave
    `func` on [0, hi]. Then g(x) = min_j (a_j x + b_j), so the epigraph t <= a_j x + b_j is exact.
    """
    pts = breakpoints(hi, step)
    vals = func(pts)
    slopes = np.diff(vals) / np.diff(pts)
    intercepts = vals[:-1] - slopes * pts[:-1]
    return slopes, intercepts


def pwlEval(func, hi, step, x):
    """Evaluate the PWL surrogate g at x (used in tests / sanity checks)."""
    slopes, intercepts = pwlSegments(func, hi, step)
    x = np.asarray(x, dtype=np.float64)
    return np.min(np.outer(x, slopes) + intercepts, axis=1)
