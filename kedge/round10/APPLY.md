# Round 10 of the dart: how to build it on a separate machine

For a machine with 4 cores, 15 GB of memory (one step needs 12 GB free) and nothing else running. About 60 to 90 minutes, an estimate from round 9's 60.
Everything new goes into `out38`, `pack_v38`, `phys38`, `pub38`. The files of round 9, which is being printed, are not touched, except the CAD file itself.

**Done on 23 December 2026.** Report: `docs/test_runs/2026-12-23_dart_round10.md`. Both patches are in the CAD in git, plus a small repair of the tail corners that is not in `CANDIDATE.patch`. So do not apply the patches again: skip step 2. For the real sizes go to step 6. The sheets now write their round 10 names and texts themselves (`kedge/round37.py`).

## Before you start: what this run gives and what it does not

- The print files come out with the **expected** fits. **Do not print the strong black parts or the covers before the builder's five measurements are in** (CANDIDATE.md section 4). Then do step 6.
- **The new drills only fit the new body.** On today's plastic body they hit the rear corner in 14 of 18 turns, and still in 12 of 18 when it is filed. The old drills run free in the new body.

## 1 Set up the machine

In a fresh clone, on `dart-v1`, with a clean `git status`:

    cd kedge
    python3.13 -m venv .venv
    .venv/bin/python -m pip install -r round10/requirements_used.txt
    npm install --no-save --prefix sim_righting @dimforge/rapier3d-compat@0.14.0
    node -e "require('playwright')"            # no error: done. Error: npm install --no-save playwright@1.63 && npx playwright install chromium
    cd ..

Also needed: `prusa-slicer` (2.7.2 was used), `pdftotext`, `g++`, `node` 22. Check: `which prusa-slicer pdftotext g++ node`.

`kedge/sim_righting/v37_check/node_modules` is a link to a folder of another session and leads nowhere in a fresh clone. Leave it as it is: node then finds the package in `kedge/sim_righting/node_modules` (tried with a dead link). Do not install it inside `kedge/` itself: that would also bring a second playwright that wants another browser.

## 2 Apply the two patches (from the top folder of the repository)

    git apply --check kedge/round10/CANDIDATE.patch kedge/round10/CHAIN.patch
    git apply kedge/round10/CANDIDATE.patch kedge/round10/CHAIN.patch
    git diff --stat        # 8 files: kedge_v37.py, flight37.py, entry37.py, legfe37.py, kedge/fw/test/test_logic.cpp, 3 in firmware/dart

If the check fails, `kedge_v37.py` was changed after this patch was made. Stop and say so; do not force it.

## 3 Firmware tests with the new drill length (about 3 minutes)

`CHAIN.patch` has already put 106.6 in place of 102.6 in `firmware/dart/test/test_logic.cpp:70`, `firmware/dart/test/fuzz_logic.cpp:108`, `firmware/dart/sim/sim_world.cpp:84` and the copy `kedge/fw/test/test_logic.cpp:70`.

    sh firmware/dart/test/run_tests.sh         # must say "host logic checks ALL PASS"; no test may be "skipped"

The firmware itself does not use the length.

## 4 The full chain

    kedge/round10/run_all38.sh 2>&1 | tee kedge/out38.chain.log

Same steps, order and limits as `run_all37.sh`, plus `drillturn37.py`. It stops at the first step that is not clean. What must be there:

| step | must say |
|---|---|
| CAD | no `wt=False`, no `WARNING`, no `skipped` |
| `drillturn37.py` | "touches in 0 of 18 turns", twice (it stops the chain otherwise) |
| `check37.py` | `CHECK CLEAN` |
| `threader37.py` | `CLEAR` |
| `launcher_fit.py` | "no new fail" (round 9: no fails; the arm presses the small dart switch by 3.32 mm3, that is wanted, up to 6) |
| `sliceall37.py` | `SLICES OK` |
| `retired37.py` | retired words NONE, hardware OK |
| end | "round 10 done, round 9 untouched" |

These do not stop the chain, so **read them** and compare with round 9:

