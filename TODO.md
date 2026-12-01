# TODO: follow-up runs (December 2026; needs the full Gurobi license)

**For:** Prisha. The canonical-suite reruns below are done and the READMEs are updated. Two follow-ups
remain. Tell Claude Code: *"Read TODO.md and do the follow-up runs."* The human steps and agent rules
further down still apply (license, tmux, Claude Code settings, never commit `*.lic` / `gurobi.env` /
`logs/`, report failures instead of patching code).

**Why:** PM cannot forbid a pair, and on sparse bids a missing bid (score 0) looked exactly like a zeroed
conflict, so PM left up to 0.88 expected reviewers on conflicted pairs (RQ1 and RQ3(a) on benchmark bids;
RQ3(c) did not record it). The code now floors every allowed pair at 10⁻⁴ before PM solves
(`experiments/shared/methods.pmInput`), as RQ2 always did. That changes PM's input wherever an allowed
pair scores exactly 0, so RQ1, RQ3(a)'s frontier and RQ3(c) are rerun on every kind. Also: two RQ1 tests
were fixed and need one full-license run to confirm.

**Time:** about 22 h of compute; about **8 h wall-clock** in three parallel lanes (needs ≥ 16 GB of RAM;
with less, run the lanes one after another, ~22 h).

### Follow-up runbook (agent)

1. `git pull`, then check the license: `.venv/bin/python -c "import gurobipy as gp; gp.Model()"` must not
   print "Restricted license". With ≥ 16 GB, write `gurobi.env` with `Threads <cores / 3>`.
2. Start the three lanes (from the repo root):
   ```bash
   mkdir -p logs
   for n in 1 2 3; do
       tmux new-session -d -s followup-$n "caffeinate -i bash -c 'bash rerun/followup$n.sh >> logs/followup$n.log 2>&1'"
   done
   ```
   - lane 1 (~8 h): RQ1 empirical;
   - lane 2 (~8 h): RQ3(a) frontier empirical;
   - lane 3 (~7 h): RQ1 adversarial and benchmark, RQ3(a) frontier adversarial and benchmark, RQ3(c),
     then the RQ1 tests (they must all pass; report the output either way).
3. Watch with `bash rerun/status.sh`; commit each step's results folder when it shows `DONE` (same folders
   as the steps table below), as before.
4. When all three lanes print `COMPLETE`: run the "Reports and figures" block below, delete `gurobi.env`,
   commit and push, and write the actual runtimes here. The README numbers are then refreshed from the new
   reports (flag anything that changed a conclusion).

### Follow-up checklist

- [ ] rq1-adversarial, rq1-benchmark, rq1-empirical (check `conflictMass` is ~0 everywhere)
- [ ] rq3a-frontier-adversarial, rq3a-frontier-benchmark, rq3a-frontier-empirical
- [ ] rq3c (new `conflictMass` column ~0 everywhere)
- [ ] RQ1 tests pass with the full license
- [ ] Reports and figures regenerated, results committed, runtimes recorded

### Optional: timing run (~1.5–2 h, not yet scripted)

Only if runtime claims matter: every method and FIRM once per representative instance (one adversarial,
one per benchmark model, AAMAS 2015, ICLR 2018) plus RQ3(a)'s exact / linearization / flow solves on
AAMAS 2015 and ICLR, 3 repeats each, **alone on the machine** with one fixed thread count for every
solver. It must run after the lanes, never alongside them.

---

# Completed (November 2026): rerun every experiment on the canonical instance suite

**For:** Prisha (full Gurobi academic license, macOS). The pip-bundled license cannot solve these sizes.
**Why:** the code now runs every experiment on the same instances and measures them the same way. The
committed results predate this and are stale until rerun. Every README says so in a note above its
results.

**How:** do the human steps below. Then tell Claude Code: *"Read TODO.md and follow the agent runbook."*
The agent checks the setup, starts the runs and watches them. It commits each result as it finishes,
and finishes with the reports, figures, tests and cleanup.

**Time:** about 24 h of compute. How long it takes on the clock depends on RAM, because `rerun/start.sh`
runs as many lanes in parallel as memory allows:

