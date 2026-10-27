"""RAMP (upstream algo_name 'RAMP').

Usage, from RAMP/:  python ramp/run.py [--config ramp/config.yaml]
"""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import runner  # noqa: E402
from ramp.algorithm import ramp  # noqa: E402


def maxprob_for(config):
    return runner.config_value(config, "maxprob", 1.0)


def solve_fractional(instance, config, reviewer_pool):
    return ramp(
        instance,
        beta=runner.config_value(config, "beta", 0.1),
        reward_region=runner.config_value(config, "reward_region", 0.2),
        pen_coauthor=runner.config_value(config, "pen_coauthor", 0.1),
        pen_2cycle=runner.config_value(config, "pen_2cycle", 0.2),
        maxprob=maxprob_for(config),
        dynamic_maxprob=config.get("dynamic_maxprob"),
        reviewer_pool=reviewer_pool,
    )


ALGORITHM = SimpleNamespace(
    name="RAMP", solve_fractional=solve_fractional, maxprob_for=maxprob_for
)

if __name__ == "__main__":
    sys.exit(runner.main(ALGORITHM, str(Path(__file__).with_name("config.yaml"))))
