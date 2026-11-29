# TODO: rerun the experiments with consistent datasets (needs the full Gurobi license)

**For:** whoever has the full Gurobi academic license (`~/gurobi.lic`; the pip-bundled license cannot
solve these sizes). **Why:** commit `249cb70` made every experiment build and treat the real datasets the
same way. The committed results listed below predate it and are stale until rerun.

## What changed in the code (no action needed, for context)

1. **One canonical real instance.** `experiments/shared/benchInstance.realInstance(name)` is now the only
   way any experiment builds a real dataset: the data plus synthetic metadata with a fixed seed (0) and
   8 regions. So every experiment sees the same conflicts on the same dataset:
   - ICLR 2018: its real conflicts (PLRA's `mask_matrix`, 3,135 pairs), read as authorship.
   - AAMAS 2015/2016, PrefLib 1–3: synthetic authors' own papers (before, RQ1/RQ3 gave them no conflicts
     while RQ2/RQ4 gave them synthetic ones).
2. **Same conflict treatment everywhere.** PM's algorithms cannot forbid a pair, so conflicted pairs get
   similarity 0 and leftover probability is reported as `conflictMass`; every optimization we wrote
   forbids conflicted pairs outright (RQ1's Goodhart programs now do, like RQ3(a)'s explicit programs).
3. **Same datasets everywhere:** all six real datasets in every experiment, except RQ3(d) (quantization),
   which needs continuous scores and so uses ICLR only.
