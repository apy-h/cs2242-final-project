#!/usr/bin/env bash
# Timing run (~2 h): run ALONE on an idle machine, after every other lane, with no gurobi.env (every solver
# at its default thread count). RQ2's methods and FIRM (timing.py, 3 repeats), then RQ3(a)'s exact /
# linearization / flow solves on the first seed of each synthetic setting, AAMAS 2015 and ICLR 2018
# (approximation.py, 3 repeats at lambda scale 0.5). Logs to logs/timing.log.
source "$(dirname "$0")/common.sh"
echo "LANE T START $(now)"
if [ -e gurobi.env ]; then echo "FAILED timing $(now) (gurobi.env exists: delete it first)"; exit 1; fi
step timing-rq2 $P $E/rq2-benchmark/timing.py --repeats 3
for r in 1 2 3; do
    step timing-rq3a-$r $P $E/rq3a-explicit-correlates/approximation.py --seeds 1 \
        --datasets aamas2015 iclr2018 --lambda-scales 0.5 --skip iclr2018:entropy:exact \
        --out $E/rq3a-explicit-correlates/results/timing/repeat-$r
done
echo "LANE T COMPLETE $(now)"
