#!/bin/sh
# Every scenario, N at a time (default 2). Each scenario is a process of its own, at most about 1 GB of memory. Stop: stop_all.sh.
#   systest/batch.sh [N]        logs: systest/runs/<scenario>.log, everything about a run: systest/runs/<scenario>/
# PY=/path/to/python picks the Python (needs numpy, opencv, pyserial).
cd "$(dirname "$0")/.."
N=${1:-2}; PY=${PY:-python3}
OUT=${SYSTEST_RUNS:-systest/runs}; mkdir -p "$OUT"
"$PY" -c "import sys; sys.path.insert(0,'systest'); import harness; harness.build()" || exit 2
NAMES=$("$PY" systest/harness.py --list | cut -d' ' -f1)
rm -f "$OUT/stop" "$OUT"/pid.* "$OUT"/*.log
part() {
  k=0
  for s in $NAMES; do
    if [ $((k % N)) -eq "$1" ] && [ ! -e "$OUT/stop" ]; then
      "$PY" systest/harness.py --scenario "$s" > "$OUT/$s.log" 2>&1 &
      echo $! > "$OUT/pid.$1"; wait $!
    fi
    k=$((k+1))
  done
  rm -f "$OUT/pid.$1"
}
i=0; while [ $i -lt "$N" ]; do part $i & i=$((i+1)); sleep 5; done
wait
ALL=$(echo "$NAMES" | wc -l)
RES=$(grep -h -E "^  (PASS|FAIL) " "$OUT"/*.log | sort -k2); echo "$RES"
OK=$(echo "$RES" | grep -c PASS)
echo "$OK of $ALL passed"
[ "$OK" -eq "$ALL" ]            # exit code: 0 only when every scenario ran and passed
