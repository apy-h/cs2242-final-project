"""Tests sized to fit Gurobi's pip-bundled restricted license (<= 2000 vars / constraints)."""

import numpy as np
import pytest

from ramp import (Instance, buildSupport, defaultConfig, plraConfig, pmConfig, rampConfig, run,
                  sampleAssignment, solveFractional)
from ramp.pwl import QuadraticPerturbation, breakpoints, pwlEval
from ramp.toy import toyInstance


# ---------- PWL ----------

def testBreakpointsIncludeQ():
    assert np.allclose(breakpoints(0.9, 0.1), np.arange(10) * 0.1)
    assert np.isclose(breakpoints(0.95, 0.1)[-1], 0.95)


def testPwlInterpolatesAndUnderestimates():
    f = QuadraticPerturbation(0.1)
    grid = breakpoints(0.9, 0.1)
    assert np.allclose(pwlEval(f, 0.9, 0.1, grid), f(grid))
    xs = np.linspace(0, 0.9, 200)
    assert np.all(pwlEval(f, 0.9, 0.1, xs) <= f(xs) + 1e-12)  # chords lie below a concave f


# ---------- Sparsification ----------

def testSupportDropsConflictsAndAuthors():
    inst = toyInstance()
    inst.conflicts = np.array([[0, 0]])
    support = buildSupport(inst, kPaper=5, kRev=5)
    pairs = set(zip(support.edgePaper.tolist(), support.edgeRev.tolist()))
    assert (0, 0) not in pairs
    assert not pairs & {tuple(a) for a in inst.authorship.tolist()}
    # Every paper keeps at least its top-5.
    assert np.all(np.bincount(support.edgePaper, minlength=inst.numPapers) >= 5 - 2)


# ---------- Sampling (solver-free) ----------

def testSamplingPreservesMarginals():
    # 3 papers x 4 reviewers, each paper needs 2, each reviewer cap 2.
    sim = np.ones((3, 4))
    inst = Instance(sim, paperDemand=2, reviewerCap=2, regions=[0, 0, 1, 1], coauthorPairs=[(0, 1)])
    support = buildSupport(inst)
    x = np.full(support.numEdges, 0.5)  # paper sums = 2, reviewer loads = 1.5
    numSamples = 4000
    total = np.zeros(support.numEdges)
    for s in range(numSamples):
        assign = sampleAssignment(inst, support, x, attributeAware=True, seed=s)
        assert np.all(np.bincount(support.edgePaper, weights=assign) == 2)
        assert np.all(np.bincount(support.edgeRev, weights=assign) <= 2)
        total += assign
    assert np.allclose(total / numSamples, x, atol=0.04)


def testAttributeAwareSeparatesSimilarReviewers():
    # One paper, 2 slots, 4 reviewers at 0.5; reviewers (0,1) coauthors and (2,3) coauthors.
    inst = Instance(np.ones((1, 4)), paperDemand=2, reviewerCap=1, regions=[0, 0, 1, 1],
                    coauthorPairs=[(0, 1), (2, 3)])
    support = buildSupport(inst)
    x = np.full(4, 0.5)
    hits = {True: 0, False: 0}
    for aware in (True, False):
        for s in range(500):
            assign = sampleAssignment(inst, support, x, attributeAware=aware, seed=s)
            chosen = set(support.edgeRev[assign > 0].tolist())
            hits[aware] += chosen in ({0, 1}, {2, 3})
    assert hits[True] == 0
    assert hits[False] > 0


# ---------- Solver + pipeline ----------

@pytest.fixture(scope="module")
def inst():
    return toyInstance()


def testDefaultIsIntegralAndFeasible(inst):
    res = run(inst, defaultConfig(), seed=0)
    assert np.allclose(res.x, np.round(res.x))
    assert np.isclose(res.metrics["quality"], res.metrics["expectedQuality"])


def testMarginalsRespectQ(inst):
    for cfg in (plraConfig(0.6), pmConfig(0.6), rampConfig(0.6)):
        res = run(inst, cfg, seed=0)
        assert res.x.max() <= 0.6 + 1e-9
        assert np.allclose(np.bincount(res.support.edgePaper, weights=res.x), inst.paperDemand)


def testQualityOrdering(inst):
    default = run(inst, defaultConfig(), seed=0).metrics["expectedQuality"]
    plra = run(inst, plraConfig(0.5), seed=0).metrics["expectedQuality"]
    pm = run(inst, pmConfig(0.5), seed=0).metrics
    assert default >= plra - 1e-6 >= pm["expectedQuality"] - 2e-6
    assert pm["support"] >= run(inst, plraConfig(0.5), seed=0).metrics["support"]


def testPwlMatchesExactQp(inst):
    support = buildSupport(inst)
    pwl = solveFractional(inst, support, pmConfig(0.9, usePwl=True, pwlStep=0.05))
    qp = solveFractional(inst, support, pmConfig(0.9, usePwl=False))
    q = QuadraticPerturbation(0.1)
    exact = lambda x: support.edgeSim @ q(x)
    assert exact(pwl.x) >= exact(qp.x) * (1 - 1e-3)


def testSoftTermsMoveTheirTargets():
    inst = toyInstance(seed=2)  # 18 in-support 2-cycles, 32 coauthor rows
    support = buildSupport(inst)
    base = solveFractional(inst, support, pmConfig(0.9)).x

    def regionMass(x):
        # Sum over (p, g) of min(1, mass from region g) — the quantity O^div rewards.
        key = support.edgePaper * 10 + inst.regions[support.edgeRev]
        return np.minimum(1, np.bincount(key, weights=x)).sum()

    div = solveFractional(inst, support, rampConfig(0.9, lambdaDiv=1.0, lambdaCo=0, lambdaCyc=0)).x
    assert regionMass(div) >= regionMass(base) - 1e-6

    from ramp.solver import coauthorRows, cycleEdgePairs
    pairs = cycleEdgePairs(inst, support)
    assert pairs
    cyc = solveFractional(inst, support, rampConfig(0.9, lambdaDiv=0, lambdaCo=0, lambdaCyc=5.0)).x
    cross = lambda x: sum(x[a] * x[b] for a, b in pairs)
    assert cross(cyc) < cross(base)

    rows = coauthorRows(inst, support, bidsOnly=True)
    co = solveFractional(inst, support, rampConfig(0.9, lambdaDiv=0, lambdaCo=5.0, lambdaCyc=0)).x
    excess = lambda x: sum(max(1.0, x[r].sum()) for r in rows)
    assert excess(co) <= excess(base) + 1e-6


def testTwoCycleEnumeration():
    # r0 authored p0, r1 authored p1; r0 bids on p1, r1 bids on p0 -> one 2-cycle.
    inst = Instance(np.ones((2, 2)), authorship=[(0, 0), (1, 1)], positiveBids=[(1, 0), (0, 1)])
    assert inst.twoCycles() == [((0, 1), (1, 0))]
