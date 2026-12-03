# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

CS2242 final project comparing reviewer–paper assignment algorithms around **RAMP** (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402), and introducing **FIRM** (RQ4). Each algorithm runs from its original authors' code, **one folder per algorithm**, unmodified; the experiments in `experiments/` call it from outside (RQ2 runs all seven on the same instances and metrics). Every experiment runs on the canonical instances of `experiments/shared/instances.suite` (adversarial, benchmark, empirical) and has a README in one template: Question, Method, Data, Results, Reproduce, Caveats. The committed results come from the suite (rerun November 2026); `TODO.md` + `rerun/` are the runbook for the remaining full-license runs (RQ1, RQ3(a) frontier and RQ3(c) after the PM conflict fix, then a timing run).

- `PM/`: an unmodified vendored copy of the PM paper's repo (github.com/YixuanEvenXu/perturbed-maximization @ 73c38bc, MIT). It has PLRA, PM-Q and PM-E in `PM/python/algorithms.py`, plus a C++ network-flow approximation. Don't edit it.
- `PLRA/`: an unmodified vendored copy of the PLRA paper's repo (Jecmen et al. 2020, github.com/theryanl/mitigating_manipulation_via_randomized_reviewer_assignment @ f1f382b, no license file). Don't edit it.
  - `core/LP_TPMS.py` is the PLRA LP; `core/bvn.cpp` is the sampler. These are CLI scripts that write `output.txt` to the working directory, so run them from a scratch directory.
  - `experiments/data/iclr2018.npz` contains pickled object arrays (`author_idx`, `paper_idx`). Read only `similarity_matrix` / `mask_matrix` from it, and never `np.load(..., allow_pickle=True)` it wholesale.
  - The matrices are reviewers × papers, transposed relative to `PM/` and `RAMP/`.
- `MILP/`: an unmodified vendored copy of the AAAI MILP repo (Leyton-Brown et al. 2022, "Matching papers and reviewers at large conferences", github.com/ChrisCameron1/LargeConferenceMatching @ 832a84c, no license file). Don't edit it.
  - The entry point is `iter_solve.py`. It writes a `.lp` file and solves it with **CPLEX** (`import cplex`), not Gurobi, and adds co-review constraints by row generation.
  - Tested upstream on Python 3.7 / pandas 1.3.2.
  - Inputs are CSVs listed in `config.yml`. `toy_config.yml` + `data_generator.py` make a toy instance.
  - `scorers/exports/` holds placeholder (John Doe) example files, not empirical data.
- `RAMP/`: the RAMP authors' repo (used with permission), split per algorithm. Read `RAMP/README.md` first.
  - `RAMP/upstream/` is the unmodified copy @ 650e476. Don't edit it.
  - `RAMP/ramp/`, `RAMP/pm/`, `RAMP/plra/` and `RAMP/default/` each hold one algorithm.
  - `RAMP/common/` holds the shared loader, sampler and runner.
  - This means there are two PM implementations: `PM/` (the PM paper's) and `RAMP/pm/` (the RAMP paper's).
- `HOTCRP/`: **written for this repository** Python port of HotCRP's review autoassigner (kohler/hotcrp @ 14b019d, MIT-style).
  - It is not vendored. It follows the repository's conventions (camelCase, docstrings cite the HotCRP function each piece reproduces).
  - Tests: `cd HOTCRP && ../.venv/bin/python -m pytest -q`.
  - Keep it faithful to HotCRP. Record any deviation in `HOTCRP/README.md`.
