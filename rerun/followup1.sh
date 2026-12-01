#!/usr/bin/env bash
# Follow-up lane 1 (~8 h): RQ1 on empirical data, with PM's input floored (methods.pmInput). Logs to logs/followup1.log.
source "$(dirname "$0")/common.sh"
echo "LANE F1 START $(now)"
step rq1-empirical $P $E/rq1-correlates/sweep.py --data empirical
echo "LANE F1 COMPLETE $(now)"
