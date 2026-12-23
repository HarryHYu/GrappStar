#!/bin/bash
# All data of the film scene again. Usage: make.sh WORK PYTHON MISSION.json ITEMS.json
# WORK: a scratch folder. PYTHON: one with numpy, scipy, manifold3d, embreex, meshoptimizer. MISSION: tools/mission.py. ITEMS: tools/launcher_items.py.
set -e
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
$2 export.py --data "$3" --items "$4" --work "$1"
$2 ao.py --work "$1"
$2 lod.py --work "$1"
$2 pack.py --work "$1" --data "$3"
