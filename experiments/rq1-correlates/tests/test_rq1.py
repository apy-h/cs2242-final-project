import numpy as np
import pytest

from bvnSampler import BvnSampler
from desiderata import exactDesiderata, groupHitProbabilities, reviewerSetCollision, sampledDesiderata
from goodhart import runGoodhart
from pmBridge import pmCorrelates, runPm
from syntheticInstance import generateInstance, manipulationTrials


@pytest.fixture(scope="module")
def instance():
    return generateInstance(numPapers=30, numReviewers=18, numRings=3, seed=7)


def testRingsInflateReportedSimilarityAndZeroOwnPaper(instance):
    for paper, colluders in instance.ringPapers():
        assert instance.reportedSimilarity[paper, instance.authorOf[paper]] == 0.0
        assert instance.trueSimilarity[paper, instance.authorOf[paper]] == 0.0
        assert np.all(instance.reportedSimilarity[paper, colluders] == 1.0)
    assert len(instance.ringPapers()) == 9


def testManipulationTargetsAreHonestNonAuthors(instance):
    trials = manipulationTrials(instance, 20, np.random.default_rng(0))
    ring = instance.ringReviewers()
    for paper, reviewer in trials:
        assert reviewer not in ring and instance.authorOf[paper] != reviewer


def testCorrelatesMatchDefinitions(instance):
    x = runPm("PMQ", instance.reportedSimilarity, instance.ellp, instance.ellr, 0.5, 0.5)
    c = pmCorrelates(x, instance.ellp, instance.ellr)
    assert c["avgMaxProb"] == pytest.approx(x.max(axis=1).mean())
    assert c["supportSize"] == int((x >= 1e-6).sum())
    positive = x[x > 0]
    assert c["entropy"] == pytest.approx(-(positive * np.log(positive)).sum())
    assert c["l2Norm"] == pytest.approx(np.linalg.norm(x))


def testPmRespectsConstraints(instance):
    x = runPm("PLRA", instance.reportedSimilarity, instance.ellp, instance.ellr, 0.4)
    assert np.allclose(x.sum(axis=1), instance.ellp, atol=1e-6)
    assert np.all(x.sum(axis=0) <= instance.ellr + 1e-6)
    assert x.max() <= 0.4 + 1e-6


def testSamplerPreservesMarginalsAndLoads(instance):
    x = runPm("PMQ", instance.reportedSimilarity, instance.ellp, instance.ellr, 0.5, 0.5)
    sampler = BvnSampler(x, instance.ellr, 0.5)
    samples = sampler.sampleMany(400)
    assert np.all(samples.sum(axis=2) == instance.ellp)
    assert np.all(samples.sum(axis=1) <= instance.ellr)
    assert not np.any(samples & (sampler.quantized == 0))
    # 400 draws: each entry's standard error is at most 0.025.
    assert np.abs(samples.mean(axis=0) - x).max() < 0.12


def testExactDesiderataOnHandBuiltAssignment(instance):
    x = np.zeros((instance.numPapers, instance.numReviewers))
    paper, colluders = instance.ringPapers()[0]
    x[paper, colluders[0]] = 0.5
    x[paper, instance.authorOf[paper]] = 0.25
    out = exactDesiderata(instance, x, optimalTrueQuality=1.0)
    assert out["colluderMass"] == pytest.approx(0.5 / len(instance.ringPapers()))
    assert out["conflictMass"] == pytest.approx(0.25)


def testDeterministicSamplesCollideAlways(instance):
    x = runPm("PLRA", instance.reportedSimilarity, instance.ellp, instance.ellr, 1.0)
    samples = np.repeat((x > 0.5)[None], 5, axis=0)
    out = sampledDesiderata(instance, samples)
    assert out["reviewerSetCollision"] == pytest.approx(1.0)
    assert 0 < out["regionDiversity"] <= 1


@pytest.mark.parametrize("algorithm, key, better", [
    ("minL2", "l2Norm", -1), ("minAvgMaxProb", "avgMaxProb", -1), ("maxEntropy", "entropy", +1)])
def testGoodhartBeatsPmOnItsOwnCorrelate(instance, algorithm, key, better):
    s, maxprob = instance.reportedSimilarity, 0.5
    pm = runPm("PMQ", s, instance.ellp, instance.ellr, maxprob, 0.5)
    floor = (s * pm).sum() * (1 - 1e-7)
    x = runGoodhart(algorithm, s, instance.ellp, instance.ellr, maxprob, floor)
    assert (s * x).sum() >= floor - 1e-6
    ours, theirs = (pmCorrelates(y, instance.ellp, instance.ellr)[key] for y in (x, pm))
    assert better * (ours - theirs) >= -1e-3 * abs(theirs)  # entropy is piecewise-linear, so allow slack


def testConflictsAreEachAuthorsOwnPaper(instance):
    mask = instance.conflicts()
    papers = np.flatnonzero(instance.authorOf >= 0)
    assert mask.sum() == len(papers) and mask[papers, instance.authorOf[papers]].all()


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


def testRealTrialsAvoidConflictsAndUseDistinctReviewers():
    from realSweep import drawTrials

    rng = np.random.default_rng(0)
    similarity = rng.random((20, 15))
    conflicts = rng.random((20, 15)) < 0.2
    single, group = drawTrials(similarity, conflicts, 10, 10, 3, np.random.default_rng(1))
    for paper, reviewers in single + group:
        assert not conflicts[paper, reviewers].any()
    assert all(len(set(reviewers)) == 3 for _, reviewers in group)
