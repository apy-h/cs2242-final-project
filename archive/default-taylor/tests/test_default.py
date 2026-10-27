import numpy as np
import pytest
from scipy.optimize import LinearConstraint, milp

from default import nodeEdgeMatrices, optimalAssignment


def randomAffinity(seed, numPapers=30, numReviewers=20, density=0.4):
    rng = np.random.default_rng(seed)
    return rng.random((numPapers, numReviewers)) * (rng.random((numPapers, numReviewers)) < density)


def integerOptimum(A, paperCap, reviewerCap, exactDemand=False):
    """Brute-force reference: the same problem as a 0/1 MILP."""
    edgePaper, edgeRev = np.nonzero(A > 0)
    nPaper, nRev = nodeEdgeMatrices(edgePaper, edgeRev, *A.shape)
    lo = paperCap if exactDemand else 0
    cons = [LinearConstraint(nPaper, lo, paperCap), LinearConstraint(nRev, 0, reviewerCap)]
    res = milp(-A[edgePaper, edgeRev], constraints=cons, integrality=np.ones(len(edgePaper)), bounds=(0, 1))
    return -res.fun


@pytest.mark.parametrize("seed", range(5))
def testBinaryFeasibleAndOptimal(seed):
    A = randomAffinity(seed)
    out = optimalAssignment(A, paperCap=3, reviewerCap=4)
    assert set(np.unique(out.B)) <= {0, 1}
    assert np.all(out.reviewsPerPaper <= 3) and np.all(out.loadPerReviewer <= 4)
    assert np.all(out.B[A <= 0] == 0)  # no edge, no assignment
    assert np.isclose(out.totalAffinity, integerOptimum(A, 3, 4))  # TU: LP optimum = IP optimum
    assert out.totalAffinity <= out.maxAffinity + 1e-9


def testHandExample():
    # Greedy would take (0,0)=3 and leave paper 1 empty; the optimum is (0,1)+(1,0) = 4.
    out = optimalAssignment([[3, 2], [2, 0]], paperCap=1, reviewerCap=1)
    assert out.B.tolist() == [[0, 1], [1, 0]]
    assert out.totalAffinity == 4


def testTiesStayIntegralAndDeterministic():
    # Sec. 2.2: equal affinities create tied optima; simplex still returns a 0/1 vertex.
    A = np.ones((12, 9))
    first = optimalAssignment(A, paperCap=3, reviewerCap=4)
    assert set(np.unique(first.B)) <= {0, 1}
    assert first.B.sum() == min(12 * 3, 9 * 4)  # Sec. 2.1 bound min(n_p c_p, n_r c_r)
    assert np.array_equal(first.B, optimalAssignment(A, paperCap=3, reviewerCap=4).B)


def testNoiseKeepsOptimumAndChecksRho():
    A = np.round(randomAffinity(1) * 5)  # integral scores, as in Sec. 2.2
    plain = optimalAssignment(A, 3, 4)
    noisy = optimalAssignment(A, 3, 4, rho=0.9 / (3 * A.shape[0]), seed=0)
    assert np.isclose(noisy.totalAffinity, plain.totalAffinity)
    with pytest.raises(ValueError):
        optimalAssignment(A, 3, 4, rho=1.0 / (3 * A.shape[0]))


def testVectorCapsAndFixedAssignments():
    A = randomAffinity(2)
    reviewerCap = np.full(A.shape[1], 4)
    reviewerCap[0] = 1
    out = optimalAssignment(A, paperCap=3, reviewerCap=reviewerCap, fixed=[(0, 0), (5, 1)])
    assert out.B[0, 0] == 1 and out.B[5, 1] == 1
    assert out.loadPerReviewer[0] == 1  # the fixed assignment used reviewer 0's only slot
    assert np.all(out.loadPerReviewer <= reviewerCap) and np.all(out.reviewsPerPaper <= 3)


def testExactDemand():
    A = randomAffinity(3, density=0.8)
    out = optimalAssignment(A, paperCap=3, reviewerCap=6, exactDemand=True)
    assert np.all(out.reviewsPerPaper == 3)
    assert len(out.incompletePapers) == 0
    assert np.isclose(out.totalAffinity, integerOptimum(A, 3, 6, exactDemand=True))
