#!/bin/bash
# All data of the film scene again, about 3 minutes: make.sh [WORK]
# WORK: an empty scratch folder (left out: a new one, deleted at the end). The course of the mission and the list of screws lie
# in tools/data. After a change of the launcher's screws or of the mission make them again first, with tools/launcher_items.py
# and with tools/mission.py (MISSION=... and ITEMS=... take other files).
# PYTHON: one with numpy, scipy, manifold3d, embreex and meshoptimizer (pip install those five). Left out: python3, and what is
# missing there goes into a venv in WORK.
set -e
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
W=${1:-$(mktemp -d)}; [ -n "$1" ] || trap 'rm -rf "$W"' EXIT; mkdir -p "$W"
D=${MISSION:-data/mission.json.gz}; I=${ITEMS:-data/items.json}; P=${PYTHON:-python3}
if ! "$P" -c "import numpy, scipy, manifold3d, embreex, meshoptimizer" 2>/dev/null; then
  [ -x "$W/venv/bin/python" ] || "$P" -m venv "$W/venv"; P="$W/venv/bin/python"
  "$P" -c "import numpy, scipy, manifold3d, embreex, meshoptimizer" 2>/dev/null || "$P" -m pip install -q numpy scipy manifold3d embreex meshoptimizer trimesh pillow
fi
"$P" export.py --data "$D" --items "$I" --work "$W"
"$P" ao.py --work "$W"
"$P" lod.py --work "$W"
"$P" pack.py --work "$W" --data "$D"
