"""Problem instance container for paper assignment."""

from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp


def _asPairs(pairs):
    """Coerce an iterable of (a, b) pairs to an (n, 2) int array."""
    if pairs is None:
        return np.zeros((0, 2), dtype=np.int64)
    arr = np.asarray(pairs, dtype=np.int64)
    return arr.reshape(-1, 2)


@dataclass
class Instance:
    """
    similarity:   (P x R) dense ndarray or scipy.sparse matrix. Negative entries = COI.
    paperDemand:  scalar or length-P array (l_p).
    reviewerCap:  scalar or length-R array (u_r).
    conflicts:    (p, r) pairs that are forbidden.
    regions:      length-R int array, region(r) for the diversity term.
    coauthorPairs:(r1, r2) pairs of reviewers who are past coauthors.
    positiveBids: (p, r) pairs where reviewer r bid positively on paper p.
    authorship:   (p, r) pairs where reviewer r authored paper p (also treated as COI).
    senior:       length-R bool array (metrics only).
    """
    similarity: object
    paperDemand: object = 3
    reviewerCap: object = 6
    conflicts: object = None
    regions: object = None
    coauthorPairs: object = None
    positiveBids: object = None
    authorship: object = None
    senior: object = None
    _cache: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        if sp.issparse(self.similarity):
            self.similarity = sp.csr_matrix(self.similarity, dtype=np.float64)
        else:
            self.similarity = np.asarray(self.similarity, dtype=np.float64)
        numPapers, numReviewers = self.similarity.shape
        self.paperDemand = np.broadcast_to(np.asarray(self.paperDemand, dtype=np.float64), (numPapers,)).copy()
        self.reviewerCap = np.broadcast_to(np.asarray(self.reviewerCap, dtype=np.float64), (numReviewers,)).copy()
        self.conflicts = _asPairs(self.conflicts)
        self.coauthorPairs = _asPairs(self.coauthorPairs)
        self.positiveBids = _asPairs(self.positiveBids)
        self.authorship = _asPairs(self.authorship)
        if self.regions is not None:
            self.regions = np.asarray(self.regions, dtype=np.int64)
        if self.senior is not None:
            self.senior = np.asarray(self.senior, dtype=bool)

    @property
    def numPapers(self):
        return self.similarity.shape[0]

    @property
    def numReviewers(self):
        return self.similarity.shape[1]

    def coauthorSets(self):
        """Closed coauthor neighbourhood N(r) = {r} U coauthors(r), as a list of sets."""
        if "coauthorSets" not in self._cache:
            sets = [{r} for r in range(self.numReviewers)]
            for a, b in self.coauthorPairs:
                sets[a].add(b)
                sets[b].add(a)
            self._cache["coauthorSets"] = sets
        return self._cache["coauthorSets"]

    def twoCycles(self):
        """
        All bid-based 2-cycles (r1, r2, p1, p2): r1 bids on r2's paper p2 and r2 bids on r1's
        paper p1. Each unordered cycle appears once. Returns list of ((p2, r1), (p1, r2)).
        """
        if "twoCycles" in self._cache:
            return self._cache["twoCycles"]
        bidsByRev, authorsOf, papersOf = {}, {}, {}
        for p, r in self.positiveBids:
            bidsByRev.setdefault(int(r), set()).add(int(p))
        for p, r in self.authorship:
            authorsOf.setdefault(int(p), set()).add(int(r))
            papersOf.setdefault(int(r), set()).add(int(p))

        cycles = set()
        for r1, bidPapers in bidsByRev.items():
            ownPapers = papersOf.get(r1)
            if not ownPapers:
                continue
            for p2 in bidPapers:
                for r2 in authorsOf.get(p2, ()):
                    if r2 == r1:
                        continue
                    for p1 in ownPapers & bidsByRev.get(r2, set()):
                        if p1 == p2:
                            continue
                        a, b = (p2, r1), (p1, r2)
                        cycles.add((a, b) if a < b else (b, a))
        self._cache["twoCycles"] = sorted(cycles)
        return self._cache["twoCycles"]
