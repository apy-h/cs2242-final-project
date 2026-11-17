"""
One canonical instance format for RQ2, plus loaders for the empirical datasets and the synthetic
metadata (regions, seniority, authorship, coauthors) attached to them.

- AAMAS 2015 and ICLR 2018 come from PM/datasets/*.in (the PM paper's copies). Format: first line
  "numPapers numReviewers", then one row of similarities per paper. Loads follow
  PM/python/classes.py InputInstance: ellp = 3, ellr = 6, plus 6 for AAMAS datasets, plus 1 for
  PrefLib 2 (matched case-insensitively; PM spells it "Preflib2", our CLI passes "preflib2").
- PrefLib 1-3 (PM/datasets/preflib*.in) load the same way and are bids too.
- AAMAS similarities are bids in {0, 0.25, 0.5, 1}; ICLR similarities are continuous text scores.
- ICLR 2018 also has real conflicts: PLRA's mask_matrix (PLRA/experiments/data/iclr2018.npz, 3,135
  pairs, the same file RQ1's realSweep uses). We read them as authorship (every reviewer-author is
  conflicted with their own paper; the pattern fits authorship closely, but the file doesn't say so),
  so ICLR's conflicts, 2-cycles and authorship-based coauthor pairs all come from the real data.
- The real datasets have no regions or seniority, and only ICLR has authorship, but RAMP and MILP use
  them, so attachMetadata() draws what is missing in a way tied to the similarity structure: regions
  follow reviewer clusters, and papers are authored by reviewers who are similar to them.
"""

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
PM_DATASETS = REPO_ROOT / "PM" / "datasets"
ICLR_NPZ = REPO_ROOT / "PLRA" / "experiments" / "data" / "iclr2018.npz"


@dataclass
class BenchInstance:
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
    realAuthorship: bool = False    # authors come from the data (ICLR's conflicts); attachMetadata keeps them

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


def loadPmDataset(name):
    """Read PM/datasets/<name>.in exactly as PM/python/classes.py InputInstance does."""
    lines = (PM_DATASETS / f"{name.lower()}.in").read_text().split("\n")
    numPapers, numReviewers = map(int, lines[0].split())
    similarity = np.array([list(map(float, line.split())) for line in lines[1:1 + numPapers]])
    if similarity.shape != (numPapers, numReviewers):
        raise ValueError(f"{name}: expected {numPapers}x{numReviewers}, got {similarity.shape}")
    ellr = 6 + 6 * name.upper().startswith("AAMAS") + (name.lower() == "preflib2")
    isBids = set(np.unique(similarity)) <= {0.0, 0.25, 0.5, 1.0}
    instance = BenchInstance(name=name, similarityModel="bids" if isBids else "text", similarity=similarity,
                             trueSimilarity=similarity.copy(), ellp=3, ellr=ellr,
                             bids=similarity.copy() if isBids else None)
    if name.lower() == "iclr2018":
        instance.authors = loadIclrAuthors(similarity)
        instance.realAuthorship = True
    return instance


def loadIclrAuthors(similarity=None):
    """
    ICLR 2018's real conflicts as authors[p] (P x R order), from PLRA's mask_matrix (R x P). Only the
    plain arrays are read (allow_pickle=False): the file's author_idx / paper_idx are pickled objects.
    If PM's similarity is given, check it is the same matrix as PLRA's, as RQ1's realSweep does.
    """
    with np.load(ICLR_NPZ, allow_pickle=False) as data:
        if similarity is not None and not np.array_equal(data["similarity_matrix"].T, similarity):
            raise ValueError("PLRA's and PM's ICLR 2018 similarity matrices differ")
        mask = data["mask_matrix"].T.astype(bool)
    return [np.flatnonzero(row).tolist() for row in mask]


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
