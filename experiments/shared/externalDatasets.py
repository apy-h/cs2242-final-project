"""
Empirical datasets that are not committed to the repository: fetch them with scripts/fetchExternalData.py
into data/external/ (gitignored), then build them through externalInstance(name), the counterpart of
instances.empiricalInstance.

- aamas2021: AAMAS 2021 bids (PrefLib 00037, file 3). 526 papers x 667 reviewers (596 PC + 71 SPC). A
  bid is yes / maybe / conflict; no response is the rest. Levels follow PM: yes 1, maybe 1/2, no response
  1/4, conflict 0. The 2,945 conflicts are NOT authorship, so they go in Instance.extraConflicts, and
  there are no authors or coauthors (attachMetadata draws synthetic ones, as for the other bid datasets).
  SPC members get seniority 3 and PC members 0, in place of attachMetadata's random seniority.
  Loads follow PM's AAMAS sets: ellp = 3, ellr = 12.
- s2orc: Wu et al. ICML 2021 (the data RAMP and the collusion paper use). 2,446 papers x 2,483 reviewers.
  Files (data/external/s2orc/): tensor_data.pl ("tpms" and "label" are reviewers x papers, so transposed
  here), papers_dictionary.json (title, abstract, authors) and reviewers_dictionary.json (name, and the
  papers each reviewer authored). Observed = true similarity = the TPMS text scores, rescaled to [0, 1]
  when they are not already. A reviewer wrote a submission when one of their authored papers has the
  same normalized title; coauthor pairs come from those real authorship lists. The "label" bids are left
  out (bids=None): their levels are not documented in the readme, so mapping them to {0, 1/4, 1/2, 1}
  would be a guess. No regions or seniority exist, so attachMetadata draws them. ellp = 3, ellr = 6, as
  PM uses for ICLR 2018. Pass topK to solveMarginals to keep the LP small.
- iclr2024: ICLR 2024 submissions from berenslab/iclr-dataset (MIT): 7,401 papers with titles, abstracts and
  author names, but no reviewer list, no scores and no author IDs. So the reviewers are built:
  * Reviewers = authors (by exact name string) with at least 2 ICLR 2024 papers, as Xu et al. used authors
    as reviewers for ICLR 2018. Two people with the same name merge into one reviewer.
  * Authors and conflicts are real: a reviewer wrote the papers they are listed on. Coauthors come from them.
  * Similarity = TF-IDF cosine between a paper's title + abstract and the reviewer's profile, the sum of
    their own 2024 papers' vectors. Then only the top 1,000 reviewers per paper and the top 1,000 papers
    per reviewer keep their score and the rest are set to 0 (RAMP's sparsification for its 20,000-paper
    dataset). Pass topK=None for the dense matrix.
  * Seniority: the top quarter of reviewers by number of ICLR papers across 2017-2024 in the file are senior
    (level 3), the rest level 0. A proxy: it counts papers, not career stage. Regions are synthetic.
  * ellp = 3, ellr = 6.
- maliciousBidding: Jecmen et al. WWW 2023 mock conference. 28 papers x 56 reviewers, each reviewer wrote
  one paper (two authors per paper), so authorship, coauthors and 2-cycles are real. Observed similarity
  uses the malicious-phase bids for the 31 reviewers who bid then, and the honest-phase bids for the rest;
  true similarity is the honest-phase bids. Similarity = half bid level (eager 1, indifferent 1/2, not
  willing and no bid 1/4) and half subject-area match. ellp = ellr = 3.
"""

import csv
import json
import math
import pickle
import re
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

from instances import METADATA_SEED, NUM_REGIONS, Instance, attachMetadata
from repoPaths import REPO_ROOT

EXTERNAL = REPO_ROOT / "data" / "external"
AAMAS_ZIP = EXTERNAL / "aamas.zip"
AAMAS_CSV = EXTERNAL / "00037-00000003.csv"
BIDDING_DIR = EXTERNAL / "malicious_bidding_dataset" / "dataset"
S2ORC_DIR = EXTERNAL / "s2orc"
ICLR_FILE = EXTERNAL / "iclr" / "iclr24v2.parquet"
ICLR_YEAR, ICLR_MIN_PAPERS, ICLR_TOP_K, ICLR_SENIOR_FRACTION = 2024, 2, 1000, 0.25
EXTERNAL_DATASETS = ("maliciousBidding", "aamas2021", "s2orc", "iclr2024")  # smallest first

