import numpy as np
import pytest

from perturbation import solvePmq
from pmBridge import runPm
from randomPerturbation import frontierAt, row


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
        name, kind, instance, ellp, ellr = "toy", "benchmark", "toy-0", 1, 1
        conflicts = np.zeros((2, 2), dtype=bool)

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


def testAttacksAvoidConflictsAndRingMembers():
    import randomPerturbation
    from instances import generateAdversarial

    instance = generateAdversarial(numPapers=16, numReviewers=12, numRings=1, seed=7)
    data = randomPerturbation.prepare(randomPerturbation.parseArgs(["--quick"]), instance)
    ring = instance.ringReviewers()
    assert data.name == "adversarial" and data.kind == "adversarial" and data.ringPapers
    for paper, reviewers in data.attacks:
        assert not data.conflicts[paper, reviewers].any() and not ring & set(reviewers)


@pytest.mark.parametrize("kind", ["adversarial", "benchmark"])
def testRunAndReportOnEveryKind(tmp_path, kind):
    """runDataset writes one row per arm with the shared dataset key; buildReport reads it."""
    import csv

    import randomPerturbation
    from instances import generateAdversarial, generateBenchmark

    args = randomPerturbation.parseArgs(["--quick", "--betas", "0.25", "1", "--qs", "0.5", "1",
                                         "--out", str(tmp_path)])
    instance = (generateAdversarial(numPapers=16, numReviewers=12, numRings=1, seed=7) if kind == "adversarial"
                else generateBenchmark("bids", numPapers=16, numReviewers=12, seed=7))
    with open(tmp_path / "rq3c.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=randomPerturbation.FIELDS)
        writer.writeheader()
        randomPerturbation.runDataset(args, randomPerturbation.prepare(args, instance), writer)
    with open(tmp_path / "rq3c.csv") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == len(args.qs) + len(args.betas) + 3   # + random beta, A_mix, per-pair beta
    key = "adversarial" if kind == "adversarial" else "benchmark bids"
    assert all(r["dataset"] == key and r["kind"] == kind for r in rows)
    assert all((r["ringHitProb"] not in ("", "nan")) == (kind == "adversarial") for r in rows)
    report = randomPerturbation.buildReport(tmp_path)
    assert "Random arms vs the deterministic frontiers" in report
