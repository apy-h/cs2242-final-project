"""
The real datasets every experiment uses: the PM paper's copies in PM/datasets/<name>.in, plus ICLR 2018's
conflicts from PLRA's copy of the same data.

- Format: first line "numPapers numReviewers", then one row of similarities per paper (P x R).
- Loads follow PM/python/classes.py InputInstance: ellp = 3, ellr = 6, plus 6 for AAMAS, plus 1 for
  PrefLib 2. Names match case-insensitively (PM spells it "Preflib2", our CLIs pass "preflib2").
- AAMAS and PrefLib similarities are bids in {0, 0.25, 0.5, 1}; ICLR's are continuous text scores.
- ICLR 2018's conflicts are PLRA's mask_matrix (PLRA/experiments/data/iclr2018.npz, R x P, 1 = conflict,
  3,135 pairs). Only that key and similarity_matrix are read, with allow_pickle=False: the file's
  author_idx / paper_idx are pickled objects.
"""

import numpy as np

from repoPaths import REPO_ROOT

PM_DATASETS = REPO_ROOT / "PM" / "datasets"
ICLR_NPZ = REPO_ROOT / "PLRA" / "experiments" / "data" / "iclr2018.npz"
REAL_DATASETS = ("preflib1", "preflib2", "preflib3", "aamas2016", "aamas2015", "iclr2018")  # smallest first
BID_LEVELS = {0.0, 0.25, 0.5, 1.0}


def readSimilarity(name):
    """(similarity P x R, ellp, ellr) from PM/datasets/<name>.in, as PM/python/classes.py reads it."""
    name = name.lower()
    lines = (PM_DATASETS / f"{name}.in").read_text().split("\n")
    numPapers, numReviewers = map(int, lines[0].split())
    similarity = np.array([list(map(float, line.split())) for line in lines[1:1 + numPapers]])
    if similarity.shape != (numPapers, numReviewers):
        raise ValueError(f"{name}: expected {numPapers}x{numReviewers}, got {similarity.shape}")
    ellr = 6 + 6 * name.startswith("aamas") + (name == "preflib2")
    return similarity, 3, ellr


def isBids(similarity):
    """True if every score is a bid level (0, 1/4, 1/2, 1), as in AAMAS and PrefLib."""
    return set(np.unique(similarity)) <= BID_LEVELS


def iclrConflicts(similarity=None):
    """
    ICLR 2018's conflicts as a P x R bool matrix (PLRA stores R x P). If PM's similarity is given, check
    that it is the same matrix as PLRA's.
    """
    with np.load(ICLR_NPZ, allow_pickle=False) as data:
        if similarity is not None and not np.array_equal(data["similarity_matrix"].T, similarity):
            raise ValueError("PLRA's and PM's ICLR 2018 similarity matrices differ")
        return data["mask_matrix"].T.astype(bool)


def loadRealDataset(name):
    """(similarity, conflicts P x R bool or None, ellp, ellr). Only ICLR 2018 has conflicts."""
    similarity, ellp, ellr = readSimilarity(name)
    conflicts = iclrConflicts(similarity) if name.lower() == "iclr2018" else None
    return similarity, conflicts, ellp, ellr
