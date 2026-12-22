# 6. Dart build

The dart is the KEDGE v37. It is built from three documents:

- **KEDGE v37 run sheet** (`kedge/pack_v37/KEDGE_v37_run_sheet.pdf`, a separate PDF: print it alongside this guide): the fit
  coupon, printing, every assembly step in order, taking it apart, the wire cut list, first power-up, motor direction
  test.
- **`docs/build/ELECTRONICS_BUILD.md`** (also as PDF): soldering skills, the pad to pad wiring table, a meter check
  after every group of wires, flashing, first power-on, bench tests with pass numbers, charging, troubleshooting. Its
  section 4 is the dart.
- **`firmware/dart/BENCH_TEST.md`** (below): the bench checks for the firmware.

LEFT is your left when the dart's NOSE POINTS AT YOU. "Seen from the LEFT" means the nose is on your right.

## Order of work

1. Print the two coupon plates (0 in PLA, 0b in TPU) and find your notch numbers (run sheet section 1). The motor gauge
   first: it says whether the two right-angle motors fit.
2. PLA fit test (plates T and U, plate D in TPU): put the whole dart together once without electronics.
3. Flash the bare XIAO (section 8.2 of this guide), set the MP1584 to 5.04 V, prepare the motors.
4. Wire both decks on the bench as one piece (electronics guide, steps D6 to D10), with the meter checks.
5. The frame: inserts, contacts, motors, cells, sockets (run sheet section 4), then both decks slide in from the tail and the
   last joints are made.
6. First power-up and the motor direction test, with nothing on the motor shafts.
7. Couplers, pods, leg, covers, line, nose (run sheet section 4).
8. `BENCH_TEST.md` (below), then the pull test of the line and the drill bite test (run sheet section 9).

Power loop plug OUT before any wire moves, before USB goes in, and whenever the dart is not being tested.

## Dart wiring (pin map)

@include firmware/dart/WIRING.md

@image docs/build/electronics/dart_v37.png Dart wiring (numbers match the cut list). To zoom in, open docs/build/electronics/dart_v37.svg on a screen.

### Dart wire cut list

@csv kedge/pack_v37/wire_cut_list.csv

## Dart bench tests

@include firmware/dart/BENCH_TEST.md
