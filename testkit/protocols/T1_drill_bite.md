# T1 Do the drills bite?

**Why:** the dart is so light that it can hardly push its drills into the ground, so this is the largest doubt in the whole dart.

**Now?** Part A as soon as one plastic drill and one drill motor are in your hand. Part B when the plastic dart is wired and has passed its bench test (`firmware/dart/BENCH_TEST.md`, steps 0 to 9). Plastic (PLA) is good enough for both.

![Sketch](sketches/T1.svg)

## You need
- one drill on its motor, the small battery pack
- kitchen scale, ruler, pen, stopwatch or phone
- garden bed, and dry sand (a sand pit, or a bucket for part A)
- for part B: the dart, its rope, the luggage scale

## Safety
- No gloves, no long hair, no loose sleeves near a turning drill. It winds them in.
- Battery out before you touch the drill.
- Tape over every bare wire end.
- **Arms not fully down on their stops: nobody pulls harder than half a kilo.** The pull then lands on the small gear of the arm motor.

## Do it
1. **A. One drill.** Motor turning the way that screws INTO the ground. Swap its two wires if it does not.
2. Motor off, press the tip on the kitchen scale until it shows 20 g, then 150 g, then 300 g. Learn how each feels.
3. In the soil: lean the drill to about 45 degrees, tip on the ground, motor on, push as you learned. **Yes** means: within 5 seconds it pulls itself in, without more push. Write the seconds. Let it go on until it stops by itself, then measure how deep it is.
4. 5 tries for each push, each in a fresh spot 10 cm away. Then 5 more at 25 degrees with 150 g. Then the next soil.
5. **B. The whole dart.** Belly down, rope slack, press AUTO. Write the depth of the less deep drill, the seconds, and how far the dart crept back. **Yes** means: both drills 40 mm deep, tail flat, both arms down on their stops, the page says ANCHORED.
6. The same with a gentle pull: stand 1 m behind the dart, hold the scale low, keep it at 200 to 300 g all the time.
7. 10 tries slack and 10 with the pull in each soil. Throw a coin for which comes next. Fresh spot half a metre away each time.

## How many, and why
- 5 a push in part A only finds the push that works. Worked out: 20 g hardly ever bites. 150 g bites in a dug bed, in about half of the tries on a moist lawn, never in dry hard ground.
- 10 in part B gives a number: 10 of 10 means the true rate is between 72 and 100 %.

## What spoils it
- You push harder when it does not bite.
- The same hole again: the soil is loose there.
- Stones and roots. Write them down, count the try.
- The battery is low, the drill turns slowly.

## Photos and film
- Film from the side, close to the ground, ruler in the picture, a card with soil and try number.
- One photo of the tip before and after.

## Stop when
- The motor gets too hot to touch, or it smells.
- 5 misses in a row at 300 g in a dug bed: keep the film. The tip of the drill has to change first. After a change the count starts at 1 again.

<!-- below: made by tools/make_sheets.py, do not edit -->

## Table to fill in

Same for all lines: Date: ______, Place: ______, Soil number (T7): ______, Which soil: ______, Weather: ______.

**A. One drill in your hand. Did it bite? Seconds? How deep in the end?**

| Drill, push | 1 | 2 | 3 | 4 | 5 | What the tip did |
|---|---|---|---|---|---|---|
| 45 degrees, 20 g | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm |   |
| 45 degrees, 150 g | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm |   |
| 45 degrees, 300 g | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm |   |
| 25 degrees, 150 g | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm |   |

**B. The whole dart**

| No. | Pull on the rope (g, 0 = slack) | Went in? | Seconds | Depth (mm) | Crept back (mm) | What the tips did, film, note |
|---|---|---|---|---|---|---|
| 1 |   | yes / no |   |   |   |   |
| 2 |   | yes / no |   |   |   |   |
| 3 |   | yes / no |   |   |   |   |
| 4 |   | yes / no |   |   |   |   |
| 5 |   | yes / no |   |   |   |   |
| 6 |   | yes / no |   |   |   |   |
| 7 |   | yes / no |   |   |   |   |
| 8 |   | yes / no |   |   |   |   |
| 9 |   | yes / no |   |   |   |   |
| 10 |   | yes / no |   |   |   |   |
| 11 |   | yes / no |   |   |   |   |
| 12 |   | yes / no |   |   |   |   |
| 13 |   | yes / no |   |   |   |   |
| 14 |   | yes / no |   |   |   |   |
| 15 |   | yes / no |   |   |   |   |
| 16 |   | yes / no |   |   |   |   |
| 17 |   | yes / no |   |   |   |   |
| 18 |   | yes / no |   |   |   |   |
| 19 |   | yes / no |   |   |   |   |
| 20 |   | yes / no |   |   |   |   |

Type the numbers into `enter.html`, or into a copy of `templates/T1_drill_bite.csv`.
