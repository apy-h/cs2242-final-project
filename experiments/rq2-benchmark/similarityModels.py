"""
Synthetic RQ2 instances: one latent topic model, observed through different similarity generation
models. Quality is always judged on the latent similarity, so the methods can be compared on how
well they cope with each kind of observed signal.

- latent ("true") similarity: cosine of paper and reviewer topic mixtures (Dirichlet).
- text: each paper is a bag of docWords words, each reviewer profile a bag of profileWords words,
  drawn from topic mixtures over a shared vocabulary; similarity = cosine of the word counts. Dense
  and continuous, like ICLR 2018's text-matching scores.
- bids: each reviewer bids on about bidsPerReviewer papers, the ones they rank highest by latent
  similarity plus noise; the top third are "eager" (1), then "willing" (0.5), then "in a pinch"
  (0.25), everything else 0. Sparse and discrete, like AAMAS 2015's {0, .25, .5, 1}.
- mixed: the average of text and bids, as conferences that combine both do (e.g. AAAI, see
  MILP/compute_scores.py).
"""

import numpy as np

from benchInstance import BenchInstance, attachMetadata

SIMILARITY_MODELS = ("text", "bids", "mixed")


def _unitRows(m, floor=0.0):
    """Each row scaled to unit L2 norm (norms below floor are raised to it, so empty rows stay 0)."""
    return m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), floor)


def _latent(rng, numPapers, numReviewers, numTopics, concentration):
    paperTopics = rng.dirichlet(np.full(numTopics, concentration), size=numPapers)
    reviewerTopics = rng.dirichlet(np.full(numTopics, concentration), size=numReviewers)
    return paperTopics, reviewerTopics, _unitRows(paperTopics) @ _unitRows(reviewerTopics).T


def textSimilarity(rng, paperTopics, reviewerTopics, vocabulary=500, docWords=200, profileWords=1000,
                   wordConcentration=0.05):
    topicWords = rng.dirichlet(np.full(vocabulary, wordConcentration), size=paperTopics.shape[1])
    paperCounts = np.stack([rng.multinomial(docWords, w) for w in paperTopics @ topicWords])
    reviewerCounts = np.stack([rng.multinomial(profileWords, w) for w in reviewerTopics @ topicWords])
    return _unitRows(paperCounts.astype(float), 1e-12) @ _unitRows(reviewerCounts.astype(float), 1e-12).T


def bidSimilarity(rng, latent, bidsPerReviewer=20, bidNoise=0.15):
    numPapers, numReviewers = latent.shape
    bids = np.zeros_like(latent)
    for r in range(numReviewers):
        count = min(max(1, rng.poisson(bidsPerReviewer)), numPapers)
        ranked = np.argsort(-(latent[:, r] + bidNoise * rng.standard_normal(numPapers)))[:count]
        for rank, paper in enumerate(ranked):
            bids[paper, r] = (1.0, 0.5, 0.25)[min(3 * rank // count, 2)]
    return bids


def generateBenchInstance(similarityModel, numPapers=200, numReviewers=120, numTopics=10,
                          topicConcentration=0.3, ellp=3, ellr=6, seed=0, **metadataKwargs):
    """
    One synthetic BenchInstance observed through `similarityModel` ("text", "bids" or "mixed"), with
    quality judged on the latent similarity and synthetic metadata attached (metadataKwargs go to
    attachMetadata). The same seed gives the same latent model under every similarity model.
    """
    if similarityModel not in SIMILARITY_MODELS:
        raise ValueError(f"unknown similarity model {similarityModel!r}; "
                         f"expected one of {SIMILARITY_MODELS}")
    rng = np.random.default_rng(seed)
    paperTopics, reviewerTopics, latent = _latent(rng, numPapers, numReviewers, numTopics,
                                                  topicConcentration)
    text = textSimilarity(rng, paperTopics, reviewerTopics)
    bids = bidSimilarity(rng, latent)
    observed = {"text": text, "bids": bids, "mixed": (text + bids) / 2}[similarityModel]
    instance = BenchInstance(name=f"synthetic-{similarityModel}-{seed}", similarityModel=similarityModel,
                             similarity=observed, trueSimilarity=latent, ellp=ellp, ellr=ellr,
                             bids=None if similarityModel == "text" else bids)
    return attachMetadata(instance, seed=seed, **metadataKwargs)
