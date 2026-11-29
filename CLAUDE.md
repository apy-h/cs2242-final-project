# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## TODO (immediate): rerun ICLR 2018 results with its real conflicts

`experiments/rq2/benchInstance.py` now gives ICLR 2018 its real conflicts (PLRA's `mask_matrix`, read as authorship) instead of synthetic authorship. This affects RQ2 and the candidate graph only. Their committed ICLR numbers predate the change, so they are stale. Other datasets are unaffected: their metadata was checked to be identical. All runs need the full Gurobi license (`~/gurobi.lic`), and RQ2's MILP also needs `.venv-milp`. Run from the repo root:

```bash
# RQ2: the README's results table comes from results/all7 (~25 min)
.venv/bin/python experiments/rq2/benchmark.py --datasets aamas2015 iclr2018 preflib1 preflib2 preflib3 --out experiments/rq2/results/all7
.venv/bin/python experiments/rq2/report.py experiments/rq2/results/all7

# Candidate graph: the README's main table comes from results/document; results/main also has ICLR.
# Pass --datasets explicitly: the default list now also includes PrefLib, whose results live in results/preflib.
.venv/bin/python experiments/candidateGraph/run.py --datasets aamas2015 iclr2018 --out experiments/candidateGraph/results/document
.venv/bin/python experiments/candidateGraph/run.py --datasets aamas2015 iclr2018 --synthetic-models text bids mixed --out experiments/candidateGraph/results/main
```

Then update the ICLR columns and any ICLR-based claims in `experiments/rq2/README.md` (Results table and findings, e.g. HotCRP's 0.63 loss and the "2-cycles about 33" note) and `experiments/candidateGraph/README.md` (Results table and findings). Remove their "ICLR results predate this change" notes, then delete this TODO. Expect lower ICLR quality: the real conflicts cover 886 of 911 papers, and for 696 papers they remove the single best-matching reviewer. `results/main` in RQ2 and `results/preflib-hotcrp` also contain ICLR, but the README cites `results/all7`.

## Project

CS2242 final project comparing reviewer–paper assignment algorithms around **RAMP** (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402). The plan is to collect each algorithm's original authors' code, **one folder per algorithm**, and compare them from our own experiment code in `experiments/` (RQ2 runs all seven on the same instances and metrics).

- `PM/`: an unmodified vendored copy of the PM paper's repo (github.com/YixuanEvenXu/perturbed-maximization @ 73c38bc, MIT). It has PLRA, PM-Q and PM-E in `PM/python/algorithms.py`, plus a C++ network-flow approximation. Don't edit it.
- `PLRA/`: an unmodified vendored copy of the PLRA paper's repo (Jecmen et al. 2020, github.com/theryanl/mitigating_manipulation_via_randomized_reviewer_assignment @ f1f382b, no license file). Don't edit it.
  - `core/LP_TPMS.py` is the PLRA LP; `core/bvn.cpp` is the sampler. These are CLI scripts that write `output.txt` to the working directory, so run them from a scratch directory.
  - `experiments/data/iclr2018.npz` contains pickled object arrays (`author_idx`, `paper_idx`). Read only `similarity_matrix` / `mask_matrix` from it, and never `np.load(..., allow_pickle=True)` it wholesale.
  - The matrices are reviewers × papers, transposed relative to `PM/` and `RAMP/`.
- `MILP/`: an unmodified vendored copy of the AAAI MILP repo (Leyton-Brown et al. 2022, "Matching papers and reviewers at large conferences", github.com/ChrisCameron1/LargeConferenceMatching @ 832a84c, no license file). Don't edit it.
  - The entry point is `iter_solve.py`. It writes a `.lp` file and solves it with **CPLEX** (`import cplex`), not Gurobi, and adds co-review constraints by row generation.
  - Tested upstream on Python 3.7 / pandas 1.3.2.
  - Inputs are CSVs listed in `config.yml`. `toy_config.yml` + `data_generator.py` make a toy instance.
  - `scorers/exports/` holds placeholder (John Doe) example files, not real data.
- `RAMP/`: the RAMP authors' repo (used with permission), split per algorithm. Read `RAMP/README.md` first.
  - `RAMP/upstream/` is the unmodified copy @ 650e476. Don't edit it.
  - `RAMP/ramp/`, `RAMP/pm/`, `RAMP/plra/` and `RAMP/default/` each hold one algorithm.
  - `RAMP/common/` holds the shared loader, sampler and runner.
  - This means there are two PM implementations: `PM/` (the PM paper's) and `RAMP/pm/` (the RAMP paper's).
- `HOTCRP/`: **our own** Python port of HotCRP's review autoassigner (kohler/hotcrp @ 14b019d, MIT-style).
  - It is not vendored. It follows our conventions (camelCase, docstrings cite the HotCRP function each piece reproduces).
  - Tests: `cd HOTCRP && ../.venv/bin/python -m pytest -q`.
  - Keep it faithful to HotCRP. Record any deviation in `HOTCRP/README.md`.
- `experiments/shared/`: **our own** code every experiment uses. `repoPaths.py` holds the repo paths and the `sys.path` setup. `pmBridge.py` wraps `PM/python` unmodified, and `bvnSampler.py` samples with `RAMP/common/build/bin/bvn` (`make -C RAMP/common`). `pmDatasets.py` is the one loader for `PM/datasets/*.in` plus ICLR 2018's real conflicts. `reporting.py` has `writeConfig`, `loadRows`, `fmt`, `table` and `directions`. Tests: `cd experiments/shared && ../../.venv/bin/python -m pytest -q`.
  - Every experiment folder has a `<folder>Paths.py` shim (`rq1Paths`, `rq2Paths`, `rq3Paths`, `cgPaths`, `quantizationPaths`, `rq3cPaths`). It puts `experiments/shared` on `sys.path` and imports `repoPaths`, which adds `shared/`, `rq1/`, `rq2/`, `RAMP/` and `HOTCRP/`. Every entry script and every `tests/conftest.py` imports its shim first; library modules don't need to.
  - Modules import each other by bare name, so module names must be unique across `shared/`, `rq1/`, `rq2/` and the running folder. `pmBridge` puts `PM/python` first on `sys.path`, so no module of ours may be called `algorithms`, `metrics`, `classes` or `utils`.
- `experiments/rq1/`: **our own** RQ1 experiment: do PM's structural correlates (AvgMaxProb, entropy, support size, L2 norm) track ground-truth robustness and diversity on synthetic adversarial instances? Read `experiments/rq1/README.md` first.
  - `syntheticInstance.py` and `desiderata.py` are reused by rq3, rq3c and quantization; `realSweep.drawTrials` by rq3 and rq3c.
  - Run: `.venv/bin/python experiments/rq1/sweep.py --quick`, then `analyze.py <run dir>`. Tests: `cd experiments/rq1 && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq2/`: **our own** RQ2 benchmark of Default, MILP, HotCRP (our `HOTCRP/` port), PLRA, PM-Q, PM-E and RAMP across similarity models (bids vs text vs mixed) on synthetic data and AAMAS 2015 / ICLR 2018 / PrefLib 1–3 (`PM/datasets/`), with synthetic metadata attached. Read `experiments/rq2/README.md` first: it records the conversion decisions.
  - `methods.METHODS` holds the canonical method names (also the `--methods` choices and the report order). Older CSVs call PM-Q `PM`, and `report.py` maps that name.
  - MILP runs on **Gurobi instead of CPLEX** through `milpGurobi.py`, in a separate `.venv-milp` (Python 3.11, pandas 1.5; gitignored). Upstream MILP breaks under pandas 2+.
  - Run: `.venv/bin/python experiments/rq2/benchmark.py --quick`, then `report.py <run dir>`. Tests: `cd experiments/rq2 && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq3/`: **our own** RQ3(a): new algorithms that optimize each PM correlate (AvgMaxProb, L2, entropy, support) explicitly. Each is solved exactly, with RAMP's piecewise linearization, or with PM's network-flow approximation. Read `experiments/rq3/README.md` first.
  - `cpp/correlateFlow.cpp` is a modified copy of `PM/cpp/lib/PerturbedMaximization.hpp` (MIT; additive gains, per-edge caps). Build it with `make -C experiments/rq3`.
  - It reuses rq1 (instances, desiderata), rq2 (`benchInstance`) and `RAMP/common/model.py` `_pwl_grid`.
  - `realFrontier.py` runs the frontier on PrefLib 1–3 with RQ1's real-data desiderata; `analyzeFrontier.py` reports such runs per dataset.
  - Tests: `cd experiments/rq3 && ../../.venv/bin/python -m pytest -q`.
- `experiments/quantization/`: **our own** test of PM's few-distinct-levels assumption (Theorem 3). It quantizes continuous similarities to k levels, runs PM on them, and scores on the original similarity. See its README. Tests: `cd experiments/quantization && ../../.venv/bin/python -m pytest -q`.
- `experiments/candidateGraph/`: **our own** implementation of the team's "Random Candidate Graph" draft (Nov 2 2026, on the team Drive), which is its source of truth. It covers Steps 0–4 with Way A (exact MILP). Way B (flow + repair) is not implemented. Stage A uses the PLRA/PM/RAMP objective plus the document's region, senior and derated-capacity rows; for RAMP it wraps `ramp.algorithm._optimize_and_extract` to add rows without editing `RAMP/`. See its README. Tests: `cd experiments/candidateGraph && ../../.venv/bin/python -m pytest -q`.
- `experiments/rq3c/`: **our own** RQ3(c): randomized perturbation functions. It compares fixed-β PM-Q, random global β, per-pair random β, and A_mix (the averaged deterministic matrix) against best-responding attackers, on RQ1's synthetic and real datasets. `perturbation.solvePmq` is PM-Q with a scalar or per-pair β; with a scalar it matches `PM/python` PMQ (tested). Tests: `cd experiments/rq3c && ../../.venv/bin/python -m pytest -q`.
- `archive/`: retired code that is not part of the comparison. It holds our own RAMP re-implementation (`archive/ramp-reimplementation/`) and the Taylor 2008 LP (`archive/default-taylor/`).
- Any further algorithm repos are to be added the same way: vendor them unmodified, and split them only if the user asks.

The virtualenv is at the repo root (`.venv`).

## Commands

The RAMP-paper algorithms run from `RAMP/`, because config paths are relative to the working directory:

```bash
.venv/bin/pip install -r RAMP/requirements.txt   # from repo root, once (gurobipy, matplotlib, PyYAML)
make -C common                                   # build the C++ BVN sampler -> common/build/bin/bvn
../.venv/bin/python ramp/run.py                  # or pm/ plra/ default/; [--config path] [--log-level WARNING]
```

Outputs go to `RAMP/results/<algo>/` (gitignored). To check that the split still matches upstream: run `upstream/runner.py` with the matching `algo_name` and compare `matching_files/prob_assignment.csv`. It is deterministic, unlike `matching_pairs.csv`. Upstream's Default needs an explicit `maxprob: 1.0` (see the bug note in `RAMP/README.md`).

Solving requires Gurobi (`gurobipy`). The pip-bundled restricted license caps models at ~2000 vars/constraints. A full academic license goes in `~/gurobi.lic`; `*.lic` is gitignored and must never be committed.

## Conventions

- Vendored and split code keeps its upstream style (snake_case in `RAMP/`, tabs in `PM/`). Split files copy upstream functions verbatim. Record any behavior change in `RAMP/README.md` under "Changes from upstream".
- Code we write ourselves (`experiments/`, `HOTCRP/`) uses camelCase for functions, variables and dataclass fields. Test names follow the same rule (`testFooBar`).
