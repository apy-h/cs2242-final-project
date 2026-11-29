# TODO: rerun every experiment on the canonical instance suite (needs the full Gurobi license)

**For:** Prisha (full Gurobi academic license, macOS). The pip-bundled license cannot solve these sizes.
**Why:** the code now runs every experiment on the same instances and measures them the same way. The
committed results predate this and are stale until rerun. Every README says so in a note above its
results.

**Estimated time:** about **24 h of compute run one after another**, or about **10 h of wall-clock time**
in the three parallel lanes below (range 7–14 h). Per-run estimates are in the checklist. They scale
the previous runs' recorded times by the new instance counts. The empirical frontier and the ICLR parts
are the least certain.

## What changed in the code (context, no action needed)

1. **One canonical instance suite** (`experiments/shared/instances.suite`), used by every experiment:
   - **adversarial:** seeds 0–9, 100 papers × 60 reviewers, 5 planted collusion rings of 3;
   - **benchmark:** text / bids / mixed similarity models × seeds 0–2, 200 × 120;
   - **empirical:** PrefLib 1–3, AAMAS 2016, AAMAS 2015, ICLR 2018.

   Every instance carries the same synthetic metadata: 8 regions, seniority 0–3 with ≥ 2 counting as
   senior, authors and coauthors, all with fixed seeds. ICLR 2018 keeps its real conflicts (PLRA's
   `mask_matrix`, 3,135 pairs) as authorship.
2. **Every experiment runs on every kind of data where its measures apply** (`--data`). The exception is
   RQ3(d), which needs continuous scores: adversarial, benchmark text and ICLR 2018 only.
3. **One metrics module** (`shared/evaluation.py`):
   - Every kind gets quality, conflict mass, manipulation gain, coordinated group attacks,
     reviewer-set collision, region diversity and senior coverage.
   - Adversarial instances also get the ring measures (colluder mass, ring hit / majority probability).
   - Manipulation trials never use conflicted pairs or ring members.
4. **Same conflict treatment everywhere.** PM's algorithms cannot forbid a pair, so conflicted pairs get
   similarity 0 and any leftover probability is reported as `conflictMass`. Every optimization written
   for this repository forbids conflicted pairs outright.
5. **Confidence intervals:**
   - Reports show mean ± 95% CI over instances, seeds or runs.
   - Every BvN-sampled metric records its Monte Carlo standard error (`<metric>Se`), so a single
     empirical run gets an interval too.
6. **One dataset order, label and color** in every figure and report (`shared/figureStyle.DATA_ORDER`).
7. **Renames:**
   - RQ1: `sweepSynthetic.py` / `sweepEmpirical.py` → `sweep.py --data <kind>`.
   - RQ3(a): `frontierSynthetic.py` / `frontierEmpirical.py` → `frontier.py --data <kind>`, and
     `frontierFigureSynthetic.py` → `frontierFigure.py`.
   - RQ4: Stage A → Step 1 (`lib/marginals.py`).

## Before you start

```bash
git pull                                         # main at or after the commit that added this file
python -c "import gurobipy as gp; gp.Model()"    # must NOT print "Restricted license"
make -C RAMP/common                              # BvN sampler
make -C experiments/rq3a-explicit-correlates     # correlateFlow (network-flow solver)
# RQ2's MILP needs .venv-milp (see experiments/rq2-benchmark/README.md, "Running")
for s in rq1-correlates/sweep rq2-benchmark/benchmark rq3c-random-perturbation/randomPerturbation \
         rq3d-quantization/quantization rq4-candidate-graph/run; do
    .venv/bin/python experiments/$s.py --help > /dev/null || echo "BROKEN: $s"
done
```

Run everything from the repo root with `.venv/bin/python`. The license goes in `~/gurobi.lic`; `*.lic`
is gitignored and must never be committed.

### Mac settings, so long jobs aren't killed

