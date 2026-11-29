import numpy as np
import pytest

from instances import Instance, attachMetadata, generateBenchmark, loadEmpiricalInstance
from evaluation import BENCHMARK_METRICS, DrawMetrics
from methods import (MILP_PYTHON, SIMILARITY_FLOOR, feasibleSimilarity, runDefault, runHotcrp, runMilp,
                     runPlra, runPme, runPmq, runRamp, writeRampDataset)
from report import buildReport


@pytest.fixture(scope="module")
def instance():
    return generateBenchmark("bids", numPapers=40, numReviewers=24, seed=3)


def testAamasIsBidsWithPmLoads():
    aamas = loadEmpiricalInstance("aamas2015")
    assert aamas.similarity.shape == (613, 201)
    assert aamas.similarityModel == "bids" and aamas.bids is not None
    assert (aamas.ellp, aamas.ellr) == (3, 12)  # PM/python/classes.py: ellr = 6 + 6 for AAMAS


@pytest.mark.parametrize("name, shape, ellr", [("preflib1", (54, 31), 6), ("preflib2", (52, 24), 7),
                                               ("Preflib2", (52, 24), 7), ("preflib3", (176, 146), 6)])
def testPreflibIsBidsWithPmLoads(name, shape, ellr):
    preflib = loadEmpiricalInstance(name)
    assert preflib.similarity.shape == shape
    assert preflib.similarityModel == "bids" and preflib.bids is not None
    assert (preflib.ellp, preflib.ellr) == (3, ellr)  # PM/python/classes.py: ellr = 6 + 1 for Preflib2


def testIclrAuthorsArePlrasConflicts():
    iclr = loadEmpiricalInstance("iclr2018")
    assert iclr.realAuthorship and iclr.similarityModel == "text" and iclr.bids is None
    assert len(iclr.authors) == 911  # papers, in PM's P x R order
    assert iclr.conflicts().sum() == 3135  # PLRA's mask_matrix


def testAttachMetadataKeepsRealAuthorship():
    similarity = np.random.default_rng(0).random((6, 8))
    real = [[0, 1], [], [2], [3, 4, 5], [], [7]]
    inst = Instance("real", "empirical", "text", similarity, similarity, ellp=2, ellr=3,
                         authors=[list(w) for w in real], realAuthorship=True)
    attachMetadata(inst, seed=0, numRegions=2, coauthorNoise=0.0)
    assert inst.authors == real  # no synthetic authors drawn: conflicts are exactly the real ones
    assert np.array_equal(np.argwhere(inst.conflicts()), [[p, r] for p, w in enumerate(real) for r in w])
    assert inst.coauthorPairs == [(0, 1), (3, 4), (3, 5), (4, 5)]  # from the real authorship


def testSyntheticInstancesStillGetSyntheticAuthors(instance):
    assert not instance.realAuthorship and any(instance.authors)


def testPreflib2StaysFeasibleWithSyntheticConflicts():
    # 52 papers x 3 = 156 reviews vs 24 reviewers x 7 = 168 slots: the tightest empirical instance.
    preflib2 = attachMetadata(loadEmpiricalInstance("preflib2"), seed=0)
    x = runDefault(preflib2).x
    assert np.allclose(x.sum(axis=1), preflib2.ellp, atol=1e-6)
    assert np.all(x.sum(axis=0) <= preflib2.ellr + 1e-6)
    assert x[preflib2.conflicts()].sum() < 1e-6


def testSimilarityModelsHaveTheRightShape(instance):
    assert set(np.unique(instance.similarity)) <= {0.0, 0.25, 0.5, 1.0}
    text = generateBenchmark("text", numPapers=40, numReviewers=24, seed=3)
    assert text.bids is None and 0 <= text.similarity.min() and text.similarity.max() <= 1
    assert len(np.unique(text.similarity)) > 100
    mixed = generateBenchmark("mixed", numPapers=40, numReviewers=24, seed=3)
    assert np.allclose(mixed.similarity, (text.similarity + instance.similarity) / 2)


def testMetadataIsConsistent(instance):
    assert all(a < b for a, b in instance.coauthorPairs)
    for paper, writers in enumerate(instance.authors):
        assert set(writers) <= set(np.argsort(-instance.similarity[paper])[:15])
    assert instance.conflicts().sum() == sum(len(w) for w in instance.authors)


def testFeasibleSimilarityFloorsAllowedPairsAndZeroesConflicts(instance):
    s = feasibleSimilarity(instance)
    conflicts = instance.conflicts()
    assert np.all(s[conflicts] == 0)
    assert np.all(s[~conflicts] >= SIMILARITY_FLOOR)


