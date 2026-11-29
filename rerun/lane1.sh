#!/usr/bin/env bash
# Lane 1: the ICLR-heavy runs (~9-10 h). Started by rerun/start.sh; logs to logs/lane1.log.
source "$(dirname "$0")/common.sh"
echo "LANE 1 START $(now)"
step rq1-empirical $P $E/rq1-correlates/sweep.py --data empirical
step rq3a-frontier-empirical $P $E/rq3a-explicit-correlates/frontier.py --data empirical
step rq3a-approximation $P $E/rq3a-explicit-correlates/approximation.py --seeds 2 --skip iclr2018:entropy:exact
echo "LANE 1 COMPLETE $(now)"
