#!/usr/bin/env bash
# Progress of the reruns (rerun/start.sh, followup*.sh, timing.sh): which sessions are alive and, per lane, its latest
# steps (START / DONE / FAILED) and whether it is complete. Usage (repo root): bash rerun/status.sh
cd "$(dirname "$0")/.." || exit 1

echo "Sessions:"
alive=0
tmuxSessions=$(tmux ls 2> /dev/null | grep -E '^(rerun|followup|timing)-')
if [ -n "$tmuxSessions" ]; then echo "$tmuxSessions" | sed 's/^/  /'; alive=1; fi
for pidFile in logs/rerun-*.pid; do
    [ -e "$pidFile" ] || continue
    if kill -0 "$(cat "$pidFile")" 2> /dev/null; then echo "  $pidFile: running"; alive=1
    else echo "  $pidFile: finished"; fi
done
[ "$alive" -eq 0 ] && echo "  none running"

for log in logs/lane1.log logs/lane2.log logs/lane3.log logs/lane4.log logs/followup*.log logs/timing.log; do
    [ -e "$log" ] || { case "$log" in *followup*|*timing*) continue ;; esac; }
    echo "$(basename "$log" .log):"
    if [ ! -e "$log" ]; then echo "  not started"; continue; fi
    grep -E '^(START|DONE|FAILED) ' "$log" | tail -n 3 | sed 's/^/  /'
    failed=$(grep -c '^FAILED ' "$log")
    [ "$failed" -gt 0 ] && echo "  $failed step(s) FAILED: read the Traceback in $log"
    grep -q '^LANE .* COMPLETE' "$log" && echo "  lane complete"
done
exit 0