def testRampLoadsOurCsvs(instance, tmp_path):
    from common import buildinstance
    from common.runner import INPUT_FILENAMES

    writeRampDataset(instance, tmp_path)
    loaded = buildinstance.InputInstance(*(tmp_path / name for name in INPUT_FILENAMES))
    assert (loaded.np, loaded.nr) == (instance.numPapers, instance.numReviewers)
    assert sum(len(c) for c in loaded.constraint) == instance.conflicts().sum()
    assert sum(len(b) for b in loaded.bid) == int((instance.bids > 0).sum())


@pytest.mark.parametrize("run", [runDefault, runHotcrp, lambda i: runPlra(i, 0.5), lambda i: runPmq(i, 0.5),
                                 lambda i: runPme(i, 0.5), lambda i: runRamp(i, 0.5)])
def testMethodsRespectConstraints(instance, run):
    result = run(instance)
    x = result.x
    assert np.allclose(x.sum(axis=1), instance.ellp, atol=1e-6)
    assert np.all(x.sum(axis=0) <= instance.ellr + 1e-6)
    assert x.max() <= result.maxprob + 1e-6
    assert x[instance.conflicts()].sum() < 1e-6


def testHotcrpIsAFullMatchingNoBetterThanDefault(instance):
    hotcrp, default = runHotcrp(instance), runDefault(instance)
    assert set(np.unique(hotcrp.x)) <= {0.0, 1.0} and hotcrp.info["incompletePapers"] == 0
    s = feasibleSimilarity(instance)
    # Default maximizes total similarity; HotCRP minimizes rank cost plus a load-balancing cost.
    assert (s * hotcrp.x).sum() <= (s * default.x).sum() + 1e-6
    assert np.array_equal(runHotcrp(instance).x, hotcrp.x)  # fixed seed -> reproducible


@pytest.mark.skipif(not MILP_PYTHON.is_file(), reason=".venv-milp not set up")
def testMilpReturnsAValidMatching(instance):
    x = runMilp(instance, maxIter=2).x
    assert set(np.unique(x)) <= {0.0, 1.0}
    assert np.all(x.sum(axis=1) <= instance.ellp) and np.all(x.sum(axis=0) <= instance.ellr)
    assert x[instance.conflicts()].sum() == 0


def testDrawMetricsCountCoauthorsAndTwoCycles():
    similarity = np.ones((2, 3))
    inst = Instance("hand", "benchmark", "text", similarity, similarity, ellp=2, ellr=2,
                    region=np.array([0, 0, 1]),
                         seniority=np.array([0, 3, 0]), authors=[[0], [1]], coauthorPairs=[(1, 2)])
    assignment = np.array([[False, True, True],   # paper 0 (by r0): r1 and r2, coauthors
                           [True, False, True]])  # paper 1 (by r1): r0 -> with r1 on paper 0, a 2-cycle
    draws = DrawMetrics(inst)
    draws.add(assignment)
    out = draws.means()
    assert np.isnan(draws.standardErrors()["twoCyclesSe"])  # one draw: no Monte Carlo error
    assert out["coauthorCoReviews"] == 1
    assert out["twoCycles"] == 1
    assert out["regionDiversity"] == 1.0
    assert out["seniorCoverage"] == 0.5


def testReportOrdersMethodsAndShowsSeedIntervals(tmp_path):
    header = ["instance", "source", "similarityModel", "seed", "numPapers", "numReviewers", "method",
              "maxprob", "seconds", "draws"] + list(BENCHMARK_METRICS)
    rows = [["synthetic-text-" + str(seed), "synthetic", "text", seed, 2, 2, method, maxprob, 1, 1]
            + [value] * len(BENCHMARK_METRICS)
            for seed, value in [(0, 0.8), (1, 0.9)] for method, maxprob in [("PM-Q", 0.5), ("Default", 1.0)]]
    (tmp_path / "benchmark.csv").write_text("\n".join(",".join(map(str, r)) for r in [header] + rows) + "\n")
    report = buildReport(tmp_path)
    assert report.index("| Default |") < report.index("| PM-Q (Q=0.5) |")  # methods.METHODS order
    assert "0.85 ± " in report  # two seeds: mean ± 95% CI
    assert "## benchmark text (2 papers x 2 reviewers)" in report  # old `source` = synthetic rows


