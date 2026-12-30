"""
Metrics of a method known only through its draws (FIRM, the perturbed ILP*), from a compact stack of draws.

A draw is stored as a (P x ellp) int array of each paper's reviewers (sorted), not a (P x R) bool matrix:
1,000 ICLR draws as bool matrices would take ~2 GB.

Realized max pair probability: the largest of P x R estimated frequencies is biased upward (with 10^5-10^6
pairs, some estimate is high by chance). DrawStats therefore keeps two independent halves of the draws:
the top pair is chosen on half A and its probability is estimated on half B (a split-sample estimate:
unbiased for the chosen pair, so conservative for the true maximum; taking the max of several half-B
estimates would bring the bias back). AvgMaxProb is estimated the same way,
per paper. The naive full-sample maxima are reported alongside.
"""

import numpy as np
from scipy import stats

def compact(assignment, ellp):
    """(P x R) bool assignment with ellp reviewers per paper -> (P x ellp) int reviewer indices."""
    rows, cols = np.nonzero(assignment)
    if len(rows) != assignment.shape[0] * ellp:
        raise ValueError("every paper must have exactly ellp reviewers")
    return cols.reshape(assignment.shape[0], ellp)


class DrawStats:
    """Accumulates draws (compact form) and computes the sampled metrics; draws alternate halves A / B."""

    def __init__(self, numPapers, numReviewers, ellp):
        self.shape, self.ellp = (numPapers, numReviewers), ellp
        self.counts = [np.zeros(self.shape, dtype=np.int32), np.zeros(self.shape, dtype=np.int32)]
        self.draws = []

    def add(self, reviewers):
        half = len(self.draws) % 2
        np.add.at(self.counts[half], (np.repeat(np.arange(self.shape[0]), self.ellp), reviewers.ravel()), 1)
        self.draws.append(reviewers)

    @property
    def numDraws(self):
        return len(self.draws)

    def marginals(self):
        return (self.counts[0] + self.counts[1]) / max(self.numDraws, 1)

    def maxPairProbability(self):
        """Split-sample max pair probability with a 95% Clopper-Pearson interval, plus the naive maximum."""
        nA, nB = (self.numDraws + 1) // 2, self.numDraws // 2
        flat = self.counts[0].ravel()
        best = int(self.counts[1].ravel()[np.argmax(flat)])
        low, high = stats.binomtest(best, nB).proportion_ci(0.95) if nB else (np.nan, np.nan)
        return {"maxPairProb": best / nB if nB else np.nan, "maxPairProbLow": float(low),
                "maxPairProbHigh": float(high), "maxPairProbNaive": float(self.marginals().max()),
                "maxPairProbHalfA": float(flat.max() / max(nA, 1))}

    def avgMaxProb(self):
        """Split-sample AvgMaxProb: each paper's top reviewer chosen on half A, estimated on half B."""
        nB = self.numDraws // 2
        top = self.counts[0].argmax(axis=1)
        return float(self.counts[1][np.arange(self.shape[0]), top].mean() / nB) if nB else np.nan

    def reviewerSetCollision(self):
        """assignmentMetrics.reviewerSetCollision on the compact draws: P(two draws give a paper the same set)."""
        stack = np.stack(self.draws)  # (draws x P x ellp), each row sorted
        n = stack.shape[0]
        collisions = []
        for p in range(self.shape[0]):
            _, counts = np.unique(stack[:, p, :], axis=0, return_counts=True)
            collisions.append((counts * (counts - 1)).sum() / (n * (n - 1)))
        return float(np.mean(collisions))

    def groupProbabilities(self, paper, reviewers):
        """(expected members on the paper, P(>= 1), P(majority of its ellp)) of a reviewer group."""
        onPaper = np.isin(np.stack([d[paper] for d in self.draws]), reviewers).sum(axis=1)
        return float(onPaper.mean()), float(np.mean(onPaper >= 1)), float(np.mean(onPaper >= self.ellp // 2 + 1))
