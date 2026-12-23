# Sizes nobody has measured, and which print plate waits for them

Addition to `ATTACK_LAUNCHER.md`, for one common rebuild. "Hand 5" = plate 5 of 7 by hand. MEASURED = by me in the print meshes. Program: `evidence/unmeasured.py`, `evidence/motor_room.py`.

| Part | The drawing assumes (file) | If it is wrong | Plates | One design for both? | Class |
|---|---|---|---|---|---|
| **One-way bearing, slot outside** | 6 wide, 1.5 deep (`cad/lib/bearings.py:35`). Maker: 3 wide | gear does not go on | hand 1, 6 | **Not by a narrow rib**, see below | MUST |
| **One-way bearing, slot in the hole** | 2.8 deep (`bearings.py:34`, `RIB_R` in `launch_d54.py`). Seller: 1.6 | axle and sleeve do not go in | hand 6, black 5 | **Yes:** a rib 1.4 tall fits both, with the same contact | MUST |
| **Jetson** | 103 long, and the rim is **exactly 103.00** (MEASURED; `winch.py:663` to `665`) | even the right size does not drop in | hand 2 (11 h 35) | yes: 104.6 between the rims | SHOULD |
| **Head of the M3 screws** | up to 5.5 wide, hole for it 6.1 (`cad/lib/fits.py`, `M3_HEAD_D`). No paper asks for it | round (pan) heads can be 6 mm wide: in a hole that prints 0.2 small they do not go down | nearly all, first hand 1 | yes: 6.6 where the wall allows it, or drill out with a 6.5 mm bit | SHOULD: measure one screw |
| **Brass insert** | hole 4.0 (`fits.py`, `M3_INSERT_D`). "M3 x 4 x 5" can mean 4 or 5 mm thick | 5 thick: splits the wall, can be drilled wider. 4.0 or less: drops in, no cure | hand 2, 5, 7, black 5 | 4.0 is the careful choice: a hole can be made wider, not narrower | measure one before hand 7 |
| **Computer board** (ESP32-S3) | 25.4 x 62.9, 69.2 with the aerial (`_frame_ebay.py:32`). `ELECTRONICS_BUILD.md` says "any variant works" | copies are often wider and shorter: loose in the box, USB opening in the wrong place | motor side 4 | not checked | SHOULD: measure length, width, middle of the USB sockets before that plate |
| **Motor driver** | 50 x 50, holes 40 apart, heat sink 22 high (24 free) (`_frame_ebay.py:34`) | does not sit on its pins | motor side 4 | cable tie | measure with the board above |
| **Wiper motor** | all from the background of a photo (`spec/params.py`, `MOTOR`) | cover, disc, ring change, as planned. Apart from the cover, no fixed printed part is nearer than 25 mm to the guessed motor (MEASURED) | only "after motor photos" and black 6 | done right already | no action |
| **Springs** | 16 wide, 165 long, wire 1.37 (`params.py`, `SPRING`); the older `cad/lib/springs.py:13` says 2.0 | no harm: slot 6.6 wide, pin 8, loop at least 12 inside in both cases; 18 mm between two springs side by side | none | done right already | no action |
| **Line** | 1.0 mm (`params.py`, `LINE`) | over 1.2 mm: less than 9 m go on | hand 1 | yes, shorter line | no action |

## Why a narrow rib in a wide slot is not a solution

A 2.6 mm rib in a 6 mm slot has 3.4 mm of play. CALCULATED: that is 8.5 degrees of the big gear and **7.4 mm of the sled**. After every push of the hand crank the sled can fall back that far before the brake holds, with up to 0.76 J (three springs), onto a rib that was sized for a steady push. With the motor, one step of the program is 17 degrees at the drive gear, and 13 of them would be lost.

So: **two files, chosen by the ruler**, or a **separate key**, printed in two widths, in a pocket of the gear. The gear's wall around the bearing is only 4.35 mm thick outside the teeth, so the pocket may be about 2 mm deep.

## The winch parts of plate 1

No change needed. They go together with outlines up to 0.10 mm fat on each face and bind at 0.15.

## Six measurements that settle all of this (ten minutes, before the rebuild)

1. Bearing: width of the slot outside, depth of the slot in the hole.
2. One screw: width of its head.
3. One brass insert: thickness and length.
4. Jetson: length and width of its board or case at the bottom.
5. Computer board: length, width, where the USB sockets are.
6. Motor driver: distance of its holes, height of the heat sink.

**Not checked:** the older parts of `base/cad` that this build leaves out, the rover, and all electrical guesses (currents, the driver's signal). Those change numbers in the program, not a print.
