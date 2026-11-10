"""
Put experiments/rq1 (pmBridge, bvnSampler), RAMP/ (common, ramp) and HOTCRP/ (hotcrp) on sys.path.
Import this first.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
for path in (HERE.parent / "rq1", REPO_ROOT / "RAMP", REPO_ROOT / "HOTCRP"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
