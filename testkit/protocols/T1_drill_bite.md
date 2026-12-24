# T1 Do the drills bite?

**Why:** the dart is light and can hardly push its drills in. This is its largest doubt.

**Now?** Part A as soon as one plastic drill sits on its motor and arm. Do the stick test (T9) first. Part B only with the **black** dart, wired and bench tested (`firmware/dart/BENCH_TEST.md`, steps 0 to 9). **Never a battery cell in the plastic dart.**

![Sketch](sketches/T1.svg)

## You need
- drill, motor, arm (dart pictures, step 14)
- the motor lead at 8.0 V (sheet MOTOR_LEAD), **never bare cells**. A helper holds its plug
- kitchen scale, ruler, pen, phone
- garden bed, dry sand
- part B: the dart, its rope, luggage scale

## Safety
- No gloves, no long hair, no loose sleeves near a turning drill. It winds them in.
- Battery out before you touch the drill.
- Tape over every bare wire end.
- **Arms not fully down on their stops: nobody pulls harder than half a kilo.** It would land on the small gear of the arm motor.

## Do it
1. **A. One drill.** Motor turning the way that screws INTO the ground. If not, swap its two wires.
2. Motor off, press the tip on the kitchen scale until it shows 20 g, then 150 g, then 300 g. Learn how each feels.
3. In the soil, on a spot an adult shows: lean the drill 45 degrees, tip on the ground, motor on, push as you learned. **Yes** means: past 2 cm and still going, within 40 seconds, with the same push. Else no. Write the seconds. Let it go on until it stands still. **No cable plans yet: at 5 cm stop.** **Plug out in 2 seconds,** then measure how deep it is.
4. 5 tries for each push, each in a fresh spot 10 cm away. Then 5 more at 20 degrees with 150 g, nearly flat as in the real dart. Then the next soil.
5. **B. The whole dart.** Belly down, rope slack, press AUTO. Write the depth of the less deep drill, the seconds, and how far the dart crept back. **Yes** means: both drills 40 mm deep, tail flat, both arms down on their stops, the page says ANCHORED.
6. The same with a gentle pull: stand 1 m behind the dart, hold the scale low, keep it at 200 to 300 g all the time.
7. 15 tries slack and 15 with the pull in each soil. Throw a coin for which comes next. Always a fresh spot, half a metre away.

## How many, and why
- 5 a push in part A only finds the push that works. Our sums disagree: at 150 g none to 6 of 10 in moist lawn, none to all in a dug bed, never in dry hard ground.
- Part B: 15 of 15 means a true rate of 80 to 100 %.

## What spoils it
- You push harder when it does not bite.
- The same hole again.
- Stones, roots: write them down, count the try.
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
| 20 degrees, 150 g | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm | yes / no ......... s ......... mm |   |

**B. The whole dart. Pull in g, 0 = slack. Notes: on the other side, with the number**

| No. | Pull (g) | Went in? | Time (s) | Deep (mm) | Crept (mm) | No. | Pull (g) | Went in? | Time (s) | Deep (mm) | Crept (mm) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 |   | yes / no |   |   |   | 16 |   | yes / no |   |   |   |
| 2 |   | yes / no |   |   |   | 17 |   | yes / no |   |   |   |
| 3 |   | yes / no |   |   |   | 18 |   | yes / no |   |   |   |
| 4 |   | yes / no |   |   |   | 19 |   | yes / no |   |   |   |
| 5 |   | yes / no |   |   |   | 20 |   | yes / no |   |   |   |
| 6 |   | yes / no |   |   |   | 21 |   | yes / no |   |   |   |
| 7 |   | yes / no |   |   |   | 22 |   | yes / no |   |   |   |
| 8 |   | yes / no |   |   |   | 23 |   | yes / no |   |   |   |
| 9 |   | yes / no |   |   |   | 24 |   | yes / no |   |   |   |
| 10 |   | yes / no |   |   |   | 25 |   | yes / no |   |   |   |
| 11 |   | yes / no |   |   |   | 26 |   | yes / no |   |   |   |
| 12 |   | yes / no |   |   |   | 27 |   | yes / no |   |   |   |
| 13 |   | yes / no |   |   |   | 28 |   | yes / no |   |   |   |
| 14 |   | yes / no |   |   |   | 29 |   | yes / no |   |   |   |
| 15 |   | yes / no |   |   |   | 30 |   | yes / no |   |   |   |

Type the numbers into `enter.html`, or into a copy of `templates/T1_drill_bite.csv`.
