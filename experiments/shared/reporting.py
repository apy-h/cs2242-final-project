"""Run-directory I/O and Markdown helpers shared by every experiment's run and report scripts."""

import csv
import json
import math
from pathlib import Path


def writeConfig(args, runDir=None):
    """Write the parsed CLI arguments to <runDir>/config.json (runDir defaults to args.out)."""
    runDir = Path(runDir or args.out)
    config = {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(args).items()}
    (runDir / "config.json").write_text(json.dumps(config, indent=2) + "\n")


def loadRows(path, textFields=()):
    """CSV rows as dicts; every column not in textFields becomes a float ("" and "nan" become NaN)."""
    with open(path) as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        for key, value in row.items():
            if key not in textFields:
                row[key] = float(value) if value != "" else math.nan
    return rows


def fmt(value):
    """3 significant digits; "–" for a missing or non-finite value."""
    if value is None or value == "":
        return "–"
    value = float(value)
    return f"{value:.3g}" if math.isfinite(value) else "–"


def table(header, body):
    """A Markdown table."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(map(str, cells)) + " |" for cells in body]
    return "\n".join(lines)


def directions(signs):
    """'a (higher = better), b (lower = better)' for a {metric: +1 / -1} dict."""
    return ", ".join(f"{k} ({'higher' if s > 0 else 'lower'} = better)" for k, s in signs.items())
