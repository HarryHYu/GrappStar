# 4. Printing

Printer: Bambu X2D (bed 256 x 256 x 260 mm). PLA for everything except loaded gears and keyed shafts, which are
PPA-CF (the print list says which). The dart's frame, leg and small load parts are PPA-CF, its covers PETG, its nose
and clamps TPU, its drills PLA.

Print settings (the 3MF files carry geometry only: set material and settings in Bambu Studio for each plate):

| Plate | Material | Layer | Walls | Infill | Top / bottom | Hole compensation |
|---|---|---|---|---|---|---|
| Dart, every plate (0, 0b, T, U, A to E) | by plate | 0.2 mm | 4 | **100 %** | solid | 0; the fit coupon tells which notch fits (run sheet section 1) |
| Base fit coupon, risk plate 1 | PLA | 0.2 mm | 4 | 40% gyroid | 5 / 5 | 0 ("print as exported") |
| Risk plate 2 | PPA-CF | 0.2 mm | 6 | 60% gyroid | 6 / 6 | 0 |
| Base plates, PLA | PLA | 0.2 mm | 4 | 40% gyroid | 5 / 5 | 0, unless the coupons showed a fit off |
| Base plates, PPA-CF | PPA-CF | 0.2 mm | 6 | 60% gyroid | 6 / 6 | 0, unless the coupons showed a fit off |

Supports: dart plates as the run sheet's print table says (tree, build plate only, under the frame and the leg; none on
the coupons). The base plates do need them: the D51 print sheet
(`base/out/d51/pack/PRINT_SHEET.pdf`) lists the parts that need supports; turn supports on in Bambu Studio for
those (type tree, "On build plate only"). The two carriage stop flexures, the gears and every winch part printed in
PPA-CF (the drum shaft with its screw, the collar, the drum, the dog ring, the idler pin, the finger, the bushing)
need 100 % infill and 5 walls, set on those objects; the print sheet marks them. The drum shaft stands on its far
end with an 8 mm brim (the 45 degree screw needs no support). The print sheet has the final word for each part.

Hole compensation is a process setting in Bambu Studio, "X-Y hole compensation" (Process, Quality tab; the name may
move between versions). It is saved with each project, so check it on every plate.

PPA-CF (risk plate 2 and the loaded base parts): hardened steel nozzle only (CF wears a brass nozzle quickly).
Dry the spool first (about 80 C for 8 hours in a filament dryer, or the printer's own drying if it has one; it
absorbs water and prints weak and stringy otherwise). Use the Bambu PPA-CF profile for temperatures. Print with the
room ventilated, and wear a dust mask when sanding or trimming CF parts.

Order: dart fit coupon first (about 3 hours, checks every fit and the motor pocket), then the base fit coupon
(`base/pack/fit_coupon/coupon_plate_1.3mf`, PLA) and the two base risk coupon plates (below, test stage 0), then the dart plates, then the base once the coupons pass and the wiper and spring numbers
are in (section 1, order of work).

## Day-one risk coupons (print before any big part)

Two plates from the base print pack with small test pieces of the riskiest features. They were made for the D50
base; D51 still uses these features: printed contact, bearing seats (693ZZ, CSK20PP; the 608 seat is no longer used), heat-set inserts and nut
traps, key rib, gear meshes, shear pin. Skip the swing splitter, dog clutch and slip clutch tests (D51 has none of
those parts). Do not print the big base parts until the coupons D51 uses pass.

Plates: `base/pack/coupons/risk_plate_1_PLA.3mf` (PLA, 24 pieces) and `risk_plate_2_PPA-CF.3mf` (PPA-CF, 26 pieces). Each
piece is also there on its own (`base/pack/coupons/rcN_*.stl`) for a reprint. A printable copy of the test sheet is
`base/pack/coupons/COUPON_TEST.pdf`. The coupons need a few bought parts (MEASURE_LIST C21): M3 screws and a jam
nut, heat-set inserts, one each of F693ZZ and 693ZZ, a CSK20PP (no 608: skip its seat).
Take the CSK20PP and bearings back out of the coupons after testing: they go into the base.

If a coupon fails: write down which test and what you saw, and do not change the CAD yourself. The sheet names the
design numbers to change; give the result to a Claude Code session in the repo and ask it to change them and re-run
the coupons (in `base/`: `../kedge/.venv/bin/python -m tools.risk_coupon`, after `bash kedge/setup_mac.sh` once from the repo
root).
Then reprint only that piece from its `rcN_*.stl`.

@imageglob base/pack/coupons/*.png Risk coupon plate

@includeglob base/pack/coupons/COUPON_TEST.md first

### Base fit coupon

@imageglob base/pack/fit_coupon/*.png Base fit coupon plate

@include base/pack/fit_coupon/COUPON.md

## Dart prints

@printlist dart

## Base prints

The D51 print pack comes from the base pipeline (`base/out/d51/pack`: PRINT_SHEET.pdf, the plates in
`plates/plate_<n>_<material>.3mf`, print_report.json, and `grappstar_d51_print_pack.zip` with every STL by
material). It holds every part already in print orientation, the plates as 3MF, and the material for each part.

@printlist base

Before printing the base:

1. The wiper and spring numbers are in params.py, and the D51 base pipeline (`bash run_all.sh d51 out/d51` in
   `base/`) and the physics were re-run (section 14, "After you measure"); the audit reads CLEAN.
2. Print one test part from the pack in PPA-CF and check the 693ZZ drops into the reel idler's seat with a firm thumb press, and an
   M3 heat-set insert sets straight. Keep hole compensation at 0 for base parts: base fits are
   tuned in the CAD through the coupons, not in the slicer.
3. PPA-CF: as in the PPA-CF paragraph and the settings table at the top of this section.
