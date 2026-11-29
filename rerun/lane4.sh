#!/usr/bin/env bash
# Lane 4: FIRM in the RQ2 benchmark (~2-4 h), added after the other lanes were planned. Not started by
# rerun/start.sh: start it by hand once a lane is complete (TODO.md, step 5). Logs to logs/lane4.log.
source "$(dirname "$0")/common.sh"
echo "LANE 4 START $(now)"
step rq2-firm $P $E/rq2-benchmark/benchmark.py --methods FIRM-PLRA FIRM-PM-Q FIRM-RAMP \
    --out $E/rq2-benchmark/results/firm
echo "LANE 4 COMPLETE $(now)"
