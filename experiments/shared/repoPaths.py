"""
Repo locations, and the sys.path setup every experiment shares. Each experiment folder's experimentPaths.py
puts this folder (and its own lib/) on sys.path and imports this module, so import that shim first.

On sys.path afterwards: experiments/shared (everything more than one experiment uses; experiment folders
never import from each other), RAMP/ (packages `common`, `ramp`) and HOTCRP/ (package `hotcrp`).
PM/python is added by pmBridge alone: its modules have generic names (algorithms, metrics, classes,
utils) that would shadow ours, so no experiment module may use those names.
"""

import sys
from pathlib import Path

SHARED = Path(__file__).resolve().parent
EXPERIMENTS = SHARED.parent
REPO_ROOT = EXPERIMENTS.parent

# Inserted after sys.path[0], so the running script's own folder still wins a name clash.
for path in (SHARED, REPO_ROOT / "RAMP", REPO_ROOT / "HOTCRP"):
    if str(path) not in sys.path:
        sys.path.insert(1, str(path))
