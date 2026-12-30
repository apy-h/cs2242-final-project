import sys
from pathlib import Path

# Tests import the folder's modules by bare name, as its scripts do.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import experimentPaths  # noqa: E402,F401
