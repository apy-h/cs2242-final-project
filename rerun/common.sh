# Sourced by the lane scripts: run from the repo root, and mark every step in the log so progress can be
# read with grep (rerun/status.sh): "START <step> <time>", then "DONE <step> <time>" or "FAILED <step> ...".
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
export PYTHONUNBUFFERED=1   # progress lines reach the log as they are printed
P=.venv/bin/python
E=experiments

now() { date '+%Y-%m-%d %H:%M:%S'; }

step() {
    local name=$1
    shift
    echo "START $name $(now)"
    "$@"
    local status=$?   # save it first: any later command substitution resets $?
    if [ "$status" -eq 0 ]; then
        echo "DONE $name $(now)"
    else
        echo "FAILED $name $(now) (exit $status)"
    fi
}
