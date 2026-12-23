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
./test_base
echo "== the same with a lighter and a heavier motor shaft in the plant (20 and 50 ms instead of 30)"
LOG=$(mktemp); trap 'rm -f "$LOG"' EXIT
for I in 20 50; do SIM_INERTIA=$I ./test_base > "$LOG" || { grep FAIL "$LOG"; exit 1; }; tail -1 "$LOG"; done
echo "== fuzz: random commands, faults, power cuts"
$CXX -I. -o test_fuzz test_fuzz.cpp
./test_fuzz 150 > "$LOG" || { cat "$LOG"; exit 1; }; tail -6 "$LOG"
for N in 1 2; do echo "== fuzz with $N of the 3 springs"; SPRINGS=$N ./test_fuzz 100 9001 > "$LOG" || { cat "$LOG"; exit 1; }; tail -3 "$LOG"; done
echo "== fuzz with faults during motion, held jogs and the pull limit check"
TOWCHK=1 MID=0.0005 JOG=0.03 FUZZ_STEPS=400 ./test_fuzz 100 5001 > "$LOG" || { cat "$LOG"; exit 1; }; tail -6 "$LOG"
