#!/usr/bin/env bash
# Follow-up lane 2 (~8 h): RQ3(a)'s frontier on empirical data, with PM's input floored. Logs to logs/followup2.log.
source "$(dirname "$0")/common.sh"
echo "LANE F2 START $(now)"
step rq3a-frontier-empirical $P $E/rq3a-explicit-correlates/frontier.py --data empirical
echo "LANE F2 COMPLETE $(now)"
