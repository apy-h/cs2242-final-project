import sys
from pathlib import Path

# Make `import ramp` work without installing the package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