| RAM (Apple menu → About This Mac) | Sessions started | Wall-clock (estimate) |
|---|---|---|
| ≥ 32 GB | 3: lane 1 ‖ lane 2 ‖ lane 3 | ~10 h (7–14 h) |
| 16–31 GB (the standard Mac today) | 2: lane 1 ‖ lane 2 then lane 3 | ~15 h (11–19 h) |
| 8 GB | 1: lane 1, then lane 2, then lane 3 | ~24 h (18–30 h) |

These estimates scale the previous runs' recorded times by the new instance counts. The empirical
frontier and the ICLR parts are the least certain.

## Human steps (once, before asking the agent)

1. **Gurobi license:** put the full academic license in `~/gurobi.lic`. `*.lic` is gitignored and must
   never be committed.
2. **Tools:** `brew install tmux uv`. `tmux` keeps the runs alive after the terminal or Claude Code
   closes; `uv` builds RQ2's MILP environment. The C++ builds need the Xcode command-line tools
   (`xcode-select --install`).
3. **Claude Code settings,** so long jobs are neither timed out nor reaped. Add this to
   `~/.claude/settings.json`, merging with any `"env"` block already there, then restart Claude Code:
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
   - `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` stops Claude Code on macOS from ending background
     shells when memory pressure is critical and the session has been idle for 30 minutes.
   - Docs: https://code.claude.com/docs/en/env-vars
4. **Keep the Mac plugged in and the lid open.** The runs keep it awake with `caffeinate -i`, but a
   closed lid on battery still sleeps.

## Agent runbook (Claude Code: follow these steps in order)

Rules for the whole run:
- Never commit `*.lic`, `gurobi.env` or `logs/`.
- Never force-push.
- Never edit `PM/`, `PLRA/`, `MILP/` or `RAMP/upstream/`.
- Don't change experiment code without asking the human. A failing run is reported, not patched.
- Run experiments only through `rerun/start.sh`, never in the foreground.
- Delete only the folders this file names, and only after their replacement run has succeeded.

1. **Update and set up** (from the repo root):
   ```bash
   git pull
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt        # skip the venv if .venv exists
   uv venv --python 3.11 .venv-milp && uv pip install --python .venv-milp/bin/python -r experiments/rq2-benchmark/requirements-milp.txt
   make -C RAMP/common                              # BvN sampler
   make -C experiments/rq3a-explicit-correlates     # correlateFlow
   ```
   `.venv-milp` (Python 3.11, pandas 1.5) is RQ2's MILP environment; upstream MILP breaks under
   pandas 2+ (`experiments/rq2-benchmark/README.md`, "Reproduce" → "MILP environment").
2. **Check before starting:**
   ```bash
   bash rerun/start.sh --dry-run
   ```
   - It prints the machine's RAM and cores, the plan it chose, and every missing prerequisite.
   - Fix anything marked `MISSING`. The license and the Claude Code settings are the human's to fix:
     ask them.
   - Confirm `echo $BASH_MAX_TIMEOUT_MS` prints `28800000` (step 3 of the human steps). If it doesn't,
     ask the human to do that step and restart Claude Code.
3. **Start:**
   ```bash
   bash rerun/start.sh
   ```
   - This starts 1–3 detached `tmux` sessions named `rerun-<n>`. Logs go to `logs/lane<N>.log`.
   - With more than one session it writes `gurobi.env` with a `Threads` cap, so parallel solves share
     the cores.
   - Tell the human the plan it chose and the wall-clock estimate from the table above.
   - To force a plan, use `--sessions 1|2|3`: fewer sessions if Activity Monitor shows red Memory
     Pressure.
4. **Watch:** run `bash rerun/status.sh` about every 30–60 minutes. Wait with a sleep/until loop or a
   monitor; don't poll in a tight loop.
   - **When a step shows `DONE`:** commit and push that step's results folder (table below), with a
     message like `Rerun <step> on the canonical suite`. Then tick its box in the checklist and commit
     that too.
   - **When a step shows `FAILED`:**
     - read the `Traceback` near it in the lane's log;
     - tell the human the step, the error and the log path;
     - continue with the other steps (the lane carries on by itself).
   - **If a session dies early** (no `COMPLETE` line, no session alive): report it with the log tail.
     Restart only the unfinished steps, by running their command from `rerun/lane<N>.sh` in a new
     `tmux` session.
   - **Lane 4 (FIRM in RQ2)** was added after `start.sh` planned lanes 1–3, so `start.sh` does not start
     it. Start it by hand as soon as any lane prints `COMPLETE` (lane 2 is the shortest), so it uses that
     lane's memory:
     ```bash
     tmux new-session -d -s rerun-4 "caffeinate -i bash -c 'bash rerun/lane4.sh >> logs/lane4.log 2>&1'"
     ```
     `status.sh` shows it with the others. If the reruns started before lane 4 existed, the human must
     not `git pull` until lanes 1–3 are complete (a running lane script is read from disk as it goes);
     pull, then start lane 4.
