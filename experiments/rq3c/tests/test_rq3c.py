import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from perturbation import solvePmq  # noqa: E402
from randomPerturbation import frontierAt, row  # noqa: E402

from pmBridge import runPm  # noqa: E402  (experiments/rq1, on sys.path via randomPerturbation)


@pytest.mark.parametrize("beta", [0.1, 0.5, 1.0])
def testScalarBetaMatchesPmsOwnPmq(beta):
    s = np.random.default_rng(0).random((30, 20))
    assert np.allclose(solvePmq(s, 3, 6, beta), runPm("PMQ", s, 3, 6, 1.0, beta), atol=1e-6)


def testPerPairBetaRespectsConstraints():
    rng = np.random.default_rng(1)
    s = rng.random((30, 20))
    x = solvePmq(s, 3, 6, rng.uniform(0.1, 1.0, s.shape), maxprob=0.6)
    assert np.allclose(x.sum(axis=1), 3, atol=1e-6) and np.all(x.sum(axis=0) <= 6 + 1e-6) and x.max() <= 0.6 + 1e-9


def testBestResponseAndValueOfHidingF():
    class Data:
        name, instance, ellp, ellr = "toy", 0, 1, 1

    x = np.full((2, 2), 0.5)
    # Two draws, two attacks: each draw has a different weak spot.
    gains = np.array([[1.0, 0.0], [0.0, 1.0]])
    out = row(Data, "random", "", x, 1.0, gains, np.full((2, 2), np.nan), np.nan, np.nan, 0.0)
    assert out["worstGain"] == pytest.approx(0.5)        # attacker must commit: best attack gains 0.5 on average
    assert out["awareWorstGain"] == pytest.approx(1.0)   # seeing the draw first: always gains 1
    assert out["valueOfHidingF"] == pytest.approx(0.5)


def testFrontierInterpolationStaysInRange():
    points = [(0.8, 2.0), (0.9, 1.0)]
    assert frontierAt(points, 0.85) == pytest.approx(1.5)
    assert np.isnan(frontierAt(points, 0.95))
