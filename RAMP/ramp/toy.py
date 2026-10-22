"""Tiny random instance for tests / smoke runs (NOT the paper's Appendix A generator)."""

import numpy as np

from .instance import Instance


def toyInstance(numPapers=10, numReviewers=12, demand=3, cap=3, numRegions=3, seed=0):
    rng = np.random.default_rng(seed)
    sim = rng.uniform(0, 1, size=(numPapers, numReviewers))

    # Each paper authored by 1-2 reviewers; coauthors of the same paper are past coauthors.
    authorship, coauthorPairs = [], []
    for p in range(numPapers):
        authors = rng.choice(numReviewers, size=rng.integers(1, 3), replace=False)
        authorship += [(p, int(r)) for r in authors]
        if len(authors) == 2:
            coauthorPairs.append((int(authors[0]), int(authors[1])))

    # Positive bids on ~30% of pairs, boosting similarity like aggscore = base^0.4 ("willing").
    bidMask = rng.random((numPapers, numReviewers)) < 0.3
    sim[bidMask] = sim[bidMask] ** 0.4
    positiveBids = np.argwhere(bidMask)

    return Instance(
        similarity=sim, paperDemand=demand, reviewerCap=cap,
        regions=rng.integers(0, numRegions, size=numReviewers),
        coauthorPairs=coauthorPairs, positiveBids=positiveBids, authorship=authorship,
        senior=rng.random(numReviewers) < 0.4,
    )
