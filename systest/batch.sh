#!/bin/sh
# Every scenario in N parallel parts (default 2; each needs about 0.5 GB of memory). Stop them with stop_all.sh.
#   systest/batch.sh [N]        logs: systest/runs/shard<i>.log, results: systest/runs/results_shard<i>.json
# PY=/path/to/python picks the Python (needs numpy, opencv, pyserial).
cd "$(dirname "$0")/.."
N=${1:-2}; PY=${PY:-python3}
OUT=${SYSTEST_RUNS:-systest/runs}; mkdir -p "$OUT"
"$PY" -c "import sys; sys.path.insert(0,'systest'); import harness; harness.build()" || exit 2
: > "$OUT/pids"
i=0; while [ $i -lt $N ]; do
  "$PY" systest/harness.py --scenario all --shard $i/$N > "$OUT/shard$i.log" 2>&1 &
  echo $! >> "$OUT/pids"
  i=$((i+1)); sleep 5
done
wait
rm -f "$OUT/pids"
RES=$(grep -h -E "^  (PASS|FAIL) " "$OUT"/shard*.log | sort -k2); echo "$RES"
echo "$(echo "$RES" | grep -c PASS) passed, $(echo "$RES" | grep -c FAIL) failed"
! echo "$RES" | grep -q FAIL && echo "$RES" | grep -q PASS      # exit code: 0 only when all passed
