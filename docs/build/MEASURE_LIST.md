# What to measure or read

Everything that is still a guess and that only you can measure, in the order in which you meet it. The page `base/spec/ASSUMPTIONS.md` says what was guessed
instead and what happens if a guess is wrong. Write the numbers into `MEASURE_RESULTS.pdf` or just send them.

Photo rule: for a caliper reading, take a photo with the caliper on the part and the number visible.

## A. Wiper motor

| Item | How | Used for |
|---|---|---|
| A1 Photos of the open gearbox with the measuring card, three depths | `base/stages/0_measuring_card` | the printed cover and the disc on the white wheel |
| A2 Strength when it is held still | `base/stages/2_motor`, test 2: kilograms on the kitchen scale, three times | two or three springs, size of the small gear |
| A3 Turns in 30 seconds, both ways | `base/stages/2_motor`, test 1 | how long a draw takes |
| A4 Does it hold with the battery off | `base/stages/2_motor`, test 3: how far the end of the arm moves by hand | the whole base relies on it |
| A5 Current while it runs free | `firmware/base/CALIBRATION.md` section 2, note the meter's number too | the program's limits |

## B. Launch springs

| Item | How | Used for |
|---|---|---|
| B1 How many you have | count | how far it can shoot |
| B2 Strength | safety glasses on. Length from hook to hook without a load, then with 1, 2 and 3 kg of water bottles hung on ONE spring. Not more than 3.5 kg. Each spring once | speed and distance |
| B3 Thickness of the wire and of the spring | caliper | the pins the springs sit on |

## C. Is it in the box (nothing has to be bought)

| Item | What it is | Used for |
|---|---|---|
| C1 M3 x 8 screws | count them: 57 for the base (60 if the old screws of the wiper motor's cover are gone), 5 for the dart, 11 to fix the launcher on the rover (73 in all) | everything |
| C2 Two one-way bearings CSK20PP | steel rings, 47 mm outside, 20 mm hole | base, stages 1 and 4 |
| C3 M3 brass inserts | count them: 19 for the base, 7 again in its strong parts, 7 for the dart, 5 again in its strong frame (1 for the base's small fit test, 6 for the dart's, if you print them). Pull them out of the plain parts if they run short. How wide and how long is one? | everything |
| C7 Resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k; a 1 uF capacitor | small parts with coloured rings, meter each on ohms | base electronics |
| C8 Fuse holder for a wire, with a 1 A fuse | | video receiver on the rover |
| C9 Round power plug 5.5 x 2.5 mm with two wires | the same size as the plug of the Jetson's own supply | Jetson on the battery |
| C10 Yellow video cable | | video receiver to the USB stick |
| C11 USB cable that carries data for each board | the Mac shows a port when it is plugged in | flashing |

## D. Labels to read

| Item | Where | Why |
|---|---|---|
| D1 Voltage the video receiver (RC832) accepts | sticker on the receiver | it gets 9.9 to 12.6 V from the battery |
| D2 Voltage the Jetson accepts | sticker on its own supply, and the page of the maker | the same |
| D3 Voltage the dart's video transmitter accepts | its data sheet or shop page | it gets 5 V |
| D4 Marking on the INA219 board (dart) | the biggest resistor must say R100 | the program counts with it |
| D5 Resistor on the motor driver board (BTS7960) | meter, battery out: `docs/build/ELECTRONICS_BUILD.md` step B4 | current scale |

## E. Rover

| Item | How | Used for |
|---|---|---|
| E1 Free flat place | tape measure: 24 cm long, 28 cm wide, 8 cm more behind it, nothing high in the 18 cm in front | the base's deck |
| E2 Height of that place over the ground | tape measure | distance of the shot, where the camera looks |
| E3 Weight of the rover | bathroom scale | does the pull move it |

## G. On the bench and in the garden

| Item | How | Used for |
|---|---|---|
| G1 Current scale of the base | `firmware/base/CALIBRATION.md` section 2 | everything that is worked out from the current |
| G2 Battery voltage on the screen against the meter | `firmware/base/BENCH_TEST.md` part 1, step 3 | the program's battery limits |
| G3 Friction and cam of the assembled base | `firmware/base/CALIBRATION.md` section 3b | the count of the draw |
| G4 Highest current and time of a draw, with one, two and three springs | `firmware/base/BENCH_TEST.md` part 2, C | the limit of the draw |
| G5 Loose line at the shot and after the landing | look, and a tape measure | the gentle wind-in while the dart drills |
| G6 Distance of the shots, for each number of springs | tape measure, three shots each | the shot table of the Jetson |
| G9 Pull on the line | luggage scale and a bungee cord or strong rubber bands: `firmware/base/CALIBRATION.md` section 4 | the tow limit. Without it the Jetson refuses to tow |
| G10 The dart's motors: currents and times | `firmware/dart/BENCH_TEST.md` steps 3 to 5, 7 and 9 | the program of the dart |
| G11 Do the pods hold when they are pushed | `firmware/dart/BENCH_TEST.md` step 3b | landings |
| G12 How hard the dart holds in your soil | `kedge/DART_PULLTEST.md` test 2 | the tow limit: 80 % of the lowest pull that moved it |
| G13 Delay of the dart's video | `jetson/README.md` section 12, step 1 | landing spot from the video |

## When you have numbers

Send them, or ask a Claude Code session in the repository to enter them. By hand:

1. Motor photos and springs: `base/spec/params.py`, then `bash base/run_all.sh d51`, then `python3 firmware/base/tools/gen_params.py`, and flash the base again.
2. The base's own calibration (G1 to G4, G9) stays in the board. Nothing to enter.
3. The dart's numbers (G10): `struct Tuning` in `firmware/dart/kedge_dart/kedge_logic.h`, BENCH_TEST.md step 10.
4. The Jetson's numbers (G6, G13): `jetson/README.md` sections 6 and 12.