AAMAS_BID_LEVEL = {"yes": 1.0, "maybe": 0.5, "conflict": 0.0}
AAMAS_NO_RESPONSE = 0.25
BIDDING_LEVEL = {"Eager to review": 1.0, "Indifferent": 0.5, "Not willing to review": 0.25}
BIDDING_NO_BID = 0.25


def _missing(path, hint="python scripts/fetchExternalData.py"):
    return FileNotFoundError(f"{path} not found. Run `{hint}` from the repo root first.")


def readAamas2021():
    """(bids P x R, conflicts P x R bool, isSpc (R,) bool) from PrefLib 00037-00000003.csv."""
    if not AAMAS_CSV.exists():
        if not AAMAS_ZIP.exists():
            raise _missing(AAMAS_CSV)
        with zipfile.ZipFile(AAMAS_ZIP) as z:
            z.extract("00037-00000003.csv", EXTERNAL)
    with open(AAMAS_CSV, newline="") as f:
        rows = list(csv.DictReader(f))
    reviewers = sorted({r["Bidder"] for r in rows}, key=lambda b: (b.split("-")[0], int(b.split("-")[1])))
    papers = sorted({int(r["Submission"]) for r in rows})
    reviewerIndex = {b: i for i, b in enumerate(reviewers)}
    paperIndex = {s: i for i, s in enumerate(papers)}
    bids = np.full((len(papers), len(reviewers)), AAMAS_NO_RESPONSE)
    conflicts = np.zeros(bids.shape, dtype=bool)
    for r in rows:
        p, q = paperIndex[int(r["Submission"])], reviewerIndex[r["Bidder"]]
        bids[p, q] = AAMAS_BID_LEVEL[r["Bid"]]
        conflicts[p, q] = r["Bid"] == "conflict"
    isSpc = np.array([b.startswith("spc") for b in reviewers])
    return bids, conflicts, isSpc


def readMaliciousBidding():
    """The mock conference as arrays; see the module docstring for what observed and true mean."""
    setupFile = BIDDING_DIR / "setup.csv"
    if not setupFile.exists():
        raise _missing(setupFile)
    with open(setupFile, newline="") as f:
        setup = list(csv.DictReader(f))
    names = [r["name"] for r in setup]
    reviewerIndex = {n: i for i, n in enumerate(names)}
    paperIds = sorted({int(r["authored_id"]) for r in setup})
    paperIndex = {p: i for i, p in enumerate(paperIds)}
    authors = [[] for _ in paperIds]
    paperArea = {}
    for r in setup:
        authors[paperIndex[int(r["authored_id"])]].append(reviewerIndex[r["name"]])
        paperArea[paperIndex[int(r["authored_id"])]] = int(r["authored_sa"])
    area = np.zeros((len(paperIds), len(names)))
    for r in setup:
        areas = {int(x) for x in r["sas"].split()}
        for p in range(len(paperIds)):
            area[p, reviewerIndex[r["name"]]] = float(paperArea[p] in areas)

    def readBids(fileName):
        with open(BIDDING_DIR / fileName, newline="") as f:
            rows = list(csv.reader(f))
        # two header rows; then one row per reviewer who bid in this phase: name, then one bid per paper
        return {row[0]: [BIDDING_LEVEL.get(x, BIDDING_NO_BID) for x in row[1:1 + len(paperIds)]]
                for row in rows[2:] if row[0] in reviewerIndex}

    def matrix(bidsByReviewer):
        m = np.full((len(paperIds), len(names)), BIDDING_NO_BID)
        for name, row in bidsByReviewer.items():
            m[:, reviewerIndex[name]] = row
        return m

    honest, malicious = readBids("honest_bidding.csv"), readBids("malicious_bidding.csv")
    honestBids, maliciousBids = matrix(honest), matrix(malicious)
    bidMalicious = np.array([n in malicious for n in names])
    observedBids = np.where(bidMalicious[None, :], maliciousBids, honestBids)
    return observedBids, honestBids, area, authors


