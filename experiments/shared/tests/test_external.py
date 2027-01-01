"""External datasets (need `python scripts/fetchExternalData.py` first; skipped when data/external is empty)."""
import numpy as np
import pytest

from externalDatasets import AAMAS_ZIP, BIDDING_DIR, ICLR_FILE, externalInstance
from rules import ruleViolations

needsAamas = pytest.mark.skipif(not AAMAS_ZIP.exists(), reason="run scripts/fetchExternalData.py aamas2021")
needsBidding = pytest.mark.skipif(not BIDDING_DIR.exists(), reason="run scripts/fetchExternalData.py maliciousBidding")


@needsAamas
def testAamas2021Shape():
    inst = externalInstance("aamas2021")
    assert inst.similarity.shape == (526, 667) and (inst.ellp, inst.ellr) == (3, 12)
    assert int(inst.extraConflicts.sum()) == 2945 and (inst.similarity[inst.extraConflicts] == 0).all()
    assert int((inst.seniority == 3).sum()) == 71 and int((inst.seniority == 0).sum()) == 596
    assert set(np.unique(inst.similarity)) == {0.0, 0.25, 0.5, 1.0}
    # conflicts are not authorship: authorship() holds only attachMetadata's synthetic authors
    assert inst.conflicts().sum() >= 2945 and (inst.conflicts() & inst.extraConflicts).sum() == 2945
    assert inst.authorship().sum() < inst.conflicts().sum()


@needsAamas
def testAamas2021ConflictsAreNotAuthorship():
    inst = externalInstance("aamas2021")
    # a draw that puts reviewers only on declared-conflict pairs must count as conflict violations
    bad = np.zeros(inst.similarity.shape, dtype=bool)
    bad[inst.extraConflicts] = True
    assert ruleViolations(inst, bad)["conflict"] == 2945


@needsBidding
def testMaliciousBiddingShape():
    inst = externalInstance("maliciousBidding")
    assert inst.similarity.shape == (28, 56) and (inst.ellp, inst.ellr) == (3, 3)
    assert inst.realAuthorship and int(inst.conflicts().sum()) == 56 and all(len(a) == 2 for a in inst.authors)
    assert not np.array_equal(inst.similarity, inst.trueSimilarity)  # malicious bids differ from honest ones


def _writeFakeS2orc(directory, pickleProtocol=4):
    """A tiny S2ORC-format copy (3 papers, 4 reviewers) in the documented layout, tpms/label reviewers x papers."""
    import json
    import pickle
    directory.mkdir(parents=True, exist_ok=True)
    tpms = np.array([[0.9, 0.1, 0.2], [0.2, 0.8, 0.1], [0.3, 0.3, 0.7], [0.5, 0.4, 0.6]])  # 4 reviewers x 3 papers
    with open(directory / "tensor_data.pl", "wb") as f:
        pickle.dump({"tpms": tpms, "label": np.zeros((4, 3)), "r_subject": np.zeros((4, 2))}, f, pickleProtocol)
    papers = {str(i): {"title": f"Paper {i}!", "abstract": "a", "authors": ["x"]} for i in range(3)}
    reviewers = {
        "0": {"name": "A", "papers": [{"title": "paper 0", "abstract": "", "authors": []}]},   # wrote paper 0
        "1": {"name": "B", "papers": [{"title": "PAPER 0.", "abstract": "", "authors": []},     # coauthor of A
                                      {"title": "paper 1", "abstract": "", "authors": []}]},
        "2": {"name": "C", "papers": [{"title": "not in the conference", "abstract": "", "authors": []}]},
        "3": {"name": "D", "papers": []}}
    (directory / "papers_dictionary.json").write_text(json.dumps(papers))
    (directory / "reviewers_dictionary.json").write_text(json.dumps(reviewers))
    return tpms


def testS2orcLoaderReadsTheDocumentedFormat(tmp_path, monkeypatch):
    import externalDatasets
    tpms = _writeFakeS2orc(tmp_path)
    monkeypatch.setattr(externalDatasets, "S2ORC_DIR", tmp_path)
    inst = externalInstance("s2orc")
    assert inst.similarity.shape == (3, 4) and np.allclose(inst.similarity, tpms.T)  # transposed to P x R
    assert inst.authors == [[0, 1], [1], []]                 # matched by normalized title, not by name
    assert inst.realAuthorship and int(inst.authorship().sum()) == 3 and inst.bids is None
    assert (0, 1) in {tuple(pair) for pair in inst.coauthorPairs}  # A and B wrote paper 0 together


def testS2orcRefusesArbitraryPickles(tmp_path, monkeypatch):
    import os
    import pickle

    import externalDatasets

    class Evil:
        def __reduce__(self):
            return (os.system, ("echo should-not-run",))

    _writeFakeS2orc(tmp_path)
    (tmp_path / "tensor_data.pl").write_bytes(pickle.dumps({"tpms": Evil()}))
    monkeypatch.setattr(externalDatasets, "S2ORC_DIR", tmp_path)
    with pytest.raises(pickle.UnpicklingError):
        externalInstance("s2orc")


def _fakeIclr(path):
    import pandas as pd
    rows = [(2024, "graph networks", "learning on graph data with networks", "A, B"),
            (2024, "graph learning", "networks for graph data", "A, C"),
            (2024, "image models", "vision learning for image data", "B, C"),
            (2024, "solo work", "learning from data", "D"),
            (2023, "old graph work", "graph networks old", "A, D")]
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["year", "title", "abstract", "authors"]).to_parquet(path)


def testIclrReadsAuthorsAsReviewers(tmp_path, monkeypatch):
    pytest.importorskip("pyarrow")
    pytest.importorskip("sklearn")
    import externalDatasets
    _fakeIclr(tmp_path / "iclr.parquet")
    monkeypatch.setattr(externalDatasets, "ICLR_FILE", tmp_path / "iclr.parquet")
    similarity, authors, seniority = externalDatasets.readIclr(topK=None)
    assert similarity.shape == (4, 3)                         # 4 papers of 2024; A, B, C have 2+ papers, D has 1
    assert authors == [[0, 1], [0, 2], [1, 2], []]            # D is not a reviewer; the 2023 paper is not a paper
    assert seniority.tolist() == [3, 0, 0]                    # A has 3 papers across years, the top quarter of 3
    assert similarity[0, 0] > similarity[2, 0]                # graph paper is closer to A's graph profile
    assert (similarity >= 0).all() and (similarity <= 1 + 1e-6).all()


def testIclrKeepsOnlyTopKPerPaperAndReviewer():
    from externalDatasets import _keepTopK
    sim = np.array([[0.9, 0.5, 0.1], [0.2, 0.8, 0.7], [0.3, 0.4, 0.6]])
    kept = _keepTopK(sim, 1) > 0
    # each paper's best reviewer is (0, 0), (1, 1), (2, 2); each reviewer's best paper is rows 0, 1, 1
    assert kept.tolist() == [[True, False, False], [False, True, True], [False, False, True]]
    assert np.array_equal(_keepTopK(sim, 3), sim)


@pytest.mark.skipif(not ICLR_FILE.exists(), reason="run scripts/fetchExternalData.py iclr2024")
def testIclr2024RealData():
    from externalDatasets import readIclr
    similarity, authors, seniority = readIclr()
    assert similarity.shape == (7401, 6221)
    assert sum(map(len, authors)) == 20054 and int((seniority == 3).sum()) == 1556
    assert int((similarity > 0).sum(axis=1).min()) >= 1000    # every paper keeps at least its top 1,000
