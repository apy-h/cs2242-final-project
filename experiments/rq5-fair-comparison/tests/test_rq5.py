import numpy as np
import pytest

from firm import solveInGraph
from firmTheory import lemma2Terms, lemma3Bound, proposition3
from ilpStar import RuleProgram
from instanceVariants import dropReviewers, withSimilarity
from instances import generateAdversarial, generateBenchmark, instanceRng
from matched import bestQualityAt
from methods import feasibleSimilarity
from rules import ruleViolations
from sampledDraws import DrawStats, compact


@pytest.fixture(scope="module")
def instance():
    return generateBenchmark("text", numPapers=40, numReviewers=40, seed=1, numRegions=8)


def testIlpStarWithRowGenerationMatchesTheFullIlp(instance):
    star = RuleProgram(instance).solve()
    assert star["complete"] and sum(ruleViolations(instance, star["x"]).values()) == 0
    allowed = ~instance.conflicts()
    eager, _ = solveInGraph(instance, [np.flatnonzero(allowed[p]) for p in range(instance.numPapers)])
    s = feasibleSimilarity(instance)
    assert star["objective"] == pytest.approx(float((s * eager).sum()), rel=2e-4)  # both within Gurobi's gap


def testLpRulesIsARelaxationAndItsForbiddenRowsBindOnlyAboveOneHalf(instance):
    star = RuleProgram(instance).solve()
    half = RuleProgram(instance, relax=True, cap=0.5).solve()
    full = RuleProgram(instance, relax=True, cap=1.0).solve()
    assert half["forbiddenRows"] == 0  # x_e + x_e' <= 2 * 0.5
    assert np.all(half["x"] <= 0.5 + 1e-9)
    assert full["objective"] >= star["objective"] - 1e-6 >= half["objective"] - 1e-6


def testPerturbedIlpWithoutNoiseIsIlpStar(instance):
    from drawers import PerturbedIlpDrawer

    star = RuleProgram(instance).solve()
    drawer = PerturbedIlpDrawer(instance, 0.0, "gaussian", scale=1.0)
    draw = drawer.draws(instance.similarity, np.random.default_rng(0), 1)[0]
    assignment = np.zeros(instance.similarity.shape, dtype=bool)
    assignment[np.repeat(np.arange(instance.numPapers), instance.ellp), draw.ravel()] = True
    s = feasibleSimilarity(instance)
    assert float((s * assignment).sum()) == pytest.approx(star["objective"], rel=2e-4)



def testTimedOutPerturbedDrawKeepsTheRules():
    from drawers import PerturbedIlpDrawer

    instance = generateBenchmark("text", seed=1)  # full size (200 x 120): 0.05 s stops every draw early
    drawer = PerturbedIlpDrawer(instance, 1.0, "gaussian", scale=1.0)
    drawer.timeLimit = 0.05  # after the ILP* start is loaded (~1 ms), before branch-and-bound finishes
    draws = drawer.draws(instance.similarity, np.random.default_rng(0), 3)
    assert drawer.solves == 3 and drawer.timedOut == 3
    for draw in draws:
        assignment = np.zeros(instance.similarity.shape, dtype=bool)
        assignment[np.repeat(np.arange(instance.numPapers), instance.ellp), draw.ravel()] = True
        assert sum(ruleViolations(instance, assignment).values()) == 0

def testSplitSampleMaxPairProbabilityIsNotBiasedUp():
    rng = np.random.default_rng(0)
    numPapers, numReviewers, ellp = 50, 30, 3
    stats = DrawStats(numPapers, numReviewers, ellp)
    for _ in range(400):  # every reviewer set uniform: every pair has probability 3/30 = 0.1
        stats.add(np.sort(np.array([rng.choice(numReviewers, ellp, replace=False) for _ in range(numPapers)]),
                          axis=1))
    out = stats.maxPairProbability()
    assert out["maxPairProbLow"] <= 0.1 <= out["maxPairProbHigh"]
    assert out["maxPairProbNaive"] > 0.15  # the naive max of 1,500 estimates is far above 0.1
    assert stats.avgMaxProb() == pytest.approx(0.1, abs=0.02)


def testCompactKeepsEachPapersReviewers():
    assignment = np.zeros((3, 5), dtype=bool)
    assignment[0, [1, 4]] = assignment[1, [0, 2]] = assignment[2, [3, 4]] = True
    assert compact(assignment, 2).tolist() == [[1, 4], [0, 2], [3, 4]]


def testBoundsReproduceTable3():
    for c, eps, rho02, rho03 in ((8, 0.107, 0.015, 7.9), (10, 0.061, 3e-4, 1.25), (16, 0.011, None, 0.009)):
        e = lemma2Terms(c, 3, 8)["epsUB"]
        assert e == pytest.approx(eps, abs=0.001)
        assert lemma3Bound(c, 0.3, 6, 440, e) == pytest.approx(rho03, rel=0.05)
        if rho02 is not None:
            assert lemma3Bound(c, 0.2, 6, 440, e) == pytest.approx(rho02, rel=0.15)
    assert lemma3Bound(4, 0.92, 6, 60, 0.05) == np.inf  # rho >= theta (1 - eps): vacuous
    assert proposition3(10, 5, 8, 4, 3, 0.0, 0.0)["variablesUB"] == 120


def testBestQualityAtInterpolatesCrossings():
    points = [(0.1, 0.2, 0.7), (0.5, 0.6, 0.9), (1.0, 1.0, 1.0)]  # (param, robustness, quality)
    assert bestQualityAt(points, 0.4) == pytest.approx(0.8)
    assert bestQualityAt(points, 1.0) == pytest.approx(1.0)
    assert np.isnan(bestQualityAt(points, 0.1))


def testDropReviewersReindexesMetadata():
    base = generateAdversarial(numPapers=40, numReviewers=30, seed=0)
    small = dropReviewers(base, 0.8, instanceRng(0, "drop"))
    assert small.numReviewers == 24 and small.similarity.shape == (40, 24)
    assert all(r < 24 for writers in small.authors for r in writers)
    assert all(a < 24 and b < 24 for a, b in small.coauthorPairs)
    assert all(len(ring) >= 2 for ring in small.rings)
    assert dropReviewers(base, 1.0, instanceRng(0, "drop")) is base


def testFirmDrawerRowFollowsEveryRule(instance):
    from drawers import FirmDrawer, evaluate
    from marginals import autoC, autoRho

    reported = np.where(instance.conflicts(), 0.0, instance.similarity)
    c = autoC(instance, 4, 0.5)
    drawer = FirmDrawer(instance, 0.5, c, autoRho(instance, 0.5))
    row = evaluate(drawer, instance, reported, single=[(0, [5])], group=[(1, [2, 3, 4])], numDraws=10,
                   numAttackDraws=6, seed=0, defaultQuality=float(reported.max()), bestTrueQuality=1.0)
    assert row["regionDiversity"] == 1.0 and row["seniorCoverage"] == 1.0
    assert 0 < row["maxPairProb"] <= 1 and np.isfinite(row["manipulationGain"])
    assert withSimilarity(instance, reported).similarity is reported


def testLazyIlpStarMatchesRowGenerationAndKeepsItsMipStart(instance):
    rows = RuleProgram(instance).solve()
    firm = rows["x"].copy()  # any rule-following assignment is a valid MIP start
    lazy = RuleProgram(instance).solve(lazy=True, start=firm)
    assert lazy["complete"] and sum(ruleViolations(instance, lazy["x"]).values()) == 0
    assert lazy["objective"] == pytest.approx(rows["objective"], rel=2e-4)
    assert lazy["bound"] >= lazy["objective"] - 1e-6
