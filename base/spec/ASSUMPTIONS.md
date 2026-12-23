# What the base assumes

One page with every number that was guessed and not measured. Each line says what it is, what was guessed, how sure the guess is,
what happens if it is wrong, and how to check it in about a minute. Sorted by how much it matters. When you have a number, write
it in the last column or just send it: one table is changed (`base/spec/params.py`) and all the parts that depend on it are made
again.

**How sure:** *sure* = from a data sheet or measured by you. *fair* = from photos or from parts of the same kind. *guess* = nobody knows yet.

## 1. The wiper motor

Only four parts touch your motor: the printed cover, the drive disc, the loose ring and the shaft (stage 2). Everything else stays as it is,
whatever comes out here.

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| Size of the round silver gearbox, where its screw ears and the pin of the white wheel are | 71.4 mm across, three ears, holes 3.2 mm | guess, read from the background of a photo | the cover does not fit | stage 0: two photos with the printed card, a script does the rest |
| The three screws of the old steel cover | you still have them, about 3 mm thick | guess, the photos show empty holes | three of your M3 x 8 hold the new cover, from above or from below. The drawing knows both ways | stage 0, "Send back" |
| How deep the white wheel lies under the rim, and is its top flat | 7.0 mm, flat | guess | the disc rubs or does not reach, the cover does not close | stage 0, three depths with the caliper |
| Is the bent steel pin still on the wheel, off its middle | yes, 5.5 mm thick, 13.7 mm from the middle | fair | without it four screws in the nylon carry the pull. They can: 17 times what is needed | look |
| Strength of the wheel when it is held still | 6 N m at 12 V (range 4.5 to 12) | guess | three springs need 2.4 to 2.8 N m, two springs 1.6 to 1.9. Weaker than 3.5: use two springs, and another pair of gears (14 and 46 teeth instead of 16 and 44) takes 16 % off | stage 2: arm on a kitchen scale, 3 kg must hold |
| Speed of the wheel | 45 turns a minute | guess | the draw takes longer or shorter than a minute, nothing else | stage 2: count the turns in 30 s |
| Current when held still, and when running free | 12 A and 1.5 A | guess | the program stops the draw too early (it stops at 8 A) | the screen shows it, firmware/base/CALIBRATION.md |
| The gearbox holds still when the motor is off | yes | fair, all wiper motors do | the line would pull itself out; the drawn sled is safe either way, it has its own one-way bearing | stage 2: try to turn the shaft by hand |

## 2. The springs

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| How many you have | 2 for certain, a 3rd perhaps | fair | with 2 the dart flies 3.5 m instead of 4.8, with 1 it flies 1.7 m. All parts are the same. With 2 the winch may pull only 27 N at 2 m (3: 41 N) | count |
| How hard they are | 4 N to open them, then 11.4 N for every 10 cm | fair, from the maker's list (38.4 N at 302 mm); corrected on 23 December, it was 7 N and 12.5 N | 10 % harder: about 5 % more speed, 10 % more distance, 10 % more load. There is room for 60 % more | hang 1, 2 and 3 kg on one spring, measure its length each time |
| Length without load, thickness | 165 mm, 16 mm | sure, from the shop's page | the pins sit 1 or 2 mm off, no harm up to 5 mm | tape measure |
| How far they may be pulled | 265 mm. The maker allows 302 mm and 38 N; the design uses 34 N | sure | they get tired after some thousand shots, not after a hundred | look for a spring that stays longer |

## 3. Screws, inserts, bearings

You buy nothing. There is one screw (M3 x 8) and one insert (M3, brass, melted into the plastic) in the whole base.

<!-- hardware:begin -->
| Stage | New screws M3 x 8 | New brass inserts |
|---|---|---|
| 1 fit test | 0 | 1 |
| 2 motor | 7 | 3 |
| 3 winch by hand | 3 | 0 |
| 4 launcher | 26 | 12 |
| 5 all together | 21 | 4 |
| **The whole base** | **57** | **20** |
| The dart | 5 | 7 |
| The dart's own fit test | 0 | 6 |
| You have | not counted yet | 40 |

Two parts are printed twice, first in PLA to try, then in PPA-CF to stay: the motor's cover (3 inserts) and the yoke (4). The table counts their inserts once: pull them out of the PLA part with the hot iron and use them again. With new ones the base needs 27. So 7 inserts are left over, or 0 with new ones. The base may never use more than 27: the build stops with an error if it does.

