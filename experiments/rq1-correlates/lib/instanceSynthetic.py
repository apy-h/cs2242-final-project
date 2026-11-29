"""
Synthetic reviewer-assignment instances with planted adversaries, for RQ1.

- Similarity follows a topic model: papers and reviewers get Dirichlet topic mixtures and their
  true similarity is the cosine of the two mixtures.
- Each reviewer's region follows their main topic (with probability regionAffinity), so assignments
  that maximize similarity tend to put same-region reviewers on a paper. That makes region diversity
  a real trade-off rather than free.
- Collusion rings follow the threat model of Jecmen et al. 2020 (PLRA, Sec. 1) and Xu et al. 2023
  (PM, Sec. 1): each ring member authors a paper, and the other members inflate their reported
  similarity on it so they get to review it.
- Algorithms only see reportedSimilarity (true similarity plus noise, plus ring inflation). Outcomes
  are judged on trueSimilarity.

Authors never review their own paper in this model, but PM/ has no conflict-of-interest constraint, so
the author's own pair gets similarity 0 (no incentive) and any leftover mass is reported as
conflictMass instead of being forbidden.
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class SyntheticInstance:
    trueSimilarity: np.ndarray      # (P x R) similarity outcomes are judged on
    reportedSimilarity: np.ndarray  # (P x R) what the algorithms see
    region: np.ndarray              # (R,) region of each reviewer
    seniority: np.ndarray           # (R,) int level 0..3; senior = level >= assignmentMetrics.SENIOR
    authorOf: np.ndarray            # (P,) reviewer who wrote each paper, -1 if not a reviewer
    rings: list                     # each ring is a list of reviewer indices
    ellp: int                       # reviewers per paper
    ellr: int                       # max papers per reviewer
    seed: int

    @property
    def numPapers(self):
        return self.trueSimilarity.shape[0]

    @property
    def numReviewers(self):
        return self.trueSimilarity.shape[1]

    @property
    def numRegions(self):
        return int(self.region.max()) + 1

    def conflicts(self):
        """(P x R) bool: each author's own paper (PM/ cannot forbid it; see the module docstring)."""
        mask = np.zeros(self.trueSimilarity.shape, dtype=bool)
        papers = np.flatnonzero(self.authorOf >= 0)
        mask[papers, self.authorOf[papers]] = True
        return mask

    def ringPapers(self):
        """(paper, colluders) for every ring member's paper; colluders are the other ring members."""
        out = []
        for ring in self.rings:
            for author in ring:
                for paper in np.flatnonzero(self.authorOf == author):
                    out.append((int(paper), [r for r in ring if r != author]))
        return out

    def ringReviewers(self):
        return {r for ring in self.rings for r in ring}


def generateInstance(numPapers=100, numReviewers=60, numTopics=8, numRegions=4, regionAffinity=0.7,
                     topicConcentration=0.3, numRings=5, ringSize=3, inflateTo=1.0,
                     noise=0.05, ellp=3, ellr=6, seed=0):
    """Draw one instance. Ring k is built in topic k mod numTopics, from its strongest unused experts."""
    if numPapers * ellp > numReviewers * ellr:
        raise ValueError("infeasible: numPapers * ellp > numReviewers * ellr")
    if numRings * ringSize > min(numPapers, numReviewers):
        raise ValueError("not enough papers/reviewers for the requested rings")
    rng = np.random.default_rng(seed)

    paperTopics = rng.dirichlet(np.full(numTopics, topicConcentration), size=numPapers)
    reviewerTopics = rng.dirichlet(np.full(numTopics, topicConcentration), size=numReviewers)
    unitPapers = paperTopics / np.linalg.norm(paperTopics, axis=1, keepdims=True)
    unitReviewers = reviewerTopics / np.linalg.norm(reviewerTopics, axis=1, keepdims=True)
    trueSimilarity = unitPapers @ unitReviewers.T

    mainTopic = reviewerTopics.argmax(axis=1)
    region = np.where(rng.random(numReviewers) < regionAffinity, mainTopic % numRegions,
                      rng.integers(numRegions, size=numReviewers))
    # Uniform over 0..3, as on the benchmark instances (so half the reviewers are senior).
    seniority = np.floor(4 * rng.random(numReviewers)).astype(int)

    reportedSimilarity = np.clip(trueSimilarity + noise * rng.standard_normal(trueSimilarity.shape), 0, 1)

    authorOf = np.full(numPapers, -1)
    rings, usedReviewers, usedPapers = [], set(), set()
    for k in range(numRings):
        topic = k % numTopics
        experts = [r for r in np.argsort(-reviewerTopics[:, topic]) if r not in usedReviewers][:ringSize]
        ring = [int(r) for r in experts]
        for author in ring:
            paper = next(int(p) for p in np.argsort(-paperTopics[:, topic]) if p not in usedPapers)
            usedPapers.add(paper)
            authorOf[paper] = author
        usedReviewers.update(ring)
        rings.append(ring)

    for paper in np.flatnonzero(authorOf >= 0):
        author = authorOf[paper]
        trueSimilarity[paper, author] = 0.0
        reportedSimilarity[paper, author] = 0.0
        ring = next(ring for ring in rings if author in ring)
        for colluder in ring:
            if colluder != author:
                reportedSimilarity[paper, colluder] = max(reportedSimilarity[paper, colluder], inflateTo)

    return SyntheticInstance(trueSimilarity, reportedSimilarity, region, seniority, authorOf, rings,
                             ellp, ellr, seed)


def manipulationTrials(instance, numTrials, rng):
    """
    Draw (paper, reviewer) targets for the counterfactual manipulation test: an honest reviewer (not in
    a ring, not the author) whose reported similarity on the paper is in the middle of their own row
    (25th-75th percentile), so raising it to 1 is a meaningful bid rather than a no-op.
    """
    ringReviewers = instance.ringReviewers()
    honest = [r for r in range(instance.numReviewers) if r not in ringReviewers]
    trials = []
    while len(trials) < numTrials:
        reviewer = int(rng.choice(honest))
        row = instance.reportedSimilarity[:, reviewer]
        low, high = np.quantile(row, [0.25, 0.75])
        candidates = np.flatnonzero((row >= low) & (row <= high) & (instance.authorOf != reviewer))
        if candidates.size:
            trials.append((int(rng.choice(candidates)), reviewer))
    return trials
