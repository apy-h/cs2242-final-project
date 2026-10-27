import itertools
import math

import numpy as np
import pytest

from hotcrp import HotcrpCosts, autoassign, preferenceIndex


def bruteForceRoundCost(preference, count):
    """Enumerate every assignment allowed in round 1: max #assignments first, then min cost."""
    numPapers, numReviewers = preference.shape
    prefIndex, bound = preferenceIndex(preference, np.zeros_like(preference))
    prefCost = (prefIndex * 60) // bound
    cap = math.ceil(numPapers * count / numReviewers)
    options = [s for k in range(count + 1) for s in itertools.combinations(range(numReviewers), k)]
    best = None
    for choice in itertools.product(options, repeat=numPapers):
        load = np.zeros(numReviewers, dtype=int)
        for revs in choice:
            load[list(revs)] += 1
        if np.any(load > cap):
            continue
        cost = sum(prefCost[p, r] for p, revs in enumerate(choice) for r in revs)
        cost += sum(100 * i for n in load for i in range(n))
        key = (-int(load.sum()), cost)
        best = key if best is None or key < best else best
    return -best[0], best[1]


@pytest.mark.parametrize("seed", range(4))
def testMatchesBruteForce(seed):
    pref = np.random.default_rng(seed).integers(-20, 21, size=(4, 3)).astype(float)
    out = autoassign(pref, count=2)
    numAssigned, cost = bruteForceRoundCost(pref, 2)
    assert out.rounds == 1
    assert out.B.sum() == numAssigned
    assert out.roundCosts[0] == cost


def testFeasibleAndRespectsConflictsAndMaxLoad():
    rng = np.random.default_rng(1)
    pref = rng.integers(-100, 101, size=(30, 12)).astype(float)
    conflicts = rng.random((30, 12)) < 0.1
    out = autoassign(pref, count=3, conflicts=conflicts, maxLoad=9)
    assert set(np.unique(out.B)) <= {0, 1}
    assert np.all(out.B[conflicts] == 0)
    assert np.all(out.reviewsPerPaper <= 3) and np.all(out.loadPerReviewer <= 9)
    assert len(out.incompletePapers) == 0


def testFollowsPreferenceRanks():
    # Reviewer 0 prefers paper 0, reviewer 1 prefers paper 1.
    out = autoassign([[10, -5], [-5, 10]], count=1)
    assert out.B.tolist() == [[1, 0], [0, 1]]


def testBalancesLoadDespiteOneFavourite():
    # Every reviewer ranks the papers identically, so preferences can't separate them; the
    # increasing assignment cost and the round-1 cap ceil(P*K/R) = 2 spread the load evenly.
    pref = np.tile(np.arange(6, 0, -1, dtype=float)[:, None], (1, 3))
    out = autoassign(pref, count=1)
    assert out.loadPerReviewer.tolist() == [2, 2, 2]


def testOnlyRanksMatter():
    pref = np.random.default_rng(3).normal(size=(10, 6))
    pref[pref == 0] = 0.1
    a = autoassign(pref, count=2)
    b = autoassign(np.exp(pref) * 50, count=2)  # strictly increasing transform, no zeros
    assert np.array_equal(a.B, b.B)


def testTopicScoreFillsMissingPreferences():
    # No preferences at all: topic scores decide.
    topic = np.array([[90.0, 10.0], [10.0, 90.0]])
    out = autoassign(np.zeros((2, 2)), count=1, topicScore=topic)
    assert out.B.tolist() == [[1, 0], [0, 1]]


def testAvoidPairsAreNeverCoassigned():
    # Reviewers 0 and 1 are everyone's favourites, but must not share a paper.
    pref = np.array([[50, 50, 1, 1]] * 4, dtype=float)
    out = autoassign(pref, count=2, avoidPairs=[(0, 1)])
    assert not np.any((out.B[:, 0] == 1) & (out.B[:, 1] == 1))
    assert len(out.incompletePapers) == 0


def testExpertiseGadgetPrefersExperts():
    # Same preferences everywhere; reviewer 2 claims X expertise on paper 0.
    pref = np.ones((2, 3))
    expertise = np.full((2, 3), np.nan)
    expertise[0, 2] = 2
    out = autoassign(pref, count=1, expertise=expertise, expertiseGadget=True)
    assert out.B[0, 2] == 1


def testTieBreakingIsSeededAndCostNeutral():
    pref = np.ones((8, 8))
    unseeded = [autoassign(pref, count=2).B for _ in range(2)]
    assert np.array_equal(*unseeded)
    seeded = [autoassign(pref, count=2, seed=s) for s in range(6)]
    assert len({o.B.tobytes() for o in seeded}) > 1
    assert len({o.roundCosts[0] for o in seeded}) == 1


def testPreferenceCostTruncates():
    # (int)(pref_index * 60 / bound): 5 rank groups -> costs 0, 12, 24, 36, 48.
    pref = np.arange(5, 0, -1, dtype=float)[:, None]
    prefIndex, bound = preferenceIndex(pref, np.zeros_like(pref))
    assert ((prefIndex[:, 0] * HotcrpCosts().preferenceCost) // bound[0]).tolist() == [0, 12, 24, 36, 48]
