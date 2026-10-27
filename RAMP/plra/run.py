"""PLRA with maxprob < 1 (upstream algo_name 'Randomized').

Usage, from RAMP/:  python plra/run.py [--config plra/config.yaml]
"""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import runner  # noqa: E402
from plra.algorithm import PLRA  # noqa: E402


def maxprob_for(config):
    return runner.config_value(config, "maxprob", 1.0)


def solve_fractional(instance, config, reviewer_pool):
    return PLRA(
        instance,
        maxprob=maxprob_for(config),
        dynamic_maxprob=config.get("dynamic_maxprob"),
        reviewer_pool=reviewer_pool,
    )


ALGORITHM = SimpleNamespace(
    name="Randomized", solve_fractional=solve_fractional, maxprob_for=maxprob_for
)

if __name__ == "__main__":
    sys.exit(runner.main(ALGORITHM, str(Path(__file__).with_name("config.yaml"))))
