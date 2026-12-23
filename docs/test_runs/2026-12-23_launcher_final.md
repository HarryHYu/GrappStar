# Launcher, final build of 23 December 2026

Shapes: `dart-v1` commit ae35ab2 (D67), branch `helper/build-1`. Later commits of `dart-v1` that were merged change no
shape (the two HOW_TO_BUILD sheets and `tools/print_sets.py` are newer than the run below).

**Result: `run_all.sh d51` ran through with every step at 0, the audit is CLEAN, holds is HOLDS OK, the build check is
OK. Three physics tests of the default build fail.**

## The final run

| Step | Exit | Seconds |
|---|---|---|
| assembly export | 0 | 103 |
| audit (beside the other steps) | 0 | 2166 |
| render / sim / steps | 0 | 148 / 134 / 124 |
| pack / bom / d51 print pack zip | 0 | 6 / 2 / 1 |
| tether check / dart on its seat / build order | 0 | 144 / 81 / 85 |
| gear stand under load / holds / stands still | 0 | 54 / 0 / 87 |
| assumptions page up to date | 0 | 0 |
| the dart's fit in the launcher | 0 | 460 |
| guide / step export (`--no-assembly`) | 0 | 2 / 516 |

Whole run 2787 s.

- **Audit: CLEAN.** 94 parts, 37036 states, 2072.5 s.
- **Tether check** CLEAN, **seat** SEAT OK, **build order** BUILD ORDER OK, **gear stand** STAND OK,
  **stands still** KICK OK, **dart's fit** FITS (no failures, 0.0 mm3 against the carriage at rest).
- **tools.build_check:** 233 checks, OK. **tools.build3d:** builds, 5.4 MB (not committed, it goes to /tmp).
- **Stages 0 to 5** with the stricter `print_checks`: no part flagged.

## Holds factors (all ok)

At 100 % infill, in brackets at 30 % where it is given.

| Load case and place | Factor |
|---|---|
| 512 N stop: bridge roof | x14.2 (x8.0) |
| 512 N stop: bridge inner wall / outer wall | x2.7 (x2.3) / x3.0 (x3.0) |
| 512 N stop: tab of the foot | x2.7 |
| 512 N stop: rear leg of the side plates | x2.4 |
| **512 N stop: side plate, inner corner over the rear foot (hottest point)** | **x1.4** |
| 512 N stop: low step in front of the feet | x4.0 (x3.8) |
| 512 N stop: square lugs / ear of the front rail | x10.2 (x5.7) / x6.0 (x3.7) |
| 3 springs: gear axle hole / red bar / rail between windows | x13.9 / x15.7 / x28.3 |
| 75 N tow: deck screws / post / arm | x7.5 (x6.0) / x7.5 / x13.4 |
| fuse pins break: deck screws | x2.4 (**x1.9**) |
| fuse pins break: post / arm | x2.4 / x4.3 |
| fuse pins break while cocking: motor foot | x3.3 (x2.7) |
| shot's kick: front screws | x3.9 (x3.1) |

## Print sets (the files to print)

| Print set | Plastic | Weight | Time |
|---|---|---|---|
| 1_launcher_by_hand_PLA_1_of_7_with_brim | PLA | 377 g | 11 h 31 min |
| 1_launcher_by_hand_PLA_2_of_7 | PLA | 564 g | 10 h 12 min |
| 1_launcher_by_hand_PLA_3_of_7 | PLA | 248 g | 5 h 39 min |
| 1_launcher_by_hand_PLA_4_of_7 | PLA | 248 g | 5 h 36 min |
| 1_launcher_by_hand_PLA_5_of_7_with_brim | PLA | 567 g | 15 h 31 min |
| 1_launcher_by_hand_PLA_6_of_7_with_brim | PLA | 368 g | 11 h 30 min |
| 1_launcher_by_hand_PLA_7_of_7_with_brim | PLA | 520 g | 13 h 02 min |
| 2_launcher_soft_parts_TPU | TPU | 51 g | 4 h 07 min |
| 3_launcher_motor_side_PLA_1_of_4_with_brim | PLA | 328 g | 7 h 38 min |
| 3_launcher_motor_side_PLA_2_of_4_with_brim | PLA | 322 g | 7 h 30 min |
| 3_launcher_motor_side_PLA_3_of_4_with_brim | PLA | 323 g | 8 h 37 min |
| 3_launcher_motor_side_PLA_4_of_4_with_brim | PLA | 342 g | 10 h 28 min |
| 4_launcher_after_motor_photos_PLA | PLA | 212 g | 5 h 36 min |
| 5_launcher_strong_parts_PPACF_with_brim | PPA-CF | 496 g | 20 h 55 min |
| 6_motor_strong_parts_PPACF | PPA-CF | 127 g | 4 h 41 min |

All together: PLA 12 plates, 4.42 kg, 112.8 h; TPU 1 plates, 0.05 kg, 4.1 h; PPA-CF 2 plates, 0.62 kg, 25.6 h; 15 plates, 5.09 kg, 142.5 h. Times are PrusaSlicer's (the ready files for Bambu
Studio have their own, in `base/print_sets/ready`).