def testBenchmarkAndReportRunOnAnAdversarialInstance(tmp_path):
    """benchmark.runInstance fills the ring columns on an adversarial instance; report.py shows them."""
    import csv

    import benchmark
    from instances import generateAdversarial

    args = benchmark.parseArgs(["--quick", "--data", "adversarial", "--methods", "Default", "PLRA", "HotCRP",
                                "--maxprobs", "0.5", "--out", str(tmp_path)])
    instance = generateAdversarial(numPapers=16, numReviewers=12, numRings=1, seed=7)
    with open(tmp_path / "benchmark.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=benchmark.FIELDS, restval="")
        writer.writeheader()
        benchmark.runInstance(args, instance, writer)
    with open(tmp_path / "benchmark.csv") as handle:
        rows = list(csv.DictReader(handle))
    assert [r["method"] for r in rows] == ["Default", "PLRA", "HotCRP"]
    assert all(r["kind"] == "adversarial" and r["instance"] == "adversarial-7" and r["seed"] == "7" for r in rows)
    assert all(r["colluderMass"] != "" and r["ringHitProb"] != "" for r in rows)
    assert rows[1]["ringHitProbSe"] not in ("", "nan")  # PLRA: several BvN draws
    report = buildReport(tmp_path)
    assert "## adversarial (16 papers x 12 reviewers)" in report
    assert "colluderMass" in report and "ringHitProb" in report


def testReportOrdersKindsAndShowsRingColumnsOnlyWhereRecorded(tmp_path):
    header = ["instance", "kind", "similarityModel", "seed", "numPapers", "numReviewers", "method", "maxprob",
              "seconds", "draws"] + list(BENCHMARK_METRICS)
    ring = {"colluderMass", "ringHitProb"}
    noRings = ["" if k in ring else 0.9 for k in BENCHMARK_METRICS]
    rows = [["preflib1", "empirical", "bids", 0, 54, 31, "Default", 1.0, 1, 1] + noRings,
            ["benchmark-bids-0", "benchmark", "bids", 0, 2, 2, "Default", 1.0, 1, 1] + noRings,
            ["adversarial-0", "adversarial", "noise", 0, 2, 2, "Default", 1.0, 1, 1] + [0.9] * len(BENCHMARK_METRICS)]
    (tmp_path / "benchmark.csv").write_text("\n".join(",".join(map(str, r)) for r in [header] + rows) + "\n")
    report = buildReport(tmp_path)
    sections = report.split("\n## ")[2:]  # after the quality-loss section
    assert [s.split(" (")[0] for s in sections] == ["adversarial", "benchmark bids", "preflib1"]
    assert ["colluderMass" in s for s in sections] == [True, False, False]


def testBenchmarkRunsFirmOnItsOwnDraws(tmp_path):
    """FIRM rows: its own runs as draws, no rule broken in any, correlates blank, Q shown in the report."""
    import csv

    import benchmark
    from instances import generateAdversarial

    args = benchmark.parseArgs(["--quick", "--methods", "FIRM-PLRA", "FIRM-PM-Q", "--maxprobs", "0.5",
                                "--out", str(tmp_path)])
    instance = generateAdversarial(numPapers=12, numReviewers=16, numRings=1, seed=3)
    with open(tmp_path / "benchmark.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=benchmark.FIELDS, restval="")
        writer.writeheader()
        benchmark.runInstance(args, instance, writer)
    with open(tmp_path / "benchmark.csv") as handle:
        rows = list(csv.DictReader(handle))
    assert [r["method"] for r in rows] == ["FIRM-PLRA", "FIRM-PM-Q"]
    for row in rows:
        assert int(row["draws"]) == args.samples and row["firmC"] != ""
        assert float(row["coauthorCoReviews"]) == 0 and float(row["twoCycles"]) == 0  # hard rules
        assert float(row["seniorCoverage"]) == 1 and float(row["regionDiversity"]) == 1
        assert float(row["conflictMass"]) == 0 and abs(float(row["coverage"]) - 1) < 1e-9
        assert row["avgMaxProb"] == "" and row["ringHitProb"] != ""
    report = buildReport(tmp_path)
    assert "| FIRM-PLRA (Q=0.5) |" in report and "FIRM rows" in report


def testFirmDrawsAreKeyedOnTheInstance():
    """runFirmMethod with the same instance stream gives the same assignments (instances.instanceRng)."""
    from instances import generateBenchmark, instanceRng
    from methods import runFirmMethod

    instance = generateBenchmark("text", numPapers=20, numReviewers=30, seed=1)
    first, second = (runFirmMethod(instance, "FIRM-PLRA", 0.5, 3, instanceRng(0, instance.name))
                     for _ in range(2))
    assert all((a == b).all() for a, b in zip(first.assignments, second.assignments))
    assert np.allclose(first.x, np.mean(first.assignments, axis=0)) and first.x.max() <= 1
