#!/usr/bin/env bash
# Start the reruns (TODO.md) in detached sessions, as many in parallel as this machine's memory allows:
#   >= 30 GB RAM: 3 sessions (lane 1 | lane 2 | lane 3)              ~10 h
#   >= 15 GB RAM: 2 sessions (lane 1 | lane 2 then lane 3)           ~15 h
#    < 15 GB RAM: 1 session  (lane 1, lane 2, lane 3 in order)       ~24 h
# Each session runs under caffeinate (macOS: no idle sleep) in tmux, or under nohup when tmux is missing,
# so the runs outlive the terminal and Claude Code. Logs: logs/lane<N>.log. Progress: bash rerun/status.sh.
#
# Usage (repo root): bash rerun/start.sh [--sessions 1|2|3] [--dry-run]
# Works with macOS's bash 3.2.
set -u
cd "$(dirname "$0")/.." || exit 1

sessions=""
dryRun=0
while [ $# -gt 0 ]; do
    case "$1" in
        --sessions) sessions="${2:-}"; shift 2 ;;
        --dry-run) dryRun=1; shift ;;
        *) echo "unknown argument: $1 (usage: bash rerun/start.sh [--sessions 1|2|3] [--dry-run])" >&2; exit 2 ;;
    esac
done

# --- this machine ---------------------------------------------------------------------------------------
if [ "$(uname)" = Darwin ]; then
    memGb=$(( $(sysctl -n hw.memsize) / 1073741824 ))
    cores=$(sysctl -n hw.ncpu)
else
    memGb=$(( $(awk '/MemTotal/ {print $2}' /proc/meminfo) / 1048576 ))
    cores=$(nproc)
fi
if [ -z "$sessions" ]; then
    if [ "$memGb" -ge 30 ]; then sessions=3; elif [ "$memGb" -ge 15 ]; then sessions=2; else sessions=1; fi
fi
case "$sessions" in
    3) plans=("1" "2" "3") ;;
    2) plans=("1" "2 3") ;;
    1) plans=("1 2 3") ;;
    *) echo "--sessions must be 1, 2 or 3" >&2; exit 2 ;;
esac
echo "Machine: ${memGb} GB RAM, ${cores} cores -> ${sessions} session(s)"

# --- prerequisites ----------------------------------------------------------------------------------------
problems=0
check() { if ! eval "$2" > /dev/null 2>&1; then echo "MISSING: $1"; problems=1; fi; }
check ".venv (python -m venv .venv && .venv/bin/pip install -r RAMP/requirements.txt)" "[ -x .venv/bin/python ]"
check "BvN sampler (make -C RAMP/common)" "[ -x RAMP/common/build/bin/bvn ]"
check "correlateFlow (make -C experiments/rq3a-explicit-correlates)" \
      "[ -x experiments/rq3a-explicit-correlates/build/correlateFlow ]"
check "RQ2's MILP environment .venv-milp (experiments/rq2-benchmark/README.md, Running)" "[ -x .venv-milp/bin/python ]"
if [ -x .venv/bin/python ]; then
    license=$(.venv/bin/python -c "import gurobipy as gp; gp.Model()" 2>&1)
    case "$license" in
        *Restricted*|*rror*) echo "MISSING: full Gurobi license in ~/gurobi.lic (got: $license)"; problems=1 ;;
    esac
fi
running=$(tmux ls 2>/dev/null | grep -c '^rerun-')
for pidFile in logs/rerun-*.pid; do
    [ -e "$pidFile" ] && kill -0 "$(cat "$pidFile")" 2>/dev/null && running=$((running + 1))
done
if [ "$running" -gt 0 ]; then
    echo "ALREADY RUNNING: $running rerun session(s); see bash rerun/status.sh"
    problems=1
fi
if [ "$problems" -ne 0 ] && [ "$dryRun" -eq 0 ]; then
    echo "Not started: fix the items above first." >&2
    exit 1
fi

# --- Gurobi threads: share the cores between parallel sessions (gurobi.env is read from the start dir) ---
if [ "$sessions" -gt 1 ] && [ ! -e gurobi.env ]; then
    threads=$(( cores / sessions ))
    [ "$threads" -lt 1 ] && threads=1
    if [ "$dryRun" -eq 1 ]; then echo "would write gurobi.env: Threads $threads"
    else echo "Threads $threads" > gurobi.env; echo "wrote gurobi.env: Threads $threads (delete it after the reruns)"; fi
fi

# --- start ------------------------------------------------------------------------------------------------
keepAwake=""
command -v caffeinate > /dev/null 2>&1 && keepAwake="caffeinate -i"
useTmux=0
command -v tmux > /dev/null 2>&1 && useTmux=1
[ "$dryRun" -eq 0 ] && mkdir -p logs

i=0
for plan in "${plans[@]}"; do
    i=$((i + 1))
    chain=""
    for lane in $plan; do
        chain="${chain}bash rerun/lane${lane}.sh >> logs/lane${lane}.log 2>&1; "
    done
    if [ "$useTmux" -eq 1 ]; then
        command="tmux new-session -d -s rerun-$i \"$keepAwake bash -c '$chain'\""
    else
        command="nohup $keepAwake bash -c '$chain' > /dev/null 2>&1 & echo \$! > logs/rerun-$i.pid"
    fi
    if [ "$dryRun" -eq 1 ]; then
        echo "would run: $command"
    else
        eval "$command"
        echo "started session rerun-$i: lane(s) $plan"
    fi
done
[ "$dryRun" -eq 0 ] && echo "Check progress with: bash rerun/status.sh"
exit 0
