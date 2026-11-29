import numpy as np
import pytest

from quantization import quantize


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


@pytest.mark.parametrize("kind", ["adversarial", "benchmark"])
def testEvaluateInstanceRunsOnTinyInstances(tmp_path, kind):
    """One row per (input, method) with quality and robustness; ring desiderata only on adversarial."""
    import csv

    import quantization
    from instances import generateAdversarial, generateBenchmark

    args = quantization.parseArgs(["--quick", "--schemes", "uniform", "--maxprobs", "0.5", "--out", str(tmp_path)])
    args.levels, args.samples, args.trials = [2], 10, 1  # smaller than --quick's
    instance = (generateAdversarial(numPapers=16, numReviewers=12, numRings=1, seed=7) if kind == "adversarial"
                else generateBenchmark("text", numPapers=16, numReviewers=12, seed=7))
    rows = list(quantization.evaluateInstance(args, instance))
    assert len(rows) == 2 * 2  # (k = 2, continuous) x (Default, PM-Q)
    assert {r["dataset"] for r in rows} == {"adversarial" if kind == "adversarial" else "benchmark text"}
    assert all(0 < r["trueQuality"] <= 1 + 1e-6 and r["conflictMass"] < 1e-6 for r in rows)
    assert all(r["regionDiversity"] != "" and r["manipulationGain"] != "" for r in rows)
    assert all((r["ringHitProb"] != "") == (kind == "adversarial") for r in rows)
    with open(tmp_path / "quantization.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=quantization.FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    report = quantization.buildReport(tmp_path)
    assert ("ringHitProb" in report) == (kind == "adversarial")
