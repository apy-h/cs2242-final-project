"""PM-Quadratic (upstream algo_name 'Perturbed_Maximization').

Usage, from RAMP/:  python pm/run.py [--config pm/config.yaml]
"""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import runner  # noqa: E402
from pm.algorithm import PMQ  # noqa: E402


def maxprob_for(config):
    return runner.config_value(config, "maxprob", 1.0)


def solve_fractional(instance, config, reviewer_pool):
    return PMQ(
        instance,
        beta=runner.config_value(config, "beta", 0.1),
        maxprob=maxprob_for(config),
        dynamic_maxprob=config.get("dynamic_maxprob"),
        reviewer_pool=reviewer_pool,
    )


ALGORITHM = SimpleNamespace(
    name="Perturbed_Maximization", solve_fractional=solve_fractional, maxprob_for=maxprob_for
)

if __name__ == "__main__":
    sys.exit(runner.main(ALGORITHM, str(Path(__file__).with_name("config.yaml"))))
