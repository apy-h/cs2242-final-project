#!/usr/bin/env bash
# Lane 3: mostly synthetic runs (~7-8 h). Logs to logs/lane3.log.
source "$(dirname "$0")/common.sh"
echo "LANE 3 START $(now)"
step rq1-adversarial $P $E/rq1-correlates/sweep.py --data adversarial
step rq3a-frontier-adversarial $P $E/rq3a-explicit-correlates/frontier.py --data adversarial
step rq2 $P $E/rq2-benchmark/benchmark.py
step rq2-intervals $P $E/rq2-benchmark/drawIntervalsEmpirical.py --draws 10000 --jobs 3
step rq1-benchmark $P $E/rq1-correlates/sweep.py --data benchmark
step rq3a-frontier-benchmark $P $E/rq3a-explicit-correlates/frontier.py --data benchmark
echo "LANE 3 COMPLETE $(now)"
