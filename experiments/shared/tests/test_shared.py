import math
from types import SimpleNamespace

import numpy as np
import pytest

from bvnSampler import BvnSampler, repairMarginals
from pmBridge import pmCorrelates, runPm
from assignmentMetrics import (groupHitProbabilities, isSenior, meanOfProportionsSe, regionDiversity,
                               reviewerSetCollision, seniorCoverage, withMonteCarloSe)
from instances import NUM_REGIONS, generateSynthetic, empiricalInstance
from pmDatasets import EMPIRICAL_DATASETS, isBids, readSimilarity
from reporting import directions, fmt, loadRows, table, writeConfig


@pytest.mark.parametrize("name, shape, ellr", [
    ("preflib1", (54, 31), 6), ("preflib2", (52, 24), 7), ("Preflib2", (52, 24), 7), ("preflib3", (176, 146), 6),
    ("aamas2016", (442, 161), 12), ("aamas2015", (613, 201), 12), ("iclr2018", (911, 2435), 6)])
def testReadPmDatasetFollowsPmLoads(name, shape, ellr):
    similarity, ellp, datasetEllr = readSimilarity(name)
    assert similarity.shape == shape and (ellp, datasetEllr) == (3, ellr)  # PM/python/classes.py
    assert isBids(similarity) == (name != "iclr2018")


def testEmpiricalInstanceIsTheSameEverywhere():
    iclr = empiricalInstance("iclr2018")
    assert iclr.realAuthorship and iclr.conflicts().sum() == 3135  # PLRA's mask_matrix, read as authorship
    assert iclr.numRegions == NUM_REGIONS == 8
    for name in EMPIRICAL_DATASETS:
        if name == "iclr2018":
            continue
        first, second = empiricalInstance(name), empiricalInstance(name)
        assert not first.realAuthorship and first.conflicts().any()  # synthetic authors' own papers
        assert np.array_equal(first.conflicts(), second.conflicts())  # fixed seed: every experiment agrees
        assert np.array_equal(first.region, second.region)


def testFmtAndTable():
    assert [fmt(v) for v in (0.123456, "", None, math.nan, "2")] == ["0.123", "–", "–", "–", "2"]
    assert table(["a", "b"], [[1, "x"]]) == "| a | b |\n|---|---|\n| 1 | x |"
    assert directions({"q": +1, "risk": -1}) == "q (higher = better), risk (lower = better)"


def testConfigRoundTripsThroughLoadRows(tmp_path):
    writeConfig(SimpleNamespace(out=tmp_path, seed=3))
    assert (tmp_path / "config.json").read_text() == f'{{\n  "out": "{tmp_path}",\n  "seed": 3\n}}\n'
    (tmp_path / "rows.csv").write_text("name,value,missing\nx,1.5,\n")
    [row] = loadRows(tmp_path / "rows.csv", textFields=("name",))
    assert row["name"] == "x" and row["value"] == 1.5 and np.isnan(row["missing"])


@pytest.fixture(scope="module")
def similarity():
    return np.random.default_rng(7).random((30, 18))  # 30 papers x 18 reviewers, ellp = 3, ellr = 6


def testPmRespectsConstraints(similarity):
    x = runPm("PLRA", similarity, 3, 6, 0.4)
    assert np.allclose(x.sum(axis=1), 3, atol=1e-6)
    assert np.all(x.sum(axis=0) <= 6 + 1e-6)
    assert x.max() <= 0.4 + 1e-6


def testCorrelatesMatchDefinitions(similarity):
    x = runPm("PMQ", similarity, 3, 6, 0.5, 0.5)
    c = pmCorrelates(x, 3, 6)
    assert c["avgMaxProb"] == pytest.approx(x.max(axis=1).mean())
    assert c["supportSize"] == int((x >= 1e-6).sum())
    positive = x[x > 0]
    assert c["entropy"] == pytest.approx(-(positive * np.log(positive)).sum())
    assert c["l2Norm"] == pytest.approx(np.linalg.norm(x))


def testRepairMarginalsFixesSolverTolerance():
    x = np.array([[0.5, 0.5 + 3e-7, 0.0], [0.5, 0.5, 1e-9]])  # row sums 1 + 3e-7 and 1 + 1e-9
    repaired = repairMarginals(x, ellr=1.0, maxprob=0.6)
    assert np.allclose(repaired.sum(axis=1), 1.0, atol=1e-12)
    assert repaired.max() <= 0.6 and np.all(repaired.sum(axis=0) <= 1.0 + 1e-12)


def testSamplerPreservesMarginalsAndLoads(similarity):
    x = runPm("PMQ", similarity, 3, 6, 0.5, 0.5)
    sampler = BvnSampler(x, 6, 0.5)
    samples = sampler.sampleMany(400)
    assert np.all(samples.sum(axis=2) == 3)
    assert np.all(samples.sum(axis=1) <= 6)
    assert not np.any(samples & (sampler.quantized == 0))
    # 400 draws: each entry's standard error is at most 0.025.
    assert np.abs(samples.mean(axis=0) - x).max() < 0.12


