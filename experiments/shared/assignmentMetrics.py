"""
Metrics of integral assignments that more than one experiment measures, defined once. Each takes plain
arrays, so it works for RQ1's synthetic instances and for the real/benchmark instances alike.

Assignments are bool arrays: one assignment is (P x R); a stack of BvN draws is (numDraws x P x R).
Functions that average do so over every draw and every paper.

Monte Carlo error: BvN draws are random (the sampler seeds from the clock), so every sampled metric gets a
standard error. withMonteCarloSe uses batch means, which works for any metric; meanOfProportionsSe is exact
for a mean of independently estimated proportions.

Seniority is an integer level 0..3 everywhere (MILP's scale: its seniority term sums the levels on a
paper); a reviewer counts as senior at level >= SENIOR.
"""

import numpy as np
from scipy import sparse

SENIOR = 2  # seniority level (0..3) from which a reviewer counts as senior
MC_BATCHES = 10  # batches for withMonteCarloSe


def isSenior(seniority):
    """(R,) bool: which reviewers are senior."""
    return np.asarray(seniority) >= SENIOR


def regionDiversity(assignments, region, ellp):
    """Mean over draws and papers of the distinct regions among a paper's reviewers / min(ellp, #regions)."""
    region = np.asarray(region)
    numRegions = int(region.max()) + 1
    present = sum(assignments[..., region == g].any(axis=-1).astype(int) for g in range(numRegions))
    return float(np.mean(present / min(ellp, numRegions)))


def seniorCoverage(assignments, seniority):
    """Share of (draw, paper) with at least one senior reviewer."""
    return float(np.mean(assignments[..., isSenior(seniority)].any(axis=-1)))


def coauthorPairArray(coauthorPairs):
    """Coauthor pairs as an (n x 2) int array (shape (0, 2) when there are none)."""
    return np.array(coauthorPairs, dtype=int).reshape(-1, 2)


def coauthorCoReviews(assignment, pairs):
    """Number of (paper, coauthor pair) where both coauthors review the paper. pairs: coauthorPairArray."""
    return int((assignment[:, pairs[:, 0]] & assignment[:, pairs[:, 1]]).sum())


def twoCycles(assignment, authorship):
    """
    Number of reviewer pairs (a, b) where a reviews a paper b wrote and b reviews a paper a wrote.
    authorship: (P x R) int, dense or sparse, authorship[p, r] = 1 if r wrote p (instance.conflicts()).
    Sparse, since a dense R x R product takes seconds per draw on ICLR.
    """
    reviews = sparse.csr_matrix(assignment.T.astype(np.int32))
    # [a, b]: a reviews a paper b wrote
    reviewsAuthorOf = (reviews @ sparse.csr_matrix(authorship)).astype(bool)
    return int(sparse.triu(reviewsAuthorOf.multiply(reviewsAuthorOf.T), k=1).sum())


def reviewerSetCollision(samples):
    """
    Mean over papers of P(two independent draws give the paper the same reviewer set), estimated without
    replacement from samples: (numSamples x P x R) bool, numSamples >= 2.
    """
    numSamples = samples.shape[0]
    collisions = []
    for paper in range(samples.shape[1]):
        _, counts = np.unique(np.packbits(samples[:, paper, :], axis=1), axis=0, return_counts=True)
        collisions.append((counts * (counts - 1)).sum() / (numSamples * (numSamples - 1)))
    return float(np.mean(collisions))


def withMonteCarloSe(samples, compute, batches=MC_BATCHES):
    """
    compute(samples) -> {metric: value}, plus {metric + "Se": its Monte Carlo standard error} by batch
    means: the draws are split into `batches` equal batches, each metric is computed per batch, and
    SE = sd(batch values) / sqrt(batches). NaN when there are too few draws for two batches of two.
    """
    values = compute(samples)
    batches = min(batches, samples.shape[0] // 2)
    if batches < 2:
        return {**values, **{f"{k}Se": float("nan") for k in values}}
    perBatch = [compute(chunk) for chunk in np.array_split(samples, batches)]
    for key in list(values):
        batchValues = np.array([b[key] for b in perBatch], dtype=float)
        values[f"{key}Se"] = float(batchValues.std(ddof=1) / np.sqrt(batches))
    return values


def meanOfProportionsSe(proportions, draws):
    """Standard error of the mean of independent proportions, each estimated from `draws` draws."""
    p = np.asarray(proportions, dtype=float)
    return float(np.sqrt(np.sum(p * (1 - p) / draws)) / len(p)) if len(p) else float("nan")


def groupHitProbabilities(samples, paper, reviewers, ellp):
    """P(>= 1) and P(a majority of the paper's ellp reviewers) of `reviewers` on `paper`, over samples."""
    onPaper = samples[:, paper, reviewers].sum(axis=1)
    return float(np.mean(onPaper >= 1)), float(np.mean(onPaper >= ellp // 2 + 1))
