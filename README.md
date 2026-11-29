# CS2242 Final Project: Comparing Reviewer–Paper Assignment Algorithms

The project centers on **RAMP** (Cui, Dai, Xu, Fang 2026, [arXiv:2601.14402](https://arxiv.org/abs/2601.14402)),
a randomized method for assigning reviewers to conference papers. We compare it against the baselines from
its paper.

**Approach:** instead of re-implementing everything ourselves, we collect **each algorithm's original
authors' code, one folder per algorithm**, and run them unmodified from our own experiment code.

**Status:** all code is collected and runs end to end. The research-question experiments live in
`experiments/` and each has a README with its method and results:
- `rq1-correlates/`: RQ1, do PM's correlates track robustness?
- `rq2-benchmark/`: RQ2, all seven algorithms (Default, MILP, HotCRP, PLRA, PM-Q, PM-E, RAMP) on the
  same instances and metrics, across bids and text;
- `rq3a-explicit-correlates/`: RQ3(a), optimizing the correlates explicitly;
- `rq3c-random-perturbation/`: RQ3(c), whether randomizing PM's perturbation function helps the way a
  random hash function does;
- `rq3d-quantization/`: RQ3(d), PM's few-distinct-levels assumption;
- `rq4-candidate-graph/`: RQ4, FIRM (Feasible Independent Randomized Matching), the algorithm this
  repository introduces (hard rules + a joint-probability guarantee), against BvN;
- `shared/`: code every experiment uses (the PM bridge, the BvN sampler, the dataset loader, report
  helpers).

Each experiment's `results/` (small CSVs, reports and figures) is committed so the whole team has the
same numbers. Rerun the commands in each README to regenerate them.

## Background in one paragraph

Every algorithm here solves some version of the same problem. We're given a similarity score for every
(paper, reviewer) pair. Each paper needs ℓ_p reviewers, and each reviewer can take at most ℓ_r papers. The
goal is to pick an assignment that maximizes total similarity.
- The **deterministic** methods (Default, MILP) return one assignment.
- The **randomized** methods (PLRA, PM, RAMP) first solve for a *probability* for every pair, capped at
  Q < 1, then sample one assignment from those probabilities using Birkhoff–von Neumann (BVN) rounding.
  Randomness makes the assignment harder to manipulate: a reviewer can't guarantee getting a friend's paper.

How the randomized methods differ:
- **PLRA:** maximizes plain total similarity under the Q cap.
- **PM:** maximizes Σ S·(x − βx²). The −βx² term rewards spreading probability across more reviewers.
- **RAMP:** PM's objective, made fast with a piecewise-linear approximation, plus soft terms for reviewer
  region diversity, coauthors reviewing the same paper, and 2-cycles ("I review yours, you review mine").
  It also uses a sampler that avoids putting similar reviewers on the same paper.

## Repository layout

| Folder | Algorithm(s) | Source paper | Upstream repo | Solver |
|---|---|---|---|---|
| `RAMP/` | **RAMP**, plus the RAMP authors' own PM, PLRA and Default | Cui et al. 2026 | [dcxdaicx/robust-assignment-via-marginal-perturbation](https://github.com/dcxdaicx/robust-assignment-via-marginal-perturbation) @ `650e476` | Gurobi |
| `PM/` | PM (quadratic and exponential), PLRA | Xu et al., NeurIPS 2023 | [YixuanEvenXu/perturbed-maximization](https://github.com/YixuanEvenXu/perturbed-maximization) @ `73c38bc` | Gurobi |
| `PLRA/` | PLRA (plus fairness and institution variants) | Jecmen et al., NeurIPS 2020 | [theryanl/mitigating_manipulation_via_randomized_reviewer_assignment](https://github.com/theryanl/mitigating_manipulation_via_randomized_reviewer_assignment) @ `f1f382b` | Gurobi |
| `MILP/` | AAAI-style integer program (deterministic) | Leyton-Brown et al. 2022 | [ChrisCameron1/LargeConferenceMatching](https://github.com/ChrisCameron1/LargeConferenceMatching) @ `832a84c` | **CPLEX** |
| `HOTCRP/` | HotCRP's review autoassigner (deterministic min-cost max-flow), **our Python port** | — (deployed system) | [kohler/hotcrp](https://github.com/kohler/hotcrp) @ `14b019d` | scipy (HiGHS) |
| `experiments/shared/` | Our code shared by every experiment: `pmBridge.py` (runs `PM/python` unmodified), `bvnSampler.py` (RAMP's C++ BvN sampler), `pmDatasets.py` (the real datasets), `reporting.py` | — | — | Gurobi |
| `experiments/rq1-correlates/` | **RQ1 experiment** (our code): do PM's structural correlates track real robustness and diversity? Uses `PM/` unmodified. See [`experiments/rq1-correlates/README.md`](experiments/rq1-correlates/README.md) | — | — | Gurobi |
| `experiments/rq2-benchmark/` | **RQ2 benchmark** (our code): Default, MILP, HotCRP, PLRA, PM-Q, PM-E and RAMP across similarity models (bids vs text) on synthetic data, AAMAS 2015, ICLR 2018 and PrefLib 1–3. Runs MILP on Gurobi. See [`experiments/rq2-benchmark/README.md`](experiments/rq2-benchmark/README.md) | — | — | Gurobi |
| `experiments/rq3a-explicit-correlates/` | **RQ3(a)** (our code): optimize each PM correlate explicitly, solved exactly, with RAMP's piecewise linearization, or with PM's network flow. See [`experiments/rq3a-explicit-correlates/README.md`](experiments/rq3a-explicit-correlates/README.md) | — | — | Gurobi + C++ |
| `experiments/rq3d-quantization/` | **PM quantization** (our code): does quantizing continuous similarities to k levels (PM's Theorem 3 assumption) change PM's quality and robustness? See [`experiments/rq3d-quantization/README.md`](experiments/rq3d-quantization/README.md) | — | — | Gurobi |
| `experiments/rq4-candidate-graph/` | **FIRM** (Feasible Independent Randomized Matching, introduced here): sample per-paper candidate lists from PLRA/PM/RAMP marginals, then an exact MILP with every rule hard; compared with BvN. See [`experiments/rq4-candidate-graph/README.md`](experiments/rq4-candidate-graph/README.md) | — | — | Gurobi |
| `experiments/rq3c-random-perturbation/` | **RQ3(c)** (our code): randomized perturbation functions (random global β, per-pair β) vs fixed-β PM against best-responding attackers. See [`experiments/rq3c-random-perturbation/README.md`](experiments/rq3c-random-perturbation/README.md) | — | — | Gurobi |

**Default** (the deterministic LP baseline) is `RAMP/default/`: the RAMP authors' code with the probability
cap at 1.

**HotCRP** is the conference system many CS venues actually use, so it serves as a "what practitioners deploy"
baseline. HotCRP is a PHP web application, so `HOTCRP/` is a Python port of only its assignment algorithm,
validated against brute force (see [`HOTCRP/README.md`](HOTCRP/README.md)). Like Default and MILP, it is
deterministic.

`PM/`, `PLRA/`, `MILP/` and `RAMP/upstream/` are **unmodified copies** of the upstream repos. Don't edit
them. If something needs changing, wrap it from outside, or split it out the way `RAMP/` is.

### Inside `RAMP/`

The RAMP authors' repo had all four of its algorithms in one file. We split them so each has its own folder:

```
RAMP/
├── upstream/   # their repo, untouched (reference)
├── common/     # shared code: CSV loader, Gurobi helpers, sampler (C++ BVN), analyzer, runner
├── ramp/       # RAMP
├── pm/         # PM, as the RAMP authors implemented it
├── plra/       # PLRA (their "Randomized")
└── default/    # Default = PLRA with cap 1 (their "Default")
```

Each algorithm folder has three files:
- `algorithm.py`: their function, copied verbatim.
- `run.py`: the entry point.
- `config.yaml`: settings for the sample dataset.

The split was checked against the original repo: on their sample dataset, all four algorithms produce
byte-identical probability outputs. We also fixed a bug in their Default, which crashed unless the config
said `maxprob: 1.0`. Details are in [`RAMP/README.md`](RAMP/README.md).

To run (needs Gurobi):

```bash
cd RAMP
../.venv/bin/pip install -r requirements.txt
make -C common                       # build the C++ sampler
../.venv/bin/python ramp/run.py      # or pm/run.py, plra/run.py, default/run.py
```

## The same algorithm appears more than once

This is deliberate: it lets us compare the original implementations with the RAMP paper's versions.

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

## Things to watch out for

- **Solvers and licenses.** Everything except `MILP/` needs Gurobi. The license bundled with
  `pip install gurobipy` is limited to about 2000 variables/constraints: enough for most tests, not for
  the real datasets. To get a free academic license:
  1. Register at <https://portal.gurobi.com> with a university email, choosing **Academic**.
  2. Under **Licenses → Request**, choose **Academic WLS License** (it works with plain
     `pip install gurobipy` on any machine). In the [Web License Manager](https://license.gurobi.com),
     create an API key and download `gurobi.lic`.
  3. Move it to your home directory (`~/gurobi.lic`).
  4. Check: `.venv/bin/python -c "import gurobipy as gp; gp.Model()"` no longer prints the
     "Restricted license" banner.

  `MILP/` was written for IBM CPLEX; RQ2 runs it on Gurobi instead (`experiments/rq2-benchmark/milpGurobi.py`).
  Never commit `*.lic` files.
- **Data formats differ per repo.** `experiments/rq2-benchmark/methods.py` converts one instance into each format:
  - `RAMP/` reads five CSVs.
  - `PM/` reads `.in` text files.
  - `PLRA/` reads `.npz` files, with matrices oriented **reviewers × papers**, transposed relative to the others.
  - `MILP/` reads its own CSVs with AAAI roles (PC, SPC, AC).
- **`PLRA/experiments/data/iclr2018.npz` contains pickled Python objects.** Read only `similarity_matrix`
  and `mask_matrix` from it. Don't load the whole file with `allow_pickle=True`.
- **Python versions.** Our `.venv` is Python 3.12. `MILP/` was written for Python 3.7 / pandas 1.3.2 and
  breaks under pandas 2+, so RQ2 runs it in its own `.venv-milp` (Python 3.11, pandas 1.5; see
  [`experiments/rq2-benchmark/README.md`](experiments/rq2-benchmark/README.md)).
- **Upstream licenses.** `PM/` is MIT. We have the RAMP authors' permission for `RAMP/`. `PLRA/` and `MILP/`
  have no license file.

[`CLAUDE.md`](CLAUDE.md) has the same layout notes, written for coding agents working in this repo.
