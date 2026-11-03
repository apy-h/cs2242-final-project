import sys
from pathlib import Path

# The rq3 modules import each other by bare name, as when frontier.py runs as a script.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rq3Paths  # noqa: E402,F401
