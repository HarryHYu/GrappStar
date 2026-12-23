#!/bin/bash
# bash docs/review/firmware_base_tests/run.sh [folder with base_logic.h]: builds every test in a temporary folder, runs them side by side
cd "$(dirname "$0")"; L=${1:-../../../firmware/base/grappstar_base}; O=$(mktemp -d); trap 'rm -rf "$O"' EXIT
one() { g++ -std=c++17 -O2 -Wall -Wno-misleading-indentation -Wno-unused-function -I"$2" -o "$1/$3.x" "$3" && "$1/$3.x" > "$1/$3.txt" 2>&1; echo "exit $?" >> "$1/$3.txt"; }
export -f one; ls ${T:-t*.cpp} | xargs -P "$(nproc)" -I{} bash -c 'one "$0" "$1" "$2"' "$O" "$L" {}
for f in ${T:-t*.cpp}; do echo "=== $f"; cat "$O/$f.txt"; done
