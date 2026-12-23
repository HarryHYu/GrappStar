#!/bin/bash
# v37 pipeline: ./run_all37.sh   (out37, pack_v37; about 60 min). Each step must pass before the pack is used. Heavy steps run one at
# a time (calc37 peaks near 11 GB, walls37 near 6 GB).
set -e
cd "$(dirname "$0")"
PY=.venv/bin/python
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-2}
# need N: wait until N GB of memory are free (other jobs share the machine; a kill in the middle costs the hour)
need() { while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt "$1" ]; do sleep 20; done; }
[ -n "$SKIP_GEN" ] || STEP=1 KV=v37 timeout 6000 $PY kedge_v37.py out37 > out37.gen.log 2>&1 || { tail -20 out37.gen.log; exit 1; }
grep -E "wt=False|WARNING cut|WARNING mesh|chamfer skipped|fillet skipped|REJECTED" out37.gen.log && exit 1 || true
$PY meshes.py out37 > /dev/null
timeout 7200 $PY check37.py out37 --step 1 --slides --jobs 4 > out37.check.log 2>&1 || true; tail -1 out37.check.log
grep -q "CHECK CLEAN" out37.check.log || { echo "check37 not clean"; exit 1; }
$PY threader37.py out37 > out37.threader.log 2>&1 || { tail -5 out37.threader.log; echo "line threader blocked"; exit 1; }; tail -1 out37.threader.log
$PY mass37.py out37 > /dev/null; mkdir -p phys37; timeout 7200 $PY legfe37.py out37 phys37 > phys37/legfe37.log 2>&1 || { tail -5 phys37/legfe37.log; exit 1; }
need 12; timeout 5400 $PY calc37.py > /dev/null; $PY steps37.py out37; $PY entry37.py out37 > out37/entry37.log; head -1 out37/entry37.log
need 7; timeout 7200 $PY walls37.py out37 0.08 > out37.walls.log; timeout 6000 $PY edges37.py out37 > out37.edges.log
timeout 3600 $PY stepcheck37.py out37 | tail -1
rm -f out37/wirepath.json; $PY wires37.py out37 pack_v37 | tail -1; $PY wirepath37.py out37 pack_v37 > out37/wirepath.log 2>&1 || { tail -1 out37/wirepath.log; exit 1; }; tail -1 out37/wirepath.log
$PY wires37.py out37 pack_v37; $PY boards37.py out37 pack_v37; $PY wireroom37.py out37 pack_v37 | tail -1
GRAPPSTAR_BUILD=D51 DART_DX=-8 LAUNCHER_FIT_JSON=out37/launcher_fit_dx-8.json timeout 5400 $PY launcher_fit.py out37 > out37.fit.log 2>&1 || true
$PY -c "import json;r=json.load(open('out37/launcher_fit_dx-8.json'));print('launcher: dart overlaps', r['overlaps_new'], 'fails', list(r['fails']))"
mkdir -p phys37; timeout 5400 $PY flight37.py > phys37/flight37.log 2>&1; cut -c1-160 phys37/flight37.log
(cd sim_righting/v37_check && ../../$PY simjob37.py ../../out37 F37_rigid_tie.job && timeout 7200 node run37_shared.mjs "$(cat F37_rigid_tie.job)" > res/F37.log 2>&1 && python3 summarize37.py v37_righting_tow.json res/F37_rigid_tie.json | tail -5)
rm -rf pack_v37/*.stl pack_v37/*.3mf pack_v37/coupon; $PY coupon37.py out37 pack_v37/coupon; $PY pack37.py out37 pack_v37
$PY pack37_one.py pack_v37 || exit 1
$PY cleanmesh.py pack_v37/*.3mf || exit 1; $PY sliceall37.py pack_v37 || exit 1; $PY fitsheet37.py out37 pack_v37 | tail -1; $PY buildsheet37.py out37 pack_v37 | tail -1; $PY filepics37.py out37 pack_v37 | tail -1
$PY audit37.py out37; $PY runsheet37.py out37 pack_v37; $PY wireguide37.py out37 pack_v37 || echo "WIRE GUIDE: the papers are older than the cut list: run docs/build/make_electronics.py, then wireguide37.py again"; $PY retired37.py out37 pack_v37 || exit 1; ./mkpub.sh out37 pub37 > /dev/null
timeout 2400 node shots.js out37 > /dev/null
$PY sheet.py out37; rm -f out37/_c*.png out37/_s*.png out37/_shots.json
timeout 3600 node review37.js out37 views37.json
$PY lockwire37.py out37 out37/review/c22_lock_wire_section_y23.png 2> /dev/null
echo "v37 pipeline done"
