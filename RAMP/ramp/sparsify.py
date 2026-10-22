"""Section 3.4: restrict the LP to top-K candidate pairs per paper and per reviewer."""

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp


@dataclass
class Support:
    """Candidate edges (p, r) that get an x variable. Arrays are aligned by edge index."""
    edgePaper: np.ndarray
    edgeRev: np.ndarray
    edgeSim: np.ndarray
    numPapers: int
    numReviewers: int

    @property
    def numEdges(self):
        return len(self.edgePaper)

    def edgeIndex(self):
        """Lookup (p, r) -> edge index."""
        return {(int(p), int(r)): e for e, (p, r) in enumerate(zip(self.edgePaper, self.edgeRev))}


def _topKRows(mat, k):
    """Linear indices (row * numCols + col) of the top-k nonnegative entries in each row."""
    numRows, numCols = mat.shape
    keep = []
    if sp.issparse(mat):
        mat = sp.csr_matrix(mat)
        for i in range(numRows):
            lo, hi = mat.indptr[i], mat.indptr[i + 1]
            cols, vals = mat.indices[lo:hi], mat.data[lo:hi]
            valid = vals >= 0
            cols, vals = cols[valid], vals[valid]
            if len(vals) > k:
                cols = cols[np.argpartition(-vals, k - 1)[:k]]
            keep.append(i * numCols + cols.astype(np.int64))
    else:
        for i in range(numRows):
            row = mat[i]
            cols = np.flatnonzero(row >= 0)
            if len(cols) > k:
                cols = cols[np.argpartition(-row[cols], k - 1)[:k]]
            keep.append(i * numCols + cols.astype(np.int64))
    return np.concatenate(keep) if keep else np.zeros(0, dtype=np.int64)


def buildSupport(instance, kPaper=1000, kRev=1000):
    """Union of per-paper top-kPaper and per-reviewer top-kRev pairs, minus COIs."""
    sim = instance.similarity
    numPapers, numReviewers = sim.shape

    byPaper = _topKRows(sim, kPaper)
    # Top-k per reviewer = top-k per row of the transpose; map indices back to (p, r).
    byRevT = _topKRows(sim.T, kRev)
    byRev = (byRevT % numPapers) * numReviewers + byRevT // numPapers
    linear = np.union1d(byPaper, byRev)

    # Drop explicit conflicts and self-authored papers.
    banned = np.concatenate([instance.conflicts, instance.authorship])
    if len(banned):
        linear = linear[~np.isin(linear, banned[:, 0] * numReviewers + banned[:, 1])]

    edgePaper, edgeRev = linear // numReviewers, linear % numReviewers
    if sp.issparse(sim):
        edgeSim = np.asarray(sim[edgePaper, edgeRev]).ravel()
    else:
        edgeSim = sim[edgePaper, edgeRev]
    return Support(edgePaper, edgeRev, edgeSim.astype(np.float64), numPapers, numReviewers)
