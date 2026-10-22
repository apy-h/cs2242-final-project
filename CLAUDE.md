# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

CS2242 final project: a re-implementation of **RAMP** (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402), a randomized reviewer–paper assignment method, plus the Default / PLRA / PM baselines. All code lives in `RAMP/`; `PM/` is an unmodified vendored copy of the upstream perturbed-maximization repo (github.com/YixuanEvenXu/perturbed-maximization @ 73c38bc, MIT) kept for reference — don't edit it. The virtualenv is at the repo root (`.venv`). `RAMP/README.md` maps each module to its paper section and records interpretation choices where the paper is underspecified — read it before changing modeling behavior, and update it when you make a new interpretation choice.

## Commands

Run from `RAMP/` (there is no package install; `tests/conftest.py` and `scripts/compare.py` put `RAMP/` on `sys.path`):

```bash
python3 -m venv .venv && .venv/bin/pip install -r RAMP/requirements.txt   # from repo root, once
../.venv/bin/python -m pytest -q                                           # all tests
../.venv/bin/python -m pytest -q tests/test_ramp.py::testPwlMatchesExactQp # single test
../.venv/bin/python scripts/compare.py --seed 2 [--papers 10 --reviewers 12] # Table-3-style comparison on a toy instance
```

Solving requires Gurobi (`gurobipy`). The pip-bundled restricted license caps models at ~2000 vars/constraints — fine for tests and toy instances, not real datasets. A full academic license goes in `~/gurobi.lic` (see `RAMP/README.md`); `*.lic` is gitignored and must never be committed.

## Architecture

Pipeline (`ramp/algorithms.py::run`): **sparsify → solve fractional LP → sample → metrics**.

- **Every algorithm is one program with different settings.** `RampConfig` (`ramp/solver.py`) holds Q, the perturbation f, soft-term weights (`lambdaDiv`, `lambdaCo`, `lambdaCyc`), `usePwl`, and `attributeAware`. `defaultConfig` / `plraConfig` / `pmConfig` / `rampConfig` are presets built with `dataclasses.replace`; a weight of 0 disables that soft term. Add new baselines/ablations as presets or config fields, not new solver code paths.
- **Edge-indexed representation.** `buildSupport` (`ramp/sparsify.py`) produces a `Support` of candidate (paper, reviewer) edges as parallel arrays (`edgePaper`, `edgeRev`, `edgeSim`). The LP variable vector `x`, the sampled `assign`, and all constraint matrices are indexed by support edge, not by a dense P×R matrix. Conflicts of interest (negative similarity, authorship) are removed here. Pass a shared `support` to `run` when comparing algorithms so they see the same candidates.
- **Solver** (`ramp/solver.py`) builds the Gurobi model with the matrix API: sparse 0/1 group matrices (`_groupMatrix`, `_rowsToMatrix`) map edges to papers/reviewers/regions/coauthor neighbourhoods/2-cycles. The concave objective f(x) = x − c·x² and the 2-cycle penalty are linearized via PWL epigraphs from `ramp/pwl.py` (breakpoints step Δ, always including Q); `usePwl=False` solves the exact QP instead.
- **Sampling** (`ramp/sampling.py`) is dependent rounding (BVN-style) preserving marginals; `attributeAware=True` steers rounding to separate similar reviewers (paper's Alg. 1–2). `run` calls `checkFeasible` on every sampled assignment.
- **Metrics** (`ramp/metrics.py`) split into `fractionalMetrics` (on `x`: entropy, AvgMaxProb, L2, support) and `integralMetrics` (on `assign`: quality, diversity, coauthor pairs, 2-cycles, seniority). `normalizeQuality` divides by the Default run's quality.
- `ramp/toy.py` is a small random instance generator for tests/demos only — not the paper's Appendix A generator.

## Conventions

- camelCase for functions, variables, and dataclass fields (e.g. `paperDemand`, `buildSupport`), including test names (`testFooBar`).
- Docstrings cite the paper section/equation a piece of code implements; keep that mapping when editing.