4. **8 synthetic regions everywhere** (RQ2 used 5; RQ4's guarantee is stated for 8).
5. **One seniority definition:** integer levels 0–3, senior = level ≥ 2, everywhere
   (`shared/assignmentMetrics.py`). RQ1's synthetic instances used a yes/no flag (30% senior); they now
   draw levels from the same random numbers (50% senior). Every other part of those instances is
   unchanged, but RQ1, RQ3(a) and RQ3(d) report senior coverage on them.
6. **Gap fixes:** RQ1's real-data run never finished ICLR; RQ3(d) and RQ3(a)'s approximation study ignored
   ICLR's conflicts; RQ3(d) gave conflicted pairs a nonzero score after quantizing.
7. **Confidence intervals:** reports show mean ± 95% CI wherever they average over instances, seeds or runs.
   RQ4's `run.py` now also records `sdQuality`, so its rerun gives intervals for FIRM and BvN. Every
   BvN-sampled metric (RQ1, RQ2, RQ3(a), RQ3(d)) now also records its Monte Carlo standard error
   (`<metric>Se` columns), so a single run on a real dataset gets an interval too.

## Before you start

```bash
git pull                                         # main at or after 249cb70
python -c "import gurobipy as gp; gp.Model()"    # must NOT print "Restricted license"
make -C RAMP/common                              # BvN sampler
make -C experiments/rq3a-explicit-correlates     # correlateFlow (network-flow solver)
# RQ2's MILP needs .venv-milp (see experiments/rq2-benchmark/README.md, "Running")
```

Run everything from the repo root with `.venv/bin/python`. Each command overwrites the results folder that
the README cites. Commit and push each experiment's results when it finishes, so a crash later doesn't lose
them. Runtimes are from the previous runs; the new ones are longer (more datasets, all with conflicts).

## Runs

- [ ] **RQ1 synthetic** (~15 min). The Goodhart programs now forbid conflicts.
  ```bash
  .venv/bin/python experiments/rq1-correlates/sweepSynthetic.py --out experiments/rq1-correlates/results/synthetic
  .venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/synthetic
  ```
- [ ] **RQ1 real data** (~2–3 h; ICLR alone ~1.5 h). All six datasets with the canonical conflicts.
  Check that `results/empirical/assignments.csv` ends up with `iclr2018` rows (the last run never finished them).
  ```bash
  .venv/bin/python experiments/rq1-correlates/sweepEmpirical.py --out experiments/rq1-correlates/results/empirical
  .venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/empirical
  ```
- [ ] **RQ1 figures and table** (seconds, after both RQ1 runs).
  ```bash
  .venv/bin/python experiments/rq1-correlates/correlationFigures.py
  .venv/bin/python experiments/rq1-correlates/goodhartTable.py
  ```
- [ ] **RQ2 benchmark** (~40 min; previously ~25 min without AAMAS 2016). The defaults now are the
  published run: all six datasets, 8 regions, output to `results/all7`.
  ```bash
  .venv/bin/python experiments/rq2-benchmark/benchmark.py
  .venv/bin/python experiments/rq2-benchmark/report.py experiments/rq2-benchmark/results/all7
  ```
- [ ] **RQ2 confidence intervals and bar figure** (~1 h for the intervals).
  ```bash
  .venv/bin/python experiments/rq2-benchmark/drawIntervalsEmpirical.py --draws 10000 --jobs 3
  .venv/bin/python experiments/rq2-benchmark/barFigureEmpirical.py
  ```
- [ ] **RQ3(a) real frontier** (runtime unknown, likely several hours: it adds AAMAS 2015/2016 and
  ICLR to PrefLib 1–3; ICLR uses fewer attack trials). If ICLR is too slow, run the five smaller
  datasets first with `--datasets preflib1 preflib2 preflib3 aamas2016 aamas2015`, commit, then report how
  long ICLR takes before continuing.
  ```bash
  .venv/bin/python experiments/rq3a-explicit-correlates/frontierEmpirical.py --out experiments/rq3a-explicit-correlates/results/frontier-empirical
  .venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-empirical
  ```
- [ ] **RQ3(a) synthetic frontier** (runtime unknown; 10 instances). Only its senior coverage changes
  (seniority levels), but rerun it so the committed CSV matches the code.
  ```bash
  .venv/bin/python experiments/rq3a-explicit-correlates/frontierSynthetic.py --out experiments/rq3a-explicit-correlates/results/frontier-synthetic
  .venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-synthetic
  .venv/bin/python experiments/rq3a-explicit-correlates/frontierFigureSynthetic.py
  ```
- [ ] **RQ3(a) approximation study** (runtime unknown; the exact support MIP is capped at 600 s per solve).
  Conflicts are now forbidden in every solve. Keep the existing three folders:
  ```bash
  .venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --datasets synthetic aamas2015 aamas2016 --out experiments/rq3a-explicit-correlates/results/approx-small
  .venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --datasets preflib1 preflib2 preflib3 --out experiments/rq3a-explicit-correlates/results/approx-preflib
  .venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --datasets iclr2018 --lambda-scales 0.1 --skip iclr2018:entropy:exact --out experiments/rq3a-explicit-correlates/results/approx-iclr
  ```
- [ ] **RQ3(c)** (a few hours; ICLR ~27 s per PM-Q solve). AAMAS/PrefLib now have conflicts.
  ```bash
  .venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --out experiments/rq3c-random-perturbation/results/main
  ```
- [ ] **RQ3(d)** (runtime unknown; previously minutes plus ICLR). Conflicts are now zeroed after
  quantizing and reported as `conflictMass` on every dataset.
  ```bash
  .venv/bin/python experiments/rq3d-quantization/quantization.py --out experiments/rq3d-quantization/results/main
  ```
- [ ] **RQ4** (runtime unknown; previously the slowest part was ICLR). The default dataset list is now all
  six, so `results/document` includes PrefLib and AAMAS 2016.
  ```bash
  .venv/bin/python experiments/rq4-candidate-graph/run.py --out experiments/rq4-candidate-graph/results/document
  .venv/bin/python experiments/rq4-candidate-graph/run.py --synthetic-models text bids mixed --out experiments/rq4-candidate-graph/results/main
  ```
  After both finish, delete `results/preflib` (now covered by `results/document`):
  `git rm -r experiments/rq4-candidate-graph/results/preflib`.
- [ ] **Smoke runs** (seconds each; keeps the committed `results/quick*` folders current):
  ```bash
  for s in rq1-correlates/sweep rq1-correlates/sweepEmpirical rq2-benchmark/benchmark rq3a-explicit-correlates/frontier \
           rq3a-explicit-correlates/frontierEmpirical rq3c-random-perturbation/randomPerturbation \
           rq3d-quantization/quantization rq4-candidate-graph/run; do
      .venv/bin/python experiments/$s.py --quick || echo "FAILED: $s"
  done
  ```

## After the runs

- [ ] Run every test suite with the full license; all should pass (`cd experiments/<folder> &&
      ../../.venv/bin/python -m pytest -q`, plus `experiments/shared` and `HOTCRP`).
- [ ] Commit and push the results. The README numbers (RQ1, RQ2, RQ3(a), RQ3(c), RQ3(d), RQ4) are then
      updated to the new results in the README pass of the cleanup; flag anything that changed a
      conclusion, not just a number.
- [ ] Delete this file once every box is checked.