# --- S2ORC ----------------------------------------------------------------------------------------------

_SAFE_GLOBALS = {("collections", "OrderedDict"), ("numpy", "ndarray"), ("numpy", "dtype"),
                 ("numpy.core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "_reconstruct"),
                 ("numpy.core.multiarray", "scalar"), ("numpy._core.multiarray", "scalar")}


class _NumpyOnlyUnpickler(pickle.Unpickler):
    """Unpickles dicts of numpy arrays and nothing else: a pickle can run code, and this file is a download."""

    def find_class(self, module, name):
        if (module, name) in _SAFE_GLOBALS:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"refusing to load {module}.{name} from tensor_data.pl")


def _loadTensorData(path):
    """tensor_data.pl as a dict of numpy arrays: torch's weights-only loader if it reads the file, else numpy-only pickle."""
    try:
        import torch
        data = torch.load(path, weights_only=True, map_location="cpu")
    except Exception:  # noqa: BLE001 - torch missing, or the file is a plain pickle
        with open(path, "rb") as f:
            data = _NumpyOnlyUnpickler(f).load()
    return {k: (v.numpy() if hasattr(v, "numpy") else np.asarray(v)) for k, v in data.items()}


def _normalizeTitle(title):
    return re.sub(r"[^a-z0-9]+", " ", str(title).lower()).strip()


def readS2orc():
    """(similarity P x R in [0, 1], authors[p] = reviewer indices) from the three S2ORC files."""
    tensorFile = S2ORC_DIR / "tensor_data.pl"
    for f in (tensorFile, S2ORC_DIR / "papers_dictionary.json", S2ORC_DIR / "reviewers_dictionary.json"):
        if not f.exists():
            raise _missing(f, "python scripts/fetchExternalData.py s2orc")
    data = _loadTensorData(tensorFile)
    tpms = np.asarray(data["tpms"], dtype=float).T  # (reviewers x papers) in the file -> (P x R)
    numPapers, numReviewers = tpms.shape
    papers = json.loads((S2ORC_DIR / "papers_dictionary.json").read_text())
    reviewers = json.loads((S2ORC_DIR / "reviewers_dictionary.json").read_text())
    if len(papers) != numPapers or len(reviewers) != numReviewers:
        raise ValueError(f"tensor_data.pl is {numPapers} x {numReviewers} but the dictionaries hold "
                         f"{len(papers)} papers and {len(reviewers)} reviewers")
    paperByTitle = {}
    for index in range(numPapers):
        paperByTitle.setdefault(_normalizeTitle(papers[str(index)]["title"]), []).append(index)
    authors = [[] for _ in range(numPapers)]
    for r in range(numReviewers):
        for authored in reviewers[str(r)]["papers"]:
            for p in paperByTitle.get(_normalizeTitle(authored["title"]), ()):
                if r not in authors[p]:
                    authors[p].append(r)
    low, high = float(tpms.min()), float(tpms.max())
    if low < 0.0 or high > 1.0:  # rescale only when needed, so scores already in [0, 1] stay as they are
        tpms = (tpms - low) / (high - low)
    return tpms, authors


# --- ICLR 2024 ------------------------------------------------------------------------------------------

def _keepTopK(similarity, k):
    """similarity with everything outside each paper's top k reviewers and each reviewer's top k papers set to 0."""
    numPapers, numReviewers = similarity.shape
    keep = np.zeros(similarity.shape, dtype=bool)
    kr, kp = min(k, numReviewers), min(k, numPapers)
    byPaper = np.argpartition(-similarity, kr - 1, axis=1)[:, :kr]
    keep[np.arange(numPapers)[:, None], byPaper] = True
    byReviewer = np.argpartition(-similarity, kp - 1, axis=0)[:kp, :]
    keep[byReviewer, np.arange(numReviewers)[None, :]] = True
    return np.where(keep, similarity, 0.0)


