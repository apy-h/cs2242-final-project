import sys
from pathlib import Path

# The rq2 modules import each other by bare name, as when benchmark.py runs as a script.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rq2Paths  # noqa: E402,F401
