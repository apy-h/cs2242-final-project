"""
Put this experiment's lib/ and experiments/shared on sys.path and run the repo-wide path setup
(repoPaths). Every experiment folder has an identical copy of this file; import it before anything else.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parent / "shared"))
import repoPaths  # noqa: E402,F401

if (HERE / "lib").is_dir() and str(HERE / "lib") not in sys.path:
    sys.path.insert(1, str(HERE / "lib"))