1. **Claude Code settings.** If Claude Code starts or watches the runs, add this to
   `~/.claude/settings.json`, merging with any `"env"` block already there:
   ```json
   {
     "env": {
       "BASH_DEFAULT_TIMEOUT_MS": "3600000",
       "BASH_MAX_TIMEOUT_MS": "28800000",
       "CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP": "1"
     }
   }
   ```
   - The timeouts are in milliseconds: a 1 h default and an 8 h maximum per command. A command that
     hits its timeout is moved to the background, not killed.
   - `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` matters on macOS. Without it, Claude Code ends
     background shells when the OS reports critical memory pressure and the session has been idle for
     30 minutes. Docs: https://code.claude.com/docs/en/env-vars
   - Restart Claude Code after editing.
2. **Run the lanes outside Claude Code's process tree.** Background tasks stop when Claude Code exits.
   So start each lane in its own `tmux` session (`brew install tmux`), with logs written to files.
   Claude can then check the logs without owning the jobs.
3. **Keep the Mac awake.** Plug it in and wrap each lane in `caffeinate -i`, which prevents idle sleep
   while the command runs.
4. **Optional: limit Gurobi's threads.** Gurobi uses every core per solve by default, so three lanes
   oversubscribe the CPU. To cap it, put a `gurobi.env` file containing the line `Threads 4` in the
   repo root, the directory every lane starts from. Use about cores ÷ 3. Delete the file afterwards.

## Parallel plan: three lanes

Each lane is one `tmux` session running its runs one after another. Logs go to `logs/` (gitignored by
`*.log`; create the folder first with `mkdir -p logs`). Start a lane like this:

```bash
tmux new -s lane1          # then paste the lane's block below; detach with Ctrl-b d, reattach: tmux attach -t lane1
```

- **Memory:** ICLR 2018 (911 × 2,435) is the only instance whose solves and draws need gigabytes. Lane 1
  runs the ICLR-heavy studies; lanes 2 and 3 touch ICLR only briefly.
  - With ≤ 16 GB of RAM, run two lanes: lane 1 first, and lanes 2 and 3 one after another in a second
    terminal.
  - With ≥ 32 GB, run all three at once.
  - Watch Activity Monitor → Memory: if Memory Pressure turns red, stop lane 3 and rerun its unfinished
    runs later.
- **Commits:** don't commit from inside the lanes; parallel `git commit`s collide on the index lock.
  When a run finishes, commit its results folder by hand. That way a later crash loses nothing.
- **Failures:** each command ends with `|| echo FAILED`, so one failure doesn't stop the lane. Search the
  logs for `FAILED` and `Traceback`.

**Lane 1, ICLR-heavy (~9–10 h):**
```bash
caffeinate -i bash -c '
P=.venv/bin/python; E=experiments
$P $E/rq1-correlates/sweep.py --data empirical                                  || echo FAILED rq1 empirical
$P $E/rq3a-explicit-correlates/frontier.py --data empirical                     || echo FAILED rq3a frontier empirical
$P $E/rq3a-explicit-correlates/approximation.py --seeds 2 --skip iclr2018:entropy:exact || echo FAILED rq3a approximation
' 2>&1 | tee logs/lane1.log
```

**Lane 2, mixed (~7 h):**
```bash
caffeinate -i bash -c '
P=.venv/bin/python; E=experiments
$P $E/rq3c-random-perturbation/randomPerturbation.py                            || echo FAILED rq3c
$P $E/rq3d-quantization/quantization.py                                         || echo FAILED rq3d
$P $E/rq4-candidate-graph/run.py                                                || echo FAILED rq4
' 2>&1 | tee logs/lane2.log
```

**Lane 3, mostly synthetic (~7–8 h):**
```bash
caffeinate -i bash -c '
P=.venv/bin/python; E=experiments
$P $E/rq1-correlates/sweep.py --data adversarial                                || echo FAILED rq1 adversarial
$P $E/rq3a-explicit-correlates/frontier.py --data adversarial                   || echo FAILED rq3a frontier adversarial
$P $E/rq2-benchmark/benchmark.py                                                || echo FAILED rq2
$P $E/rq2-benchmark/drawIntervalsEmpirical.py --draws 10000 --jobs 3            || echo FAILED rq2 intervals
$P $E/rq1-correlates/sweep.py --data benchmark                                  || echo FAILED rq1 benchmark
$P $E/rq3a-explicit-correlates/frontier.py --data benchmark                     || echo FAILED rq3a frontier benchmark
' 2>&1 | tee logs/lane3.log
```

