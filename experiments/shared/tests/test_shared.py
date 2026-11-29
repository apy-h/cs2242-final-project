import math
from types import SimpleNamespace

import numpy as np
import pytest

from bvnSampler import BvnSampler, repairMarginals
from pmBridge import pmCorrelates, runPm
from benchInstance import NUM_REGIONS, realInstance
from pmDatasets import REAL_DATASETS, isBids, readSimilarity
from reporting import directions, fmt, loadRows, table, writeConfig


@pytest.mark.parametrize("name, shape, ellr", [
    ("preflib1", (54, 31), 6), ("preflib2", (52, 24), 7), ("Preflib2", (52, 24), 7), ("preflib3", (176, 146), 6),
    ("aamas2016", (442, 161), 12), ("aamas2015", (613, 201), 12), ("iclr2018", (911, 2435), 6)])
def testReadPmDatasetFollowsPmLoads(name, shape, ellr):
    similarity, ellp, datasetEllr = readSimilarity(name)
    assert similarity.shape == shape and (ellp, datasetEllr) == (3, ellr)  # PM/python/classes.py
    assert isBids(similarity) == (name != "iclr2018")


def testRealInstanceIsTheSameEverywhere():
    iclr = realInstance("iclr2018")
    assert iclr.realAuthorship and iclr.conflicts().sum() == 3135  # PLRA's mask_matrix, read as authorship
    assert iclr.numRegions == NUM_REGIONS == 8
    for name in REAL_DATASETS:
        if name == "iclr2018":
            continue
        first, second = realInstance(name), realInstance(name)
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
