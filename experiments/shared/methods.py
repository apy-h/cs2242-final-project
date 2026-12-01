"""
Run each RQ2 method on a Instance through its authors' unmodified code, and return the (P x R)
marginal assignment matrix.

- Default / PLRA / PM-Q / PM-E: PM/python/algorithms.py PLRA (maxprob 1 for Default, the cap Q for
  PLRA), PMQ and PME, via experiments/shared/pmBridge.py. PM has no conflict-of-interest constraint,
  so conflicted pairs get similarity 0, below every allowed pair (see feasibleSimilarity); any leftover
  mass shows up in the conflictMass metric. (A negative similarity would make PMQ's objective
  non-concave.)
- RAMP: RAMP/ramp/algorithm.py ramp(), called in-process on a RAMP InputInstance loaded from the five
  CSVs that RAMP/common/buildinstance.py reads. Conflicts are passed as constraint -1. RAMP's coauthor
  and 2-cycle terms only range over bid pairs, so they are inactive on text-only data, as upstream.
- MILP: MILP/iter_solve.py (AAAI) in its own environment (.venv-milp) through milpGurobi.py. Every
  reviewer is a PC member. MILP gets the same similarity as its text scores (ntpms = nacl = nk) and,
  where the data has bids, the bids on AAAI's scale, so it combines them its own way
  (score = text^(1/exponent(bid)), MILP/compute_scores.py).
- HotCRP: our port of HotCRP's default review autoassigner (HOTCRP/hotcrp, min-cost max-flow). It gets
  the floored similarity as each reviewer's preference (only the per-reviewer rank order matters),
  conflicts as HotCRP conflicts, count = ellp and max_load = ellr. It ignores regions, seniority and
  coauthors, as HotCRP's default does. Ties are broken with a fixed seed, as HotCRP shuffles its flow
  network; the result is one deterministic 0/1 matching.
- FIRM-PLRA / FIRM-PM-Q / FIRM-RAMP: FIRM (marginals.py Step 1 with that objective at cap q = Q / c, then
  firm.py Steps 2-4), the algorithm RQ4 introduces. FIRM samples its own assignments, so runFirmMethod
  returns them (MethodResult.assignments) and x is their mean, an unbiased estimate of FIRM's marginals.
"""

import csv
import json
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

import repoPaths  # noqa: F401  (RAMP/ and HOTCRP/ on sys.path)
from pmBridge import runPm
from repoPaths import REPO_ROOT

# Every method, in report order. The randomized ones run at each cap Q; the others are deterministic.
METHODS = ("Default", "MILP", "HotCRP", "PLRA", "PM-Q", "PM-E", "RAMP")
RANDOMIZED = ("PLRA", "PM-Q", "PM-E", "RAMP")
# FIRM with each Step-1 objective (marginals.OBJECTIVES). Kept out of METHODS so runs that predate FIRM
# (and their defaults) are unchanged; benchmark.py runs them with --methods.
FIRM_METHODS = {"FIRM-PLRA": "PLRA", "FIRM-PM-Q": "PM", "FIRM-RAMP": "RAMP"}
ALL_METHODS = METHODS + tuple(FIRM_METHODS)
MILP_PYTHON = REPO_ROOT / ".venv-milp" / "bin" / "python"
MILP_SCRIPT = Path(__file__).resolve().with_name("milpGurobi.py")

# RAMP/ramp/config.yaml (the RAMP authors' sample settings), except maxprob, which is swept.
RAMP_DEFAULTS = {"beta": 0.1, "reward_region": 0.05, "pen_coauthor": 0.2, "pen_2cycle": 0.1}
# MILP/toy_config.yml HYPER_PARAMS, with roles collapsed to PC and the loads/threshold set per instance.
MILP_DEFAULTS = {
    "sparsity_k": 50, "score_threshold": 0.0, "region_reward": 0.1, "coreview_dis0_pen": -0.3,
    "coreview_dis1_pen": -0.2, "cycle_pen": -0.05, "bid_inverse_exponents": [0.05, 1, 1.5, 2.5, 4],
    "remove_non_symmetric": True, "relax_paper_capacity": True, "sen_reward": 0.1, "min_seniority": 0,
    "target_seniority": 5, "include_d1": True,
    "paper_distribution_pen": {"AC": {20: -0.05, 30: -0.05, 40: -0.05, 50: -0.05, 60: -0.5},
                               "SPC": {8: -0.05, 12: -0.05, 16: -0.05, 20: -0.05, 24: -0.5}},
}
SIMILARITY_FLOOR = 1e-4
# Our bid levels -> AAAI's rubric (0.05 not willing, 1 not entered, 2 in a pinch, 4 willing, 6 eager).
AAAI_BIDS = {0.25: 2, 0.5: 4, 1.0: 6}


