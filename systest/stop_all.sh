#!/bin/sh
# Stop the harness processes that batch.sh started (their process ids are in systest/runs/pids); each one stops its own
# base and dart simulators.
cd "$(dirname "$0")/.."
F=${SYSTEST_RUNS:-systest/runs}/pids
[ -f "$F" ] || { echo "nothing running (no $F)"; exit 0; }
while read -r p; do kill "$p" 2>/dev/null && echo "stopped $p"; done < "$F"
rm -f "$F"
