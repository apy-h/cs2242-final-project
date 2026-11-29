"""
One canonical instance format for RQ2, plus the real datasets (experiments/shared/pmDatasets.py:
AAMAS 2015/2016, ICLR 2018, PrefLib 1-3) and the synthetic metadata (regions, seniority, authorship,
coauthors) attached to them.

- ICLR 2018's real conflicts (PLRA's mask_matrix) are read as authorship: every reviewer-author is
  conflicted with their own paper. The pattern fits authorship closely, but the file doesn't say so.
  So ICLR's conflicts, 2-cycles and authorship-based coauthor pairs all come from the real data.
- The real datasets have no regions or seniority, and only ICLR has authorship, but RAMP and MILP use
  them, so attachMetadata() draws what is missing in a way tied to the similarity structure: regions
  follow reviewer clusters, and papers are authored by reviewers who are similar to them.
"""

from dataclasses import dataclass, field

import numpy as np

from pmDatasets import iclrConflicts, isBids, readSimilarity


@dataclass
class BenchInstance:
    """
    One assignment instance as every RQ2 method sees it: similarity, loads, and the reviewer metadata
    (regions, seniority, authorship, coauthors) the rule-aware methods and the metrics use.
    """
    name: str
    similarityModel: str            # "bids", "text" or "mixed"
    similarity: np.ndarray          # (P x R) what the algorithms see
    trueSimilarity: np.ndarray      # (P x R) what quality is judged on (= similarity for real data)
    ellp: int
    ellr: int
    bids: np.ndarray = None         # (P x R) bid levels in {0, .25, .5, 1}, or None if there are no bids
    region: np.ndarray = None       # (R,) int
    seniority: np.ndarray = None    # (R,) int in 0..3 (MILP's scale); "senior" means >= 2
    authors: list = field(default_factory=list)       # authors[p] = reviewers who wrote paper p
    coauthorPairs: list = field(default_factory=list)  # (r1, r2) with r1 < r2
    realAuthorship: bool = False    # authors come from the data (ICLR's conflicts), kept by attachMetadata

    @property
    def numPapers(self):
        return self.similarity.shape[0]

    @property
    def numReviewers(self):
        return self.similarity.shape[1]

    @property
    def numRegions(self):
        return int(self.region.max()) + 1

    def conflicts(self):
        """(P x R) bool: a reviewer may not review a paper they wrote."""
        mask = np.zeros(self.similarity.shape, dtype=bool)
        for paper, writers in enumerate(self.authors):
            mask[paper, list(writers)] = True
        return mask

    def authoredBy(self):
        """authoredBy[r] = papers reviewer r wrote."""
        out = [[] for _ in range(self.numReviewers)]
        for paper, writers in enumerate(self.authors):
            for r in writers:
                out[r].append(paper)
        return out


def loadRealInstance(name):
    """A real dataset as a BenchInstance (bids where the data is bids; ICLR's real authorship)."""
    similarity, ellp, ellr = readSimilarity(name)
    bids = isBids(similarity)
    instance = BenchInstance(name=name, similarityModel="bids" if bids else "text",
                             similarity=similarity, trueSimilarity=similarity.copy(), ellp=ellp, ellr=ellr,
                             bids=similarity.copy() if bids else None)
    if name.lower() == "iclr2018":
        instance.authors = [np.flatnonzero(row).tolist() for row in iclrConflicts(similarity)]
        instance.realAuthorship = True
    return instance


def attachMetadata(instance, seed=0, numRegions=5, regionAffinity=0.7, authoredFraction=0.5,
                   maxAuthors=3, authorPool=15, coauthorNoise=0.002):
    """
    Draw synthetic reviewer metadata tied to the similarity structure (in place, returns instance):
    - region: each reviewer's cluster (argmax over the top singular vectors of the similarity matrix),
      kept with probability regionAffinity, otherwise uniform. So similar reviewers share regions and
      region diversity costs some quality.
    - seniority: uniform over 0..3.
    - authors: a fraction authoredFraction of papers get 1..maxAuthors authors, drawn from the
      paper's authorPool most similar reviewers. Authors may not review their own paper. Skipped when
      the instance has real authorship (ICLR 2018), whose authors (= its real conflicts) are kept.
    - coauthorPairs: reviewers who wrote a paper together, plus a few random same-region pairs.
    """
    rng = np.random.default_rng(seed)
    numReviewers = instance.numReviewers
    s = instance.similarity
    _, _, vt = np.linalg.svd(s - s.mean(), full_matrices=False)
    cluster = np.abs(vt[:numRegions]).argmax(axis=0)
    instance.region = np.where(rng.random(numReviewers) < regionAffinity, cluster,
                               rng.integers(numRegions, size=numReviewers))
    instance.seniority = rng.integers(0, 4, size=numReviewers)

    if not instance.realAuthorship:
        instance.authors = [[] for _ in range(instance.numPapers)]
        for paper in np.flatnonzero(rng.random(instance.numPapers) < authoredFraction):
            pool = np.argsort(-s[paper])[:authorPool]
            instance.authors[paper] = sorted(rng.choice(pool, size=rng.integers(1, maxAuthors + 1),
                                                        replace=False).tolist())
    pairs = set()
    for writers in instance.authors:
        pairs.update((a, b) for i, a in enumerate(writers) for b in writers[i + 1:])
    for a in range(numReviewers):
        for b in range(a + 1, numReviewers):
            if instance.region[a] == instance.region[b] and rng.random() < coauthorNoise:
                pairs.add((a, b))
    instance.coauthorPairs = sorted(pairs)
    return instance
