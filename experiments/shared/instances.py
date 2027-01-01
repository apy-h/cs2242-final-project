"""
The one instance format every experiment uses, and the only ways to build one. There are three kinds of
data:

- adversarial (generateAdversarial): synthetic, with planted collusion rings and noisy observed
  similarity. Built to test robustness: it has ground truth empirical data never has (who colludes, and the
  honest trueSimilarity behind the inflated observed similarity).
- benchmark (generateBenchmark): synthetic, observed through a realistic similarity model (text, bids or
  mixed), with no attackers. Built to compare algorithms on quality and rules.
- empirical (empiricalInstance): the six empirical datasets (pmDatasets.py).

generateSynthetic(kind, ...) dispatches to the two generators. Both draw papers' and reviewers' topic
mixtures the same way, and quality is judged on the latent similarity (their cosine).

Every instance carries the same metadata, which the rule-aware methods and metrics need: regions,
seniority (integer levels 0..3, senior = level >= assignmentMetrics.SENIOR), authorship and coauthor
pairs. Conflicts are the authors' own papers. ICLR 2018's authors are its real conflicts (PLRA's
mask_matrix, read as authorship; see experiments/rq2-benchmark/README.md for why); everything else is
synthetic and drawn with a fixed seed, so every experiment sees the same instance.
"""

import zlib
from dataclasses import dataclass, field

import numpy as np

from pmDatasets import EMPIRICAL_DATASETS, iclrConflicts, isBids, readSimilarity

NUM_REGIONS = 8     # synthetic regions per instance (FIRM's guarantee is stated for 8)
METADATA_SEED = 0   # seed of the synthetic metadata on the empirical datasets
KINDS = ("adversarial", "benchmark", "empirical")
BENCHMARK_OBSERVATIONS = ("text", "bids", "mixed")
# The synthetic instances every experiment runs on (suite), so results line up across experiments.
SUITE_SIZE = {"adversarial": (100, 60), "benchmark": (200, 120)}   # (papers, reviewers)
SUITE_SEEDS = {"adversarial": 10, "benchmark": 3}
QUICK_SIZE, QUICK_SEEDS = (40, 24), 1
QUICK_DATASETS = ("preflib1", "preflib2")  # the small empirical datasets a quick run may use


@dataclass
class Instance:
    """One assignment instance: what the algorithms see, what quality is judged on, and the metadata."""
    name: str
    kind: str                       # "adversarial", "benchmark" or "empirical"
    similarityModel: str            # observed similarity: "noise", "text", "bids" or "mixed"
    similarity: np.ndarray          # (P x R) observed similarity, what the algorithms see
    trueSimilarity: np.ndarray      # (P x R) what quality is judged on (= similarity for empirical data)
    ellp: int                       # reviewers per paper
    ellr: int                       # max papers per reviewer
    seed: int = None
    bids: np.ndarray = None         # (P x R) bid levels in {0, .25, .5, 1}, or None if there are no bids
    region: np.ndarray = None       # (R,) int
    seniority: np.ndarray = None    # (R,) int level 0..3
    authors: list = field(default_factory=list)       # authors[p] = reviewers who wrote paper p
    coauthorPairs: list = field(default_factory=list)  # (r1, r2) with r1 < r2
    realAuthorship: bool = False    # authors come from the data (ICLR's conflicts)
    extraConflicts: np.ndarray = None  # (P x R) bool conflicts that are not authorship (AAMAS 2021), or None
    rings: list = field(default_factory=list)          # adversarial: each ring is a list of reviewers
    ringPaperAuthors: list = field(default_factory=list)  # adversarial: (paper, its ring author)

    @property
    def numPapers(self):
        return self.similarity.shape[0]

    @property
    def numReviewers(self):
        return self.similarity.shape[1]

    @property
    def numRegions(self):
        return int(self.region.max()) + 1

    def authorship(self):
        """(P x R) bool: reviewer r wrote paper p. Only these pairs make coauthors and 2-cycles."""
        mask = np.zeros(self.similarity.shape, dtype=bool)
        for paper, writers in enumerate(self.authors):
            mask[paper, list(writers)] = True
        return mask

    def conflicts(self):
        """(P x R) bool: a reviewer may not review a paper they wrote, or one they declared a conflict with."""
        mask = self.authorship()
        if self.extraConflicts is not None:
            mask |= self.extraConflicts
        return mask

    def authoredBy(self):
        """authoredBy[r] = papers reviewer r wrote."""
        out = [[] for _ in range(self.numReviewers)]
        for paper, writers in enumerate(self.authors):
            for r in writers:
                out[r].append(paper)
        return out

    def ringPapers(self):
        """(paper, colluders) for every ring paper; colluders are the author's fellow ring members."""
        ringOf = {r: ring for ring in self.rings for r in ring}
        return [(paper, [r for r in ringOf[author] if r != author]) for paper, author in self.ringPaperAuthors]

    def ringReviewers(self):
        return {r for ring in self.rings for r in ring}


