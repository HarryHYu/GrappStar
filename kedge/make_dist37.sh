#!/bin/bash
# v37 delivery zips: ./make_dist37.sh  (after run_all37.sh) -> dist_v37/
set -e
cd "$(dirname "$0")"
V=v37; OUT=out37; P=pack_v37; D=dist_$V/KEDGE_$V; FW=../firmware/dart
rm -rf dist_$V; mkdir -p $D/{print,step,firmware,docs,source}
cp $P/*.stl $P/*.3mf $D/print/; cp $OUT/*.step $D/step/
mkdir -p $D/firmware/kedge_dart $D/firmware/test
cp $FW/kedge_dart/*.ino $FW/kedge_dart/*.h $D/firmware/kedge_dart/; cp $FW/test/*.cpp $D/firmware/test/ 2>/dev/null || true; cp $FW/*.md $D/firmware/
cp $P/KEDGE_v37_run_sheet.pdf $P/KEDGE_v37_fit_test_sheet.pdf $P/KEDGE_v37_build_in_pictures.pdf $P/KEDGE_v37_what_is_in_each_file.pdf $P/wire_guide.html $P/KEDGE_v37_wire_cutting_sheet.pdf $P/wire_cut_list.csv $P/print_report.json $OUT/audit_sheet.png $OUT/sections.png $OUT/audit.json $OUT/check37.json \
   $OUT/mass_props.json $OUT/threader37.json $OUT/wireroom.json $OUT/step_check.json $OUT/steps37.json $OUT/walls37.json $OUT/edges37.json $P/coupon/coupon37.json $OUT/launcher_fit_dx-8.json \
   phys37/calc37.json phys37/legfe37.json phys37/flight37.json sim_righting/v37_check/v37_righting_tow.json V37_PROGRESS.md V37_LAUNCH_INTERFACE.md V36_TEST_NOTES.md DART_PULLTEST.md $D/docs/
cp kedge_v37.py check37.py calc37.py mass37.py mass34.py flight35.py flight37.py steps37.py walls37.py edges37.py wires37.py wireroom37.py pack37.py pack37_one.py one_plate37.json \
   coupon37.py stepcheck37.py audit37.py runsheet37.py fitsheet37.py buildsheet37.py cleanmesh.py platenames37.py filepics37.py wirepath37.py boards37.py wireguide37.py test_wireguide37.py entry37.py sliceall37.py review37.js views37.json run_all37.sh make_dist37.sh launcher_fit.py meshes.py viewer.html shots.js sheet.py \
   mkpub.sh dart_model.py requirements.txt edgefix37.py merge_edges37.py edges_fix37.json lockwire37.py retired37.py threader37.py roundoff37.py legfe37.py $D/source/ 2>/dev/null || true
cp sim_righting/v37_check/run37_shared.mjs sim_righting/v37_check/summarize37.py sim_righting/v37_check/F37_rigid_tie.job $D/source/
mkdir -p $D/print/coupon && cp $P/coupon/*.stl $D/print/coupon/
cd dist_$V && zip -qr KEDGE_${V}_build_pack.zip KEDGE_$V && (cd KEDGE_$V/print && zip -q ../../KEDGE_${V}_STL_3MF.zip *.stl *.3mf) && (cd KEDGE_$V/step && zip -q ../../KEDGE_${V}_STEP.zip *.step)
ls -la
