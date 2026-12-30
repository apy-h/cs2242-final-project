"""Variants of a canonical instance: another observed similarity, or fewer reviewers (tighter capacity)."""

import dataclasses

import numpy as np


def withSimilarity(instance, similarity):
    """The instance as the algorithms see it after a manipulation (true similarity unchanged)."""
    return dataclasses.replace(instance, similarity=similarity)


def dropReviewers(instance, keepShare, rng):
    """
    Keep a random keepShare of the reviewers (sorted, chosen with rng), so the capacity n_r * ellr shrinks
    against the fixed demand n_p * ellp. Authorship, coauthor pairs and rings are restricted to the kept
    reviewers and re-indexed; a paper whose authors were all dropped simply has no author in the instance.
    """
    if keepShare >= 1:
        return instance
    numKeep = int(round(keepShare * instance.numReviewers))
    kept = np.sort(rng.choice(instance.numReviewers, numKeep, replace=False))
    newIndex = {int(r): i for i, r in enumerate(kept)}
    remap = lambda reviewers: [newIndex[r] for r in reviewers if r in newIndex]  # noqa: E731
    rings = [remap(ring) for ring in instance.rings]
    ringPaperAuthors = [(p, newIndex[a]) for p, a in instance.ringPaperAuthors if a in newIndex]
    keptRings = [ring for ring in rings if len(ring) >= 2]
    ringOf = {r for ring in keptRings for r in ring}
    return dataclasses.replace(
        instance, name=f"{instance.name}-keep{keepShare:g}",
        similarity=instance.similarity[:, kept], trueSimilarity=instance.trueSimilarity[:, kept],
        bids=None if instance.bids is None else instance.bids[:, kept],
        region=instance.region[kept], seniority=instance.seniority[kept],
        authors=[remap(writers) for writers in instance.authors],
        coauthorPairs=[(newIndex[a], newIndex[b]) for a, b in instance.coauthorPairs
                       if a in newIndex and b in newIndex],
        rings=keptRings, ringPaperAuthors=[(p, a) for p, a in ringPaperAuthors if a in ringOf])
