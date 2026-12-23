#!/bin/bash
# Round 10 of the dart: the chain of run_all37.sh with its own folders (out38, pack_v38, phys38, pub38, out38.*.log), so nothing of round 9 is written.
#   kedge/round10/run_all38.sh            about 60 to 90 min on 4 cores, 15 GB, nothing else running. Stops at the first step that is not clean.
#   SKIP_GEN=1 ...                        out38 is already there
#   LIGHT=1 ...                           leaves out the long and the big steps (only for a trial of this script)
# Needs CANDIDATE.patch and CHAIN.patch applied (APPLY.md). Same steps, same order and same limits as run_all37.sh, plus drillturn37.py, which must be clean.
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python; O=out38; K=pack_v38; H=phys38; U=pub38
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-2}
need() { while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt "$1" ]; do sleep 20; done; }
say() { echo "[$(date +%H:%M)] $*"; }
grep -q "D_LONGER=4.0" kedge_v37.py || { echo "CANDIDATE.patch is not applied"; exit 1; }
grep -q FLIGHT_OUT flight37.py && grep -q LHX legfe37.py || { echo "CHAIN.patch is not applied"; exit 1; }
mkdir -p $O $K $H
say "1 CAD"
[ -n "$SKIP_GEN" ] || STEP=1 KV=v38 timeout 6000 $PY kedge_v37.py $O > $O.gen.log 2>&1 || { tail -20 $O.gen.log; exit 1; }
grep -E "wt=False|WARNING cut|WARNING mesh|chamfer skipped|fillet skipped|REJECTED" $O.gen.log && exit 1 || true
$PY meshes.py $O > /dev/null
say "2 drill turned by hand while the arm swings out"
$PY drillturn37.py $O > $O.drillturn.log 2>&1 || { cat $O.drillturn.log; echo "DRILL TOUCHES THE BODY"; exit 1; }; cat $O.drillturn.log
say "3 parts against each other"
if [ -z "$LIGHT" ]; then timeout 7200 $PY check37.py $O --step 1 --slides --jobs 4 > $O.check.log 2>&1 || true; tail -1 $O.check.log
  grep -q "CHECK CLEAN" $O.check.log || { echo "check37 not clean"; exit 1; }; fi
$PY threader37.py $O > $O.threader.log 2>&1 || { tail -5 $O.threader.log; echo "line threader blocked"; exit 1; }; tail -1 $O.threader.log
say "4 mass, strength"
$PY mass37.py $O > /dev/null
if [ -z "$LIGHT" ]; then timeout 7200 $PY legfe37.py $O $H > $H/legfe37.log 2>&1 || { tail -5 $H/legfe37.log; exit 1; }
  need 12; CALC_OUT=$O timeout 5400 $PY calc37.py "$PWD/$H" > /dev/null; fi
$PY steps37.py $O; $PY entry37.py $O $H > $O/entry37.log; head -1 $O/entry37.log
if [ -z "$LIGHT" ]; then need 7; timeout 7200 $PY walls37.py $O 0.08 > $O.walls.log; timeout 6000 $PY edges37.py $O > $O.edges.log
  timeout 3600 $PY stepcheck37.py $O | tail -1; fi
say "5 wires"
rm -f $O/wirepath.json; $PY wires37.py $O $K | tail -1; $PY wirepath37.py $O $K > $O/wirepath.log 2>&1 || { tail -1 $O/wirepath.log; exit 1; }; tail -1 $O/wirepath.log
$PY wires37.py $O $K > /dev/null; $PY boards37.py $O $K; $PY wireroom37.py $O $K | tail -1
if [ -z "$LIGHT" ]; then say "6 launcher"
  GRAPPSTAR_BUILD=D51 DART_DX=-8 LAUNCHER_FIT_JSON=$O/launcher_fit_dx-8.json timeout 5400 $PY launcher_fit.py $O > $O.fit.log 2>&1 || true
  $PY - <<P || exit 1
