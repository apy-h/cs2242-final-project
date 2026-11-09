import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sampleQuality import drawProblems, runPlra  # noqa: E402

from bvnSampler import BvnSampler  # noqa: E402  (on sys.path via sampleQuality)
from similarityModels import generateBenchInstance  # noqa: E402


@pytest.fixture(scope="module")
def instance():
    return generateBenchInstance("text", numPapers=30, numReviewers=18, seed=2)


def testEveryDrawIsAValidExactSubset(instance):
    x = runPlra(instance, 0.5).x
    sampler = BvnSampler(x, instance.ellr, 0.5)
    for _ in range(50):
        assert drawProblems(instance, sampler.sample(), x) == 0


def testDrawProblemsCatchesEachViolation(instance):
    x = runPlra(instance, 0.5).x
    draw = BvnSampler(x, instance.ellr, 0.5).sample()
    paper, reviewer = map(int, np.argwhere(draw)[0])
    broken = draw.copy()
    broken[paper, reviewer] = False  # paper now short a reviewer
    assert drawProblems(instance, broken, x) == 1
    outside = draw.copy()
    support = x > 1e-9
    p, r = map(int, np.argwhere(~support & ~instance.conflicts())[0])
    outside[p, r] = True  # a pair outside x's support (also over the paper's load)
    assert drawProblems(instance, outside, x) >= 2


def testDrawsAverageToTheMarginals(instance):
    x = runPlra(instance, 0.5).x
    sampler = BvnSampler(x, instance.ellr, 0.5)
    mean = np.mean([sampler.sample() for _ in range(600)], axis=0)
    assert np.abs(mean - x).max() < 0.1  # 600 draws: per-entry standard error <= 0.021
