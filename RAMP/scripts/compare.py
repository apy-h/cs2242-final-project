"""Run Default / PLRA / PM / RAMP on one instance and print a Table-3-style comparison."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ramp import buildSupport, defaultConfig, normalizeQuality, plraConfig, pmConfig, rampConfig, run
from ramp.toy import toyInstance

ROWS = ["runtime", "normQuality", "support", "entropy", "avgMaxProb", "l2Norm",
        "diversity", "coauthorPairs", "twoCycles", "seniority"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--papers", type=int, default=10)
    parser.add_argument("--reviewers", type=int, default=12)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    inst = toyInstance(args.papers, args.reviewers, seed=args.seed)
    configs = {"default": defaultConfig(), "plra": plraConfig(), "pm": pmConfig(), "ramp": rampConfig()}
    support = buildSupport(inst)  # shared so all methods see the same candidates
    results = normalizeQuality({name: run(inst, cfg, seed=args.seed, support=support)
                                for name, cfg in configs.items()})

    print(f"{'metric':<14}" + "".join(f"{n:>12}" for n in results))
    for row in ROWS:
        cells = [res.metrics.get(row, float("nan")) for res in results.values()]
        print(f"{row:<14}" + "".join(f"{c:>12.3f}" if isinstance(c, float) else f"{c:>12}" for c in cells))


if __name__ == "__main__":
    main()
