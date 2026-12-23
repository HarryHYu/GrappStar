#!/bin/sh
# Build and run the PC tests of the base firmware (g++ 9 or newer, python 3). About 3 minutes.
# One group with the event log: SIMLOG=1 ./test_base cock    (the names are in main() of test_base.cpp)
set -e
cd "$(dirname "$0")"
echo "== params generator"
python3 test_gen_params.py
echo "== firmware logic (simulation)"
CXX="g++ -std=c++17 -O2 -g -Wall -Wextra -Wno-unused-parameter -Wno-misleading-indentation -fsanitize=address,undefined"
$CXX -o test_base test_base.cpp
LOG=$(mktemp -d); trap 'rm -rf "$LOG"' EXIT
# also with a lighter and a heavier motor shaft in the plant (20 and 50 ms instead of 30); all three at the same time
SIM_INERTIA=20 ./test_base > "$LOG/20" & P1=$!; SIM_INERTIA=50 ./test_base > "$LOG/50" & P2=$!
./test_base || { kill $P1 $P2; exit 1; }
echo "== the same with a lighter and a heavier motor shaft in the plant"
wait $P1 || { grep FAIL "$LOG/20"; kill $P2; exit 1; }; tail -1 "$LOG/20"
wait $P2 || { grep FAIL "$LOG/50"; exit 1; }; tail -1 "$LOG/50"
echo "== fuzz: random commands, faults, power cuts"
$CXX -I. -o test_fuzz test_fuzz.cpp
./test_fuzz 150 > "$LOG/a" & P0=$!
for N in 1 2; do SPRINGS=$N ./test_fuzz 100 9001 > "$LOG/s$N" & eval P$N=$!; done
TOWCHK=1 MID=0.0005 JOG=0.03 FUZZ_STEPS=400 ./test_fuzz 100 5001 > "$LOG/m" & P3=$!
BAD=0; wait $P0 || { cat "$LOG/a"; BAD=1; }; tail -6 "$LOG/a"
echo "== fuzz with 1 of the 3 springs"; wait $P1 || { cat "$LOG/s1"; BAD=1; }; tail -3 "$LOG/s1"
echo "== fuzz with 2 of the 3 springs"; wait $P2 || { cat "$LOG/s2"; BAD=1; }; tail -3 "$LOG/s2"
echo "== fuzz with faults during motion, held jogs and the pull limit check"; wait $P3 || { cat "$LOG/m"; BAD=1; }; tail -6 "$LOG/m"
exit $BAD
