import math
from types import SimpleNamespace

import numpy as np
import pytest

from pmDatasets import REAL_DATASETS, isBids, loadRealDataset, readPmDataset
from reporting import directions, fmt, loadRows, table, writeConfig


@pytest.mark.parametrize("name, shape, ellr", [
    ("preflib1", (54, 31), 6), ("preflib2", (52, 24), 7), ("Preflib2", (52, 24), 7), ("preflib3", (176, 146), 6),
    ("aamas2015", (613, 201), 12), ("iclr2018", (911, 2435), 6)])
def testReadPmDatasetFollowsPmLoads(name, shape, ellr):
    similarity, ellp, datasetEllr = readPmDataset(name)
    assert similarity.shape == shape and (ellp, datasetEllr) == (3, ellr)  # PM/python/classes.py
    assert isBids(similarity) == (name != "iclr2018")


def testOnlyIclrHasConflictsAndTheyArePlrasMask():
    similarity, conflicts, _, _ = loadRealDataset("iclr2018")
    assert conflicts.shape == similarity.shape and conflicts.sum() == 3135
    assert all(loadRealDataset(name)[1] is None for name in REAL_DATASETS if name != "iclr2018")


def testFmtAndTable():
    assert [fmt(v) for v in (0.123456, "", None, math.nan, "2")] == ["0.123", "–", "–", "–", "2"]
    assert table(["a", "b"], [[1, "x"]]) == "| a | b |\n|---|---|\n| 1 | x |"
    assert directions({"q": +1, "risk": -1}) == "q (higher = better), risk (lower = better)"


def testConfigRoundTripsThroughLoadRows(tmp_path):
    writeConfig(SimpleNamespace(out=tmp_path, seed=3))
    assert (tmp_path / "config.json").read_text() == f'{{\n  "out": "{tmp_path}",\n  "seed": 3\n}}\n'
    (tmp_path / "rows.csv").write_text("name,value,missing\nx,1.5,\n")
    [row] = loadRows(tmp_path / "rows.csv", textFields=("name",))
    assert row["name"] == "x" and row["value"] == 1.5 and np.isnan(row["missing"])
