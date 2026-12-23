# Dart version 37: rebuild from source and all checks, 23 December 2026

## Answer
- **Yes, the source gives these files.** A new build of all parts is byte for byte the same as `kedge/out37`: 65 STL, 64 mesh files and `parts.json`. The 22 STEP files differ only in the date and name header. The parts in the 8 print files have the right shape.
- **All checks exit clean.** No check failed. Four saved reports or results differ slightly from a new run (below); none changes a pass.
- **Check before the print is trusted:** the print files hold shapes only. No filling, material, support or brim setting is inside them. **100 % filling must be set in the slicer by hand** (the sheets say so).

## Computer
4 cores, 15 GB memory, no swap. Python 3.13.18, PrusaSlicer 2.7.2, Node 22.22.0, g++ 13.3.0. build123d 0.13.0, trimesh 5.2.0, manifold3d 3.5.4, numpy 2.6.0rc1, scipy 1.18.1, shapely 2.2.0, playwright 1.66.1. Physics library for the righting simulation: rapier3d-compat 0.14.0.
Set up outside git: `kedge/.venv` (`pip install -r kedge/requirements.txt pytest`), `apt-get install prusa-slicer`.
The checks ran in a copy of `kedge`, `base`, `firmware` and `jetson` outside the repository, so no committed file was touched. The build, the collision check, wall thickness, strength and the launcher fit ran with no other heavy job.

## The version 37 programs and their order
From `kedge/run_all37.sh`, `kedge/CLAUDE.md`, `kedge/V37_PROGRESS.md` and the header of `kedge_v37.py`. All are run from `kedge/` with `.venv/bin/python` unless said.

| Stage | Command |
|---|---|
| model | `STEP=1 KV=v37 python kedge_v37.py out37`; `meshes.py out37` |
| assembly path, collisions | `check37.py out37 --step 1 --slides --jobs 4`; `threader37.py out37` |
| mass, strength | `mass37.py out37`; `legfe37.py out37 phys37`; `calc37.py`; `steps37.py out37`; `entry37.py out37` |
| walls, edges, STEP | `walls37.py out37 0.08`; `edges37.py out37`; `stepcheck37.py out37` |
| wiring | `wires37.py`, `wirepath37.py`, `wires37.py`, `boards37.py`, `wireroom37.py` (each `out37 pack_v37`) |
| launcher, flight | `GRAPPSTAR_BUILD=D51 DART_DX=-8 LAUNCHER_FIT_JSON=out37/launcher_fit_dx-8.json python launcher_fit.py out37`; `flight37.py` |
| righting and tow | in `sim_righting/v37_check`: `simjob37.py ../../out37 F37_rigid_tie.job`; `node run37_shared.mjs "$(cat F37_rigid_tie.job)"`; `summarize37.py v37_righting_tow.json res/F37_rigid_tie.json` |
| packing | `coupon37.py out37 pack_v37/coupon`; `pack37.py out37 pack_v37`; `pack37_one.py pack_v37`; `cleanmesh.py pack_v37/*.3mf`; `sliceall37.py pack_v37` |
| sheets | `fitsheet37.py`, `buildsheet37.py`, `filepics37.py`, `runsheet37.py`, `afterprint37.py` (each `out37 pack_v37`); `fitpic37.py pack_v37`; `audit37.py out37`; `retired37.py out37 pack_v37` |
| dart programs | `firmware/dart/test/run_tests.sh` |

Not run (pictures, viewer and zip files, or tools that change the source): `shots.js`, `sheet.py`, `review37.js`, `lockwire37.py`, `mkpub.sh`, `make_dist37.sh`, `edgefix37.py`, `merge_edges37.py`.

## Steps, times and results
| Step | Minutes | Result |
|---|---|---|
| New build of all parts | 8.4 | clean, 64 parts, no warnings |
| Compare STL (volume, box, surface distance) | 0.0 | 65 of 65 byte identical |
| Compare print files with the parts | 9.0 | largest surface distance 0.0025 mm |
| Remake coupons and print files | 0.5 | all 8 print file models byte identical |
| `check37.py` (1 degree steps, every slide) | 18.5 | CHECK CLEAN |
| `threader37.py` | 1.5 | clear, least 0.246 mm (paperclip), 0.069 mm (printed needle) |
| `mass37.py`, `steps37.py`, `entry37.py`, `meshes.py` | 0.2 | same as committed |
| `stepcheck37.py` | 1.2 | all STEP valid |
| `walls37.py` | 31.4 | same as committed, 8.0 GB (see notes) |
| `edges37.py` | 1.8 | same as committed |
| `legfe37.py` | 2.4 | same values |
| `calc37.py` (run twice more) | 1.1, 1.7 | runs; numbers move a little each time; 6.2 GB |
| Wiring programs | 0.9 | 47 wires all get through; wire room OK, 3.99; cut list identical |
| Launcher fit, project settings | 6.0 | FITS |
| Launcher fit, `kedge/launcher_fit.py ../kedge/out37` | 6.1 | FITS |
| `flight37.py` | 2.8 | log identical; 10 of 12 printed cases nose first (see notes) |
| Righting and tow simulation | 7.7 | 170 of 170 righted; result file identical |
| `sliceall37.py`, `cleanmesh.py` | 1.5 | no slicer errors; hours and grams identical; meshes whole |
| Sheets and pictures remade | 2.2 | text of all 5 PDFs identical; pictures identical |
| `retired37.py` | 0.0 | no retired words; 5 screws, 7 inserts, 2 nuts, 4 paperclips |
| Dart program tests | 3.7 | 364 logic checks, random tests, 16 simulator, 10 rover client, 12 web page: all pass |