import json, sys
a, b = (json.load(open(f"{o}/launcher_fit_dx-8.json")) for o in ("out37", "$O"))
print("launcher: dart overlaps", b["overlaps_new"], "fails", list(b["fails"]), "| round 9:", a["overlaps_new"], list(a["fails"]))
new = [k for k in b["fails"] if k not in a["fails"]]
print("NEW FAILS AGAINST THE LAUNCHER:" if new else "launcher: no new fail", new or ""); sys.exit(1 if new else 0)
P
fi
say "7 flight, righting"
if [ -z "$LIGHT" ]; then FLIGHT_OUT=$O timeout 5400 $PY flight37.py "$PWD/$H" > $H/flight37.log 2>&1; cut -c1-160 $H/flight37.log; fi
S=sim_righting/v37_check                                                       # the job is a copy with its own name, result file and summary: F37 stays
$PY - <<P
import json
j = json.load(open("$S/F37_rigid_tie.job")); j["tag"] = "F38_rigid_tie"; j["out"] = "res/F38_rigid_tie.json"; json.dump(j, open("$S/F38_rigid_tie.job", "w"))
P
(cd $S && ../../$PY simjob37.py ../../$O F38_rigid_tie.job)
[ -n "$LIGHT" ] || (cd $S && timeout 7200 node run37_shared.mjs "$(cat F38_rigid_tie.job)" > res/F38.log 2>&1 && python3 summarize37.py v38_righting_tow.json res/F38_rigid_tie.json | tail -5)
say "8 print files and sheets"
rm -rf $K/*.stl $K/*.3mf $K/coupon $K/WAIT_for_the_five_sizes; $PY coupon37.py $O $K/coupon; $PY pack37.py $O $K
$PY pack37_one.py $K || exit 1
$PY cleanmesh.py $K/*.3mf || exit 1; [ -n "$LIGHT" ] || $PY sliceall37.py $K || exit 1
$PY fitsheet37.py $O $K | tail -1; $PY buildsheet37.py $O $K | tail -1; $PY filepics37.py $O $K | tail -1
if [ -z "$LIGHT" ]; then $PY audit37.py $O; $PY runsheet37.py $O $K; $PY wireguide37.py $O $K || echo "WIRE GUIDE: the papers are older than the cut list: run docs/build/make_electronics.py, then wireguide37.py again"; $PY retired37.py $O $K || exit 1; ./mkpub.sh $O $U > /dev/null
  say "9 pictures"
  timeout 2400 node shots.js $O > /dev/null; $PY sheet.py $O; rm -f $O/_c*.png $O/_s*.png $O/_shots.json
  timeout 3600 node review37.js $O views37.json; $PY lockwire37.py $O $O/review/c22_lock_wire_section_y23.png 2> /dev/null; fi
# the three files of this round under names that cannot be mixed up with round 9
mkdir -p $K/WAIT_for_the_five_sizes
cp $K/4_dart_real_black_parts_PPA-CF.3mf $K/WAIT_for_the_five_sizes/round10_strong_black_parts_PPA-CF.3mf
cp $K/5_dart_real_covers_PETG.3mf $K/WAIT_for_the_five_sizes/round10_covers_PETG.3mf
cp $K/2_dart_drills_PLA.3mf $K/WAIT_for_the_five_sizes/round10_drills_PLA.3mf
for f in $K/KEDGE_v37_*.pdf; do [ -e "$f" ] && mv "$f" "${f/KEDGE_v37_/KEDGE_round10_}"; done
git diff --quiet HEAD -- out37 pack_v37 phys37 pub37 edges_fix37.json one_plate37.json sim_righting/v37_check || { echo "A FILE OF ROUND 9 WAS CHANGED:"; git diff --stat HEAD -- out37 pack_v37 phys37 pub37 edges_fix37.json one_plate37.json sim_righting/v37_check; exit 1; }
say "round 10 done, round 9 untouched"
