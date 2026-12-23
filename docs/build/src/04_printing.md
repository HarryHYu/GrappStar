# 4. Printing

Printer: Bambu X2D (bed 256 x 256 x 260 mm).

**The settings are the same for every plate of the dart and of the base:** 0.2 mm layers, 100 % infill, 4 walls, hole compensation 0. The 3MF files carry only the
shapes: set the material and these settings in Bambu Studio for each plate.

| | Supports | Brim |
|---|---|---|
| Dart | as the run sheet's print table says (tree, build plate only, under the frame and the leg; none on the fit test) | 5 mm where the table says so |
| Base | none, on no plate | 5 mm where the table below says so |

"X-Y hole compensation" is in Bambu Studio under Process, Quality (the name may move between versions). It is saved with each project, so look at it on every plate.
If the fit tests say that a gap is wrong, the number is changed in the design (one table for each machine) and the files are made again; the slicer stays at 0.

Material:

- **PLA** for everything that is large and quiet, for the dummy parts and for every first try.
- **PPA-CF** (black, with carbon) for what moves and carries load. Hardened steel nozzle, never a brass one (the X2D comes with a hardened one).
  Main nozzle, spool outside, not through the AMS. Dry the spool first: on the printer's heatbed at 110 to 120 C for 12 hours, under its cardboard box, turned over after 6 hours
  with gloves. Another brand: what its label says. Never in a kitchen oven. Wet filament prints weak. Wash the plate, then a thin coat of glue stick. Use the Bambu PPA-CF profile
  only if the label says so, else Generic PPA-CF. Fresh air in the room, gloves and glasses when you take supports off, a dust mask when you sand or trim it.
  The first black print is one small piece of 44 minutes: `docs/next_version/faster_print/BLACK_PLASTIC.md`.
- **TPU** (soft) for the base's bumpers and fingers and for the dart's nose and clamps. Slowly, from a spool outside, not through the AMS.

The order of the first prints is in "Start here" at the front of this guide.

## Dart prints

@printlist dart

## Base prints

The base is printed in stages. One stage is printed, built and tested, then comes the next one: a wrong guess then costs one small plate and not the whole machine.
Each stage has its own folder in `base/stages` with its 3MF files and its sheet.

@printlist base

If one part breaks or gets lost: every part of the finished base alone, already lying the right way round, is in
`base/out/d51/pack/grappstar_d51_print_pack.zip`, folder STL.

Do not print anything from `base/pack`: those are test pieces of an older base.
