"""Put experiments/shared on sys.path and run its repo-wide path setup (repoPaths). Import this first."""

import sys
from pathlib import Path

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "shared"))
import repoPaths  # noqa: E402,F401
