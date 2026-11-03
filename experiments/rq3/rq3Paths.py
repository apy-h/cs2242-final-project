"""Put experiments/rq1, experiments/rq2 and RAMP/ (common, ramp) on sys.path. Import this first."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
for path in (HERE.parent / "rq1", HERE.parent / "rq2", REPO_ROOT / "RAMP"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