## Checklist (tick each box when its run has finished and its results are committed)

Runs (see the lanes for the order and the exact commands):
- [ ] **RQ1 adversarial** (~30 min) → `experiments/rq1-correlates/results/adversarial`
- [ ] **RQ1 benchmark** (~2–3 h) → `results/benchmark`
- [ ] **RQ1 empirical** (~2–3 h; ICLR alone ~1.5 h) → `results/empirical`. Check that it has `iclr2018` rows
      (the last run never finished them).
- [ ] **RQ2, all kinds in one run** (~1 h) → `experiments/rq2-benchmark/results/all7`
- [ ] **RQ2 empirical draw intervals** (~1 h) → `results/draws-empirical`
- [ ] **RQ3(a) frontier adversarial** (~30 min) → `experiments/rq3a-explicit-correlates/results/frontier-adversarial`
- [ ] **RQ3(a) frontier benchmark** (~2 h) → `results/frontier-benchmark`
- [ ] **RQ3(a) frontier empirical** (~3–6 h, the least certain: it adds AAMAS 2015/2016 and ICLR to
      PrefLib 1–3, with fewer attack trials on ICLR) → `results/frontier-empirical`. If ICLR is too
      slow, stop it, rerun with `--datasets preflib1 preflib2 preflib3 aamas2016 aamas2015`, commit,
      and record how long ICLR took.
- [ ] **RQ3(a) approximation study** (~2 h with `--seeds 2`; the exact support MIP is capped at 600 s
      per solve; ICLR's exact entropy is skipped as too slow) → `results/approximation`. Then remove
      the three old size-split folders: `git rm -r experiments/rq3a-explicit-correlates/results/approx-{small,preflib,iclr}`
- [ ] **RQ3(c), all kinds in one run** (~4 h; ICLR ~27 s per PM-Q solve) → `experiments/rq3c-random-perturbation/results/main`
- [ ] **RQ3(d), continuous-score instances** (~1–3 h; ICLR now also gets the robustness measures)
      → `experiments/rq3d-quantization/results/main`
- [ ] **RQ4, all kinds in one run** (~1 h) → `experiments/rq4-candidate-graph/results/main`. Then remove the
      two folders it replaces: `git rm -r experiments/rq4-candidate-graph/results/{document,preflib}`

Reports and figures (seconds each, after the runs above):
```bash
P=.venv/bin/python; E=experiments
for k in adversarial benchmark empirical; do $P $E/rq1-correlates/analyze.py $E/rq1-correlates/results/$k > /dev/null; done
$P $E/rq1-correlates/correlationFigures.py
$P $E/rq1-correlates/goodhartTable.py
$P $E/rq2-benchmark/report.py $E/rq2-benchmark/results/all7 > /dev/null
$P $E/rq2-benchmark/barFigureEmpirical.py
for k in adversarial benchmark empirical; do $P $E/rq3a-explicit-correlates/analyzeFrontier.py $E/rq3a-explicit-correlates/results/frontier-$k > /dev/null; done
$P $E/rq3a-explicit-correlates/frontierFigure.py
$P $E/rq3c-random-perturbation/hidingFigure.py
$P $E/rq3d-quantization/qualityFigure.py
$P $E/rq4-candidate-graph/firmFigure.py --runs $E/rq4-candidate-graph/results/main
```
- [ ] Reports and figures regenerated and committed.

## After the runs

- [ ] Run every test suite with the full license; all should pass: `cd experiments/<folder> &&
      ../../.venv/bin/python -m pytest -q` for `shared` and each experiment, plus `cd HOTCRP && ../.venv/bin/python -m pytest -q`.
- [ ] Commit and push. The README numbers (RQ1, RQ2, RQ3(a), RQ3(c), RQ3(d), RQ4) and their
      "predate the suite" notes are then updated in the README pass. Flag anything that changed a
      conclusion, not just a number.
- [ ] Record the actual runtimes next to the estimates above, so the next rerun can be planned from them.
- [ ] Delete `gurobi.env` (if created) and this file once every box is checked.
