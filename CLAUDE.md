# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

CS2242 final project comparing reviewer–paper assignment algorithms around **RAMP** (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402). The plan is to collect each algorithm's original authors' code, **one folder per algorithm**, and later compare them. A cross-algorithm comparison harness is planned but does not exist yet.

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
- Code we write ourselves (e.g. the future comparison harness) uses camelCase for functions, variables and dataclass fields. Test names follow the same rule (`testFooBar`).