If the old screws of the motor's cover are gone, three more M3 x 8 hold it: 60 screws.
<!-- hardware:end -->

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| Number of M3 x 8 screws you have | enough | guess | the places marked "no load" work with a cable tie or a drop of glue for the start | count, stage 1 asks for it |
| Hole for the brass inserts ("M3 x 4 x 5" can mean two kinds) | 4.0 mm wide, for an insert up to 5 mm long | guess | the insert drops in, or splits the plastic: the hole becomes 4.3 or 4.6 mm, in the dart too | stage 1, test 6: three holes, and measure one insert |
| M3 screws hold straight in printed plastic, in a 2.6 mm hole | 300 N each, about 30 kg | fair | the hole becomes 2.5 or 2.7 mm | stage 1, test 7 |
| The one-way bearings: 47 mm outside, 20 mm hole, 14 mm wide | as said | sure, the name of the type | the bearing does not go in | stage 1, tests 4 and 5 |
| Their slots: outside 3 or 6 mm wide and 1.5 deep, inside 6 mm wide and 1.6 deep or more | both kinds fit (D69), nothing to measure | good: the maker's sheet says 3 x 1.5 and DIN 6885 sheet 3, another brand may have 6 | a slot between 3 and 6 mm: the narrow nose goes in with more play; a slot less deep: the key or the rib has to be scraped | stage 1, tests 4 and 5 |
| What a one-way bearing carries | far more than here (4.6 of about 80 N m) | sure | | |

## 4. The dart and its line

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| Mass of the dart, ready to fly | 254.7 g | fair, from the drawing of the dart (v37) | 10 g more: 2 % less distance | kitchen scale |
| The line | braided, 1 mm thick, holds 60 kg | fair | thicker than 1.2 mm: 9 m do not fit well on the drum, a loose loop climbs over its rim | caliper; weigh a loop with a luggage scale |
| How easily the free drum turns | the line starts to pull off at about 60 g | guess, depends on the two soft fingers | too easy: loops of loose line after the landing. Too hard: 1 N more costs 2 m of distance | stage 3, test 2 |
| How much line lies loose after a shot | 1 m with three springs | guess | the winch needs some seconds more | look after the first shots |
| What pulls the dart out of the ground | unknown. The base pulls 50 N at most (5 kg) | guess | the dart comes out sooner: less pulling force | pull test of the dart |

## 5. The rover

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| Free flat place on it | 24 cm long and 28 cm wide for the base, 8 cm more behind for the drum, and nothing high in the 18 cm in front of it, where the rail sticks out | guess | the deck gets another outline | tape measure |
| Height of that place over the ground | 15 cm | guess | on the floor the dart flies 10 cm less far, that is all | tape measure |
| Thickness of the rover's plate, bolts | the same M3 x 8 screws: their heads sink into the deck and 5 mm comes out below, enough for a plastic plate of 5 mm or more (2.5 mm hole) or thin metal with a nut under it | worked out | wood screws or cable ties through the same holes | look |
| Which way is forward | the launcher throws over the front edge of the rover | guess | turn the base, the holes are its own drill guide | look |
| How slippery the floor is, for the tests without a board | friction 0.3, like wood on a smooth floor. Then 2 kg on the deck hold the launcher for one spring, 4 kg for two, 6 kg for three | fair, worked out in `base/physics/kick.py` | it slides a few cm back or its rear end hops: more weight | first shots, look from the side |
| Does it tip the rover | the shot does not (a wheel hops less than 1 cm). **The rope can:** it pulls 40 cm above the deck. A 5 kg rover with 30 cm between its axles tips onto its nose at about 27 N, a 10 kg one at 40 N (`docs/rover/ROVER_FIT.md`) | worked out, the rover is not known | pull limit two thirds of the tipping pull; launcher so that the balance point is midway between the axles; two sticks 20 cm ahead of the front wheels | tipping test by hand with a luggage scale, before the winch ever pulls |

## 6. The boards

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| Computer board (ESP32-S3 DevKitC) | 63 x 25.4 mm | sure, maker's drawing | a new box | caliper |
| Motor driver (BTS7960, with the big heat sink) | 50 x 50 mm, holes 40 x 40 mm apart, heat sink 22 mm high | fair, many makers | a new box | caliper |
| Small board with the resistors | 55 x 31 x 1.6 mm | guess, you cut it | file it to fit, or a cable tie | caliper |
| Jetson | 103 x 90.5 mm, 35 mm high | fair, maker's drawing | the rim on the deck is made wider | caliper |
| The motor driver's own current signal | 1 A in 8500, with your 680 ohm resistor | guess, differs from board to board | the pull on the screen is wrong | firmware/base/CALIBRATION.md, 2 |
| Battery | 3 cells, 5200 mAh, a 20 A fuse in the motor wire | sure | | |

