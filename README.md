# CS2242 Final Project: Comparing Reviewer–Paper Assignment Algorithms

This repository compares algorithms that assign reviewers to conference papers, centered on **RAMP**
(Cui, Dai, Xu, Fang 2026, [arXiv:2601.14402](https://arxiv.org/abs/2601.14402)), a randomized assignment
method, and the baselines from its paper. It also introduces **FIRM** (Feasible Independent Randomized
Matching), a randomized assignment that obeys every assignment rule exactly (RQ4).

Each algorithm runs from **its original authors' code, one folder per algorithm, unmodified**. The
experiments in `experiments/` call that code from outside.

## Experiments

Each experiment has a README in the same format (Question, Method, Data, Results, Reproduce, Caveats):

| Folder | Question |
|---|---|
| [`rq1-correlates/`](experiments/rq1-correlates/README.md) | **RQ1:** do PM's structural correlates (AvgMaxProb, entropy, support size, L2 norm) track robustness and diversity? |
| [`rq2-benchmark/`](experiments/rq2-benchmark/README.md) | **RQ2:** how do all seven algorithms (Default, MILP, HotCRP, PLRA, PM-Q, PM-E, RAMP) compare on the same instances and metrics, across similarity models (bids, text, mixed)? FIRM (RQ4) runs on the same instances and metrics as an eighth method. |
| [`rq3a-explicit-correlates/`](experiments/rq3a-explicit-correlates/README.md) | **RQ3(a):** does optimizing PM's correlates explicitly beat PM, and how fast and accurate are the approximations? |
| [`rq3c-random-perturbation/`](experiments/rq3c-random-perturbation/README.md) | **RQ3(c):** does randomizing PM's perturbation function help, the way a random hash function does? |
| [`rq3d-quantization/`](experiments/rq3d-quantization/README.md) | **RQ3(d):** does quantizing similarities to a few levels (PM's Theorem 3 assumption) help or hurt PM? |
| [`rq4-candidate-graph/`](experiments/rq4-candidate-graph/README.md) | **RQ4:** can a randomized assignment (FIRM) obey every rule and still bound joint probabilities, compared with BvN sampling? |

Every experiment runs on the same **canonical instances** (`experiments/shared/instances.suite`), on every
kind of data its measures apply to:
- **adversarial:** synthetic instances with planted collusion rings;
- **benchmark:** synthetic instances observed through text scores, bids or both;
- **empirical:** PrefLib 1–3, AAMAS 2016, AAMAS 2015 and ICLR 2018.

Four more empirical datasets load through `experiments/shared/externalDatasets.py` (`externalInstance(name)`):
malicious bidding (28 × 56), AAMAS 2021 (526 × 667), S2ORC (2,446 × 2,483) and ICLR 2024 (7,401 × 6,221, reviewers
built from authors). They are not committed: run `python scripts/fetchExternalData.py` (S2ORC: `... s2orc`), after
`pip install -r requirements-external.txt` for ICLR 2024 and S2ORC. No results in `results/` use them yet.

Each experiment's `results/` (small CSVs, reports and figures) is committed, so everyone has the same
numbers. All of them come from the canonical suite, run with a full Gurobi academic license.

## Background

Every algorithm here solves a version of the same problem. Each (paper, reviewer) pair has a similarity
score. Each paper needs ℓ_p reviewers, and each reviewer takes at most ℓ_r papers. The goal is an
assignment with high total similarity.
- The **deterministic** methods (Default, MILP, HotCRP) return one assignment.
- The **randomized** methods (PLRA, PM, RAMP) first solve for a *probability* for every pair, capped at
  Q < 1. They then sample one assignment with those probabilities, using Birkhoff–von Neumann (BvN)
  rounding. Randomness makes the assignment harder to manipulate: a reviewer cannot guarantee getting a
  friend's paper.

How the randomized methods differ:
- **PLRA:** maximizes plain total similarity under the cap Q.
- **PM:** maximizes Σ S·(x − βx²). The −βx² term rewards spreading probability across more reviewers.
- **RAMP:** PM's objective, made fast with a piecewise-linear approximation, plus soft terms for reviewer
  region diversity, coauthors reviewing the same paper, and 2-cycles ("I review yours, you review mine").
  It also has a sampler that avoids putting similar reviewers on the same paper.
- **FIRM:** samples a short candidate list per paper from such probabilities, then picks the assignment
  with an exact integer program in which every rule is hard.

## Repository layout

| Folder | Algorithm(s) | Source paper | Upstream repo | Solver |
|---|---|---|---|---|
| `RAMP/` | **RAMP**, plus the RAMP authors' own PM, PLRA and Default | Cui et al. 2026 | [dcxdaicx/robust-assignment-via-marginal-perturbation](https://github.com/dcxdaicx/robust-assignment-via-marginal-perturbation) @ `650e476` | Gurobi |
| `PM/` | PM (quadratic and exponential), PLRA | Xu et al., NeurIPS 2023 | [YixuanEvenXu/perturbed-maximization](https://github.com/YixuanEvenXu/perturbed-maximization) @ `73c38bc` | Gurobi |
| `PLRA/` | PLRA (plus fairness and institution variants) | Jecmen et al., NeurIPS 2020 | [theryanl/mitigating_manipulation_via_randomized_reviewer_assignment](https://github.com/theryanl/mitigating_manipulation_via_randomized_reviewer_assignment) @ `f1f382b` | Gurobi |
| `MILP/` | AAAI-style integer program (deterministic) | Leyton-Brown et al. 2022 | [ChrisCameron1/LargeConferenceMatching](https://github.com/ChrisCameron1/LargeConferenceMatching) @ `832a84c` | **CPLEX** (run on Gurobi here) |
| `HOTCRP/` | HotCRP's review autoassigner (deterministic min-cost max-flow), a Python port written for this repository | — (deployed system) | [kohler/hotcrp](https://github.com/kohler/hotcrp) @ `14b019d` | scipy (HiGHS) |
| `experiments/` | The experiments above, plus `shared/`: the canonical instances (`instances.py`), metric definitions (`evaluation.py`), runners for all seven methods and FIRM (`methods.py`), FIRM itself (`firm.py`, `marginals.py`, `rules.py`), wrappers of `PM/python` and RAMP's BvN sampler, report and figure conventions | — | — | Gurobi |

- **Default** (the deterministic LP baseline) is `RAMP/default/`: the RAMP authors' code with the
  probability cap at 1. The experiments use the same LP through `PM/python` (PLRA at Q = 1).
- **HotCRP** is the conference system many computer-science venues use, so it serves as a "what
  practitioners deploy" baseline. HotCRP is a PHP web application, so `HOTCRP/` ports only its assignment
  algorithm, validated against brute force (see [`HOTCRP/README.md`](HOTCRP/README.md)).
- `PM/`, `PLRA/`, `MILP/` and `RAMP/upstream/` are **unmodified copies** of the upstream repositories. Don't
  edit them. If something needs changing, wrap it from outside, or split it out the way `RAMP/` is.

### Inside `RAMP/`

The RAMP authors' repository has all four of its algorithms in one file. Here they are split into one
folder each:

```
RAMP/
├── upstream/   # their repository, untouched (reference)
├── common/     # shared code: CSV loader, Gurobi helpers, C++ BvN sampler, analyzer, runner
├── ramp/       # RAMP
├── pm/         # PM, as the RAMP authors implemented it
├── plra/       # PLRA (their "Randomized")
└── default/    # Default = PLRA with cap 1 (their "Default")
```

Each algorithm folder has `algorithm.py` (their function, copied verbatim), `run.py` (the entry point) and
`config.yaml` (settings for the sample dataset). On the sample dataset, all four produce probability
outputs byte-identical to the original repository's. The split also fixes a bug in their Default, which
crashed unless the config said `maxprob: 1.0`. Details are in [`RAMP/README.md`](RAMP/README.md).

## The same algorithm appears more than once

This is deliberate: it allows comparing the original implementations with the RAMP paper's versions.

| Algorithm | Implementations |
|---|---|
| PLRA | `PLRA/core/LP_TPMS.py` (original), `PM/python/algorithms.py::PLRA`, `RAMP/plra/` |
| PM | `PM/python/algorithms.py::PMQ` (original), `RAMP/pm/` |
| Default | `RAMP/default/`; the experiments use `PM/python/algorithms.py::PLRA` at Q = 1 (the same LP) |

How the two PMs differ:

| | `PM/` | `RAMP/pm/` |
|---|---|---|
| Variables | Every (paper, reviewer) pair | Only pairs with similarity > 0 |
| Conflicts of interest | Not handled | Handled |
| Demand / capacity | One value for all papers and one for all reviewers | Per paper and per reviewer, plus reviewer minimum loads |
| Solver method | Gurobi default | Barrier method |
| Sampler | None in the Python code | Included |

The optimization model (objective and constraints) is the same in both.

## Setup

From the repository root:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # Python 3.12; includes RAMP/requirements.txt
make -C RAMP/common                                                  # the C++ BvN sampler
make -C experiments/rq3a-explicit-correlates                         # RQ3(a)'s network-flow solver
```

RQ2's MILP runs in a second environment, `.venv-milp` (Python 3.11, pandas 1.5), because `MILP/` was
written for Python 3.7 / pandas 1.3.2 and breaks under pandas 2+. See
[`experiments/rq2-benchmark/README.md`](experiments/rq2-benchmark/README.md), "Reproduce" → "MILP
environment". Each experiment's tests run with `cd experiments/<folder> && ../../.venv/bin/python -m pytest -q`.

To run the RAMP-paper algorithms on their sample dataset:

```bash
cd RAMP
../.venv/bin/python ramp/run.py      # or pm/run.py, plra/run.py, default/run.py
```

## Things to watch out for

- **Solvers and licenses.** Everything except `MILP/` needs Gurobi. The license bundled with
  `pip install gurobipy` is limited to about 2,000 variables/constraints: enough for most tests, not for
  the empirical datasets. To get a free academic license:
  1. Register at <https://portal.gurobi.com> with a university email, choosing **Academic**.
  2. Under **Licenses → Request**, choose **Academic WLS License** (it works with plain
     `pip install gurobipy` on any machine). In the [Web License Manager](https://license.gurobi.com),
     create an API key and download `gurobi.lic`.
  3. Move it to your home directory (`~/gurobi.lic`).
  4. Check: `.venv/bin/python -c "import gurobipy as gp; gp.Model()"` no longer prints the
     "Restricted license" banner.

  `MILP/` was written for IBM CPLEX; RQ2 runs it on Gurobi instead (`experiments/shared/milpGurobi.py`).
  Never commit `*.lic` files.
- **Data formats differ per repository.** `experiments/shared/methods.py` converts one instance into each
  format:
  - `RAMP/` reads five CSVs.
  - `PM/` reads `.in` text files.
  - `PLRA/` reads `.npz` files, with matrices oriented **reviewers × papers**, transposed relative to the
    others.
  - `MILP/` reads its own CSVs with AAAI's reviewer roles (PC, SPC, AC; see the RQ2 README).
- **`PLRA/experiments/data/iclr2018.npz` contains pickled Python objects.** Read only `similarity_matrix`
  and `mask_matrix` from it. Don't load the whole file with `allow_pickle=True`.
- **Upstream licenses.** `PM/` is MIT. `RAMP/` is used with the RAMP authors' permission. `PLRA/` and
  `MILP/` have no license file.