5. **When every lane (1–4) prints `COMPLETE`:**
   - run the "Reports and figures" block below and commit;
   - do the two removals in the checklist;
   - run all tests ("After the runs");
   - delete `gurobi.env`;
   - write the actual runtimes next to the estimates in the checklist (the lane logs have each step's
     `START`/`DONE` times);
   - commit, push, and tell the human what finished, what failed, and anything surprising in the reports.

### Steps, their lane, and the folder to commit

| Step (log name) | Lane | Results folder to commit | Estimate | Actual |
|---|---|---|---|---|
| `rq1-empirical` | 1 | `experiments/rq1-correlates/results/empirical` (must contain `iclr2018` rows) | 2–3 h | 7 h 40 m (ICLR ~half) |
| `rq3a-frontier-empirical` | 1 | `experiments/rq3a-explicit-correlates/results/frontier-empirical` | 3–6 h | ~3 h 50 m without ICLR + 3 h 57 m ICLR alone |
| `rq3a-approximation` | 1 | `experiments/rq3a-explicit-correlates/results/approximation` | ~2 h | 37 m |
| `rq3c` | 2 | `experiments/rq3c-random-perturbation/results/main` | ~4 h | 1 h 55 m |
| `rq3d` | 2 | `experiments/rq3d-quantization/results/main` | 2–5 h (group attacks add ICLR re-solves) | ~45 m without ICLR; ICLR 1 of 13 settings in ~4.5 h (dropped) |
| `rq4` | 2 | `experiments/rq4-candidate-graph/results/main` | ~1 h | 7 m |
| `rq1-adversarial` | 3 | `experiments/rq1-correlates/results/adversarial` | ~30 min | 37 m |
| `rq3a-frontier-adversarial` | 3 | `experiments/rq3a-explicit-correlates/results/frontier-adversarial` | ~30 min | 41 m |
| `rq2` | 3 | `experiments/rq2-benchmark/results/all7` | ~1 h | 25 m |
| `rq2-intervals` | 3 | `experiments/rq2-benchmark/results/draws-empirical` | ~1 h | 1 h 24 m |
| `rq2-firm` | 4 | `experiments/rq2-benchmark/results/firm` | 2–4 h (new; least certain) | 20 m |
| `rq1-benchmark` | 3 | `experiments/rq1-correlates/results/benchmark` | 2–3 h | 1 h 43 m |
| `rq3a-frontier-benchmark` | 3 | `experiments/rq3a-explicit-correlates/results/frontier-benchmark` | ~2 h | 1 h 47 m |

If `rq3a-frontier-empirical` is still on ICLR after 6 h, ask the human whether to wait. The
alternative is to stop that session, rerun the step with
`--datasets preflib1 preflib2 preflib3 aamas2016 aamas2015`, and record how long ICLR had taken.

## Checklist

Runs (tick each when its folder is committed):
- [x] rq1-adversarial
- [x] rq1-benchmark
- [x] rq1-empirical
- [x] rq2
- [x] rq2-intervals
- [x] rq2-firm
- [x] rq3a-frontier-adversarial
- [x] rq3a-frontier-benchmark
- [x] rq3a-frontier-empirical (merged: five datasets + ICLR alone, 3 h 57 m)
- [x] rq3a-approximation
- [x] rq3c
- [x] rq3d (without ICLR 2018: 1 of 13 settings in ~4.5 h; dropped)
- [x] rq4

Removals (only after the replacement step is `DONE`):
- [x] After `rq3a-approximation`: `git rm -r experiments/rq3a-explicit-correlates/results/approx-{small,preflib,iclr}`
- [x] After `rq4`: `git rm -r experiments/rq4-candidate-graph/results/{document,preflib}`

