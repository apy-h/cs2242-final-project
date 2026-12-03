# TODO: follow-up runs and timing run (December 2026; needs the full Gurobi license)

**For:** Prisha (full Gurobi academic license, macOS). Do the human steps, then tell Claude Code:
*"Read TODO.md and follow the agent runbook."* The agent sets up, starts the runs, watches them, commits
each result as it finishes, and ends with the reports, figures, tests and timing run.

**What and why:**
1. **Follow-up runs (required).** PM cannot forbid a reviewer–paper pair. On sparse bids, a missing bid
   (score 0) looked exactly like a zeroed conflict, so PM left up to 0.88 expected reviewers on conflicted
   pairs (RQ1 and RQ3(a) on benchmark bids; RQ3(c) did not record it). The code now floors every allowed
   pair at 10⁻⁴ before PM solves (`experiments/shared/methods.pmInput`), as RQ2 always did. This changes
   PM's input wherever an allowed pair scores exactly 0, so **RQ1, RQ3(a)'s frontier and RQ3(c)** are
   rerun on every kind of data. Two fixed RQ1 tests also need one full-license run.
2. **Timing run (after the follow-ups).** The `seconds` columns of the earlier runs are only
   order-of-magnitude valid: lanes ran in parallel with unequal thread caps. This run times every method
   and FIRM, and RQ3(a)'s exact / linearization / flow solves, on representative instances, 3 repeats
   each, **alone on the machine**.

**Time:** the follow-ups are about 22 h of compute; the wall-clock depends on RAM. The timing run adds
about 2 h after them.

| RAM (Apple menu → About This Mac) | Follow-up sessions | Follow-up wall-clock | Total with timing |
|---|---|---|---|
| ≥ 30 GB | 3: F1 ‖ F2 ‖ F3 | ~8 h | ~10 h |
| 15–29 GB | 2: F1 then F3 ‖ F2 | ~15 h | ~17 h |
| < 15 GB | 1: F1, F2, F3 in order | ~22 h | ~24 h |

Estimates use the November runs' recorded times (record at the bottom). ICLR is the least certain part.

## Human steps (once, before asking the agent)

These are already done if the November reruns ran on this Mac; check them anyway.

1. **Gurobi license:** the full academic license is in `~/gurobi.lic`. `*.lic` is gitignored and must
   never be committed.
2. **Tools:** `brew install tmux uv`. The C++ builds need the Xcode command-line tools
   (`xcode-select --install`).
3. **Claude Code settings,** so long jobs are neither timed out nor reaped. In `~/.claude/settings.json`
   (merged with any `"env"` block already there; restart Claude Code after):
   ```json
   {
     "env": {
       "BASH_DEFAULT_TIMEOUT_MS": "3600000",
       "BASH_MAX_TIMEOUT_MS": "28800000",
       "CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP": "1"
     }
   }
   ```
   - The timeouts are in milliseconds: a 1 h default and an 8 h maximum per command. A command that hits
     its timeout is moved to the background, not killed.
   - `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` stops Claude Code on macOS from ending background
     shells under critical memory pressure after 30 idle minutes.
   - Docs: https://code.claude.com/docs/en/env-vars
4. **Keep the Mac plugged in, the lid open, and other heavy apps closed** (above all during the timing
   run). The runs keep it awake with `caffeinate -i`, but a closed lid on battery still sleeps.

## Agent runbook (Claude Code: follow these steps in order)

Rules for the whole run:
- Never commit `*.lic`, `gurobi.env` or `logs/`. Never force-push.
- Never edit `PM/`, `PLRA/`, `MILP/` or `RAMP/upstream/`.
- Don't change experiment code without asking the human. A failing run is reported, not patched.
- Run experiments only in detached `tmux` sessions as below, never in the foreground.
- Don't `git pull` while a session is running: a running lane script is read from disk as it goes.