# --- metadata -------------------------------------------------------------------------------------------

def _drawAuthorsAndCoauthors(instance, rng, authoredFraction, maxAuthors, authorPool, coauthorNoise,
                             drawAuthors=True, keepExisting=False):
    """
    Synthetic authors (a fraction authoredFraction of papers get 1..maxAuthors authors from their
    authorPool most similar reviewers; with keepExisting, papers that already have authors are skipped;
    drawAuthors=False keeps the authors as they are), then coauthor pairs: reviewers who wrote a paper
    together, plus a few random same-region pairs.
    """
    s = instance.similarity
    if drawAuthors and not keepExisting:
        instance.authors = [[] for _ in range(instance.numPapers)]
    if drawAuthors:
        for paper in np.flatnonzero(rng.random(instance.numPapers) < authoredFraction):
            if keepExisting and instance.authors[paper]:
                continue
            pool = np.argsort(-s[paper])[:authorPool]
            instance.authors[paper] = sorted(rng.choice(pool, size=rng.integers(1, maxAuthors + 1),
                                                        replace=False).tolist())
    pairs = set()
    for writers in instance.authors:
        pairs.update((a, b) for i, a in enumerate(writers) for b in writers[i + 1:])
    for a in range(instance.numReviewers):
        for b in range(a + 1, instance.numReviewers):
            if instance.region[a] == instance.region[b] and rng.random() < coauthorNoise:
                pairs.add((a, b))
    instance.coauthorPairs = sorted(pairs)


def attachMetadata(instance, seed=METADATA_SEED, numRegions=NUM_REGIONS, regionAffinity=0.7,
                   authoredFraction=0.5, maxAuthors=3, authorPool=15, coauthorNoise=0.002):
    """
    Synthetic reviewer metadata for benchmark and empirical instances, tied to the similarity structure
    (in place, returns instance):
    - region: each reviewer's cluster (argmax over the top singular vectors of the similarity matrix),
      kept with probability regionAffinity, otherwise uniform. So similar reviewers share regions and
      region diversity costs some quality.
    - seniority: uniform over 0..3.
    - authors and coauthors (_drawAuthorsAndCoauthors). Skipped for real authorship (ICLR 2018), whose
      authors (= its real conflicts) are kept; coauthor pairs then come from them.
    """
    rng = np.random.default_rng(seed)
    numReviewers = instance.numReviewers
    s = instance.similarity
    _, _, vt = np.linalg.svd(s - s.mean(), full_matrices=False)
    cluster = np.abs(vt[:numRegions]).argmax(axis=0)
    instance.region = np.where(rng.random(numReviewers) < regionAffinity, cluster,
                               rng.integers(numRegions, size=numReviewers))
    instance.seniority = rng.integers(0, 4, size=numReviewers)
    _drawAuthorsAndCoauthors(instance, rng, authoredFraction, maxAuthors, authorPool, coauthorNoise,
                             drawAuthors=not instance.realAuthorship)
    return instance


# --- empirical ------------------------------------------------------------------------------------------

def loadEmpiricalInstance(name):
    """An empirical dataset without metadata (bids where the data is bids; ICLR's real authorship)."""
    similarity, ellp, ellr = readSimilarity(name)
    bids = isBids(similarity)
    instance = Instance(name=name, kind="empirical", similarityModel="bids" if bids else "text",
                        similarity=similarity, trueSimilarity=similarity.copy(), ellp=ellp, ellr=ellr,
                        bids=similarity.copy() if bids else None)
    if name.lower() == "iclr2018":
        instance.authors = [np.flatnonzero(row).tolist() for row in iclrConflicts(similarity)]
        instance.realAuthorship = True
    return instance


def empiricalInstance(name, seed=METADATA_SEED, numRegions=NUM_REGIONS):
    """The canonical empirical instance: the dataset plus attachMetadata(seed, numRegions)."""
    instance = attachMetadata(loadEmpiricalInstance(name), seed=seed, numRegions=numRegions)
    instance.seed = seed
    return instance


# --- synthetic ------------------------------------------------------------------------------------------

def _unitRows(m, floor=0.0):
    """Each row scaled to unit L2 norm (norms below floor are raised to it, so empty rows stay 0)."""
    return m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), floor)


