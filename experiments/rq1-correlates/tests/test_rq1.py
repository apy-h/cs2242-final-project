import numpy as np
import pytest

from evaluation import exactDesiderata, sampledDesiderata
from goodhart import runGoodhart
from pmBridge import pmCorrelates, runPm
from sweepSetup import goodhartFloor
from instances import generateAdversarial


@pytest.fixture(scope="module")
def instance():
    return generateAdversarial(numPapers=30, numReviewers=18, numRings=3, seed=7)


def testRingsInflateObservedSimilarityAndZeroOwnPaper(instance):
    for (paper, author), (_, colluders) in zip(instance.ringPaperAuthors, instance.ringPapers()):
        assert instance.similarity[paper, author] == 0.0 and instance.trueSimilarity[paper, author] == 0.0
        assert np.all(instance.similarity[paper, colluders] == 1.0)
        assert instance.authors[paper] == [author]  # ring papers keep their one ring author
    assert len(instance.ringPapers()) == 9


def testExactDesiderataOnHandBuiltAssignment(instance):
    x = np.zeros((instance.numPapers, instance.numReviewers))
    paper, colluders = instance.ringPapers()[0]
    x[paper, colluders[0]] = 0.5
    x[paper, instance.ringPaperAuthors[0][1]] = 0.25
    out = exactDesiderata(instance, x, bestTrueQuality=1.0)
    assert out["colluderMass"] == pytest.approx(0.5 / len(instance.ringPapers()))
    assert out["conflictMass"] == pytest.approx(0.25)


def testDeterministicSamplesCollideAlways(instance):
    x = runPm("PLRA", instance.similarity, instance.ellp, instance.ellr, 1.0)
    samples = np.repeat((x > 0.5)[None], 5, axis=0)
    out = sampledDesiderata(instance, samples)
    assert out["reviewerSetCollision"] == pytest.approx(1.0)
    assert 0 < out["regionDiversity"] <= 1


@pytest.mark.parametrize("algorithm, key, better", [
    ("minL2", "l2Norm", -1), ("minAvgMaxProb", "avgMaxProb", -1), ("maxEntropy", "entropy", +1)])
def testGoodhartBeatsPmOnItsOwnCorrelate(instance, algorithm, key, better):
    """
    On PM's own feasible set (no pair forbidden), the program does at least as well as PM on its correlate.
    Forbidding conflicted pairs would shrink the program's feasible set below PM's, which on this tiny
    instance can leave PM ahead; that is tested separately below.
    """
    s, maxprob = instance.similarity, 0.5
    pm = runPm("PMQ", s, instance.ellp, instance.ellr, maxprob, 0.5)
    floor = goodhartFloor(1.0, (s * pm).sum())
    x = runGoodhart(algorithm, s, instance.ellp, instance.ellr, maxprob, floor)
    assert (s * x).sum() >= floor - 1e-6
    ours, theirs = (pmCorrelates(y, instance.ellp, instance.ellr)[key] for y in (x, pm))
    assert better * (ours - theirs) >= -1e-3 * abs(theirs)  # entropy is piecewise-linear, so allow slack


@pytest.mark.parametrize("algorithm", ["minL2", "minAvgMaxProb", "maxEntropy"])
def testGoodhartForbidsConflictedPairs(instance, algorithm):
    """As in the sweep: PM on the conflict-zeroed similarity sets the floor; the program forbids conflicts."""
    conflicts = instance.conflicts()
    s = np.where(conflicts, 0.0, instance.similarity)
    pm = runPm("PMQ", s, instance.ellp, instance.ellr, 0.5, 0.5)
    x = runGoodhart(algorithm, s, instance.ellp, instance.ellr, 0.5, goodhartFloor(1.0, (s * pm).sum()), conflicts)
    assert x[conflicts].sum() == 0


def testConflictsAreEachAuthorsOwnPaper(instance):
    mask = instance.conflicts()
    assert mask.sum() == sum(len(w) for w in instance.authors)
    assert all(mask[p, w].all() for p, w in enumerate(instance.authors))
    assert sum(len(w) for w in instance.authors) > len(instance.ringPapers())  # plus synthetic authors


def testSeniorityLevelsAreUniform(instance):
    assert set(np.unique(instance.seniority)) <= {0, 1, 2, 3}


def testEmpiricalTrialsAvoidConflictsAndUseDistinctReviewers():
    from attackTrials import drawTrials

    rng = np.random.default_rng(0)
    similarity = rng.random((20, 15))
    conflicts = rng.random((20, 15)) < 0.2
    single, group = drawTrials(similarity, conflicts, 10, 10, 3, np.random.default_rng(1))
    for paper, reviewers in single + group:
        assert not conflicts[paper, reviewers].any()
    assert all(len(set(reviewers)) == 3 for _, reviewers in group)


@pytest.mark.parametrize("kind", ["adversarial", "benchmark"])
def testSweepAndReportRunOnEveryKind(tmp_path, kind):
    """sweep.runInstance writes one row per configuration with the kind's desiderata; analyze reads it."""
    import csv

    import analyze
    import sweep
    from instances import generateBenchmark
    from reporting import writeConfig

    args = sweep.parseArgs(["--data", kind, "--quick", "--goodhart", "--betas", "0.5", "--alphas", "1",
                             "--out", str(tmp_path)])
    instance = (generateAdversarial(numPapers=16, numReviewers=12, numRings=1, seed=7) if kind == "adversarial"
                else generateBenchmark("bids", numPapers=16, numReviewers=12, seed=7))
    writeConfig(args)
    with open(tmp_path / "assignments.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=sweep.FIELDS, restval="")
        writer.writeheader()
        sweep.runInstance(args, instance, writer)
    with open(tmp_path / "assignments.csv") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == len(args.maxprobs) * (1 + len(args.betas) + len(args.alphas))
    assert all(r["groupHitProb"] != "" and r["regionDiversity"] != "" for r in rows)
    assert all((r["ringHitProb"] != "") == (kind == "adversarial") for r in rows)
    report = analyze.buildReport(tmp_path)
    assert f"{kind} instances" in report and ("ringHitProb" in report) == (kind == "adversarial")