1. **Update and set up** (repo root):
   ```bash
   git pull
   [ -x .venv/bin/python ] || { python3 -m venv .venv && .venv/bin/pip install -r requirements.txt; }
   .venv/bin/pip install -r requirements.txt                   # picks up any new requirement
   [ -x .venv-milp/bin/python ] || { uv venv --python 3.11 .venv-milp && \
       uv pip install --python .venv-milp/bin/python -r experiments/rq2-benchmark/requirements-milp.txt; }
   make -C RAMP/common                                         # BvN sampler
   make -C experiments/rq3a-explicit-correlates                # correlateFlow
   rm -f gurobi.env                                            # a leftover cap from November
   ```
2. **Check:**
   ```bash
   bash rerun/start.sh --dry-run
   ```
   Use it only for the machine's RAM and cores and for `MISSING` prerequisites; ignore the lane plan it
   prints (that was November's). Fix anything `MISSING`; the license and the Claude Code settings are
   the human's to fix, so ask them. Confirm `echo $BASH_MAX_TIMEOUT_MS` prints `28800000`; if it doesn't,
   ask the human to do human step 3 and restart Claude Code.
3. **Start the follow-ups,** with as many sessions as the RAM table above allows:
   ```bash
   mkdir -p logs
   S=3   # 3, 2 or 1, from the RAM table
   if [ "$S" -gt 1 ]; then echo "Threads $(( $(sysctl -n hw.ncpu) / S ))" > gurobi.env; fi
   run() { tmux new-session -d -s "$1" "caffeinate -i bash -c '$2'"; }
   case $S in
       3) for n in 1 2 3; do run followup-$n "bash rerun/followup$n.sh >> logs/followup$n.log 2>&1"; done ;;
       2) run followup-a "bash rerun/followup1.sh >> logs/followup1.log 2>&1; bash rerun/followup3.sh >> logs/followup3.log 2>&1"
          run followup-b "bash rerun/followup2.sh >> logs/followup2.log 2>&1" ;;
       1) run followup-a "for n in 1 2 3; do bash rerun/followup\$n.sh >> logs/followup\$n.log 2>&1; done" ;;
   esac
   ```
   - Lane F1 (~8 h): RQ1 empirical. Lane F2 (~8 h): RQ3(a) frontier empirical. Lane F3 (~7 h): RQ1
     adversarial and benchmark, RQ3(a) frontier adversarial and benchmark, RQ3(c), then the RQ1 tests.
   - `gurobi.env` caps each Gurobi solve's threads so parallel sessions share the cores; it is read from
     the repo root, where every step starts.
   - Tell the human the plan and the wall-clock estimate.
4. **Watch:** run `bash rerun/status.sh` about every 30–60 minutes (a sleep/until loop or a monitor, not
   a tight loop).
   - **When a step shows `DONE`:** commit and push its results folder (table below), with a message like
     `Follow-up rerun of <step> with PM's input floored`. Tick its box in the checklist; commit that too.
   - **When a step shows `FAILED`:** read the `Traceback` near it in the log, tell the human the step,
     the error and the log path, and let the other steps carry on.
   - **`rq1-tests`** must pass (`DONE`). Report its last lines either way; if it fails, show the failing
     test names.
   - **If a session dies early** (no `COMPLETE` line, no session alive): report it with the log tail, and
     restart only the unfinished steps by running their lines from `rerun/followup<N>.sh` in a new
     `tmux` session.
   - If `rq3a-frontier-empirical` is still on ICLR after 6 h, ask the human whether to wait.
5. **When every follow-up lane prints `COMPLETE`:**
   - run the "Reports and figures" block below; commit and push the reports and figures;
   - check that every `conflictMass` in the new RQ1, RQ3(a) and RQ3(c) results is ~0 (at most 10⁻³), and
     report any that isn't;
   - write the actual runtimes in the steps table (from the `START`/`DONE` lines in the logs).
6. **Timing run** (~2 h; only when no other session is running):
   ```bash
   rm -f gurobi.env                          # every solver at its default thread count
   tmux ls 2> /dev/null                      # must list no rerun/followup session
   tmux new-session -d -s timing "caffeinate -i bash -c 'bash rerun/timing.sh >> logs/timing.log 2>&1'"
   ```
   - It runs `experiments/rq2-benchmark/timing.py` (every method and FIRM on adversarial seed 0,
     benchmark text / bids / mixed seed 0, AAMAS 2015 and ICLR 2018; 3 repeats), then RQ3(a)'s
     `approximation.py` on the first seed of each synthetic setting, AAMAS 2015 and ICLR (3 repeats).
   - Ask the human to leave the Mac alone while it runs. Watch with `bash rerun/status.sh`.
   - When it prints `COMPLETE`: commit `experiments/rq2-benchmark/results/timing` and
     `experiments/rq3a-explicit-correlates/results/timing`, and show the human
     `experiments/rq2-benchmark/results/timing/report.md`.
7. **Finish:**
   - run every test suite ("Tests" below) and report the result;
   - make sure `gurobi.env` is deleted;
   - tick the checklist, commit and push;
   - tell the human what finished, what failed, and anything surprising (above all a change in a PM row
     on benchmark bids, or nonzero `conflictMass`).

### Steps, their lane, and the folder to commit

| Step (log name) | Lane | Results folder to commit | Estimate | Actual |
|---|---|---|---|---|
| `rq1-empirical` | F1 | `experiments/rq1-correlates/results/empirical` (must contain `iclr2018` rows) | ~8 h | 8 h 45 m |
| `rq3a-frontier-empirical` | F2 | `experiments/rq3a-explicit-correlates/results/frontier-empirical` | ~8 h | 8 h 47 m |
| `rq1-adversarial` | F3 | `experiments/rq1-correlates/results/adversarial` | ~40 min | 36 m |
| `rq1-benchmark` | F3 | `experiments/rq1-correlates/results/benchmark` | ~1 h 45 m | 1 h 26 m |
| `rq3a-frontier-adversarial` | F3 | `experiments/rq3a-explicit-correlates/results/frontier-adversarial` | ~40 min | 34 m |
| `rq3a-frontier-benchmark` | F3 | `experiments/rq3a-explicit-correlates/results/frontier-benchmark` | ~1 h 45 m | ~1 h 15 m (2 h 28 m wall-clock incl. a 1 h 13 m pause) |
| `rq3c` | F3 | `experiments/rq3c-random-perturbation/results/main` | ~2 h | 1 h 26 m |
| `rq1-tests` | F3 | (nothing; report the output) | ~5 min | 4 s (14 passed) |
| `timing-rq2` | T | `experiments/rq2-benchmark/results/timing` | ~1 h | 40 m (rerun; the first attempt failed when the network dropped) |
| `timing-rq3a-1` … `-3` | T | `experiments/rq3a-explicit-correlates/results/timing` | ~20 min each | 18 m each |

### Reports and figures (seconds each, after the follow-ups)

```bash
P=.venv/bin/python; E=experiments
for k in adversarial benchmark empirical; do $P $E/rq1-correlates/analyze.py $E/rq1-correlates/results/$k > /dev/null; done
$P $E/rq1-correlates/correlationFigures.py
$P $E/rq1-correlates/goodhartTable.py
for k in adversarial benchmark empirical; do $P $E/rq3a-explicit-correlates/analyzeFrontier.py $E/rq3a-explicit-correlates/results/frontier-$k > /dev/null; done
$P $E/rq3a-explicit-correlates/frontierFigure.py
$P $E/rq3c-random-perturbation/randomPerturbation.py --report $E/rq3c-random-perturbation/results/main > /dev/null
$P $E/rq3c-random-perturbation/hidingFigure.py
```

### Tests (full license)

```bash
for d in experiments/shared experiments/rq1-correlates experiments/rq2-benchmark experiments/rq3a-explicit-correlates \
         experiments/rq3c-random-perturbation experiments/rq3d-quantization experiments/rq4-candidate-graph; do
    (cd $d && ../../.venv/bin/python -m pytest -q) || echo "TESTS FAILED: $d"
done
(cd HOTCRP && ../.venv/bin/python -m pytest -q) || echo "TESTS FAILED: HOTCRP"
```

## Checklist

- [x] rq1-adversarial, rq1-benchmark, rq1-empirical committed
- [x] rq3a-frontier-adversarial, rq3a-frontier-benchmark, rq3a-frontier-empirical committed
- [x] rq3c committed
- [x] RQ1 tests pass with the full license
- [x] Reports and figures regenerated and committed; `conflictMass` ~0 everywhere
- [x] Follow-up runtimes written in the steps table
- [x] Timing run committed (`results/timing` in RQ2 and RQ3(a))
- [x] Every test suite passes; `gurobi.env` deleted; everything pushed
- [ ] Then (Aarna, with Claude Code): refresh the RQ1, RQ3(a) and RQ3(c) README numbers, remove their
      "rerun pending" caveats, and add the timing results where runtime is discussed
- [ ] Delete this file and `rerun/` once every box is checked

---

## Record: November 2026 reruns on the canonical instance suite (done)

Every experiment was rerun on `experiments/shared/instances.suite` with `rerun/start.sh` (lanes 1–3) and
`rerun/lane4.sh` (FIRM in RQ2); the READMEs were updated from the results on 2026-12-01. Recorded times:

| Step | Lane | Estimate | Actual |
|---|---|---|---|
| `rq1-empirical` | 1 | 2–3 h | 7 h 40 m (ICLR ~half) |
| `rq3a-frontier-empirical` | 1 | 3–6 h | ~3 h 50 m without ICLR + 3 h 57 m ICLR alone |
| `rq3a-approximation` | 1 | ~2 h | 37 m |
| `rq3c` | 2 | ~4 h | 1 h 55 m |
| `rq3d` | 2 | 2–5 h | ~45 m without ICLR; ICLR 1 of 13 settings in ~4.5 h (dropped) |
| `rq4` | 2 | ~1 h | 7 m |
| `rq1-adversarial` | 3 | ~30 min | 37 m |
| `rq3a-frontier-adversarial` | 3 | ~30 min | 41 m |
| `rq2` | 3 | ~1 h | 25 m |
| `rq2-intervals` | 3 | ~1 h | 1 h 24 m |
| `rq2-firm` | 4 | 2–4 h | 20 m |
| `rq1-benchmark` | 3 | 2–3 h | 1 h 43 m |
| `rq3a-frontier-benchmark` | 3 | ~2 h | 1 h 47 m |

What the code changed before those reruns:
1. **One canonical instance suite** (`experiments/shared/instances.suite`), used by every experiment:
   adversarial (seeds 0–9, 100 × 60, 5 planted collusion rings of 3), benchmark (text / bids / mixed ×
   seeds 0–2, 200 × 120) and empirical (PrefLib 1–3, AAMAS 2016, AAMAS 2015, ICLR 2018). All carry the
   same fixed-seed synthetic metadata; ICLR keeps its real conflicts as authorship.
2. **Every experiment runs on every kind of data where its measures apply** (`--data`); RQ3(d) needs
   continuous scores, so it uses adversarial, benchmark text and ICLR.
3. **One metrics module** (`shared/evaluation.py`); manipulation trials never use conflicted pairs or
   ring members.
4. **Conflicts:** zeroed for PM (any leftover reported as `conflictMass`) and forbidden in every
   optimization written for this repository.
5. **Confidence intervals:** mean ± 95% CI over instances, seeds or runs; every BvN-sampled metric also
   records its Monte Carlo standard error (`<metric>Se`).
6. **One dataset order, label and color** in every figure and report (`shared/figureStyle.DATA_ORDER`).
7. **FIRM in RQ2:** `benchmark.py --methods FIRM-PLRA FIRM-PM-Q FIRM-RAMP`; `report.py results/all7
   results/firm` merges the two runs.
