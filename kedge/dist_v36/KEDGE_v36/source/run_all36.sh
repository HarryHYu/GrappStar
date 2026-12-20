#!/bin/bash
# v36 pipeline: ./run_all36.sh   (out36, pack_v36; about 25 min). Each step must pass before the pack is used.
set -e
cd "$(dirname "$0")"
PY=.venv/bin/python
STEP=1 KV=v36 timeout 1800 $PY kedge_v36.py out36 > out36.gen.log 2>&1 || { tail -20 out36.gen.log; exit 1; }
grep -E "wt=False|WARNING cut" out36.gen.log && exit 1 || true
$PY meshes.py out36 > /dev/null
timeout 3000 $PY check36.py out36 --step 1 --slides > out36.check.log 2>&1 || true; tail -1 out36.check.log
grep -q "CHECK CLEAN" out36.check.log || { echo "check36 not clean"; exit 1; }
$PY mass36.py out36 > /dev/null; $PY calc36.py > /dev/null; $PY steps36.py out36; $PY walls36.py out36 6000 > /dev/null
timeout 1800 $PY stepcheck36.py out36 | tail -1
$PY wires36.py out36 pack_v36; $PY wireroom36.py out36 pack_v36 | tail -1
GRAPPSTAR_BUILD=D51 DART_DX=-8 LAUNCHER_FIT_JSON=out36/launcher_fit_dx-8.json timeout 2400 $PY launcher_fit.py out36 > out36.fit.log 2>&1 || true
$PY -c "import json;r=json.load(open('out36/launcher_fit_dx-8.json'));print('launcher: dart overlaps', r['overlaps_new'], 'fails', list(r['fails']))"
timeout 3600 $PY flight36.py > phys36/flight36.log 2>&1; cut -c1-160 phys36/flight36.log
(cd sim_righting/v36_check && timeout 3600 node run36_shared.mjs "$(cat F36_rigid_tie.job)" > res/F36.log 2>&1 && python3 summarize36.py v36_righting_tow.json res/F36_rigid_tie.json | tail -5)
rm -f pack_v36/*.stl pack_v36/*.3mf; $PY pack36.py out36 pack_v36
$PY audit36.py out36; $PY runsheet36.py out36 pack_v36; ./mkpub.sh out36 pub36 > /dev/null
timeout 900 node shots.js out36 > /dev/null && $PY sheet.py out36 && rm -f out36/_c*.png out36/_s*.png out36/_shots.json
timeout 1200 node review36.js out36 views36_final.json && $PY fig36.py
echo "v36 pipeline done"