- `experiments/shared/`: **written for this repository** code every experiment uses; experiment folders never import from each other. `instances.py` is the one instance class and the only way to build data: `generateAdversarial` (synthetic, planted collusion rings), `generateBenchmark` (synthetic, text / bids / mixed observed similarity) and `empiricalInstance` (the six empirical datasets from `pmDatasets.py`, with the same fixed-seed synthetic metadata everywhere; ICLR keeps its real conflicts as authorship). `evaluation.py` holds the metric definitions (ring and attack desiderata, benchmark metrics), `suite(kind)` in `instances.py` the canonical instances every experiment runs on, `assignmentMetrics.py` the per-assignment metrics and Monte Carlo errors, `attackTrials.py` the manipulation trials, `methods.py` (+ `milpGurobi.py`) the runners for all seven methods and FIRM, `firm.py` / `marginals.py` / `rules.py` FIRM itself (RQ4's algorithm; shared because RQ2 runs it too), `pmBridge.py` / `bvnSampler.py` the wrappers of `PM/python` and RAMP's BvN sampler (`make -C RAMP/common`), `reporting.py` / `figureStyle.py` the report and figure conventions (`figureStyle.DATA_ORDER`, `orderData`, `dataLabel`, `dataColor`: one order, label and color per dataset), `repoPaths.py` the paths. Tests: `cd experiments/shared && ../../.venv/bin/python -m pytest -q`.
  - Every experiment folder has an identical `experimentPaths.py` shim. It puts `experiments/shared` on `sys.path` and imports `repoPaths`, which adds `shared/`, `RAMP/` and `HOTCRP/`; the shim also adds the experiment's own `lib/`. Experiment folders never import from each other: anything two experiments use lives in `shared/`. Every entry script and every `tests/conftest.py` imports its shim first; library modules don't need to.
  - Modules import each other by bare name, so module names must be unique across `shared/` and the running experiment (its root and `lib/`). `pmBridge` puts `PM/python` first on `sys.path`, so no module here may be called `algorithms`, `metrics`, `classes` or `utils`.
- `experiments/rq1-correlates/`: **written for this repository** RQ1 experiment: do PM's structural correlates (AvgMaxProb, entropy, support size, L2 norm) track ground-truth robustness and diversity, on adversarial, benchmark and empirical instances? Read `experiments/rq1-correlates/README.md` first.
  - Run: `.venv/bin/python experiments/rq1-correlates/sweep.py --data adversarial --quick` (one kind per run, into `results/<kind>`), then `analyze.py <run dir>`. Tests: `cd experiments/rq1-correlates && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq2-benchmark/`: **written for this repository** RQ2 benchmark of Default, MILP, HotCRP (the `HOTCRP/` port), PLRA, PM-Q, PM-E and RAMP on every kind of data in `instances.suite` (`benchmark.py --data adversarial benchmark empirical`, default all: adversarial instances with ring metrics, the bids / text / mixed similarity models, and the six empirical datasets). Read `experiments/rq2-benchmark/README.md` first: it records the conversion decisions.
  - `methods.METHODS` holds the canonical method names (the `--methods` default and the report order). FIRM runs as `FIRM-PLRA` / `FIRM-PM-Q` / `FIRM-RAMP` (`methods.FIRM_METHODS`) only when named in `--methods`, into its own run (`results/firm`); `report.py all7 firm` merges the runs.
  - MILP runs on **Gurobi instead of CPLEX** through `milpGurobi.py`, in a separate `.venv-milp` (Python 3.11, pandas 1.5; gitignored). Upstream MILP breaks under pandas 2+.
  - Run: `.venv/bin/python experiments/rq2-benchmark/benchmark.py --quick`, then `report.py <run dir>`. Tests: `cd experiments/rq2-benchmark && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq3a-explicit-correlates/`: **written for this repository** RQ3(a): new algorithms that optimize each PM correlate (AvgMaxProb, L2, entropy, support) explicitly. Each is solved exactly, with RAMP's piecewise linearization, or with PM's network-flow approximation. Read `experiments/rq3a-explicit-correlates/README.md` first.
  - `cpp/correlateFlow.cpp` is a modified copy of `PM/cpp/lib/PerturbedMaximization.hpp` (MIT; additive gains, per-edge caps). Build it with `make -C experiments/rq3a-explicit-correlates`.
  - It uses `shared/` (instances, evaluation, attack trials) and `RAMP/common/model.py` `_pwl_grid`.
  - `frontier.py --data <kind>` traces the frontier on one kind of data (into `results/frontier-<kind>`) with RQ1's desiderata; `analyzeFrontier.py` reports any run per dataset; `frontierFigure.py` draws one row per kind run. `approximation.py --data ...` runs the approximation study on the suite.
  - Tests: `cd experiments/rq3a-explicit-correlates && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq3c-random-perturbation/`: **written for this repository** RQ3(c): randomized perturbation functions. It compares fixed-β PM-Q, random global β, per-pair random β, and A_mix (the averaged deterministic matrix) against best-responding attackers, on every kind of data in `instances.suite` (`--data`, default all; `--report <run dir>` rebuilds the report). `perturbation.solvePmq` is PM-Q with a scalar or per-pair β; with a scalar it matches `PM/python` PMQ (tested). Tests: `cd experiments/rq3c-random-perturbation && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq3d-quantization/`: **written for this repository** test of PM's few-distinct-levels assumption (Theorem 3). It quantizes continuous similarities to k levels, runs PM on them, and scores on the original similarity. It needs continuous scores, so it runs on the adversarial, benchmark-text and ICLR 2018 instances of the suite (`--data`; `--report <run dir>` rebuilds the report). See its README. Tests: `cd experiments/rq3d-quantization && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq4-candidate-graph/`: **written for this repository** RQ4: FIRM (Feasible Independent Randomized Matching), the algorithm this repository introduces. Step 1 (`shared/marginals.py`) solves the PLRA/PM/RAMP objective with FIRM's region, senior and derated-capacity rows (for RAMP it wraps `ramp.algorithm._optimize_and_extract` to add rows without editing `RAMP/`); `shared/firm.py` draws an independent candidate list per paper and picks the assignment with an exact MILP in which every rule is hard. `run.py` compares FIRM with BvN sampling on every kind of data in `instances.suite` (`--data`). See its README. Tests: `cd experiments/rq4-candidate-graph && ../../.venv/bin/python -m pytest -q`.
- Any further algorithm repos are to be added the same way: vendor them unmodified, and split them only if the user asks.

The virtualenv is at the repo root (`.venv`; `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).

- `rerun/`: `start.sh` + `lane1-4.sh` were the November reruns; `followup1-3.sh` rerun what the PM conflict fix changed, `timing.sh` is the timing run (alone on the machine), `status.sh` shows progress; `TODO.md` is the runbook. Both are deleted once the runs are done.
- Per-instance randomness (attack trials, RQ3(c)'s per-pair β, FIRM's draws) comes from `instances.instanceRng(seed, instance.name)`, so an instance gets the same draws in every run.

## Commands

From the repo root, once: `.venv/bin/pip install -r requirements.txt` (includes `RAMP/requirements.txt`). The RAMP-paper algorithms run from `RAMP/`, because config paths are relative to the working directory:

```bash
make -C common                                   # build the C++ BvN sampler -> common/build/bin/bvn
../.venv/bin/python ramp/run.py                  # or pm/ plra/ default/; [--config path] [--log-level WARNING]
```

Outputs go to `RAMP/results/<algo>/` (gitignored). To check that the split still matches upstream: run `upstream/runner.py` with the matching `algo_name` and compare `matching_files/prob_assignment.csv`. It is deterministic, unlike `matching_pairs.csv`. Upstream's Default needs an explicit `maxprob: 1.0` (see the bug note in `RAMP/README.md`).

Solving requires Gurobi (`gurobipy`). The pip-bundled restricted license caps models at ~2000 vars/constraints. A full academic license goes in `~/gurobi.lic`; `*.lic` is gitignored and must never be committed.

## Conventions

- Vendored and split code keeps its upstream style (snake_case in `RAMP/`, tabs in `PM/`). Split files copy upstream functions verbatim. Record any behavior change in `RAMP/README.md` under "Changes from upstream".
- Code written for this repository (`experiments/`, `HOTCRP/`) uses camelCase for functions, variables and dataclass fields. Test names follow the same rule (`testFooBar`).
