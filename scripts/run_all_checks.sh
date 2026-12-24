#!/bin/sh
# Runs every calculation behind the reports and every test, and says what came out the same. See REPRODUCE.md.
#   sh scripts/run_all_checks.sh              every calculation behind a number of the reports and every test, under half an hour on 4 cores
#   sh scripts/run_all_checks.sh all          the other calculations of the project and the tests of the pages in a browser too
#   sh scripts/run_all_checks.sh sums         only the calculations and the numbers of the reports
#   sh scripts/run_all_checks.sh tests        only the tests
#   sh scripts/run_all_checks.sh WORD         only lines of scripts/reproduce/jobs.txt that contain WORD
# It installs its Python packages into .reproduce/ in this folder and works there on copies. Delete .reproduce/ and nothing is left.
# It loads packages from pypi.org and npmjs.org the first time. It sends nothing. JOBS=2 uses 2 cores, PYTHON=/path/to/python3.13 picks a Python.
set -e
cd "$(dirname "$0")/.."
OUT=.reproduce
PY=${PYTHON:-}
if [ -z "$PY" ]; then
  for p in python3.13 python3.12 python3.11 python3; do
    if command -v $p >/dev/null 2>&1 && $p -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] <= (3, 13))' 2>/dev/null; then PY=$p; break; fi
  done
fi
if [ -z "$PY" ]; then echo "STOP: I need Python 3.11, 3.12 or 3.13. See REPRODUCE.md."; exit 2; fi
mkdir -p $OUT
env_for() {     # env_for NAME: an environment of its own, made once, made again when the list of packages changes
  list=scripts/reproduce/packages_$1.txt; dir=$OUT/env_$1
  if ! cmp -s "$list" "$dir/installed.txt"; then
    echo "Installing the packages of $list (once, some minutes)"
    rm -rf "$dir"; "$PY" -m venv "$dir"
    if "$dir/bin/python" -m pip install -q --disable-pip-version-check -r "$list" > "$OUT/install_$1.log" 2>&1; then cp "$list" "$dir/installed.txt"
    else echo "Could not install $list. The end of $OUT/install_$1.log:"; tail -5 "$OUT/install_$1.log"; fi
  fi
}
env_for sums & env_for rover & env_for cad & wait
if command -v npm >/dev/null 2>&1 && [ ! -d $OUT/node/node_modules/@dimforge ]; then       # the physics engine of the landing simulation
  mkdir -p $OUT/node; (cd $OUT/node && npm install --no-save --no-audit --no-fund @dimforge/rapier3d-compat@0.14.0) > $OUT/install_node.log 2>&1 || echo "Could not fetch @dimforge/rapier3d-compat, the landings will be left out"
fi
exec "$OUT/env_sums/bin/python" scripts/reproduce/run.py "$@"
