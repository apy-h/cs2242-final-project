import numpy as np
import pytest

from instances import attachMetadata, generateBenchmark, loadEmpiricalInstance
from assignmentMetrics import isSenior
from firm import listAccepted, pivotalSample, runFirm, twoCyclePairs
from rules import ruleViolations
from run import pairMasses, rejectionBound
from marginals import autoC, solveMarginals


@pytest.fixture(scope="module")
def instance():
    return generateBenchmark("text", numPapers=120, numReviewers=132, seed=4, numRegions=8)


def testAutoCKeepsCUnlessPapersLackReviewers(instance):
    assert autoC(instance, 4, 0.5) == 4
    preflib1 = attachMetadata(loadEmpiricalInstance("preflib1"), seed=0, numRegions=8)
    assert autoC(preflib1, 4, 0.5) == 4
    # PrefLib 2: 24 reviewers, so with author conflicts some paper has < 24 = ellp * c / Q0 eligible.
    preflib2 = attachMetadata(loadEmpiricalInstance("preflib2"), seed=0, numRegions=8)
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
def testStep1HasFirmsRows(instance, objective):
    x, _ = solveMarginals(instance, objective, q=0.125, rho=0.5)
    assert x.max() <= 0.125 + 1e-6
    assert np.allclose(x.sum(axis=1), instance.ellp, atol=1e-5)
    assert np.all(x.sum(axis=0) <= 0.5 * instance.ellr + 1e-5)
    assert np.all(x[:, isSenior(instance.seniority)].sum(axis=1) >= 1 - 1e-5)
    for g in range(instance.numRegions):
        assert np.all(x[:, instance.region == g].sum(axis=1) <= 1 + 1e-5)
    assert x[instance.conflicts()].sum() < 1e-6


def testPipelineOutputObeysEveryRuleAndUsesOnlyListedPairs(instance):
    x, _ = solveMarginals(instance, "PLRA", q=0.125, rho=0.5)
    assignment, info = runFirm(instance, x, 4, np.random.default_rng(1))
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


def testRejectionBoundMatchesKnownValues():
    assert rejectionBound(4, 3, 8) == pytest.approx(0.9216, abs=1e-4)  # gamma >= 0.9216 at c = 4
    assert rejectionBound(3, 3, 8) == pytest.approx(0.7624, abs=1e-4)


def testPairMassesCountEachPatternOnce(instance):
    x = np.zeros((instance.numPapers, instance.numReviewers))
    p1, p2 = [p for p in range(instance.numPapers) if instance.authors[p]][:2]
    r1, r2 = instance.authors[p1][0], instance.authors[p2][0]
    x[p2, r1], x[p1, r2] = 0.5, 0.25
    assert pairMasses(instance, x)[0] == pytest.approx(0.125)


# Fingerprints of FIRM's first three runs on two quick instances, recorded before the optional hooks
# (sampler, minLength, onList, onGraph) were added to firm.py: with their defaults, FIRM must be unchanged.
GOLDEN = {"adversarial": [("c6170afedc22182b", 1, 40, 360), ("cd5398f7036f5973", 1, 40, 360),
                          ("88e1925922231356", 1, 40, 360)],
          "benchmark": [("625fe70fe5e79d2c", 1, 40, 360), ("0081b9866506bb42", 1, 40, 360),
                        ("9db6651ef42095e8", 1, 40, 360)]}


@pytest.mark.parametrize("kind", sorted(GOLDEN))
def testHooksLeaveFirmUnchanged(kind):
    import hashlib

    from instances import instanceRng, suite
    from marginals import autoRho

    inst = next(iter(suite(kind, quick=True)))
    c = autoC(inst, 4, 0.5)
    x, _ = solveMarginals(inst, "PLRA", 0.5 / c, autoRho(inst, 0.5))
    rng, seen, graphs = instanceRng(0, inst.name), [], []
    for expected in GOLDEN[kind]:
        assignment, info = runFirm(inst, x, c, rng, onList=lambda p, r, reason: seen.append(reason),
                                   onGraph=graphs.append)
        digest = hashlib.sha256(np.packbits(assignment).tobytes()).hexdigest()[:16]
        assert (digest, info["graphs"], int(info["listAttempts"].sum()), info["variables"]) == expected
    assert len(seen) == sum(e[2] for e in GOLDEN[kind]) and len(graphs) == len(GOLDEN[kind])
    assert all(g["constraints"] > 0 for g in graphs)


def testIndependentSamplerAndLengthTest():
    from firm import LIST_FAILURES, independentSample, listRejection

    rng = np.random.default_rng(1)
    pi = np.array([0.2, 0.5, 0.9, 0.0])
    counts = np.zeros(4)
    for _ in range(20000):
        counts[independentSample(pi, rng)] += 1
    assert np.allclose(counts / 20000, pi, atol=0.015)
    inst = generateBenchmark("text", numPapers=20, numReviewers=40, seed=0, numRegions=8)
    assert listRejection(inst, np.array([0, 1]), minLength=3) == "tooShort"
    assert listRejection(inst, np.array([], dtype=int)) in LIST_FAILURES
