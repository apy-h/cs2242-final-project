"""
Sample integral assignments from a marginal matrix x with the RAMP authors' C++ BvN sampler
(RAMP/common/cpp/bvn.cpp, built with `make -C RAMP/common`). PM/python has no sampler of its own.

The sampler needs probabilities quantized to 1e-7 units with integral paper sums and within the
reviewer capacities. That is done once per x with RAMP/common/sampling.py's
_round_paper_probabilities, through a minimal view of the instance. The sampler's baseline mode
(no --optimize-sampling) is plain dependent rounding: it preserves every marginal.

The binary seeds itself from the clock, so sample sets are not reproducible bit for bit; metrics
estimated from them carry Monte Carlo error only.
"""

import subprocess
from collections import defaultdict

import numpy as np

from repoPaths import REPO_ROOT
from common import sampling as rampSampling  # RAMP/common (on sys.path via repoPaths)

BVN_BINARY = REPO_ROOT / "RAMP" / "common" / "build" / "bin" / "bvn"


class _RampView:
    """The attributes _round_paper_probabilities reads from RAMP's InputInstance."""

    def __init__(self, numPapers, numReviewers, ellr):
        self.np = numPapers
        self.nr = numReviewers
        self.constraint = [{} for _ in range(numPapers)]
        self.ellr = [ellr] * numReviewers

    def paper_id(self, paper):
        return str(paper)

    def reviewer_id(self, reviewer):
        return str(reviewer)


def repairMarginals(x, ellr, maxprob):
    """
    Remove solver-tolerance error (~1e-6) so x can be quantized exactly: clip to [0, maxprob], zero the
    entries the quantizer would drop anyway (<= its EPSILON; many tiny ones add up to whole 1e-7 units),
    scale down any reviewer column whose load exceeds ellr, then put each paper row's residual to the
    nearest integer on the entry with the most room (below the cap and in its reviewer's load).
    """
    x = np.clip(np.asarray(x, dtype=float), 0.0, maxprob)
    x[x <= rampSampling.EPSILON] = 0.0
    load = x.sum(axis=0)
    over = load > ellr
    x[:, over] *= ellr / load[over]
    load = x.sum(axis=0)
    for p in range(x.shape[0]):
        residual = round(x[p].sum()) - x[p].sum()
        room = np.minimum(maxprob - x[p], ellr - load) if residual > 0 else x[p]
        r = int(np.argmax(room))
        if room[r] < abs(residual):
            raise RuntimeError(f"cannot repair row {p}: residual {residual:.2e}, room {room[r]:.2e}")
        x[p, r] += residual
        load[r] += residual
    return x


class BvnSampler:
    """
    Draws integral assignments whose expectation is x (each pair is assigned with probability x[p, r]).

    region / coauthorPairs / optimizeSampling feed bvn.cpp's RAMP mode (--optimize-sampling), which
    steers rounding away from same-region and coauthor reviewer pairs on a paper. Without them it is
    plain marginal-preserving dependent rounding.
    """

    def __init__(self, x, ellr, maxprob, region=None, coauthorPairs=(), optimizeSampling=False):
        if not BVN_BINARY.is_file():
            raise RuntimeError(f"BvN sampler not found at {BVN_BINARY}; build it with "
                               "`make -C RAMP/common`")
        x = repairMarginals(x, ellr, maxprob)
        self.numPapers, self.numReviewers = x.shape
        probabilities = [defaultdict(float, ((int(r), float(x[p, r]))
                                             for r in np.flatnonzero(x[p] > rampSampling.EPSILON)))
                         for p in range(self.numPapers)]
        view = _RampView(self.numPapers, self.numReviewers, ellr)
        papersForReviewer = rampSampling._round_paper_probabilities(view, probabilities, maxprob)

        self.quantized = np.zeros_like(x)
        for p, row in enumerate(probabilities):
            for r, value in row.items():
                self.quantized[p, r] = value
        # Input format read by bvn.cpp main(): counts, per-reviewer "region institution", coauthor
        # pairs, then "reviewer paperVertex probability" edges (see RAMP/common/sampling.py _sampler_input).
        region = np.zeros(self.numReviewers, dtype=int) if region is None else np.asarray(region)
        lines = [f"{self.numReviewers} {self.numPapers}"]
        lines += [f"{int(g)} 1" for g in region]
        lines.append(str(len(coauthorPairs)))
        lines += [f"{a} {b}" for a, b in coauthorPairs]
        for r, papers in enumerate(papersForReviewer):
            lines += [f"{r} {p + self.numReviewers} {probabilities[p][r]:.7f}" for p in papers]
        self.samplerInput = "\n".join(lines) + "\n"
        self.command = [str(BVN_BINARY)] + (["--optimize-sampling"] if optimizeSampling else [])

    def sample(self):
        """One integral (P x R) assignment."""
        result = subprocess.run(self.command, input=self.samplerInput, text=True,
                                capture_output=True, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"BvN sampler failed: {result.stderr.strip() or result.returncode}")
        assignment = np.zeros((self.numPapers, self.numReviewers), dtype=bool)
        for line in result.stdout.split("\n"):
            if line.strip():
                reviewer, paperVertex = map(int, line.split())
                assignment[paperVertex - self.numReviewers, reviewer] = True
        return assignment

    def sampleMany(self, numSamples):
        """(numSamples x P x R) bool array of independent draws."""
        return np.stack([self.sample() for _ in range(numSamples)])
