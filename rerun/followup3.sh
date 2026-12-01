#!/usr/bin/env bash
# Follow-up lane 3 (~7 h): the other affected runs, with PM's input floored, then the RQ1 tests.
# Logs to logs/followup3.log.
source "$(dirname "$0")/common.sh"
echo "LANE F3 START $(now)"
step rq1-adversarial $P $E/rq1-correlates/sweep.py --data adversarial
step rq1-benchmark $P $E/rq1-correlates/sweep.py --data benchmark
step rq3a-frontier-adversarial $P $E/rq3a-explicit-correlates/frontier.py --data adversarial
step rq3a-frontier-benchmark $P $E/rq3a-explicit-correlates/frontier.py --data benchmark
step rq3c $P $E/rq3c-random-perturbation/randomPerturbation.py
step rq1-tests bash -c "cd $E/rq1-correlates && ../../.venv/bin/python -m pytest -q"
echo "LANE F3 COMPLETE $(now)"