@dataclass
class MethodResult:
    """One method's output on one instance: the (P x R) marginals x at cap maxprob, and solve time."""
    method: str
    maxprob: float
    x: np.ndarray
    seconds: float
    info: dict = field(default_factory=dict)
    assignments: list = None  # the method's own integral draws (FIRM), instead of BvN draws from x


def pmInput(similarity, conflicts):
    """
    A similarity matrix as PM-family solvers should see it: floored at SIMILARITY_FLOOR on every allowed
    pair and 0 on conflicts. PM cannot forbid a pair; without the floor, an allowed pair with score 0 (a
    missing bid) looks exactly like a zeroed conflict, and PM may put probability on conflicts.
    """
    s = np.maximum(similarity, SIMILARITY_FLOOR)
    s[conflicts] = 0.0
    return s


def feasibleSimilarity(instance):
    """
    The similarity every method gets: observed similarity, floored at SIMILARITY_FLOOR on every
    non-conflicted pair, and 0 on conflicts. On sparse bid data "no bid" must mean unattractive, not
    forbidden: RAMP and MILP only create variables for positive scores (RAMP is otherwise infeasible
    at Q < 1), while PM's dense model uses every pair. The floor gives all methods the same feasible
    set, and makes PM (which has no COI constraint) prefer any allowed pair over a conflicted one.
    """
    return pmInput(instance.similarity, instance.conflicts())


def runDefault(instance):
    start = time.time()
    x = runPm("PLRA", feasibleSimilarity(instance), instance.ellp, instance.ellr, 1.0)
    return MethodResult("Default", 1.0, x, time.time() - start)


def runHotcrp(instance, seed=0):
    from hotcrp import autoassign  # HOTCRP/, our port

    start = time.time()
    out = autoassign(feasibleSimilarity(instance), count=instance.ellp, conflicts=instance.conflicts(),
                     maxLoad=instance.ellr, seed=seed)
    seconds = time.time() - start
    info = {"seed": seed, "rounds": out.rounds, "incompletePapers": len(out.incompletePapers)}
    return MethodResult("HotCRP", 1.0, out.B.astype(float), seconds, info)


def runPlra(instance, maxprob):
    start = time.time()
    x = runPm("PLRA", feasibleSimilarity(instance), instance.ellp, instance.ellr, maxprob)
    return MethodResult("PLRA", maxprob, x, time.time() - start)


def runPmq(instance, maxprob, beta=0.5):
    start = time.time()
    x = runPm("PMQ", feasibleSimilarity(instance), instance.ellp, instance.ellr, maxprob, beta)
    return MethodResult("PM-Q", maxprob, x, time.time() - start, {"beta": beta})


def runPme(instance, maxprob, alpha=1.0):
    start = time.time()
    x = runPm("PME", feasibleSimilarity(instance), instance.ellp, instance.ellr, maxprob, alpha)
    return MethodResult("PM-E", maxprob, x, time.time() - start, {"alpha": alpha})


# Each randomized method's runner, called as runner(instance, maxprob).
RANDOMIZED_RUNNERS = {"PLRA": runPlra, "PM-Q": runPmq, "PM-E": runPme}


