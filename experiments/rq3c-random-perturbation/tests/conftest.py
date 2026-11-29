import sys
from pathlib import Path

# The rq3c modules import each other by bare name, as when they run as scripts.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rq3cPaths  # noqa: E402,F401
