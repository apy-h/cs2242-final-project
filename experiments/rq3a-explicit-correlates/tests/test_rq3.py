import numpy as np
import pytest

from analyzeFrontier import interpolate
from figureStyle import instanceDataset
from explicitCorrelates import FLOW_BINARY, METHODS, correlateValue, solveExplicit

pytestmark = pytest.mark.skipif(not FLOW_BINARY.is_file(),
                                reason="run `make -C experiments/rq3a-explicit-correlates` first")


@pytest.fixture(scope="module")
def problem():
    rng = np.random.default_rng(1)
    similarity = rng.random((30, 18))
    conflicts = np.zeros(similarity.shape, dtype=bool)
    conflicts[np.arange(8), np.arange(8)] = True
    return similarity, conflicts


@pytest.mark.parametrize("correlate", ["l2", "entropy", "support"])
@pytest.mark.parametrize("lam", [0.1, 0.4])
def testPwlAndFlowSolveTheSameDiscretizedProblem(problem, correlate, lam):
    similarity, conflicts = problem
    pwl = solveExplicit(correlate, similarity, 3, 6, 0.8, lam, "pwl", conflicts)[1]["objective"]
    flow = solveExplicit(correlate, similarity, 3, 6, 0.8, lam, "flow", conflicts)[1]["objective"]
    exact = solveExplicit(correlate, similarity, 3, 6, 0.8, lam, "exact", conflicts)[1]["objective"]
    assert flow == pytest.approx(pwl, rel=1e-6)
    assert exact >= pwl - 1e-6 * abs(pwl)


@pytest.mark.parametrize("correlate, method", [(c, m) for c, ms in METHODS.items() for m in ms])
def testSolutionsAreFeasible(problem, correlate, method):
    similarity, conflicts = problem
    x, _ = solveExplicit(correlate, similarity, 3, 6, 0.8, 0.3, method, conflicts)
    assert np.allclose(x.sum(axis=1), 3, atol=1e-6)
    assert np.all(x.sum(axis=0) <= 6 + 1e-6)
    assert x.max() <= 0.8 + 1e-6 and x.min() >= -1e-9
    assert x[conflicts].sum() < 1e-6


def testLargerLambdaImprovesTheCorrelate(problem):
    similarity, conflicts = problem
    for correlate, methods in METHODS.items():
        low, high = (solveExplicit(correlate, similarity, 3, 6, 1.0, lam, methods[0], conflicts)[0]
                     for lam in (0.01, 1.0))
        assert correlateValue(correlate, high) >= correlateValue(correlate, low) - 1e-6
        assert (similarity * high).sum() <= (similarity * low).sum() + 1e-6


def testCorrelateValuesMatchPmDefinitions():
    x = np.array([[0.5, 0.5, 0.0], [1.0, 0.05, 0.95]])
    assert correlateValue("avgMaxProb", x) == pytest.approx(-(0.5 + 1.0))
    assert correlateValue("l2", x) == pytest.approx(-(0.25 + 0.25 + 1 + 0.0025 + 0.9025))
    assert correlateValue("support", x) == pytest.approx(4.5)  # four pairs >= 0.1, one at half
    assert correlateValue("entropy", x) == pytest.approx(-(2 * 0.5 * np.log(0.5) + 0.05 * np.log(0.05)
                                                          + 0.95 * np.log(0.95)))


def testInterpolateOnlyInsideTheFrontier():
    points = [(0.8, 1.0), (0.9, 0.0)]
    assert interpolate(points, 0.85) == pytest.approx(0.5)
    assert np.isnan(interpolate(points, 0.95))


@pytest.mark.parametrize("kind", ["adversarial", "benchmark"])
def testFrontierAndReportRunOnEveryKind(tmp_path, kind):
    """frontier.runInstance writes one row per configuration with the kind's desiderata; the analyzer reads it."""
    import csv

    import analyzeFrontier
    import frontier
    from instances import generateAdversarial, generateBenchmark
    from reporting import writeConfig

    args = frontier.parseArgs(["--data", kind, "--quick", "--plra-maxprobs", "0.5", "1", "--betas", "0.5",
                               "--alphas", "1", "--correlates", "avgMaxProb", "entropy", "--out", str(tmp_path)])
    instance = (generateAdversarial(numPapers=16, numReviewers=12, numRings=1, seed=7) if kind == "adversarial"
                else generateBenchmark("bids", numPapers=16, numReviewers=12, seed=7))
    writeConfig(args)
    with open(tmp_path / "frontier.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=frontier.FIELDS, restval="")
        writer.writeheader()
        frontier.runInstance(args, instance, writer)
    with open(tmp_path / "frontier.csv") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == len(frontier.configs(args))
    assert all(r["groupHitProb"] != "" and r["regionDiversity"] != "" for r in rows)
    assert all((r["ringHitProb"] != "") == (kind == "adversarial") for r in rows)
    report = analyzeFrontier.buildReport(tmp_path)
    assert f"{kind} instances" in report and ("ringHitProb" in report) == (kind == "adversarial")


def testApproximationReadsTheSuite():
    """approximation.py builds its instances from instances.suite and names them in the shared data order."""
    import approximation

    args = approximation.parseArgs(["--data", "benchmark", "empirical", "--seeds", "1",
                                    "--datasets", "preflib1"])
    names = [instanceDataset(i) for i in approximation.instances(args)]
    assert names == ["benchmark text", "benchmark bids", "benchmark mixed", "preflib1"]

