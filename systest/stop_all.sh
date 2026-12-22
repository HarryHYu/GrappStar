#!/bin/sh
# Stop a running batch.sh: no new scenario starts, and the running ones end (their process ids are in systest/runs/pid.*); each
# one stops its own base and dart simulators.
cd "$(dirname "$0")/.."
OUT=${SYSTEST_RUNS:-systest/runs}
ls "$OUT"/pid.* >/dev/null 2>&1 || { echo "nothing running"; exit 0; }
touch "$OUT/stop"
for f in "$OUT"/pid.*; do p=$(cat "$f"); kill "$p" 2>/dev/null && echo "stopped $p"; done