- `phys38/calc37.json`: arm stop at 75 N, expected about 2.7 times safe (round 9: 2.8). Leg ring 2.3 times (round 9: 2.5).
- `out38.walls.log`: thin places. Expected new numbers are in `checks/walls_new.txt`.
- `out38.edges.log`: new sharp edges are likely at the sloped tail corners and the raised ceilings. Judge them by eye. Do not run `merge_edges37.py` for them without a decision (see 5).
- `stepcheck37.py` must say `ALL STEP VALID`. The CAD was never built with STEP files in this round, so this is the step most likely to find something.
- `sim_righting/v37_check/v38_righting_tow.json` against `v37_righting_tow.json`.

If only a later step has to be repeated: `SKIP_GEN=1 kedge/round10/run_all38.sh`.

**The print files**, in `kedge/pack_v38/WAIT_for_the_five_sizes/`:

- `round10_strong_black_parts_PPA-CF.3mf`
- `round10_covers_PETG.3mf`
- `round10_drills_PLA.3mf`

Slicer: tree supports, on the build plate only, and "Don't support bridges" ON (then the holes for the motors are nearly free of support, CANDIDATE.md section 5).
The other files in `pack_v38` have the same names as in `pack_v37`. Never copy them into one folder.
The sheets are renamed to `KEDGE_round10_*.pdf`, but their text still says v37 and names the old files. They need a pass by hand before the builder gets them. The sheet "after the print" is not part of the chain.

## 5 Every place where 37 is written into the code

`run_all38.sh` deals with all of the first group. Do not run these by hand without the arguments shown.

| place | what it would overwrite or read | instead |
|---|---|---|
| `run_all37.sh`, every line | `out37`, `pack_v37`, `phys37`, `pub37`, `out37.*.log`; line 26 deletes the print files first | **never run it after the patch: it would put round 10 into round 9's folders** |
| `calc37.py:20`, `:265` | reads `out37`, writes `phys37/calc37.json` | `CALC_OUT=out38 calc37.py $PWD/phys38` |
| `entry37.py:6`, `:37` | wrote `phys37/entry37.json` whatever it was given | `entry37.py out38 phys38` (after CHAIN.patch) |
| `flight37.py:15`, `:27`, `:76` | always read `out37`, writes `phys37` | `FLIGHT_OUT=out38 flight37.py $PWD/phys38` (after CHAIN.patch) |
| `legfe37.py:16` to `:18` | used the fit `snug` for the leg's hole | uses `leg_hex` (after CHAIN.patch) |
| `sim_righting/v37_check/F37_rigid_tie.job` | `simjob37.py` rewrites it in place; its "out" names `res/F37_rigid_tie.json`; summary `v37_righting_tow.json` | a copy `F38_rigid_tie.job` with its own names |
| `pack37_one.py:10` | default `pack_v37` | give `pack_v38` |
| `runsheet37.py:261`, `fitsheet37.py:158`, `buildsheet37.py:159`, `filepics37.py:96`, `afterprint37.py:111`, `retired37.py:38` | sheet names `KEDGE_v37_*.pdf` inside the pack folder | new folder; renamed at the end |

Not in the chain, but the same trap:

| place | what happens | what to do |
|---|---|---|
| `make_dist37.sh:5`, `:6`, `:12` | deletes and remakes `dist_v37` from `out37`, `pack_v37`, `phys37` with the **patched** CAD source | do not run; needs its own copy for round 10 |
| `wireguide37.py:78`, `review37.js:4` | default to `out37`, `pack_v37` | always give both folders |
| `merge_edges37.py:4` | changes `edges_fix37.json`, which the CAD reads for both rounds | only on purpose; then build again from step 4 |
| `one_plate37.json`, `views37.json`, `platenames37.py` | shared by both rounds, only read | leave |
| `kedge/soil/geom.json`, `dart_hold.py:7`, `drill_in.py:10` | drill length 102.63 and thread 16 of round 9 | leave; round 10's sums are in `round10/soil/` |

The CAD keeps its file name `kedge_v37.py`. Round 9's version stays in git (md5 `3efe494c44b492e92016ff556c0cb82f`). To build round 9 again, take that version out of git into a separate clone.

## 6 When the five measurements are in

    kedge/.venv/bin/python kedge/round10/checks/fits_from_test.py pin=5.50 shaft=9.00 cover=26.20 tray=22.00 body=22.30 hole_taken_off=0

(the numbers here are the drawn sizes; put in the measured ones). Type the new numbers into the FIT table at the top of `kedge/kedge_v37.py`, then run step 4 again, whole. Only those print files are the real ones.