def _writeCsv(path, header, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def writeRampDataset(instance, directory):
    """The five CSVs RAMP/common/buildinstance.py InputInstance reads (RAMP/upstream/datasets/sample)."""
    directory = Path(directory)
    authored = instance.authoredBy()
    coauthors = [[] for _ in range(instance.numReviewers)]
    for a, b in instance.coauthorPairs:
        coauthors[a].append(b)
        coauthors[b].append(a)
    _writeCsv(directory / "paper_info.csv", ["paper_id", "senior_reviewers_needed", "reviewers_needed"],
              [[f"p{p}", 0, instance.ellp] for p in range(instance.numPapers)])
    _writeCsv(directory / "reviewer_info.csv",
              ["reviewer_id", "max_load", "min_load", "seniority", "region", "authored_paper_ids",
               "coauthor_reviewer_ids"],
              [[f"r{r}", instance.ellr, 0, int(instance.seniority[r]), int(instance.region[r]),
                json.dumps([f"p{p}" for p in authored[r]]), json.dumps([f"r{c}" for c in coauthors[r]])]
               for r in range(instance.numReviewers)])
    similarity = feasibleSimilarity(instance)
    papers, reviewers = np.nonzero(similarity > 0)
    _writeCsv(directory / "similarity_scores.csv", ["paper_id", "reviewer_id", "score"],
              [[f"p{p}", f"r{r}", repr(float(similarity[p, r]))] for p, r in zip(papers, reviewers)])
    bidRows = []
    if instance.bids is not None:
        papers, reviewers = np.nonzero(instance.bids > 0)
        bidRows = [[f"p{p}", f"r{r}", repr(float(instance.bids[p, r]))]
                   for p, r in zip(papers, reviewers)]
    _writeCsv(directory / "bid_scores.csv", ["paper_id", "reviewer_id", "score"], bidRows)
    papers, reviewers = np.nonzero(instance.conflicts())
    _writeCsv(directory / "constraints.csv", ["paper_id", "reviewer_id", "constraint"],
              [[f"p{p}", f"r{r}", -1] for p, r in zip(papers, reviewers)])


def runRamp(instance, maxprob, **params):
    from common import buildinstance  # RAMP/common
    from common.runner import INPUT_FILENAMES
    from ramp.algorithm import ramp  # RAMP/ramp, verbatim upstream

    settings = {**RAMP_DEFAULTS, **params}
    with tempfile.TemporaryDirectory() as directory:
        writeRampDataset(instance, directory)
        rampInstance = buildinstance.InputInstance(*(Path(directory) / name for name in INPUT_FILENAMES))
    start = time.time()
    assignment = ramp(rampInstance, maxprob=maxprob, **settings)
    seconds = time.time() - start
    x = np.zeros(instance.similarity.shape)
    for p, row in enumerate(assignment):
        paper = int(rampInstance.paper_id(p)[1:])
        for r, value in row.items():
            x[paper, int(rampInstance.reviewer_id(r)[1:])] = value
    return MethodResult("RAMP", maxprob, x, seconds, settings)


RANDOMIZED_RUNNERS["RAMP"] = runRamp


def writeMilpDataset(instance, directory, **hyperParams):
    """MILP/README.md input files + config, with every reviewer a PC member."""
    directory = Path(directory)
    similarity = feasibleSimilarity(instance)
    papers, reviewers = np.nonzero(similarity > 0)
    scores = similarity[papers, reviewers]
    _writeCsv(directory / "scores.csv", ["paper", "reviewer", "ntpms", "nacl", "nk"],
              [[p, r, repr(float(v)), repr(float(v)), repr(float(v))]
               for p, r, v in zip(papers, reviewers, scores)])
    bidRows = []
    if instance.bids is not None:
        papers, reviewers = np.nonzero(instance.bids > 0)
        bidRows = [[p, r, AAAI_BIDS[float(instance.bids[p, r])]] for p, r in zip(papers, reviewers)]
    _writeCsv(directory / "bids.csv", ["paper", "reviewer", "bid"], bidRows)
    authored = instance.authoredBy()
    _writeCsv(directory / "reviewers.csv",
              ["reviewer", "role", "seniority", "conflict_papers", "authored", "region"],
              [[r, "PC", int(instance.seniority[r]), json.dumps(authored[r]), json.dumps(authored[r]),
                f"Region{int(instance.region[r])}"] for r in range(instance.numReviewers)])
    _writeCsv(directory / "distances.csv", ["reviewer_1", "reviewer_2", "distance"],
              [row for a, b in instance.coauthorPairs for row in ([a, b, 0], [b, a, 0])])
    config = {
        "RAW_SCORES_FILE": "scores.csv", "CACHED_SCORES_FILE": "cached_scores.csv", "BIDS_FILE": "bids.csv",
        "REVIEWERS_FILE": "reviewers.csv", "COAUTHOR_DISTANCE_FILE": "distances.csv",
        "NAN_AS_ZERO_SCORE": False, "POSITIVE_BID_THR": 4, "DEFAULT_BID_WHEN_NO_BIDS": 1,
        "HYPER_PARAMS": {**MILP_DEFAULTS,
                         "max_reviews_per_paper_PC": instance.ellp, "max_reviews_per_paper_SPC": 0,
                         "max_reviews_per_paper_AC": 0, "max_papers_per_reviewer_PC": instance.ellr,
                         "max_papers_per_reviewer_SPC": 0, "max_papers_per_reviewer_AC": 0, **hyperParams},
    }
    (directory / "config.yml").write_text(yaml.safe_dump(config, sort_keys=False))


def runMilp(instance, workDir=None, maxIter=10, **hyperParams):
    """Run MILP's row generation (up to maxIter rounds) and return the final 0/1 matching."""
    if not MILP_PYTHON.is_file():
        raise RuntimeError(f"{MILP_PYTHON} missing; see experiments/rq2-benchmark/README.md "
                           "(MILP environment)")
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(workDir or tmp)
        (directory / "results").mkdir(parents=True, exist_ok=True)
        writeMilpDataset(instance, directory, **hyperParams)
        start = time.time()
        result = subprocess.run([str(MILP_PYTHON), str(MILP_SCRIPT), "--config_file", "config.yml",
                                 "--add_soft_constraints", "--output_files_prefix", "./results/milp",
                                 "--max_iter", str(maxIter)],
                                cwd=directory, capture_output=True, text=True, check=False)
        seconds = time.time() - start
        matchings = sorted((directory / "results").glob("milp_iter_*_matching.csv"),
                           key=lambda p: int(p.name.split("_")[2]))
        if result.returncode != 0 or not matchings:
            raise RuntimeError(f"MILP failed (exit {result.returncode}):\n{result.stderr[-3000:]}")
        x = np.zeros(instance.similarity.shape)
        with open(matchings[-1]) as handle:
            for row in csv.DictReader(handle):
                x[int(row["paper"]), int(row["reviewer"])] = 1.0
        statusFile = matchings[-1].with_name(matchings[-1].name.replace("_matching.csv", "_status.json"))
        status = json.loads(statusFile.read_text())
    return MethodResult("MILP", 1.0, x, seconds, {"iterations": len(matchings), "status": status["status"]})


def runFirmMethod(instance, method, maxprob, draws, rng, c=4, rho=0.5, beta=0.5, maxGraphs=50):
    """
    FIRM with Step-1 objective FIRM_METHODS[method] and final pair cap Q0 = maxprob: Step 1 once at
    q = Q0 / c (c lowered and rho raised per instance as in RQ4: marginals.autoC / autoRho), then `draws`
    independent runs of Steps 2-4. x is the mean of the runs' assignments.
    """
    from firm import runFirm
    from marginals import autoC, autoRho, solveMarginals

    c, rho = autoC(instance, c, maxprob), autoRho(instance, rho)
    start = time.time()
    step1, step1Seconds = solveMarginals(instance, FIRM_METHODS[method], maxprob / c, rho, beta=beta)
    runs = [runFirm(instance, step1, c, rng, maxGraphs=maxGraphs) for _ in range(draws)]
    assignments = [assignment for assignment, _ in runs]
    info = {"c": c, "rho": rho, "step1Seconds": step1Seconds,
            "meanGraphs": float(np.mean([i["graphs"] for _, i in runs]))}
    return MethodResult(method, maxprob, np.mean(assignments, axis=0), time.time() - start, info, assignments)
