"""Solve Taylor's LP on a random affinity matrix and print the Sec. 2.1 diagnostics."""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from default import optimalAssignment  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--papers", type=int, default=100)
    parser.add_argument("--reviewers", type=int, default=60)
    parser.add_argument("--paperCap", type=int, default=3)
    parser.add_argument("--reviewerCap", type=int, default=6)
    parser.add_argument("--candidates", type=int, default=5, help="soft assignments per paper (CVPR'06: 3 of 5)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--exactDemand", action="store_true")
    args = parser.parse_args()

    # Each paper gets `candidates` reviewers ranked with scores candidates..1 (the Sec. 2.1 example).
    rng = np.random.default_rng(args.seed)
    A = np.zeros((args.papers, args.reviewers))
    for p in range(args.papers):
        A[p, rng.choice(args.reviewers, args.candidates, replace=False)] = np.arange(args.candidates, 0, -1)

    out = optimalAssignment(A, args.paperCap, args.reviewerCap, exactDemand=args.exactDemand)
    print(f"assignments        {out.B.sum()} / {args.papers * args.paperCap}")
    print(f"incomplete papers  {len(out.incompletePapers)}")
    print(f"total affinity     {out.totalAffinity:.1f} / {out.maxAffinity:.1f} max "
          f"({out.totalAffinity / out.maxAffinity:.1%})")
    print(f"max reviewer load  {out.loadPerReviewer.max()} (cap {args.reviewerCap})")
    print(f"solve time         {out.solveTime * 1e3:.1f} ms")


if __name__ == "__main__":
    main()
