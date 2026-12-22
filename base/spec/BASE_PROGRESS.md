# Base (D53 to D55): state and handover, 22 December 2026

The job was: make the base ready for testing, connected to the real wiper motor through its white wheel, matched to dart v37, printable, easy to build and to
test in stages. It is done on the computer. Nothing of it has been printed yet.

- How it works: `D51.md`. Why it is so: `DECISIONS.md` D53 to D55f. What was guessed: `ASSUMPTIONS.md`. What to print and do: `base/stages`, 0 to 5.

## What comes next

1. The photos of stage 0. `tools/measure_photo.py solve ... --write` writes `spec/motor_measured.json`; then stage 2 again
   (`cd base; GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.stages 2`): cover, disc and check sheet follow the motor.
2. The answers of stage 1: gaps are changed in `cad/lib/fits.py`, then all stages and the pipeline again.
3. Springs (how many, how strong), motor strength, free place on the rover: `spec/params.py`.
4. After every change of `params.py`: `bash base/run_all.sh d51`, then `python3 firmware/base/tools/gen_params.py`.

## Checks (all of 22 December 2026, params 1.8.0)

`JOBS=3 STEP_ARGS=--no-assembly bash base/run_all.sh d51`: every step passed, 27 minutes.

| Check | Result |
|---|---|
| Collisions, 92 parts in 33624 states of the whole mission | CLEAN, 80 contacts allowed on purpose, 3 gear pairs right |
| Path of the line in every phase | OK |
| Build order: every step played backwards, a screwdriver on every screw | OK |
| What holds it together (`physics/holds.py`) | lowest factor 2.3 (post of the gear stand when the filament fuse breaks); with 30 % infill on the plates where it is allowed 2.0 (deck screw of the motor plate when the fuse breaks, the bridge on the deck 2.1 at a hard stop) |
| Gears and shafts (`physics/d51.py`, `physics/motor_chain.py`) | lowest: teeth of the main gear's small ring (PLA) 1.6 against the value for many pulls at 75 N (the line is never pulled over 50 N), 1.7 against one strong load when the fuse breaks |
| Does it stand still without screws (`physics/kick.py`) | 2, 4, 6 kg on the deck for 1, 2, 3 springs in stage 4 (hops 11 mm at most); nothing in stage 5 (23 mm with three springs) |
| Print pack: 24 plates, sliced for real | no supports, no floating islands, no closed voids; the plates are the model |
| Fit of the dart, from the dart's side (`kedge/launcher_fit.py out37`, dart shifted by 0) | FITS, 765 states, no overlap but the pressed contact lever (0.4 mm3). Report: `out/d51/launcher_fit_v37.json` |
| Dart on its seat (`tools/dart_seat.py`) | touches the yoke behind and below within 0.1 mm, 0.4 mm play at most to the sides, free upward |
| STEP files | 92 valid |
| Tool tests (`tools/tests`) | 142 passed |

Main numbers: 18.1 J, 8.16 m/s, 5.95 m with three springs; 6.83 m/s, 4.4 m with two; 4.24 m/s, 2.0 m with one (on the rover, line on). Drawing three springs takes 4.6 N m on the
main shaft, 2.3 to 2.8 N m at the white wheel of the motor's guessed 6. The filament fuse breaks at 10.2 N m on the main shaft, 2.2 times the draw.

## Good to know

- `kedge/launcher_fit.py` still asks whether the dart rests on the part `launch_carriage`. The half pipe is on `launch_carriage_yoke` now, so its "rest" numbers are always 0 and say nothing.
  `tools/dart_seat.py` does this check.
- The stage sheets exist twice from one source: as PDF to print and as Markdown (`stages/<n>/img/<n>.md`) for the build guide.
- `out/system` (the big page with rover, base and dart together) still shows the base of 11 December and dart v35.
- Not proved by any calculation: that the dart, wound home tail first, slides over the sled's nose into the half pipe. Stage 5 and the first field tests show it.