def readIclr(year=ICLR_YEAR, minPapers=ICLR_MIN_PAPERS, topK=ICLR_TOP_K, seniorFraction=ICLR_SENIOR_FRACTION):
    """(similarity P x R, authors[p] = reviewer indices, seniority (R,)) for one ICLR year; see the module docstring."""
    from scipy import sparse
    if not ICLR_FILE.exists():
        raise _missing(ICLR_FILE, "python scripts/fetchExternalData.py iclr2024")
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize
    table = pd.read_parquet(ICLR_FILE, columns=["year", "title", "abstract", "authors"])
    nameLists = [[a.strip() for a in text.split(",") if a.strip()] for text in table["authors"]]
    inYear = np.flatnonzero(table["year"].to_numpy() == year)
    if len(inYear) == 0:
        raise ValueError(f"no ICLR {year} papers in {ICLR_FILE}")
    yearNames = [list(dict.fromkeys(nameLists[i])) for i in inYear]
    papersInYear = Counter(a for names in yearNames for a in names)
    papersEver = Counter(a for names in nameLists for a in set(names))  # seniority: all years in the file
    pool = sorted(a for a, count in papersInYear.items() if count >= minPapers)
    reviewerIndex = {a: i for i, a in enumerate(pool)}
    authors = [[reviewerIndex[a] for a in names if a in reviewerIndex] for names in yearNames]

    text = (table["title"].iloc[inYear] + ". " + table["abstract"].iloc[inYear]).tolist()
    paperVectors = TfidfVectorizer(sublinear_tf=True, stop_words="english", min_df=2,
                                   dtype=np.float32).fit_transform(text)  # rows are unit length
    rows = [r for writers in authors for r in writers]
    cols = [p for p, writers in enumerate(authors) for _ in writers]
    wrote = sparse.csr_matrix((np.ones(len(rows), dtype=np.float32), (rows, cols)),
                              shape=(len(pool), len(inYear)))
    reviewerVectors = normalize(wrote @ paperVectors)  # the sum of a reviewer's own papers, as a unit vector
    similarity = (paperVectors @ reviewerVectors.T).toarray().astype(float)
    if topK is not None:
        similarity = _keepTopK(similarity, topK)

    order = np.argsort([-papersEver[a] for a in pool], kind="stable")
    seniority = np.zeros(len(pool), dtype=int)
    seniority[order[:math.ceil(seniorFraction * len(pool))]] = 3
    return similarity, authors, seniority


def externalInstance(name, seed=METADATA_SEED, numRegions=NUM_REGIONS):
    """The canonical instance of an external dataset: the data plus attachMetadata(seed, numRegions)."""
    if name == "aamas2021":
        bids, conflicts, isSpc = readAamas2021()
        instance = Instance(name=name, kind="empirical", similarityModel="bids", similarity=bids.copy(),
                            trueSimilarity=bids.copy(), ellp=3, ellr=12, bids=bids, extraConflicts=conflicts)
        attachMetadata(instance, seed=seed, numRegions=numRegions)
        instance.seniority = np.where(isSpc, 3, 0)  # SPC members are the seniors, PC members are not
    elif name == "maliciousBidding":
        observed, honest, area, authors = readMaliciousBidding()
        instance = Instance(name=name, kind="empirical", similarityModel="mixed",
                            similarity=0.5 * observed + 0.5 * area, trueSimilarity=0.5 * honest + 0.5 * area,
                            ellp=3, ellr=3, bids=observed, authors=authors, realAuthorship=True)
        attachMetadata(instance, seed=seed, numRegions=numRegions)
    elif name == "s2orc":
        similarity, authors = readS2orc()
        instance = Instance(name=name, kind="empirical", similarityModel="text", similarity=similarity,
                            trueSimilarity=similarity.copy(), ellp=3, ellr=6, authors=authors,
                            realAuthorship=True)
        attachMetadata(instance, seed=seed, numRegions=numRegions)
    elif name == "iclr2024":
        similarity, authors, seniority = readIclr()
        instance = Instance(name=name, kind="empirical", similarityModel="text", similarity=similarity,
                            trueSimilarity=similarity.copy(), ellp=3, ellr=6, authors=authors,
                            realAuthorship=True)
        attachMetadata(instance, seed=seed, numRegions=numRegions)
        instance.seniority = seniority  # papers-published proxy, in place of attachMetadata's random levels
    else:
        raise ValueError(f"unknown external dataset {name!r}; choose from {EXTERNAL_DATASETS}")
    instance.seed = seed
    return instance
