#!/bin/bash
# v36 delivery zips: ./make_dist36.sh  (after run_all36.sh) -> dist_v36/
set -e
cd "$(dirname "$0")"
V=v36; OUT=out36; P=pack_v36; D=dist_$V/KEDGE_$V; FW=../firmware/dart
rm -rf dist_$V; mkdir -p $D/{print,step,firmware,docs,source}
cp $P/*.stl $P/*.3mf $D/print/; cp $OUT/*.step $D/step/
mkdir -p $D/firmware/kedge_dart $D/firmware/test
cp $FW/kedge_dart/*.ino $FW/kedge_dart/*.h $D/firmware/kedge_dart/; cp $FW/test/*.cpp $D/firmware/test/ 2>/dev/null || true; cp $FW/*.md $D/firmware/
cp $P/KEDGE_v36_run_sheet.pdf $P/wire_cut_list.csv $P/print_report.json $OUT/audit_sheet.png $OUT/sections.png $OUT/audit.json $OUT/check36.json \
   $OUT/mass_props.json $OUT/wireroom.json $OUT/step_check.json $OUT/steps36.json $OUT/walls36.json $OUT/launcher_fit_dx-8.json \
   phys36/calc36.json phys36/flight36.json sim_righting/v36_check/v36_righting_tow.json V36_PROGRESS.md V36_LAUNCH_INTERFACE.md DART_PULLTEST.md $D/docs/
cp kedge_v36.py check36.py calc36.py mass36.py mass34.py flight35.py flight36.py steps36.py walls36.py wires36.py wireroom36.py pack36.py stepcheck36.py \
   audit36.py runsheet36.py fig36.py review36.js views36_final.json run_all36.sh make_dist36.sh launcher_fit.py meshes.py viewer.html shots.js sheet.py \
   mkpub.sh dart_model.py requirements.txt $D/source/ 2>/dev/null || true
cp sim_righting/v36_check/run36_shared.mjs sim_righting/v36_check/summarize36.py sim_righting/v36_check/F36_rigid_tie.job $D/source/
cd dist_$V && zip -qr KEDGE_${V}_build_pack.zip KEDGE_$V && (cd KEDGE_$V/print && zip -q ../../KEDGE_${V}_STL_3MF.zip *.stl *.3mf) && (cd KEDGE_$V/step && zip -q ../../KEDGE_${V}_STEP.zip *.step)
ls -la
