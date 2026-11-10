import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cgPaths  # noqa: E402,F401
from candidateGraph import listAccepted, pivotalSample, runPipeline, solveInGraph, twoCyclePairs  # noqa: E402
from rules import ruleViolations  # noqa: E402
from run import pairMasses, rejectionBound  # noqa: E402
from similarityModels import generateBenchInstance  # noqa: E402
from benchInstance import attachMetadata, loadPmDataset  # noqa: E402
from stageA import SENIOR, autoC, solveStageA  # noqa: E402


@pytest.fixture(scope="module")
def instance():
    return generateBenchInstance("text", numPapers=120, numReviewers=132, seed=4, numRegions=8)


def testAutoCKeepsTheDocumentsCUnlessPapersLackReviewers(instance):
    assert autoC(instance, 4, 0.5) == 4
    preflib1 = attachMetadata(loadPmDataset("preflib1"), seed=0, numRegions=8)
    assert autoC(preflib1, 4, 0.5) == 4
    # PrefLib 2: 24 reviewers, so with author conflicts some paper has < 24 = ellp * c / Q0 eligible.
    preflib2 = attachMetadata(loadPmDataset("preflib2"), seed=0, numRegions=8)
    c = autoC(preflib2, 4, 0.5)
    assert c < 4
    eligible = (~preflib2.conflicts()).sum(axis=1)
    assert np.all(eligible * (0.5 / c) >= preflib2.ellp)  # every paper can meet demand at cap q


def testPivotalSamplingHasExactSizeAndMarginals():
    rng = np.random.default_rng(0)
    pi = rng.random(25)
    pi = np.minimum(pi / pi.sum() * 8, 0.95)
    pi *= 8 / pi.sum()  # integer total, all entries < 1
    counts, n = np.zeros(25), 5000
    for _ in range(n):
        chosen = pivotalSample(pi, rng)
        assert len(chosen) == 8
        counts[chosen] += 1
    assert np.abs(counts / n - pi).max() < 0.03  # 5000 draws: standard error <= 0.007


@pytest.mark.parametrize("objective", ["PLRA", "PM", "RAMP"])
def testStageAHasTheDocumentsRows(instance, objective):
    x, _ = solveStageA(instance, objective, q=0.125, rho=0.5)
    assert x.max() <= 0.125 + 1e-6
    assert np.allclose(x.sum(axis=1), instance.ellp, atol=1e-5)
    assert np.all(x.sum(axis=0) <= 0.5 * instance.ellr + 1e-5)
    assert np.all(x[:, instance.seniority >= SENIOR].sum(axis=1) >= 1 - 1e-5)
    for g in range(instance.numRegions):
        assert np.all(x[:, instance.region == g].sum(axis=1) <= 1 + 1e-5)
    assert x[instance.conflicts()].sum() < 1e-6


def testPipelineOutputObeysEveryRuleAndUsesOnlyListedPairs(instance):
    x, _ = solveStageA(instance, "PLRA", q=0.125, rho=0.5)
    assignment, info = runPipeline(instance, x, 4, np.random.default_rng(1))
    assert all(v == 0 for v in ruleViolations(instance, assignment).values())
    listed = np.zeros_like(assignment)
    for p, reviewers in enumerate(info["lists"]):
        assert len(reviewers) == 12 and listAccepted(instance, reviewers)
        listed[p, reviewers] = True
    assert not (assignment & ~listed).any()


def testTwoCyclePatternIsDetected(instance):
    # Each paper lists the other's author: that pair of edges is a 2-cycle the MILP must forbid.
    p1, p2 = [p for p in range(instance.numPapers) if instance.authors[p]][:2]
    r1, r2 = instance.authors[p1][0], instance.authors[p2][0]
    patterns = twoCyclePairs(instance, {(p2, r1), (p1, r2)})
    assert frozenset({(p2, r1), (p1, r2)}) in patterns


def testRuleViolationsCountsEachRule(instance):
    assignment = np.zeros((instance.numPapers, instance.numReviewers), dtype=bool)
    assignment[0, :3] = True
    counts = ruleViolations(instance, assignment)
    assert counts["demand"] == instance.numPapers - 1  # every other paper has no reviewers


def testTheorem2BoundMatchesTable1():
    assert rejectionBound(4, 3, 8) == pytest.approx(0.9216, abs=1e-4)  # document Table 1: gamma >= 0.9216
    assert rejectionBound(3, 3, 8) == pytest.approx(0.7624, abs=1e-4)


def testPairMassesCountEachPatternOnce(instance):
    x = np.zeros((instance.numPapers, instance.numReviewers))
    p1, p2 = [p for p in range(instance.numPapers) if instance.authors[p]][:2]
    r1, r2 = instance.authors[p1][0], instance.authors[p2][0]
    x[p2, r1], x[p1, r2] = 0.5, 0.25
    assert pairMasses(instance, x)[0] == pytest.approx(0.125)
