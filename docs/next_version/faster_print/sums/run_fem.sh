#!/bin/bash
# all cases, four at a time, one core each (about 10 minutes). PY=python with numpy scipy trimesh shapely pypardiso
cd "$(dirname "$0")"; export MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
{ for c in 0 1 2; do for w in light solid plain; do echo 1 $w 4 $c; done; done; for c in 0 1; do for w in light solid; do echo 2 $w 3 $c; done; done; } | xargs -P4 -L1 ${PY:-python3} deck_fem.py