def testRegionAndSeniorMetricsAgreeForOneDrawAndAStack():
    rng = np.random.default_rng(0)
    draws = rng.random((5, 6, 9)) < 0.3
    region, seniority = rng.integers(0, 4, 9), rng.integers(0, 4, 9)
    perDraw = [regionDiversity(d, region, ellp=3) for d in draws]
    assert regionDiversity(draws, region, ellp=3) == pytest.approx(np.mean(perDraw))
    assert seniorCoverage(draws, seniority) == pytest.approx(np.mean([seniorCoverage(d, seniority) for d in draws]))
    assert list(isSenior([0, 1, 2, 3])) == [False, False, True, True]


def testReviewerSetCollision():
    same = np.zeros((4, 2, 3), dtype=bool)
    same[:, :, 0] = True
    assert reviewerSetCollision(same) == pytest.approx(1.0)
    different = np.zeros((2, 1, 3), dtype=bool)
    different[0, 0, 0] = different[1, 0, 1] = True
    assert reviewerSetCollision(different) == pytest.approx(0.0)


def testGroupHitProbabilities():
    samples = np.zeros((4, 1, 3), dtype=bool)
    samples[:2, 0, 0] = True       # draws 0-1: one group member on the paper
    samples[0, 0, 1] = True        # draw 0: two of them, a majority of ellp = 3
    assert groupHitProbabilities(samples, 0, [0, 1], ellp=3) == (0.5, 0.25)


def testMonteCarloStandardErrors():
    rng = np.random.default_rng(0)
    draws = rng.random((200, 4, 5)) < 0.3
    out = withMonteCarloSe(draws, lambda s: {"share": float(s.mean())})
    exact = np.sqrt(0.3 * 0.7 / draws.size)  # binomial SE of the overall share
    assert out["share"] == pytest.approx(draws.mean()) and 0.3 * exact < out["shareSe"] < 3 * exact
    assert np.isnan(withMonteCarloSe(draws[:3], lambda s: {"share": float(s.mean())})["shareSe"])
    assert meanOfProportionsSe([0.5, 0.5], 100) == pytest.approx(np.sqrt(2 * 0.25 / 100) / 2)


def testSyntheticGeneratorsShareOneInstanceClass():
    adversarial = generateSynthetic("adversarial", seed=3)
    benchmark = generateSynthetic("benchmark", observation="mixed", numPapers=40, numReviewers=24, seed=3)
    for inst, kind in ((adversarial, "adversarial"), (benchmark, "benchmark")):
        assert inst.kind == kind and inst.numRegions == NUM_REGIONS
        assert set(np.unique(inst.seniority)) <= {0, 1, 2, 3} and inst.conflicts().any() and inst.coauthorPairs
    assert adversarial.ringPapers() and not benchmark.ringPapers()
    # The metadata layer adds synthetic authors but keeps every ring paper's single ring author.
    assert all(adversarial.authors[p] == [a] for p, a in adversarial.ringPaperAuthors)


def testQuickSuiteNeverLoadsLargeEmpiricalDatasets():
    """A quick run uses at most PrefLib 1-2, even when only ICLR is requested."""
    from instances import QUICK_DATASETS, suite

    assert [i.name for i in suite("empirical", quick=True)] == list(QUICK_DATASETS)
    assert list(suite("empirical", quick=True, datasets=("iclr2018",))) == []
    assert [i.name for i in suite("empirical", quick=True, datasets=("preflib2", "iclr2018"))] == ["preflib2"]


def testTrialsDependOnTheInstanceNotItsPositionInTheRun():
    """instanceRng keys on the instance's name: the same attacks in a full run and a partial rerun."""
    from attackTrials import drawTrials
    from instances import generateBenchmark, instanceRng

    a, b = (generateBenchmark("text", numPapers=20, numReviewers=15, seed=s) for s in (0, 1))
    draw = lambda inst: drawTrials(inst.similarity, inst.conflicts(), 3, 2, 3, instanceRng(0, inst.name))  # noqa: E731
    assert draw(a) == draw(a)
    assert draw(a) != draw(b)


def testDatasetKeysForInstancesAndRows():
    from figureStyle import datasetOf, instanceDataset, rowDataset
    from instances import generateAdversarial, generateBenchmark
    from reporting import runKind

    assert instanceDataset(generateAdversarial(numPapers=12, numReviewers=10, numRings=1, seed=0)) == "adversarial"
    assert instanceDataset(generateBenchmark("bids", numPapers=12, numReviewers=10, seed=0)) == "benchmark bids"
    assert datasetOf("empirical", "bids", "aamas2015") == "aamas2015"
    assert rowDataset({"instance": "benchmark-text-1", "kind": "benchmark", "similarityModel": "text"}) == "benchmark text"
    assert rowDataset({"instance": "3", "dataset": "preflib2"}, kind="empirical") == "preflib2"  # older runs
    assert runKind({"data": "benchmark"}) == "benchmark"
    assert runKind({"datasets": ["preflib1"]}) == "empirical" and runKind({}) == "adversarial"


def testPmInputFloorsAllowedPairsAndZeroesConflicts():
    """PM cannot forbid pairs: allowed zero scores are floored so they never tie with a conflict."""
    from methods import SIMILARITY_FLOOR, pmInput

    similarity = np.array([[0.0, 0.5], [0.0, 0.0]])
    conflicts = np.array([[False, False], [True, False]])
    out = pmInput(similarity, conflicts)
    assert out[0, 0] == SIMILARITY_FLOOR and out[0, 1] == 0.5 and out[1, 1] == SIMILARITY_FLOOR
    assert out[1, 0] == 0.0
    assert similarity[0, 0] == 0.0  # the input is not modified
