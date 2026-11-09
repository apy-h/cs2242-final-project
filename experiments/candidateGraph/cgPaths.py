"""Put experiments/rq2 (and through it experiments/rq1 and RAMP/) on sys.path. Import this first."""

import sys
from pathlib import Path

RQ2 = Path(__file__).resolve().parents[1] / "rq2"
if str(RQ2) not in sys.path:
    sys.path.insert(0, str(RQ2))

import rq2Paths  # noqa: E402,F401
