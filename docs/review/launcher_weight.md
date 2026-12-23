# Where the launcher's mass is and what can be saved

State 23 Dec 2026, base D59, weaker springs (D61) where marked. **Everything here is calculated. Nothing of this version has been printed, weighed, pulled or fired.** Grams and hours come from the slicer (PrusaSlicer 2.7.2, the repository's own settings, one part at a time). "Factor" = what the part holds divided by its load; the project's own minimum is 1.5.

## 0. The answer in short

| | Launcher on the rover, without battery and computer | Pull it needs by itself, 30 degrees, freely rolling wheels (0.673 x weight) |
|---|---|---|
| Now, everything 100 % | 5.80 kg | 38 N |
| A: slicer settings only | **5.08 kg** (-0.72 kg, -12 h of printing) | 34 N |
| A + B: small changes of shape | 4.90 kg | 32 N |
| C1: same machine, screwed straight to the rover, no deck, no box | about 4.6 kg | 30 N |
| C2: new layout, the winch draws the sled, same wiper motor | about 3.2 kg | 21 N |
| C3: C2 with a small bought worm motor | about 2.2 kg | 14 N |

- The holding force of the dart is about 49 N at best (simulated). Saving mass helps, but settings and pockets alone will not make this a light machine.
- **One part is 22 % of the machine: the wiper motor**, 1.28 kg in shop lists, 1.1 kg assumed in the repository, not weighed. The motor alone is more than twice the whole 543 g launcher it is compared with. That mass can't be reached with this motor.
- A costs nothing and must be decided **before the first plate is printed**. The big deck tile is file 1 of 6 of the first set.
- One correction goes the other way: **the lighter side plates that the project already allows are too weak for three springs** (part 3).

### Loads used, and the new spring numbers

I calculated with the old loads: 560 N when the sled hits the soft rings, three springs 120 N, fuse pins 10.16 N m. The new spring numbers (102.5 N, 3.92 N m, 360 to 500 N at the rings) are lower, so most results are on the careful side. **Not all:** if the soft plastic is stiffer in a fast blow the rings may see 640 N. That is 14 % more than I used. So every factor for the sled's stop is given twice, at 560 and at 640 N. The winch and fuse cases don't change.

## 1. Where the mass is now

| Group | kg | Remark |
|---|---|---|
| Printed parts | 3.90 | 2.99 PLA, 0.86 PPA-CF, 0.05 TPU (`base/out/d51/BOM.md`) |
| Wiper motor | 1.28 | shop lists [1.28](https://www.robotistan.com/12v-55-rpm-windscreen-wiper-motor), [1.30](https://www.directindustry.com/prod/oslv-italia/product-38050-2688954.html), [1.31](https://directindustry.com/prod/chiaphua-components/product-61070-575147.html); repository assumes 1.1; **weigh it** |
| Two one-way bearings | 0.24 | shop lists [109](https://www.123bearing.com/bearing-housing/needle-roller-bearing/drawn-cup-roller-clutch/csk20-pp) to [113 g](https://www.bearingrevolution.co.uk/csk-20-pp-c3_-one-way-clutch-bearing-with-a-20mm-bore-_-budget-range-34538) each, model of the rover study 120 g |
| Three springs | 0.16 | own sum |
| Motor driver, small computer, fuse, board | 0.11 | typical values |
| Wires | 0.08 | guess |
| Screws and inserts | 0.06 | counted |
| **Launcher** | **5.8** | with light or heavy bought parts 5.3 to 6.2 |
| Computer (Jetson) | 0.20 | **on the rover anyway** |
| Battery 3S 5200 mAh | 0.34 to 0.45 | **on the rover anyway**, not weighed |
| Dart | 0.255 | leaves with the shot |

So the "6 kg" holds 0.2 kg that the rover carries anyway. The battery was never in it.

The ten heaviest printed parts are 2.6 kg: big deck tile 558 g, front rail 331, gear stand 282, main gear 232, motor plate 224, rear rail 218, left side plate 216, right side plate 202, electronics box 173, big gear 155 to 160.

## 2. Table per part

Grams as sliced. A = what I recommend. B = extra on top of A. "stays" = must stay solid.

| Part | now, 100 % | 4 walls, 25 % gyroid | 6 walls, 30 % cubic | **A** | h saved | B, on top of A | Why |
|---|---|---|---|---|---|---|---|
| Deck, big tile | 558 | 266 | 297 | **297** (6 walls) | 3.3 | 204 (windows) | part 3 and 4 |
| Deck, small tile | 139 | 71 | 81 | **81** (6 walls) | 0.8 | about 62 (windows) | same |
| Front rail | 336 | 201 | about 252 | **252** (6 walls) | 2.1 | | the two stop ears |
| Rear rail | 222 | 156 | about 197 | **161** (4 walls) | 1.7 | | carries little when the bar over the gears is on |
| Side plate left | 218 | 120 | 138 | **about 154** (legs solid) | 0.9 | | the legs |
| Side plate right | 204 | 114 | 132 | **about 147** (legs solid) | 0.8 | | the legs |
| Main gear | 235 | 122 | 144 | **144** (6 walls) | 1.5 | | teeth are all wall |
| Three equal gears | 3 x 43.5 | 3 x 24 | 3 x 27.6 | **3 x 27.6** (6 walls) | 0.8 | | same |
| Motor plate | 226 | 117 | 139 | stays | | no | stub bends, gears move apart |
| Gear stand | 284 | 149 | about 173 | stays | | no | leans, posts |
| Winch frame | 131 | 93 | 117 | stays | | | only 13 g to win |
| Bar over the gears | 52 | 31 | 35 | stays | | | thin, 17 g, not calculated |
| Electronics box | 173 | 157 | | stays | | about 125 (floor 2 mm) | walls are thin already |
| Its lid | 56 | 43 | | stays | | about 41 (2 mm) | same |
| Big gear | 156 | 111 (6 walls) | 114 | stays | | | rack teeth and one-way bearing; brake of a drawn sled |
| Drive gear, drum, rings, levers, blocks | 123 | | | stays | | | small, loaded |
| Black set (PPA-CF) | 632 | | | stays | | | shafts, sled, yoke, pins: bending and threads |
| **Sum of the changes** | | | | **-0.72 kg** | **11.8 h** | **-0.17 kg** | |

"About" for the front rail, rear rail and gear stand at 6 walls: read off between two slices. For the side plates: the two halves were sliced apart. For the box, lid and small tile in B: hand sums.

More about infill, on the big tile: 15 % saves another 7 % of its mass, 40 % costs 10 % and is **slower than solid** (gyroid: 7.2 h at 15 %, 10.0 h at 25 %, 14.3 h at 40 %, solid 10.1 h). "Cubic" gives nearly the same grams as gyroid and is a quarter to a third faster. So: 30 % cubic, as the project already found.

## 3. A: what may be light, what may not

Method: small-cube bending model of each part, walls and closed layers solid, 30 % infill counted with a tenth of the stiffness. Checked on a bar (6.63 mm against 6.51 mm by formula) and on the gear stand (0.29/0.28/0.43 mm lean against 0.32/0.32/0.49 mm in `physics/stand_lean.py`). PLA: 40 MPa along the layers, 15 across them, as in the repository.

| Part and load | solid | 6 walls 30 % | 4 walls 30 % | with the rule below | Verdict |
|---|---|---|---|---|---|
| **Side plate, legs, sled hits the rings** (560 N) | 2.5 | 1.26 | **1.05** | legs solid: **1.74** | light only above the legs |
| the same at 640 N | 2.2 | 1.10 | **0.92** | 1.52 | |
| Front rail, root of the stop ears, 560 N | 2.9 | **1.8** | 1.28 | solid from 95 to 140 mm height: 2.4 | 6 walls |
| the same at 640 N | 2.6 | **1.57** | 1.12 | 2.1 | |
| Big deck tile, bridge pulled up, 560 / 640 N (screwed to a stiff plate) | 5.4 / 4.7 | **2.2 / 1.9** | | | yes |
| Big deck tile, motor plate's screws when the fuse breaks | 4.9 | 4.1 | | | yes |
| Gear stand, fuse breaks | 2.8 | 1.36 (25 %, 8 closed layers) | 1.02 (25 %) | | **stays solid** |
| Gear stand, lean at 50 N / fuse (limits 0.8 / 3.5 mm) | 0.43 / 2.1 | 0.64 / 3.1 | **0.87 / 4.1** | | **stays solid** |
| Motor plate: gears move apart when the fuse breaks | 1.6 mm | 2.3 mm | 2.8 mm | | **stays solid** |
| Three equal gears, tooth root | 1 | 1.09 x the stress | 1.17 x | | 6 walls: the repository's factor 1.7 becomes 1.56 |
| Rear rail, winch 50 N, bar over the gears fitted | above 20 | | about 10 | | 4 walls |

**The finding that matters: side plates.** Decision D55e, `physics/holds.py` and sheet 4 allow 4 walls and 30 % on both side plates and print "holds 2.8 times the load". `holds.py` checks the feet, the lugs and the square hole. **It never checks the legs.** There the sled's stop gives 38 MPa in the rear leg, just above the foot. That is a factor of 1.05, or 0.92 at 640 N. I also calculated the stop as a short blow on a plate that can swing: 1.05 becomes 1.18, so the picture stays. With one spring the light plates hold (2.0), with two they have 1.26 (old spring numbers).
Rule: legs solid. In Bambu Studio (from memory, try it first): right click on the side plate, "Add modifier", "Cube", push it over the foot and the three legs up to where the legs join the plate, set 100 % infill in it. Plate itself: 4 walls, 30 % cubic. If that is too fiddly: print both side plates solid, it costs 120 g.

**Rear rail:** this is only right with the bar over the three gears in place. Without that bar the tooth force bends the rail: solid factor 1.0 across the layers when the fuse breaks, light 0.5. The sheet should say: never run the winch without the bar.

**Main gear** (hand sums, fuse torque 10.16 N m): 185 N at the teeth, which are all wall at 6 walls. Web 6.5 mm with 2 mm closed skin: 1.2 MPa shear at 26 mm radius. Six sided hole: under 2 MPa. Checked with the cube model, one tooth carrying everything at fuse break: tooth 14.0 MPa at 6 walls, 13.6 solid, 16.4 at 4 walls; web 3.3 MPa. The repository allows 15 MPa in gear teeth for many pulls, so 6 walls, not 4.

**Inserts and screws:** the repository counts 480 N for an insert in 30 % infill, 600 N solid. The hardest pulled one here sees about 180 N. Fine. (`holds.py` gives 1.9 for the motor plate's inserts in a light deck when the fuse breaks, with 480 N.)

## 4. B: small changes of shape

All shapes were cut on the real meshes and calculated or sliced. Files: `light.py`, `bdesign.py`, `deckb.py`, `bgeo.py`, pictures `b_deck.png`, `b_side.png`, `b_geo.png`.

| Change | Grams on top of A | Result | Verdict |
|---|---|---|---|
| Windows in the big deck tile (under the box, under the computer, in the free rear corner; 9 mm stay round every screw) | -93 | sled's stop 1.8 at 560 N, 1.55 at 640 N; motor plate's screws 2.1; bridge gives 0.41 mm, solid tile 0.14 mm | yes, **only when screwed to a flat plate**. Loose on a table: not calculated |
| Windows in the small deck tile | about -19 | not calculated by itself | with the big one |
| Box floor 4.5 to 2 mm, lid 3 to 2 mm (the deck is right below) | about -63 | hand sum of mass only | yes |
| 4 mm pockets in the solid side plates | -45 against solid | factor 2.4 | worse than A, not both |
| Rear leg of the side plates 6 mm wider | +6 each | 4 walls 1.05 to 1.16, 6 walls 1.26 to 1.5: the stiffer leg takes more load | no |
| 4 mm pockets in the motor plate | -31 | gears move 3.6 mm apart at the fuse, solid 1.6 mm | **no** |
| 4 mm pockets in the gear stand | -22 | factor 2.8 falls to 1.35 | **no** |
| Rail walls 6 to 4 mm | 0 | same grams as the light print | no |
| Windows in the front rail's gate | about -15 | hand estimate | not worth it |

B is small because A already takes the plastic out of the same places, without any drawing work.

## 5. C: a flight weight version (sketch)

**C1, same machine, screwed straight to the rover.** Starts from A.

| Change | Grams |
|---|---|
| Both deck tiles go (297 + 81), two shoes with the bridges for the launcher's feet come (about 40 each) | -298 |
| Electronics box, lid and clamp go; the electronics share a box with the rover's computer | -230 |
| **Launcher** | **about 4.6 kg** |

Price: today the deck is what sets the distances between motor plate, gear stand and launcher feet. Without it the rover's plate must be flat and its holes right to about 0.3 mm. So the deck tile would be used once as a drilling template. For the first build I would keep the deck.

**C2, new layout.** The machine carries two drives: one for drawing the sled (main shaft, sleeve, two one-way bearings, big gear, drive gear, axle) and a gear row of about 0.6 kg to a winch at the rear. If the winch rope itself pulls the sled back to a latch, one drive is enough.

| Part | g | Part | g |
|---|---|---|---|
| Two rails, light | 413 | Motor as it is | 1280 |
| Two simple feet | 180 | Motor cover, disc, puck, shaft, small gear | 186 |
| Shoes on the rover | 80 | Smaller motor plate | 120 |
| Sled, yoke, pins, bumpers | 200 | One gear on the winch shaft | 100 |
| Latch and trigger | 55 | Springs, screws, wires | 256 |
| Winch frame, drum, shaft, brake | 278 | **Sum** | **about 3.15 kg** |

Sums: three springs 102.5 N (120 N before) on the drum's 21 to 29 mm radius: 2.2 to 3.5 N m. With 2.75 : 1 and 85 % that is 1.5 N m at the motor's wheel at most, less than today's draw. The rope is made for 75 N and the dart's rope post holds 2.5 times that, so at 120 N only 1.6: **the sled needs its own hook, not the dart's rope.** The latch must hold 120 N for hours and let go under load. Nothing of that is designed; it is a new machine with new tests, not a repair of this one.

**C3, C2 with a small worm motor** (type 5840, 12 turns a minute, [stall listed at 100 kg cm](https://www.RobotShop.com/products/5840-31zy-12v-12rpm-high-torque-worm-gear-motor) = 9.8 N m, [0.45 kg in one shop](https://ozrobotics.com/shop/brushed-high-torque-dc-worm-gear-reduction-motor-5840-31zy-dc-worm-gear-motor-12v-16rpm-1505-ratio/), probably with packaging). 3.5 N m to draw = 36 % of stall, 1.45 N m for 50 N of tow = 15 %. Rope speed about 3 cm/s, 4.4 m in about 2.5 minutes. About 0.98 kg less: **2.2 kg**. It has to be bought, and the rule is that nothing is bought. The spare small motors are far too weak: drawing at today's speed needs about 4 W at the shaft.

Not worth it: a shorter rail (5 cm less saves 49 g and needs 27 % more spring force), two springs instead of three (52 g, but the throw falls from 4.8 to 3.5 m).

**Believable targets:** 5.1 kg now, 4.6 kg on a known rover, about 3 kg with a new layout. The "under 3 kg" in `docs/competitions/diamond/09_NUMBERS.md` is not in reach of the present layout with this motor.

## 6. What the launcher needs on a rover

- A flat plate, 24 cm long and 28 cm wide, 8 cm more behind it, nothing high in the 18 cm in front.
- All 11 screws. The hardest pull on one is 149 N with all 11 and 271 N with only the 7 that can still be reached later (rover study, sled's stop with 560 N; at 640 N 14 % more). Four sit under the electronics box: screws first, box after.
- From the rover: battery and computer. On the launcher stay motor, motor driver, small computer.
- For C1 also: the feet held against 900 N upward a side at the rear (sum of the sled's stop), the front step, and a drilling template.
- A lighter launcher doesn't stop the rover from tipping forward in a pull. The rover study gives 27 N instead of 29 N for 0.7 kg less on a 5 kg rover, and the needed pull falls by about 2 N as well.

## 7. The kick

Two models: the repository's `physics/kick.py` and the rover study's `recoil.c`. Same shape, everything scaled. Limits of the repository: hop 15 mm, slide 20 mm.

**Loose on a smooth table** (friction 0.3, new spring numbers, nothing on the deck). Hop / slide in mm, own copy of `recoil.c`:

| Launcher | 1 spring | 2 springs | 3 springs |
|---|---|---|---|
| 5.8 kg, now | 2 / 6 | 4 / 10 | 7 / 10 |
| 5.0 kg, about A | 2 / 7 | 6 / 12 | 9 / 14 |
| 4.5 kg | 2 / 7 | 7 / 13 | 11 / 17 |
| 4.0 kg | 3 / 5 | 9 / 15 | 13 / **22** |
| 3.5 kg | 4 / 6 | 11 / 20 | **16 / 34** |
| 3.0 kg | 5 / 9 | 14 / **28** | **21 / 45** |
| 2.0 kg | 11 / **25** | **27 / 70** | **39 / 114** |

- Over the limits below **4.2 kg with 3 springs, 3.5 kg with 2, about 2.3 kg with 1**. On a rough table (friction 0.6) it slides less and hops more: limits 4.0, 2.9 and 1.7 kg.
- The repository's own `kick.py` with the new numbers is stricter on the hop: 3 springs 23 mm at 4.5 kg, 29 at 4.0, 53 at 3.0. 2 springs 16 mm at 4.0 kg, 28 at 3.0. 1 spring 9 mm at 3.0 kg, 20 at 2.0. By that model 3 springs are over 15 mm already today, 2 springs from about 4.2 kg down, 1 spring from about 2.5 kg down. The two models differ by a factor of two on the hop; only a test can settle it.
- The hand cranked launcher without its motor side is the light one: 2.9 kg now, 2.3 kg after A. Bare it hops 30 mm and slides 70 mm with 3 springs. With the sheet's 2, 4 and 6 kg on the deck it hops about 2 mm and slides 7 to 11 mm. **The sheet's weights stay right after A** and stay necessary. The weight that stops the crank from tipping it goes up by about 0.4 kg (hand sum); at 3 springs that is about 1.5 kg of the 6 kg on the deck.

**On a rover** it matters little. Wheels held, 3 springs, wheel base 30 cm:

| Rover | launcher 5.8 kg: hop / back | 4.5 kg | 3.0 kg | 2.0 kg |
|---|---|---|---|---|
| 3 kg | 9 / 5 mm | 13 / 5 | 20 / 6 | 27 / 8 |
| 5 kg | 6 / 4 mm | 9 / 4 | 15 / 4 | 21 / 5 |
| 10 kg | 3 / 3 mm | 4 / 3 | 6 / 3 | 9 / 5 |

- The nose is up by 0.9 to 1.8 degrees when the dart leaves (5.8 to 3.0 kg). That moves the landing point by a few centimetres.
- Falling over backward, nose 20 degrees uphill: the rover study's rule (balance point 12 cm ahead of the rear axle) still holds down to 2.2 kg.
- With free wheels a 5 kg rover rolls back 26 mm now, 46 mm with 3 kg.

**Fault found in `recoil.c` of the rover study.** When the sled comes to rest on the ring, the program can lose the sled's speed again and again and so push the rover backward for ever. With the new spring numbers it gave 311 mm instead of 36 mm. The rest force of the springs (29.9 N) is also fixed in `recoil_run.py` and is 20.1 N now. My copy `rc/recoil_fixed.c` and `rc/rr.py` cures both. With the old numbers it repeats the study's table to within 2 %, so the printed table is right. **Don't run the original again with the new numbers.**

## 8. Ranked list: grams per hour of work

Work = time to change the project's files and check them. The builder needs about ten minutes in the slicer for all of A.

| | Change | Grams | Work | g per hour | Risk |
|---|---|---|---|---|---|
| 1 | Both deck tiles: 6 walls, 30 % cubic | 320 | 0.5 h | 640 | low; weakest place 1.8 at 640 N (bridge wall) |
| 2 | Rails: front 6 walls, rear 4 walls, 30 % cubic | 145 | 0.5 h | 290 | low; the ears of the front rail are the place to look at |
| 3 | Main gear and three equal gears: 6 walls, 30 % cubic | 139 | 1 h | 140 | medium; tooth factor 1.7 falls to 1.56, wear unknown |
| 4 | Side plates: light above, legs solid | 121 | 1.5 h | 80 | medium; the builder must place a block in the slicer; 1.52 at 640 N |
| 5 | C1: no deck, no box, straight on the rover | 528 | 12 h | 44 | high: gear distances depend on the rover's plate |
| 6 | Deck windows | 112 | 3.5 h | 32 | medium; only when screwed down |
| 7 | C2: the winch draws the sled | 1400 more | 60 h or more | 23 | very high; new latch, all tests again |
| 8 | Thin floor of the box, thin lid | 63 | 3 h | 21 | low |
| - | C3: small worm motor | 980 | 20 h after C2 | 49 | must be bought |

Free and first: **weigh the wiper motor and the bearings.** The guess is open by 0.2 to 0.4 kg, more than all of B.

## 9. What to change exactly for A

1. `base/physics/holds.py:31-32` (`LOW`): let each part have its own walls. Front rail 6, rear rail 4, deck tiles 6, side plates 4 **with solid legs**; add main gear and the three equal gears with 6.
2. `base/physics/holds.py`, `rows()`: new row "legs of the side plate" for the sled's stop: 38 MPa at 4 walls, 23 MPa with solid legs, 16 MPa solid, all at 560 N, in proportion to the force. The row for the ears uses the mean stress; the peak at the root is about twice that.
3. `base/physics/holds.py:167`: the stop force now comes from the file as 495 N. Use 640 N there, or the check gets softer than before.
4. `base/tools/stages.py`: `_low()` (line 138) must slice with walls per part; sheet 4 table and text (lines 621 to 625): new side plate line; sheet 5 text (line 829): main gear and three equal gears may be light.
5. `base/tools/print_sets.py:384` throws the section "Save plastic" away, and line 416 writes "100 % infill" for every file. **So the builder who prints the sets never learns about the light print.** Keep the section, or write the settings per part into the table. The files hold several parts each, so the setting goes on the part, not on the plate (Bambu Studio: "Objects", click the part, "Strength").
6. `docs/build/START_HERE.md:7` ("100 % infill"), `base/spec/D51.md:186`, `base/spec/ASSUMPTIONS.md:110` and `125-135`.
7. `base/spec/DECISIONS.md` D55b and D55e: "everything at 100 %" is the owner's rule. **The owner must agree first.**

Settings per file of the print sets:

| File | Part | Setting |
|---|---|---|
| 1, 1 of 6 | big deck tile | 6 walls, 30 % cubic |
| 1, 2 of 6 | left side plate | 4 walls, 30 % cubic, block with 100 % over foot and legs |
| 1, 3 of 6 | right side plate | the same |
| 1, 4 of 6 | small deck tile, front rail | 6 walls, 30 % cubic |
| 1, 5 of 6 | rear rail | 4 walls, 30 % cubic |
| 3, 1 of 4 | one equal gear | 6 walls, 30 % cubic |
| 3, 3 of 4 | main gear | 6 walls, 30 % cubic |
| 3, 4 of 4 | two equal gears | 6 walls, 30 % cubic |
| all others | | 100 % |

Always 0.2 mm layers and 5 closed layers above and below.

## 10. What I could not check

- Real masses: motor, bearings, battery, computer. Real strength of the printed plastic.
- The rover: plate, weight and wheel base are unknown.
- How stiff the soft rings are in a fast blow. 640 N is the value I was given, not measured.
- Tiredness of the plastic after hundreds of shots, and wear of light gears. Heat: PLA softens at 55 to 60 degrees, light parts sooner than solid ones.
- Bambu Studio's own times and grams; I used PrusaSlicer. The steps for the modifier block are from memory; I have not clicked them. Somebody must try them once before they go on a sheet.
- The deck's windows when the launcher stands loose on a table.
- The cube model smears walls in cubes of 2.6 to 4 mm. I trust its factors to about 20 %, less at sharp corners.

## 11. Files in this folder

`fem.py`, `parts_fem.py` (the cube model), `side.py`, `front.py`, `stand.py`, `motorp.py`, `rail.py`, `gear.py`, `gear2.py`, `bfem.py`, `redo.py` (load cases), `pulse.py` (the blow), `*.log` (their results), `sweep.json`, `bslice.json` (slices), `kick_sweep.py`, `kick_repo.py`, `fallback.py`, `s4.py`, `rc/` (kick). `ks_new.log`, `fb_new.log`, `kick_repo.log` hold the kick results with the new spring numbers; older `kick_sweep.log` and `fallback.log` come from the faulty program and must not be used. In `b_deck.log`, `b_side*.log` and `stand.log` the pull across the layers of light parts is too high (it counted the soft infill); `b_deck2.log` and `redo.log` are the corrected runs. The cube model needs the package pypardiso with the MKL libraries; I deleted them (700 MB).