## Stage plates (the step by step way)

| Plate | Plastic | Weight | Time |
|---|---|---|---|
| 1a_fit_test_PLA | PLA | 122 g | 4 h 07 min |
| 1b_fit_test_PPACF | PPA-CF | 45 g | 1 h 58 min |
| 2a_shaft_and_arm | PLA | 145 g | 4 h 08 min |
| 2b_motor_plate | PLA | 226 g | 5 h 01 min |
| 2c_check_sheet | PLA | 4 g | 0 h 10 min |
| 2d_cover_and_disc | PLA | 118 g | 3 h 07 min |
| 2e_final_set | PPA-CF | 180 g | 6 h 50 min |
| 3a_frame_and_crank | PLA | 196 g | 5 h 49 min |
| 3b_winch_try | PLA | 151 g | 4 h 12 min |
| 3c_soft_fingers | TPU | 5 g | 0 h 29 min |
| 3d_winch_final | PPA-CF | 179 g | 6 h 52 min |
| 4a_deck_big | PLA | 564 g | 10 h 12 min |
| 4b_rails | PLA | 559 g | 18 h 02 min |
| 4c_deck_small_and_tools | PLA | 500 g | 10 h 53 min |
| 4d_side_left | PLA | 234 g | 5 h 06 min |
| 4e_side_right | PLA | 220 g | 4 h 53 min |
| 4f_moving_try | PLA | 461 g | 15 h 33 min |
| 4g_bumpers | TPU | 46 g | 3 h 37 min |
| 4h_moving_final | PPA-CF | 446 g | 19 h 02 min |
| 5a_gear_stand | PLA | 284 g | 6 h 20 min |
| 5b_three_gears | PLA | 197 g | 5 h 26 min |
| 5c_main_gear_lid | PLA | 290 g | 7 h 10 min |
| 5d_box | PLA | 173 g | 5 h 28 min |
| 5e_main_shaft | PPA-CF | 42 g | 1 h 34 min |

## What failed, and what was done

| What | Cause | Done |
|---|---|---|
| `pack`, `d51 print pack zip` (early runs) | stored plates older than the model | plates remade |
| stage 4: `frame_deck_1` not watertight | edges shared by four faces at the new bridges | shape fixed in `dart-v1` (94007c1) |
| stage 4: slicer remark under a print set's file name | the slice cache is keyed by shape, so it returned another file's name | fixed in `tools/stages.py` |
| stage 4: "Collapsing overhang" on `frame_deck_2` | ceiling of the foot's tunnel and the 3 mm relief, a bridge between both walls | **accepted by me** in `tools/stages.py`, see below |
| howto: plate code left in the text | follow-on of the stage 4 failure | gone with it |
| 21 to 25 tests failing together | test files that import D51 tools changed the setting for the whole session | `test_build_check.py` fixed here (`test_build3d.py` was fixed in `dart-v1`) |

## Still open

1. **Three tests fail** (default build D50, not the D51 launcher): `physics/test_phys_spec.py`
   `test_headline_launch_band` (launch speed 6.14, the band starts above 6.5), `test_committed_ballistics_not_stale`
   (`ballistics.json` is from other inputs), `test_spec_launch_headline_matches_model` (spec 4.7 m, model 3.88 m at
   34 deg). Without `test_build3d.py`: 337 passed, 2 skipped, 1 xfailed, 3 failed.
2. **`test_build3d.py` passes only alone** (3 of 3). In one process with the other tests it gives 3 errors
   (`KeyError: 'winch_shaft'`): `spec/params.py` is read once per process, so the test cannot switch to D51 later.
3. **Look at the foot's tunnel on the small deck tile** after printing (print set by hand `5_of_7`, stage plate
   4c): the slicer remark above was accepted from a layer check, not from a print. `tools/print_sets.py` does not check
   slicer remarks at all.
4. **`docs/build/GrappStar_Build_Guide.md` still says "about 40 cm"** for at least one contact lever wire; the building
   sheets and HOW_TO_BUILD say 60 cm. `docs/build/ELECTRONICS_BUILD.md` (row 12) quotes the old number too.

## Changed by hand

- `base/tools/stages.py`: one part alone on a plate takes the slicer's remarks; the `frame_deck_2` remark accepted with
  its reason; contact lever wires "about 60 cm long".
- `base/tools/stage_kit.py`: no raw `**` or backticks in the stage sheets.
- `base/tools/tests/test_build_check.py`: takes the D51 setting back after its import.
- Removed the plate files of the old print set layout from `base/print_sets`.
- Looked at as pictures: all plate pictures and all pages of the stage sheets 0 to 5 and both HOW_TO_BUILD sheets (before
  D67); after D67 only the changed stage 3 and 4 plate pictures.

## Mistakes of mine in the history

- Commit b9d7e0d also committed the first run's `base/out` by accident; 5ebedac put it back.
- Commit 8d82f55 holds half-built stage files of a stopped run; later commits replaced them.