Screws and inserts: the programs check the counts (`retired37.py`) and the insertion paths (`check37.py`). I know of no separate version 37 program that checks screw to insert fit.

## Print files against the parts
| File | Parts | Check |
|---|---|---|
| 1 fit test, its socket piece, its soft pieces | 31, 1, 3 | match the remade coupons |
| 2 drills | 2 | both drills, once each |
| 3 soft parts | 3 | nose, two cell clamps |
| 3 test build | 30 | every hard part once, 2 spare leg couplers, 9 tools |
| 4 real black parts | 16 | every black part once, 2 spare leg couplers |
| 5 real covers | 3 | two covers and the lid |

All are inside the 256 x 256 mm bed, flat on it, with no overlap (smallest gap 7.49 mm, plates 3 test build and 4).

## Differences found
No STL or print file part differs by more than 0.02 mm. Each item below was traced; nothing was changed.

1. **No filling setting in the print files.** Each `.3mf` holds only `[Content_Types].xml`, `_rels/.rels` and the model: no metadata. `write_3mf` (`kedge/cleanmesh.py:606`) writes shapes only. "100 %" exists only in the sheets and `print_report.json`.
2. **Part names are not all as in the building sheet.** The print files use program names (`frame`, `tail_plate`, `leg_carrier`, `hatch`, `coupler_L`, `leg_coupler_L`). The labelled pictures translate them, but some labels (`kedge/filepics37.py`, lines 37 to 39) differ from the building sheet: "small shafts" and "spare" (sheet: "small six-sided piece"), "shaft" (sheet: "round shafts"), "paperclip post" (sheet: "small round post"), "insert wrench" (sheet: "the block with the slit"). "needles" and "motor gauge" are not named in the building sheet.
3. **Strength numbers are not repeatable.** `phys37/calc37.json`: 37 values differ from committed, 33 between two new runs. Cause: `kedge/calc37.py:44` picks random points (`trimesh.sample.volume_mesh`) with no seed. Examples: stop lever 14.67 committed, 14.65 and 14.68 new; horn root stress 28.8 to 29.0 MPa. The safety factor there stays 2.8.
4. **Launcher fit numbers moved because the launcher changed.** Committed report: launcher parameters 1.9.1; now 1.10.0 (`base/spec/params.py:555`). Pod on the lever nub 3.32 then, 3.29 now (limit 6.0); gap test with the dart 0.5 mm lower 934 then, 925 now. Still FITS. With the plain command (no 8 mm shift) the nub overlap is 0.41.
5. **`out37/step_check.json` is out of date:** it still lists `leg_plug_L` and `leg_plug_R`, parts that were removed. A new run has no such entries (`kedge/stepcheck37.py:17` reads whatever STEP files exist). All other values are the same.
6. **`out37/check37.json` is out of date in one field:** it has no `angles` entry, which the present `kedge/check37.py:40` writes (231). All other values are the same.

## Failures
None. One mistake of mine: the first firmware test run used a copy without `jetson/`, so the 10 rover client tests were skipped. The script still printed "Jetson client tests OK" (`firmware/dart/sim/test_jetson_client.py:40` skips, `run_tests.sh` does not notice). Rerun with the folder: 10 of 10 pass.

## Notes for the print (same in the committed reports, so not new)
- Flight (`phys37/flight37.log`): with one spring (4.24 m/s) the dart is not nose first in some 47 degree rail cases (rover tilted 13 degrees nose up), at both line drags. The project notes already record this.
- Leg coupler socket on the motor's stub: safety factor 0.78 without friction, 1.24 with, at the highest righting load (`calc37.py`). The project notes already call it the part that gives first.
- `walls37.py`, material under 1.2 mm: frame 59.5 mm3, tail cover 12.7, lid 114, lower tray 16, upper tray 2.5. The project notes explain the first two. The lid area is 1.0 mm thick (a 0.2 mm pocket over the motor, noted in `V37_PROGRESS.md`). The lower tray is 0.9 mm thick at one spot checked (x 101.5, y 9.3); I did not trace why.
