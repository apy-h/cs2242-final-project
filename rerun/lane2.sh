#!/usr/bin/env bash
# Lane 2: one-run-over-every-kind experiments, each touching ICLR briefly (~7 h). Logs to logs/lane2.log.
source "$(dirname "$0")/common.sh"
echo "LANE 2 START $(now)"
step rq3c $P $E/rq3c-random-perturbation/randomPerturbation.py
step rq3d $P $E/rq3d-quantization/quantization.py
step rq4 $P $E/rq4-candidate-graph/run.py
echo "LANE 2 COMPLETE $(now)"
