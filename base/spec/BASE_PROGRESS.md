# Base (D53 to D59): state and handover, 23 December 2026

The job was: make the base ready for testing, connected to the real wiper motor through its white wheel, matched to dart v37, printable, easy to build and to
test in stages. It is done on the computer. Nothing of it has been printed yet.

- How it works: `D51.md`. Why it is so: `DECISIONS.md` D53 to D59. What was guessed: `ASSUMPTIONS.md`. What to print and do: `base/stages`, 0 to 5; a picture of every print file: `base/stages/WHAT_IS_IN_EACH_FILE.pdf` (`python -m tools.stage_index`, after every `tools.stages`).

## Since D56

- D57 (Harry: "why do we have massive gears"): the 20 cm wheel to the winch is gone, three equal 7 cm gears in a row on three posts instead. Winch gear 20 teeth, screw's lead 45 mm.
- D58 (an independent review of D57): ribs on the gear stand (it leaned 1.3 mm at a hard pull, now 0.5), 3.4 mm of room to the winch frame (was 0.04), honest friction of the row
  (15.4 N per ampere, not 18.9; so NOT more pull than with the big wheel, about 9 % less), the electronics box goes in from the left, the sheet says what to do with tight gears.
- The mission page (`out/system/sim.html`, `python -m tools.system_sim`, page only: `--page-only`) shows the present base and dart v37 as a film with plain words.

- D59 (a second independent review, `REVIEW_D58.md`): screws instead of bits of filament everywhere but in the fuse (57 screws, 20 inserts), more play in every gear, bumpers 3 mm longer so that the first
  tooth always finds its gap, rail on wider feet, a ramp for the dart that comes home, 9 m of line. Firmware base-3.0.5.
- Print files for Harry: `base/print_sets` (`python -m tools.print_sets`): five sets on as few plates as possible, a picture with names for every plate. The stages stay the way to test.

## What comes next

1. The photos of stage 0. `tools/measure_photo.py solve ... --write` (needs a Python with OpenCV: `python3`, not the one of the CAD) writes `spec/motor_measured.json`. Look at its
   "sure to" column: nothing is written while a size is missing or not sure enough. The answers about the old cover screws go into `points.json` (`ears_fixed`). Then stage 2 again
   (`cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.stages 2`): cover, disc and check sheet follow the motor.
2. The answers of stage 1: gaps, the filament hole (`FIL_D`, only the fuse uses it) and the insert hole (`M3_INSERT_D`) are changed in `cad/lib/fits.py`, then all stages and the pipeline again. The dart uses
   4.0 mm insert holes too: tell it the answer.
3. Springs (how many, how strong), motor strength, free place on the rover: `spec/params.py`.
4. After every change of `params.py`: `bash base/run_all.sh d51`, then `python3 firmware/base/tools/gen_params.py`.

## Checks (23 December 2026, params 1.10.0, D59)

`JOBS=2 STEP_ARGS=--no-assembly bash base/run_all.sh d51`: every step passed (about 60 minutes with two workers; the assembly STEP needs about 8 GB: leave it out).

| Check | Result |
|---|---|
| Collisions, 94 parts in 38456 states of the whole mission | CLEAN, 76 contacts allowed on purpose, 5 gear pairs right |
| Path of the line in every phase | OK |
| Build order: every step played backwards, a screwdriver on every screw | OK |
| The printed red bar (mesh out of plate 4c) in both windows of the printed rail (out of plate 4b) | goes in from the left without touching, 0.6 mm play up and down, 0.8 along the rail; holds 18 times the pull of three springs |
| What holds it together (`physics/holds.py`) | lowest factor 2.4 (one post of the gear stand, and the deck screws of the stand and the motor plate, when the filament fuse breaks); with 30 % infill on the plates where it is allowed 1.9 (the same screws) |
| Gears and shafts (`physics/d51.py`, `physics/motor_chain.py`) | lowest: teeth of the three equal gears (PLA) 1.9 against the value for many pulls at 75 N (the line is never pulled over 50 N), 1.7 against one strong load when the fuse breaks |
| Does it stand still without screws (`physics/kick.py`) | 2, 4, 6 kg on the deck for 1, 2, 3 springs in stage 4 (hops 11 mm at most); nothing in stage 5 (23 mm with three springs) |
| Print pack: 24 plates, sliced for real | no supports, no floating islands, no closed voids; the plates are the model |
| Fit of the dart, from the dart's side (`kedge/launcher_fit.py ../kedge/out37`, a step of the full run now; with the dart's line and the loop of its ON plug) | FITS, 765 states, no overlap but the pressed contact lever (0.4 mm3). Report: `out/d51/launcher_fit_v37.json` |
| Dart on its seat (`tools/dart_seat.py`) | touches the yoke behind and below within 0.1 mm, 0.4 mm play at most to the sides, free upward |
| STEP files | 93 of 94 valid; the invalid one is `launch_dart`, the picture of the dart in the launcher model (the dart's own STEP files are valid) |
| The gear stand under load (`physics/stand_lean.py`) | leans 0.5 mm at a 50 N pull (limit 0.8), 2.3 mm when the fuse breaks (limit 3.5) |
| Firmware (`firmware/base/test/run_tests.sh`) | 606 of 606, fuzz runs with 3, 2 and 1 springs without a finding |
| Tests of the parts and tools (`cad/parts/test_launch*.py`, `tools/tests`, without `GRAPPSTAR_BUILD`) | 202 passed, among them the way from drawn photos to the finished cover and disc |
| Drill guide on the disc, test arm on the shaft at every angle, red bar in both windows at every place where the base may stop a draw (`tools/tests/test_stage_parts.py`) | no contact |
| Fuse pins with 40 mm (3.2 mm out on both sides), motor turning | 3.5 mm from the main gear, nothing else near; pliers reach every end at every angle, along the pin or from the side |

Main numbers: 18.1 J, 8.16 m/s, 5.95 m with three springs; 6.83 m/s, 4.4 m with two; 4.24 m/s, 2.0 m with one (on the rover, line on). Drawing three springs takes 4.6 N m on the
main shaft, 2.3 to 2.8 N m at the white wheel of the motor's guessed 6. The filament fuse breaks at 10.2 N m on the main shaft, 2.2 times the draw.

## Good to know

- `kedge/launcher_fit.py` writes into the dart's folder. To run it while the dart is being rebuilt: copy the `.npz` files and `parts.json` of `kedge/out37` somewhere and give it that folder.
- The stage sheets exist twice from one source: as PDF to print and as Markdown (`stages/<n>/img/<n>.md`) for the build guide.
- Not proved by any calculation: that the dart, wound home tail first, slides over the sled's nose into the half pipe. Stage 5 and the first field tests show it.
