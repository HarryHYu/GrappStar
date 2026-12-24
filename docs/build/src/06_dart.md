# 6. Dart build

The dart is the KEDGE v37. It is built from three documents:

- **The run sheet** (`kedge/pack_v38/KEDGE_round10_run_sheet.pdf`, a separate PDF: print it alongside this guide): printing, every assembly step
  in order, taking it apart, the wire cut list, first power-up, motor direction test. It is the newest one and the steps here have its numbers. The plastic dart that is
  printed already is the version before: what is different on it stands in `ELECTRONICS_BUILD.pdf` section 4.0 ("which body do you have?").
- **`docs/build/ELECTRONICS_BUILD.md`** (also as PDF): soldering skills, the pad to pad wiring table, a meter check
  after every group of wires, flashing, first power-on, bench tests with pass numbers, charging, troubleshooting. Its
  section 4 is the dart.
- **`firmware/dart/BENCH_TEST.md`** (below): the bench checks for the firmware.

LEFT is your left when the dart's NOSE POINTS AT YOU. "Seen from the LEFT" means the nose is on your right.

## Order of work

1. The test build in PLA (`3_dart_test_build_PLA`, everything hard on one plate, printed already, and `3_dart_soft_parts_TPU`): put the whole dart together once without electronics and
   take the three photos of the dart evening (the sheet `docs/build/dart_one_evening/DART_ONE_EVENING.pdf`), one word with each: tight, good or loose. No measuring: only if a photo is not enough you are asked for one of the five sizes at a time. This plastic body gets only its two small motors and **never a battery cell**. Steps 3 to 9 are for the next body.
2. Parts do not fit? Only then print the two fit test files (`1_dart_fit_test_PLA`, `1_dart_fit_test_soft_pieces_TPU`) and find your notch numbers (the fit test sheet, short form in run sheet section 0). The motor
   gauge first: it says whether the two right-angle motors fit.
3. Flash the bare XIAO (section 8.2 of this guide), set the MP1584 to 5.04 V, prepare the motors (electronics guide, steps D1 to D5).
4. The frame: brass inserts (run sheet section 3), then the battery contacts with their wires and the battery board, both right-angle motors, sockets and capacitor
   (its steps 4.1 to 4.5, electronics guide step D6). **No battery cells yet.**
5. Wire both decks on the bench, held apart by the tray racks: the lower deck's own ends first, then the upper deck (run sheet step 4.6, electronics guide
   steps D7 to D10). Meter check, then power them once on the bench supply (D11).
6. Only now the two battery cells, each with a ring of Kapton round its button, their soft clamps and the voltage check (4.7, 4.8). From here on the 3-pin socket and the battery board are live: tape over them,
   loop plug out. Then both decks slide in from the tail together and the last joints are made (4.9, 4.10).
7. **First power in the dart and the direction test of the two right-angle motors (4.11), then the flat sides of the motor stubs (4.12): lid, covers and tail cover are still
   off**, nothing is on the motor shafts. Then the two round shafts and the drills, their wires pulled in and soldered from above (4.13 to 4.15).
8. Then close it: lid, covers, line, tail cover, leg (one pod cap at a time comes off for it and goes back on), nose (4.16 to 4.22).
9. The rest of `BENCH_TEST.md` (below), then the pull test of the line and the drill bite test (run sheet section 9).

Power loop plug OUT before any wire moves, before USB goes in, and whenever the dart is not being tested.

## Dart wiring (pin map)

@include firmware/dart/WIRING.md without Why these pins (for whoever changes them)

The wiring in five parts (the numbers match the cut list). The whole drawing on one sheet, to zoom in on a screen: `docs/build/electronics/dart_v37.svg`.

@image docs/build/electronics/dart_v37_a.png Part A: cells, battery board and the two white sockets

@image docs/build/electronics/dart_v37_b.png Part B: motor supply and grounds

@image docs/build/electronics/dart_v37_c.png Part C: 5 volts and video

@image docs/build/electronics/dart_v37_d.png Part D: 3.3 volts and the two sensors

@image docs/build/electronics/dart_v37_e.png Part E: orders to the motor drivers, and the motors

### Dart wire cut list

Which way each wire runs inside the dart: the run sheet and the 3D wire guide show it.

@csv kedge/pack_v38/wire_cut_list.csv without route

## Dart bench tests

@include firmware/dart/BENCH_TEST.md