## 7. The printing

| What it is | Guess | How sure | If it is wrong | Check |
|---|---|---|---|---|
| Gaps between parts | 0.20 mm a side where something slides, 0.25 where it turns, 0.15 round steel | guess for your printer | everything too tight or too loose. ONE table (`base/cad/lib/fits.py`) is changed and all parts are made again | stage 1: the whole test is about this |
| Strength of PPA-CF along the layers, across them | 60 and 30 N per mm2 for one strong pull; 25 and 15 for many | fair, half of the data sheet | wet filament loses a third: dry it | stage 2, arm test; look for white lines |
| Strength of PLA along the layers, across them | 40 and 15 N per mm2 | fair | the loads on PLA parts stay under half of it | look for white lines round the two bridges on the deck |
| Strength of the bits of filament that act as a fuse | two of them break between 2.7 and 3.9 N m on the motor shaft; three springs need 1.8, with dry gears up to 2.2 (47 to 81 percent) | guess | too weak: they break while drawing. New ones every 10 shots with three springs. If they still break, put in the third one, there is a hole for it | stage 2, last test |
| TPU for the bumpers and the soft fingers | about as hard as a car tyre (95 A) | fair | softer: the sled hits harder | press it with a finger nail |
| Friction of the sled in the rail | 0.30 | guess | 0.20 or 0.40 hardly changes the speed | stage 4, test 1: it falls by its own weight |

## 8. What it costs in filament and time

Everything is printed with 100 % infill. The times come from a slicer with careful speeds; your printer is probably faster.

<!-- plates:begin -->
| Stage | PLA | PPA-CF | TPU | Time on the printer |
|---|---|---|---|---|
| 1 fit test | 122 g | 45 g |  | 6 h, 2 plates |
| 2 motor | 494 g | 180 g |  | 19 h, 5 plates |
| 3 winch by hand | 346 g | 179 g | 5 g | 17 h, 4 plates |
| 4 launcher | 2536 g | 446 g | 46 g | 87 h, 8 plates |
| 5 all together | 945 g | 42 g |  | 26 h, 5 plates |
| **Everything** | **4.4 kg** | **892 g** | **51 g** | **156 h** |
<!-- plates:end -->

If you want to save plastic, these plates may be lighter. They carry little for their size, and the slicer still puts solid walls round every hole.

<!-- light:begin -->
| Plate | 100 % infill | 30 % infill, pattern "cubic" | Weakest place at 30 % |
|---|---|---|---|
| 4a_deck_big | 564 g, 10 h 15 min | 6 walls: 300 g, 6 h 55 min | holds 1.9 times the load |
| 4b_rails | 559 g, 18 h 05 min | 6 walls: 451 g, 15 h 00 min | holds 3.7 times the load |
| 4c_deck_small_and_tools (only the small deck tile is lighter) | 499 g, 10 h 55 min | 6 walls: 439 g, 10 h 10 min | holds 2.3 times the load |

Either works; the lower one saves 0.4 kg and 7 hours.
<!-- light:end -->

Everything else stays at 100 %: all PPA-CF and TPU parts, the gears, the sled, the yoke, axles, sleeve and pins, the motor plate, the gear stand (its post carries both gears when the filament fuse breaks), the winch
frame, the red bar, the crank and the dummy (its weight counts). The electronics box and its lid have such thin walls that 30 % would save only 26 g. Not the pattern "gyroid": it saves the same plastic but prints longer
than 100 %.

## 9. Numbers worked out from these guesses

| | 1 spring | 2 springs | 3 springs |
|---|---|---|---|
| Energy in the springs, drawn | 5 J | 10 J | 15 J |
| Speed of the dart | 3.9 m/s | 6.1 m/s | 7.3 m/s |
| Distance from the rover (deck 15 cm over the ground), line on | 1.7 m | 3.5 m | 4.8 m |
| Distance without the line | 1.9 m | 4.1 m | 5.5 m |
| Motor needs, at the white wheel | 0.7 N m | 1.3 to 1.6 N m | 2.0 to 2.3 N m |
| Force on the hand crank | 12 N | 24 N | 36 N |
