"""
Taylor (2008), "On the Optimal Assignment of Conference Papers to Reviewers": the deterministic LP
used as the Default baseline.

    maximize a^T b  s.t.  N_p b <= c_p,  N_r b <= c_r,  0 <= b <= 1        (Eq. 3-4)

over the edges of the affinity graph. K = (N_p; N_r; I; -I) is totally unimodular and d is integral,
so every vertex is 0/1; a simplex solver returns a vertex, hence a binary assignment.
"""

import time
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog


@dataclass
class Assignment:
    B: np.ndarray               # (P x R) 0/1 assignment matrix
    edgePaper: np.ndarray       # LP edges: A_ij > 0 and not fixed, row-major
    edgeRev: np.ndarray
    edgeAffinity: np.ndarray
    b: np.ndarray               # 0/1 per edge
    totalAffinity: float        # a^T b (original a, without the Sec. 2.2 noise)
    maxAffinity: float          # Sec. 2.1: every paper gets its c_p favourite reviewers
    reviewsPerPaper: np.ndarray # row sums of B (Sec. 2.1: papers may be under-assigned)
    loadPerReviewer: np.ndarray # column sums of B
    paperCap: np.ndarray
    solveTime: float

    @property
    def incompletePapers(self):
        return np.flatnonzero(self.reviewsPerPaper < self.paperCap)


def _capVector(cap, n, name):
    """Sec. 2.3: a cap may be a scalar or a per-paper / per-reviewer vector; must be integral (TU)."""
    vec = np.broadcast_to(np.asarray(cap, dtype=np.float64), (n,)).copy()
    if np.any(vec < 0) or not np.allclose(vec, np.round(vec)):
        raise ValueError(f"{name} must be non-negative integers")
    return np.round(vec)


def nodeEdgeMatrices(edgePaper, edgeRev, numPapers, numReviewers):
    """Eq. (2): N_p (P x E) and N_r (R x E), with a 1 where edge j touches the node."""
    numEdges = len(edgePaper)
    cols, ones = np.arange(numEdges), np.ones(numEdges)
    nPaper = sp.csr_matrix((ones, (edgePaper, cols)), shape=(numPapers, numEdges))
    nRev = sp.csr_matrix((ones, (edgeRev, cols)), shape=(numReviewers, numEdges))
    return nPaper, nRev


def optimalAssignment(affinity, paperCap, reviewerCap, fixed=(), rho=0.0, seed=None, exactDemand=False):
    """
    affinity:    (P x R) matrix A; only A_ij > 0 are edges (Sec. 2.3: zero removes the edge).
    paperCap:    c_p, scalar or length-P (max reviewers per paper).
    reviewerCap: c_r, scalar or length-R (max papers per reviewer).
    fixed:       Sec. 2.3 manual assignments (p, r); they are taken out of the LP and the caps reduced.
    rho:         Sec. 2.2 tie-breaking noise a + rho * delta, delta ~ U[0, 1]; needs rho * sum(c_p) < 1.
                 Not required with a simplex solver, which never stops inside a facet.
    exactDemand: require N_p b = c_p instead of <= (RAMP's Eq. 2), for like-for-like comparisons.
    """
    A = np.asarray(affinity, dtype=np.float64)
    numPapers, numReviewers = A.shape
    paperCap = _capVector(paperCap, numPapers, "paperCap")
    reviewerCap = _capVector(reviewerCap, numReviewers, "reviewerCap")

    # Sec. 2.3: manual assignments consume capacity and leave the optimisation.
    B = np.zeros((numPapers, numReviewers), dtype=np.int8)
    for p, r in fixed:
        B[p, r] = 1
    remPaper = paperCap - B.sum(axis=1)
    remRev = reviewerCap - B.sum(axis=0)
    if np.any(remPaper < 0) or np.any(remRev < 0):
        raise ValueError("fixed assignments exceed a paper or reviewer cap")

    edgePaper, edgeRev = np.nonzero((A > 0) & (B == 0))
    edgeAffinity = A[edgePaper, edgeRev]
    a = edgeAffinity
    if rho > 0:
        if rho * paperCap.sum() >= 1:
            raise ValueError("Sec. 2.2 requires rho * (c_p n_p) < 1")
        a = a + rho * np.random.default_rng(seed).random(len(a))

    nPaper, nRev = nodeEdgeMatrices(edgePaper, edgeRev, numPapers, numReviewers)
    if exactDemand:
        aUb, bUb, aEq, bEq = nRev, remRev, nPaper, remPaper
    else:
        aUb, bUb, aEq, bEq = sp.vstack([nPaper, nRev]).tocsr(), np.concatenate([remPaper, remRev]), None, None

    t0 = time.perf_counter()
    res = linprog(-a, A_ub=aUb, b_ub=bUb, A_eq=aEq, b_eq=bEq, bounds=(0, 1), method="highs-ds")
    solveTime = time.perf_counter() - t0
    if res.status != 0:
        raise RuntimeError(f"LP failed: {res.message}")

    b = np.rint(res.x).astype(np.int8)
    if not np.allclose(res.x, b, atol=1e-6):
        raise RuntimeError("LP returned a fractional vertex; constraints are not TU (non-integral caps?)")
    B[edgePaper, edgeRev] = b

    positive = np.where(A > 0, A, 0.0)
    topSorted = -np.sort(-positive, axis=1)
    maxAffinity = sum(topSorted[p, :int(paperCap[p])].sum() for p in range(numPapers))

    return Assignment(B, edgePaper, edgeRev, edgeAffinity, b, float((A * B).sum()), float(maxAffinity),
                      B.sum(axis=1), B.sum(axis=0), paperCap, solveTime)
