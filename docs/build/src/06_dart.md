# 6. Dart build

The dart is the KEDGE v37. It is built from three documents:

- **KEDGE v37 run sheet** (`kedge/pack_v38/KEDGE_round10_run_sheet.pdf`, a separate PDF: print it alongside this guide): the fit
  coupon, printing, every assembly step in order, taking it apart, the wire cut list, first power-up, motor direction
  test.
- **`docs/build/ELECTRONICS_BUILD.md`** (also as PDF): soldering skills, the pad to pad wiring table, a meter check
  after every group of wires, flashing, first power-on, bench tests with pass numbers, charging, troubleshooting. Its
  section 4 is the dart.
- **`firmware/dart/BENCH_TEST.md`** (below): the bench checks for the firmware.

LEFT is your left when the dart's NOSE POINTS AT YOU. "Seen from the LEFT" means the nose is on your right.

## Order of work

1. Print the two fit test files (`1_dart_fit_test_PLA`, `1_dart_fit_test_soft_pieces_TPU`) and find your notch numbers (the fit test sheet, short form in run sheet section 0). The motor gauge
   first: it says whether the two right-angle motors fit. The same print also has the small tools, among them the two tray racks for soldering.
2. The test build in PLA (`3_dart_test_build_PLA`, everything hard on one plate, and `3_dart_soft_parts_TPU`): put the whole dart together once without electronics.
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

@include firmware/dart/WIRING.md

@image docs/build/electronics/dart_v37.png Dart wiring (numbers match the cut list). To zoom in, open docs/build/electronics/dart_v37.svg on a screen.

### Dart wire cut list

@csv kedge/pack_v38/wire_cut_list.csv

## Dart bench tests

@include firmware/dart/BENCH_TEST.md
