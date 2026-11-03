import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from quantization import quantize  # noqa: E402


@pytest.mark.parametrize("scheme", ["quantile", "uniform"])
@pytest.mark.parametrize("levels", [2, 4, 16])
def testQuantizeHasAtMostKLevelsAndPreservesTheMean(scheme, levels):
    s = np.random.default_rng(0).random((50, 30)) ** 3  # skewed, like text scores
    q = quantize(s, levels, scheme)
    assert len(np.unique(q)) <= levels
    assert q.mean() == pytest.approx(s.mean())


def testQuantizeKeepsOrder():
    s = np.random.default_rng(1).random((20, 20))
    q = quantize(s, 4, "quantile")
    order = np.argsort(s.ravel())
    assert np.all(np.diff(q.ravel()[order]) >= -1e-12)  # monotone: never swaps two scores


def testQuantileBinsHaveEqualMass():
    s = np.random.default_rng(2).random((100, 40))
    _, counts = np.unique(quantize(s, 4, "quantile"), return_counts=True)
    assert counts.max() - counts.min() <= 2


def testContinuousIsUnchanged():
    s = np.random.default_rng(3).random((5, 5))
    assert np.array_equal(quantize(s, None), s)