Reports and figures (seconds each, after all runs):
```bash
P=.venv/bin/python; E=experiments
for k in adversarial benchmark empirical; do $P $E/rq1-correlates/analyze.py $E/rq1-correlates/results/$k > /dev/null; done
$P $E/rq1-correlates/correlationFigures.py
$P $E/rq1-correlates/goodhartTable.py
$P $E/rq2-benchmark/report.py $E/rq2-benchmark/results/all7 $E/rq2-benchmark/results/firm > /dev/null
$P $E/rq2-benchmark/barFigure.py
for k in adversarial benchmark empirical; do $P $E/rq3a-explicit-correlates/analyzeFrontier.py $E/rq3a-explicit-correlates/results/frontier-$k > /dev/null; done
$P $E/rq3a-explicit-correlates/frontierFigure.py
$P $E/rq3c-random-perturbation/randomPerturbation.py --report $E/rq3c-random-perturbation/results/main > /dev/null
$P $E/rq3c-random-perturbation/hidingFigure.py
$P $E/rq3d-quantization/quantization.py --report $E/rq3d-quantization/results/main > /dev/null
$P $E/rq3d-quantization/qualityFigure.py
$P $E/rq4-candidate-graph/firmFigure.py --runs $E/rq4-candidate-graph/results/main
```
- [x] Reports and figures regenerated and committed.

## After the runs

- [ ] Every test suite passes with the full license (all pass except 2 RQ1 Goodhart tests, `testGoodhartBeatsPmOnItsOwnCorrelate[minL2-l2Norm--1]` and `[maxEntropy-entropy-1]`, which already failed at cf773ca before the reruns):
  ```bash
  for d in experiments/shared experiments/rq1-correlates experiments/rq2-benchmark experiments/rq3a-explicit-correlates \
           experiments/rq3c-random-perturbation experiments/rq3d-quantization experiments/rq4-candidate-graph; do
      (cd $d && ../../.venv/bin/python -m pytest -q) || echo "TESTS FAILED: $d"
  done
  (cd HOTCRP && ../.venv/bin/python -m pytest -q) || echo "TESTS FAILED: HOTCRP"
  ```
- [x] Actual runtimes written next to the estimates in the steps table.
- [x] `gurobi.env` deleted; results committed and pushed.
- [ ] Then the README numbers (RQ1, RQ2, RQ3(a), RQ3(c), RQ3(d), RQ4) and their "predate the suite"
      notes are updated in the README pass. Flag anything that changed a conclusion, not just a number.
- [ ] Delete this file and `rerun/` once every box is checked.

## What changed in the code (context)

1. **One canonical instance suite** (`experiments/shared/instances.suite`), used by every experiment:
   - adversarial: seeds 0–9, 100 × 60, 5 planted collusion rings of 3;
   - benchmark: text / bids / mixed × seeds 0–2, 200 × 120;
   - empirical: PrefLib 1–3, AAMAS 2016, AAMAS 2015, ICLR 2018.

   All instances carry the same synthetic metadata: 8 regions, seniority 0–3 with ≥ 2 counting as
   senior, authors and coauthors, all with fixed seeds. ICLR keeps its real conflicts as authorship.
2. **Every experiment runs on every kind of data where its measures apply** (`--data`). RQ3(d) needs
   continuous scores, so it uses adversarial, benchmark text and ICLR only.
3. **One metrics module** (`shared/evaluation.py`): the same desiderata on every kind, plus the ring
   measures on adversarial instances. Manipulation trials never use conflicted pairs or ring members.
4. **Same conflict treatment everywhere:** zeroed for PM (any leftover reported as `conflictMass`) and
   forbidden in every optimization written for this repository.
5. **Confidence intervals:** reports show mean ± 95% CI over instances, seeds or runs. Every BvN-sampled
   metric also records its Monte Carlo standard error (`<metric>Se`).
6. **One dataset order, label and color** in every figure and report (`shared/figureStyle.DATA_ORDER`).
7. **Renames:**
   - RQ1: `sweep.py --data <kind>` (was `sweepSynthetic.py` / `sweepEmpirical.py`).
   - RQ3(a): `frontier.py --data <kind>` and `frontierFigure.py`.
   - RQ4: Step 1 (`shared/marginals.py`; FIRM's modules moved from RQ4's `lib/` to `shared/` so RQ2 can
     run FIRM too).
8. **FIRM in RQ2:** `benchmark.py --methods FIRM-PLRA FIRM-PM-Q FIRM-RAMP` (lane 4) scores FIRM on RQ2's
   metrics next to the seven methods; `report.py results/all7 results/firm` merges the two runs.