def _latentTopics(rng, numPapers, numReviewers, numTopics, concentration):
    """Dirichlet topic mixtures of papers and reviewers, and their cosine (the latent similarity)."""
    paperTopics = rng.dirichlet(np.full(numTopics, concentration), size=numPapers)
    reviewerTopics = rng.dirichlet(np.full(numTopics, concentration), size=numReviewers)
    return paperTopics, reviewerTopics, _unitRows(paperTopics) @ _unitRows(reviewerTopics).T


def textSimilarity(rng, paperTopics, reviewerTopics, vocabulary=500, docWords=200, profileWords=1000,
                   wordConcentration=0.05):
    """Cosine of sampled bag-of-words counts: dense and continuous, like ICLR 2018's text scores."""
    topicWords = rng.dirichlet(np.full(vocabulary, wordConcentration), size=paperTopics.shape[1])
    paperCounts = np.stack([rng.multinomial(docWords, w) for w in paperTopics @ topicWords])
    reviewerCounts = np.stack([rng.multinomial(profileWords, w) for w in reviewerTopics @ topicWords])
    return _unitRows(paperCounts.astype(float), 1e-12) @ _unitRows(reviewerCounts.astype(float), 1e-12).T


def bidSimilarity(rng, latent, bidsPerReviewer=20, bidNoise=0.15):
    """
    Each reviewer bids on about bidsPerReviewer papers, the ones they rank highest by latent similarity
    plus noise: the top third "eager" (1), then "willing" (0.5), then "in a pinch" (0.25), else 0. Sparse
    and discrete, like AAMAS 2015's bids.
    """
    numPapers, numReviewers = latent.shape
    bids = np.zeros_like(latent)
    for r in range(numReviewers):
        count = min(max(1, rng.poisson(bidsPerReviewer)), numPapers)
        ranked = np.argsort(-(latent[:, r] + bidNoise * rng.standard_normal(numPapers)))[:count]
        for rank, paper in enumerate(ranked):
            bids[paper, r] = (1.0, 0.5, 0.25)[min(3 * rank // count, 2)]
    return bids


def generateBenchmark(observation, numPapers=200, numReviewers=120, numTopics=10, topicConcentration=0.3,
                      ellp=3, ellr=6, seed=0, **metadataKwargs):
    """
    A benchmark instance: one latent topic model observed through `observation` ("text", "bids", or
    "mixed" = their average, as conferences that combine both do, e.g. AAAI). Metadata via
    attachMetadata (metadataKwargs). The same seed gives the same latent model under every observation.
    """
    if observation not in BENCHMARK_OBSERVATIONS:
        raise ValueError(f"unknown observation {observation!r}; expected one of {BENCHMARK_OBSERVATIONS}")
    rng = np.random.default_rng(seed)
    paperTopics, reviewerTopics, latent = _latentTopics(rng, numPapers, numReviewers, numTopics,
                                                        topicConcentration)
    text = textSimilarity(rng, paperTopics, reviewerTopics)
    bids = bidSimilarity(rng, latent)
    observed = {"text": text, "bids": bids, "mixed": (text + bids) / 2}[observation]
    instance = Instance(name=f"benchmark-{observation}-{seed}", kind="benchmark", similarityModel=observation,
                        similarity=observed, trueSimilarity=latent, ellp=ellp, ellr=ellr, seed=seed,
                        bids=None if observation == "text" else bids)
    return attachMetadata(instance, seed=seed, **metadataKwargs)


def generateAdversarial(numPapers=100, numReviewers=60, numTopics=8, numRegions=NUM_REGIONS, regionAffinity=0.7,
                        topicConcentration=0.3, numRings=5, ringSize=3, inflateTo=1.0, noise=0.05, ellp=3,
                        ellr=6, seed=0, authoredFraction=0.5, maxAuthors=3, authorPool=15, coauthorNoise=0.002):
    """
    An adversarial instance (threat model of Jecmen et al. 2020 and Xu et al. 2023):
    - each reviewer's region follows their main topic with probability regionAffinity, so assignments that
      maximize similarity tend to put same-region reviewers on a paper (region diversity costs quality);
    - seniority uniform over 0..3; observed similarity = latent + noise, clipped to [0, 1];
    - ring k is built in topic k mod numTopics from its strongest unused experts: each member authors a
      paper (similarity 0 to it), and the other members inflate their observed similarity on it to
      inflateTo, so they get to review it;
    - then, from a separate random stream (the core above is unchanged by it), synthetic authors for the
      other papers and coauthor pairs, as on benchmark instances.
    """
    if numPapers * ellp > numReviewers * ellr:
        raise ValueError("infeasible: numPapers * ellp > numReviewers * ellr")
    if numRings * ringSize > min(numPapers, numReviewers):
        raise ValueError("not enough papers/reviewers for the requested rings")
    rng = np.random.default_rng(seed)
    paperTopics, reviewerTopics, trueSimilarity = _latentTopics(rng, numPapers, numReviewers, numTopics,
                                                                topicConcentration)
    mainTopic = reviewerTopics.argmax(axis=1)
    region = np.where(rng.random(numReviewers) < regionAffinity, mainTopic % numRegions,
                      rng.integers(numRegions, size=numReviewers))
    seniority = np.floor(4 * rng.random(numReviewers)).astype(int)
    reported = np.clip(trueSimilarity + noise * rng.standard_normal(trueSimilarity.shape), 0, 1)

    rings, ringPaperAuthors, usedReviewers, usedPapers = [], [], set(), set()
    for k in range(numRings):
        topic = k % numTopics
        ring = [int(r) for r in np.argsort(-reviewerTopics[:, topic]) if r not in usedReviewers][:ringSize]
        for author in ring:
            paper = next(int(p) for p in np.argsort(-paperTopics[:, topic]) if p not in usedPapers)
            usedPapers.add(paper)
            ringPaperAuthors.append((paper, author))
        usedReviewers.update(ring)
        rings.append(ring)
    authors = [[] for _ in range(numPapers)]
    for paper, author in ringPaperAuthors:
        authors[paper] = [author]
        trueSimilarity[paper, author] = 0.0
        reported[paper, author] = 0.0
        for colluder in next(ring for ring in rings if author in ring):
            if colluder != author:
                reported[paper, colluder] = max(reported[paper, colluder], inflateTo)

    instance = Instance(name=f"adversarial-{seed}", kind="adversarial", similarityModel="noise",
                        similarity=reported, trueSimilarity=trueSimilarity, ellp=ellp, ellr=ellr, seed=seed,
                        region=region, seniority=seniority, authors=authors, rings=rings,
                        ringPaperAuthors=ringPaperAuthors)
    _drawAuthorsAndCoauthors(instance, np.random.default_rng([seed, 1]), authoredFraction, maxAuthors,
                             authorPool, coauthorNoise, keepExisting=True)
    return instance


def generateSynthetic(kind, observation=None, **kwargs):
    """generateAdversarial(**kwargs) for kind "adversarial"; generateBenchmark(observation, **kwargs) for "benchmark"."""
    if kind == "adversarial":
        return generateAdversarial(**kwargs)
    if kind == "benchmark":
        return generateBenchmark(observation, **kwargs)
    raise ValueError(f"unknown synthetic kind {kind!r}; expected 'adversarial' or 'benchmark'")


def instanceRng(seed, name):
    """
    A random stream for one instance, keyed on its name: the instance gets the same draws (attack trials,
    random perturbations) whatever else is in the run (a partial rerun, another --data selection).
    """
    return np.random.default_rng([seed, zlib.crc32(name.encode())])


def suite(kind, quick=False, seeds=None, observations=BENCHMARK_OBSERVATIONS, datasets=EMPIRICAL_DATASETS):
    """
    The canonical instances of one kind, which every experiment runs on:
    - adversarial: seeds 0..9, 100 papers x 60 reviewers;
    - benchmark: every observation (text, bids, mixed) x seeds 0..2, 200 x 120;
    - empirical: the six datasets, smallest first.
    quick: one small (40 x 24) seed per synthetic setting; of the empirical datasets only PrefLib 1-2
    (QUICK_DATASETS), so a quick run never loads a large dataset such as ICLR. seeds / observations /
    datasets narrow the set (an experiment that needs, e.g., continuous scores passes observations).
    """
    if kind == "empirical":
        names = [d for d in EMPIRICAL_DATASETS if d in datasets]
        for name in (n for n in names if n in QUICK_DATASETS) if quick else names:
            yield empiricalInstance(name)
        return
    if kind not in SUITE_SIZE:
        raise ValueError(f"unknown kind {kind!r}; expected one of {KINDS}")
    numPapers, numReviewers = QUICK_SIZE if quick else SUITE_SIZE[kind]
    seedRange = range(seeds if seeds is not None else QUICK_SEEDS if quick else SUITE_SEEDS[kind])
    if kind == "adversarial":
        for seed in seedRange:
            yield generateAdversarial(numPapers=numPapers, numReviewers=numReviewers, seed=seed)
    else:
        for observation in observations:
            for seed in seedRange:
                yield generateBenchmark(observation, numPapers=numPapers, numReviewers=numReviewers, seed=seed)
