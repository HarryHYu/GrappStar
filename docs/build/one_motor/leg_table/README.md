# The leg test without a motor

[LEG_TABLE.pdf](LEG_TABLE.pdf), one page with a form, about 45 minutes (GUESSED), two people. Nobody has tried it.

**What existed already:** [ONE_MOTOR](../README.md) (the leg turns the plastic dart over, with a motor), [TABLE_CHECK](../../../next_version/drill_bite/TABLE_CHECK.md) (the leg and the push on the drills). Nothing without a motor for getting up.

## What can it say about the later dart?

| Question | Answer |
|---|---|
| Does the dart fall onto its belly once the leg is far enough open? | **Yes, this it can say.** Only shape and place of the weight count, not grams: 81 mm behind the front in the plastic dart, 82 in the real one (CALCULATED) |
| How strong must the leg motor be? | Half: 57 g on the scale x 2.5 = 145 g on the 10 cm arm of ONE_MOTOR step 0, 0.142 N m for 252.5 g (CALCULATED). The simulation of round 11 needs between 0.137 and 0.147. Whether the motor has it only step 0 says: 0.21 N m is GUESSED |
| Does it get up on its side? | **No.** There the leg does nothing, the arms do it |
| Sand, slopes, a landing? | No. Slopes of 10 to 15 degrees change the grams by 4 to 6 %, less than the reading is good for. In sand the leg's end sinks, and this dart has half the weight |

## Why no cord

A hand that pulls the leg with a cord pushes the dart from outside. A motor pushes the leg and the body against each other. A force read on the cord is therefore not the motor's. The thread here is tied to the dart at both ends. The most weight on the leg's end is 57 g, a tenth of what breaks its thin part (0.6 kg, CALCULATED with a GUESSED strength).

## Why no coins

Taped under the belly (128 g) the weight sits too low: in the sum the dart then falls at 90 degrees already and rolls off its side by itself. That would have been a wrong yes. The angle does not need them (`leg_table.txt`).

## Two fresh readers

Two programs, no persons, saw only the page. **The doubter:** the hand stands the dart up, not the leg, so the last sentence claimed too much; "a little to the other side" could help the fall; the second row doubles the luck. **The player:** four hands needed for thread and angle, too small an angle on paper, belly and back not named. Repaired: stop at 90 degrees that must stand, dots on the thread instead of an angle, two people, both ends touch at the start, the sentence says who stood it up. The repaired page was not read again.

`leg_table.py` (two minutes, with `../flip.py`), `page.py`.
