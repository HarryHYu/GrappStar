# The motor side, built by hand once in the head

24 December 2026. From HOW_TO_BUILD_2_motor_side alone, in its order. **MEASURED** = in the drawing's solids. **CALCULATED** = own sum. **GUESSED** = judgement. **The wiper motor itself is guessed from photos:** sizes, second pin, old screws, strength. Nothing was printed or built. Scripts: `by_motor.py` (all lines in `out_motor.txt`) and `base/tools/build_check.py` (236 checks: way in, hex key, iron; run again, no fault).

**Answer.** Every part gets to its place and every screw is reached. No part has to change, nothing to buy, no glue, no other screw than M3 x 8, the motor's own and wood screws. Two things were missing: how the black parts of the motor side get in, and how to see that the joint on the white wheel is right. Both are in the sheet now, still 13 pages.

## The joint on the white wheel

| Question | Answer |
|---|---|
| **Is it held by something firm?** | Yes, if the wheel still has its second steel pin (GUESSED from photos: yes). The pin stands 8.6 mm deep in the slot of the disc. Under the closed cover the disc can rise only 1.3 mm, so 7.3 stay in (MEASURED). No glue, no pressing |
| How hard is it loaded? (CALCULATED) | At the pull where the two bits of filament break (3.9 N m) the pin presses with 7 MPa on the disc, the blocks of disc and ring with 3. Plain plastic takes 50. With the motor blocked at its worst guess (12 N m): 22 |
| Without the pin, or a loose one? | Four M3 x 8 into the white wheel: 53 N each, 3 MPa on the nylon. **They need a 2.5 mm drill. If he has none, there is no other way in the sheet.** The fifth photo of the motor shows the pin first |
| **Does he see that it is right?** | Now yes: pin in its slot, disc does not rock, gives less than 1 mm at its edge (drawn: 0.7) |
| And after that, under the cover? | Ring or shaft a quarter turn wrong, ring or disc upside down, pin not in its slot: the cover stands off by 4.6 to 12.8 mm. **Only a forgotten ring closes the cover:** then the shaft moves 6.6 mm up and down instead of 1. The sheet names both now |
| **Does it come apart again?** | Yes, all seven steps are free. Two fingers lift the disc by its blocks, they stand 7.8 mm above the edge of the gearbox |

## What was wrong, worst first

| | Where | What happens | Repair |
|---|---|---|---|
| **1 MUST** | pages 6 and 13 | The sheet said "strong black parts must be in before any spring", but **not which, not how**. Seven parts sit deep in the machine: winch gear, main shaft, motor shaft, small gear, cover, disc, ring | new part on the last page, 6 steps, after test 3 |
| **2 MUST** | the same | **The motor unit does not come out past the third contact lever** (MEASURED: the main gear hits it after 24 mm). He would pull, and break the lever | Jetson out, lever off first |
| **3 MUST** | page 4, step 4 | Nothing said how to see that the disc is held | see above |
| **4 SHOULD** | page 4, step 7 | "Something is too high: send a photo". One day lost for a quarter turn. Or he pulls it down with the screws | the three causes, "never pull it down with the screws" |
| **5 SHOULD** | page 4, step 7 | The old cover screws: the hole is 9 mm wide and 23 deep, a nut spanner does not go in (GUESSED: 10 to 11 mm thick). And our cover is 2.4 mm thick there, a steel one about 1: they bite about three turns less | both said: which tool, at least 4 full turns (GUESSED) |
| **6 SHOULD** | page 4, step 3 | A fat print shows only when all is together | shaft, cover, plate and small gear in the hand first |

## Bad prints

Every outline too wide by so much on each side (MEASURED in the drawing, no real print):

| | 0.05 | 0.10 | 0.15 |
|---|---|---|---|
| disc on the pins of the wheel | goes | goes | goes |
| ring on disc, shaft on ring | goes | goes | tight |
| shaft in cover and plate, gears on their posts, long bar, main gear and its shaft, winch gear | goes | goes | **sticks** |
| small gear on the shaft | goes | just | **sticks** |
| teeth of the three gears and the winch gear | goes, the last pair just | **rubs** | rubs |
| hole for the filament (1.75) | 2.1 | 2.0 | 1.9 |

So up to 0.10 all goes together, but the row of gears is the first to rub. The sheet has the way out: "file the teeth lightly where they shine", then ten full turns. Plate 1 of BOOK_1 finds a worse printer long before, with the two numbers for it.

## Tired hands

One hand holds, the other screws, at every step (build_check). The steps to do with a second person: motor unit in and out (it falls over until its 2 screws are in), and the levers with their wires. Turned by a third under the plate the motor also fits: the sheet says how to look, "the long can to the RIGHT", and I checked that the side is right.

## Screws and inserts

| | screws M3 x 8 | inserts |
|---|---|---|
| Part A: plate on the cover | 3 | 3 |
| Part A: disc, only without a good second pin | 4 | 0 |
| Part B: stand 2, winch gear 1, long bar 2, left lever 3, right lever 3, third lever 1 + 2, motor foot 2, computer board 1, driver 2, box 1, lid 1 | 21 | 4 |
| **Together, the sheet says the same** | **28** | **7** |
| Changing to black | 0 | 0, if the 3 come out of the plain cover, else 3 |

Whole launcher 57 screws. Brass, all new each time: 27 and 13 for the dart = 40, none to spare. If the old cover screws are lost: 3 screws more. His worm motors are not used here.

## Open

1. **Black plastic.** File c (123 g with its start) fits on the first roll after the launcher by hand, 89 g are left. **File 6 (121 g) does not.** So the motor side can do tests 1 to 3 on this roll, test 4 with a spring waits. The numbers of the joint would allow plain cover, disc and ring; they were kept black because of the heat, and nobody has measured that. I did not change the rule.
2. Is the second pin there and firm, how do the old screws look, how deep is the wheel: only the photos tell.
3. The electronics steps were read only for hands and screws, no wire and no program was checked.

## A plastic strip as a thermometer on the cover? Dropped

The idea: a thin plain strip across two supports on the closed cover sags when it gets hot, so it would show whether plain cover, disc and ring are enough. **It would always stay straight, and that would look like a yes.** CALCULATED with the guesses of [MOTOR_PLATE](../MOTOR_PLATE.md) (`../evidence/strip_on_cover.py`), warmer than the air:

| | Metal under the cover | Outside of the cover, at most in the 90 minutes after |
|---|---|---|
| Test 3, five draws with rubber bands | 15 (12 to 22) | **4** (2 to 10) |
| Five shots, two springs | 33 (25 to 48) | 9 (4 to 20) |
| Ten shots without a rest, three springs | 72 (54 to 106) | 21 (9 to 49) |

The cover is 25 mm thick, so its outside says little about the disc inside. And tests 2 and 3 hardly load the motor. What costs nothing instead: the plain parts come out anyway when the black ones go in, so the last page now says: look at them, bent, shiny or a wider slot, photo. That shows wear, it does not prove that plain is enough. The rule stays: black before the first spring with the motor. **And the last row says: never ten shots without a rest,** whatever the plastic. The sheet (page 11) now asks for 30 minutes of rest after 5 shots with springs.
