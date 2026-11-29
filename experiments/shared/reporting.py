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


def runKind(config):
    """
    A run's kind of data from its config.json. Runs made before the scripts had --data were adversarial,
    or empirical when they list datasets (RQ1's and RQ3(a)'s earlier sweeps).
    """
    data = config.get("data")
    if isinstance(data, str):
        return data
    return "empirical" if "datasets" in config else "adversarial"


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


def meanCi(values, axis=0, level=0.95):
    """
    Mean and the half-width of its t confidence interval over `axis`, ignoring NaNs. The half-width is NaN
    where fewer than two values are finite.
    """
    import numpy as np
    from scipy import stats

    values = np.asarray(values, dtype=float)
    n = np.isfinite(values).sum(axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.nansum(values, axis=axis) / n
        sd = np.sqrt(np.nansum((values - np.expand_dims(mean, axis)) ** 2, axis=axis) / (n - 1))
        half = stats.t.ppf(0.5 + level / 2, np.maximum(n - 1, 1)) * sd / np.sqrt(n)
    return mean, np.where(n >= 2, half, np.nan)


def fmtCi(mean, half):
    """'0.123 ± 0.045', or just the mean when there is no interval."""
    return fmt(mean) if half is None or not math.isfinite(float(half)) else f"{fmt(mean)} ± {fmt(half)}"


def meanCiCell(rows, key):
    """
    One table cell: the mean ± 95% CI over rows (instances, seeds); a single row that has a <key>Se column
    shows its Monte Carlo interval instead (± 1.96 SE over its BvN draws).
    """
    if len(rows) == 1 and math.isfinite(float(rows[0].get(f"{key}Se", math.nan))):
        return fmtCi(rows[0][key], 1.959964 * float(rows[0][f"{key}Se"]))
    return fmtCi(*meanCi([r[key] for r in rows]))


def directions(signs):
    """'a (higher = better), b (lower = better)' for a {metric: +1 / -1} dict."""
    return ", ".join(f"{k} ({'higher' if s > 0 else 'lower'} = better)" for k, s in signs.items())
