#!/bin/bash
# Round 11 of the dart: the whole chain of round 10 with its own folders (out39, pack_v39, phys39, pub39). Same checks and the same limits; steps that do not
# need each other run side by side. Differences: the launcher check at the dart's TRUE place (DART_DX=0, round 10 had 8 mm of air at the pusher), the new
# parts in check37, the key against the launcher and in the wrong socket (small_plate.py), the drills sliced in both plastics.
#   kedge/round11/run_all39.sh [first step]     steps: 1 CAD  2 quick checks  3 long checks  4 strength, walls  5 wires  6 files and sheets  7 pictures  8 the last word (does it really go in, how strong is it)
#   (first step, last step. Step 6 needs the results of step 3; 5 may run beside 3; nothing big beside 4: it needs up to 12 GB)
cd "$(dirname "$0")/.."; PY=.venv/bin/python; O=out39; K=pack_v39; H=phys39; U=pub39; FROM=${1:-1}; TO=${2:-8}
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; mkdir -p $O $K $H; say() { echo "[$(date +%H:%M)] $*"; }; on() { [ "$FROM" -le "$1" ] && [ "$TO" -ge "$1" ]; }; die() { say "STOPPED: $*"; exit 1; }
if on 1; then say "1 CAD"; STEP=${STEP:-1} KV=v39 timeout 6000 $PY kedge_v37.py $O > $O.gen.log 2>&1 || { tail -20 $O.gen.log; die CAD; }
  grep -E "wt=False|WARNING cut|WARNING mesh|chamfer skipped|fillet skipped|REJECTED|round 11: (chamfer|round) left" $O.gen.log && die "the CAD log has a warning"; $PY meshes.py $O > /dev/null; fi
if on 2; then say "2 drill turned, needle, mass, belly steps, key"
  $PY drillturn37.py $O > $O.drillturn.log 2>&1 & a=$!; $PY threader37.py $O > $O.threader.log 2>&1 & b=$!; ($PY mass37.py $O > $O.mass.log; $PY steps37.py $O > $O.steps.log; $PY entry37.py $O $H > $O/entry37.log) & c=$!
  wait $a || { cat $O.drillturn.log; die "a drill touches the body"; }; wait $b || { tail -5 $O.threader.log; die "needle blocked"; }; wait $c; $PY round11/small_plate.py $O > $O.key.log 2>&1 || die "key or small pieces"
  cat $O.drillturn.log; tail -1 $O.threader.log | cut -c1-200; grep -E "^folded|^deployed" $O.mass.log; fi
if on 3; then say "3 parts against each other, launcher, flight, righting (side by side)"
  timeout 7200 $PY check37.py $O --step 1 --slides --jobs 3 > $O.check.log 2>&1 & a=$!
  (GRAPPSTAR_BUILD=D51 DART_DX=0 LAUNCHER_FIT_JSON=$O/launcher_fit.json timeout 5400 $PY launcher_fit.py $O > $O.fit.log 2>&1; FLIGHT_OUT=$O timeout 5400 $PY flight37.py "$PWD/$H" > $H/flight37.log 2>&1
   S=sim_righting/v37_check; $PY -c "import json; j = json.load(open('$S/F37_rigid_tie.job')); j['tag'] = 'F39_rigid_tie'; j['out'] = 'res/F39_rigid_tie.json'; json.dump(j, open('$S/F39_rigid_tie.job', 'w'))"
   cd $S && ../../$PY simjob37.py ../../$O F39_rigid_tie.job && timeout 7200 node run37_shared.mjs "$(cat F39_rigid_tie.job)" > res/F39.log 2>&1 && python3 summarize37.py v39_righting_tow.json res/F39_rigid_tie.json > ../../$O.righting.log) & b=$!
  wait $a; tail -1 $O.check.log; wait $b || { tail -3 sim_righting/v37_check/res/F39.log; die 'launcher, flight or righting did not run to the end'; }; tail -5 $O.righting.log; cut -c1-160 $H/flight37.log; tail -1 $O.fit.log
  grep -q "CHECK CLEAN" $O.check.log || die "check37"; grep -q "^FITS" $O.fit.log || die launcher; fi
if on 4; then say "4 strength, walls, edges, STEP"
  timeout 7200 $PY legfe37.py $O $H > $H/legfe37.log 2>&1 & a=$!; timeout 6000 $PY edges37.py $O > $O.edges.log 2>&1 & b=$!; [ -n "$NOSTEP" ] || timeout 3600 $PY stepcheck37.py $O > $O.step.log 2>&1 & c=$!; wait $a || die legfe; wait $b; wait $c; [ -n "$NOSTEP" ] || tail -1 $O.step.log
  WALL_JOBS=2 timeout 7200 $PY walls37.py $O 0.08 > $O.walls.log 2>&1 || die walls; CALC_OUT=$O timeout 5400 $PY calc37.py "$PWD/$H" > $O.calc.log 2>&1 || die calc; fi
if on 5; then say "5 wires"; rm -f $O/wirepath.json; $PY wires37.py $O $K | tail -1; $PY wirepath37.py $O $K > $O/wirepath.log 2>&1 || { tail -3 $O/wirepath.log; die wires; }; tail -1 $O/wirepath.log | cut -c1-200
  $PY wires37.py $O $K > /dev/null || die wires; $PY boards37.py $O $K || die 'board drawing'; $PY wireroom37.py $O $K | tee $O.wireroom.log | tail -1; grep -q 'WIRE ROOM OK' $O.wireroom.log || die 'wire room'; fi
if on 6; then say "6 print files and sheets"; rm -rf $K/*.stl $K/*.3mf $K/coupon $K/WAIT_for_the_five_sizes $K/source_shapes_do_not_print; mkdir -p $K/WAIT_for_the_five_sizes $K/source_shapes_do_not_print $K/print_now; $PY coupon37.py $O $K/coupon && $PY pack37.py $O $K > $O.pack.log && $PY pack37_one.py $K || die pack
  $PY cleanmesh.py $K/*.3mf $K/WAIT_for_the_five_sizes/*.3mf $K/source_shapes_do_not_print/*.3mf $K/print_now/*.3mf || die mesh; $PY sliceall37.py $K || die slices
  set -o pipefail; $PY fitsheet37.py $O $K | tail -1 & a=$!; ($PY filepics37.py $O $K | tail -1 && $PY buildsheet37.py $O $K | tail -1) & b=$!; wait $a || die "fit test sheet"; wait $b || die "picture sheets"; $PY audit37.py $O | tail -2; $PY runsheet37.py $O $K && $PY retired37.py $O $K || die "words or hardware"
  $PY wireguide37.py $O $K || say 'WIRE GUIDE: it needs section 4.12 of docs/build/ELECTRONICS_BUILD.md; the pages themselves are written'; $PY round11/ready.py || die ready; fi
if on 7; then say "7 pictures"; timeout 2400 node shots.js $O > /dev/null; $PY sheet.py $O; rm -f $O/_c*.png $O/_s*.png $O/_shots.json; ./mkpub.sh $O $U > /dev/null & timeout 3600 node review37.js $O views37.json > /dev/null; wait; $PY lockwire37.py $O $O/review/c22_lock_wire_section_y23.png 2> /dev/null; $PY runsheet37.py $O $K && $PY retired37.py $O $K || die 'words or hardware'; fi
if on 8; then say "8 the last word"; $PY round11/last_word.py $O $H || die "a limit is passed, see above. Nothing black is printed from this"; fi
say "steps $FROM to $TO done"
