# RAMP-paper algorithms

Code from the RAMP authors (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402), used with their permission.
It is split into one folder per algorithm.

| Folder | Algorithm | Upstream `algo_name` | Function |
|---|---|---|---|
| `ramp/` | RAMP | `RAMP` | `ramp()` |
| `pm/` | PM-Quadratic, f(x) = x − βx² | `Perturbed_Maximization` | `PMQ()` |
| `plra/` | PLRA, maxprob < 1 | `Randomized` | `PLRA()` |
| `default/` | Deterministic LP, PLRA with maxprob = 1 | `Default` | `PLRA()` |
| `common/` | Shared code: CSV instance loader, Gurobi helpers, probability rounding + C++ BVN sampler, analyzer, runner | | |
| `upstream/` | Unmodified copy of github.com/dcxdaicx/robust-assignment-via-marginal-perturbation @ `650e476`. Don't edit it. | | |

Each algorithm folder contains:
- `algorithm.py`: the solver function, copied verbatim from `upstream/python/algorithms.py`.
- `run.py`: the entry point. It maps config keys to the function's arguments.
- `config.yaml`: settings for the included sample dataset.

`plra/` and `default/` hold the same `PLRA()` function. Default always solves with maxprob = 1.0.

## Running

From `RAMP/`, using the repo's `.venv` (the root `requirements.txt` already includes this folder's):

```bash
../.venv/bin/pip install -r requirements.txt   # gurobipy, matplotlib, PyYAML
make -C common                                 # builds common/build/bin/bvn
../.venv/bin/python ramp/run.py                # or pm/, plra/, default/; --config to override
```

Config paths are relative to the working directory, so run from `RAMP/`. Results go to `results/<algo>/`
(gitignored). The output files are the same as upstream's: `matching_files/prob_assignment.csv`,
`matching_pairs.csv`, `statistics.txt`, and the plots. See `upstream/README.md` for the input CSV format and
the config fields.

## Used by the experiments

The experiments in `experiments/` import this code directly, so a change here changes their results:
- `ramp/algorithm.py` `ramp()`: RAMP in RQ2 and RQ4 (`experiments/shared/methods.runRamp`). RQ4's Step 1 also
  adds FIRM's rows by wrapping `ramp.algorithm._optimize_and_extract` at run time, without editing the file.
- `common/build/bin/bvn`: the BvN sampler behind every experiment's draws (`experiments/shared/bvnSampler.py`).
- `common/model.py` `_pwl_grid`: the piecewise-linear grid of RQ3(a)'s "pwl" solver.

## Changes from upstream

The split was checked by running the original `upstream/runner.py` and each folder's `run.py` on the sample
dataset (last on 2026-11-29). `prob_assignment.csv` is byte-identical for all four algorithms. Two-stage mode
(`2stage: true`) also runs. To repeat the check:
- build upstream's own sampler with `make -C upstream cpp`, and delete `upstream/build/` afterwards;
- add `algo_name` (`RAMP`, `Perturbed_Maximization`, `Randomized`, `Default`) to a copy of each folder's config;
- give upstream's Default an explicit `maxprob: 1.0` (the bug below);
- compare each run's `matching_files/prob_assignment.csv` (`matching_pairs.csv` is random).

- `common/model.py`: the helpers from `algorithms.py` (lines 3–104), copied verbatim.
- `common/sampling.py`: `solver.py` without `_solve_fractional_assignment`. `solve()` takes a
  `solve_fractional` callable instead of `algo_name`, and the sampler binary lives under `common/build/`.
- `common/runner.py`: `runner.py` with the algorithm passed in by `run.py`. `algo_name` is no longer a
  config key.
- **Bug fix (Default).** Upstream passed the config's `maxprob` to the rounding step even though Default
  always solves with 1.0. As a result, Default failed whenever the config set `maxprob < 1`, and crashed
  with `TypeError` when `maxprob` was omitted. In the split version, each `run.py` passes the cap its
  algorithm actually used (`maxprob_for`).
- The baseline configs use `optimize_sampling: false` (standard BVN). `ramp/config.yaml` keeps upstream's
  sample settings (`optimize_sampling: true`, β = 0.1, region 0.05, coauthor 0.2, 2-cycle 0.1).
