# T3 Does it turn itself upright?

**Why:** the dart can land on any side and works only if it gets onto its belly by itself.

**Now?** Not yet: only with the **black** dart, wired and bench tested. **Never a battery cell in the plastic dart** (its own sheet: ONE_MOTOR). The dart is laid down by hand here. For the 30 real landings later use the same sheet and write "real shot".

![Sketch](sketches/T3.svg)

## You need
- the dart, charged full, its web page open, program 4.8 or newer
- soft ground, flat, about 1 m x 1 m, and one place that slopes down gently (a hand's width on half a metre)
- a stiff board of 60 cm, a doormat, some books
- phone on a stand, tape measure

## Safety
- The leg swings 12 cm out over the nose. Faces and hands away.
- To touch it: STOP on the page, wait for IDLE or ANCHORED, then plug out.

## Do it
1. Plug out. Leg and drill arms folded to their stops.
2. Lay the dart in the start position of the next line on the table. The lines are already mixed, keep their order.
3. Plug in. Start the film. Hands off. Press AUTO.
4. **Upright** means: belly down and flat, and it stays so. Write the number of righting moves and the time of the line "upright" on the web page.
5. Let it go on and drill in. Write ANCHORED yes or no, and the seconds.
6. RELEASE, wait, STOP, plug out. Smooth the ground or move on.
7. If it is not upright after 60 seconds, or the page says FAULT, write "no". Do not help it.
8. **Board test, before line 1.** Doormat on the board, one end 5 cm up. Dart on its side, leaning on one arm, nose downhill, line loose. AUTO, hands off. STOP when it lies upright, or the drills catch the mat. Ten tries, then ten at 10 cm. Upright at 5 cm: ____ of 10, at 10 cm: ____ of 10 (simulation: 10 and 10).
9. After every 6 lines, plug out, move the leg gently by hand. Loose on its motor: two new small couplers, and start at line 1 again.

## How many, and why
- 5 a position and 30 in all. 30 of 30 means the true rate is between 89 and 100 %. With 27 of 30 it is 74 to 97 %.
- In our computer simulation: 1409 of 1410 on smooth ground up to 15 degrees. Not tested with a real dart yet, the real count will be lower.

## What spoils it
- You turn it a little while you plug in.
- The line pulls. Lay it **loose**: with 200 g of pull it never gets up (simulated).
- Always the same smooth spot. Move after every 6 lines.
- A weak battery. Start full. Charge when the page shows under 7.0 V.

## Photos and film
- One film a try, from the side, whole dart in the picture, card with the line number.
- A photo of the ground before the first try.

## Stop when
- A motor hums and nothing moves for 5 seconds: STOP.
- The leg, an arm or a coupler cracks. Photo. New part, new count.

<!-- below: made by tools/make_sheets.py, do not edit -->

## Table to fill in

Same for all lines: Date: ______, Place: ______, Soil number (T7): ______, Which soil: ______, Laid down / real shot: ______.

**The order was drawn by lot. Keep it.**

| No. | Start position | Upright? | Moves | Seconds | Drilled in? | Seconds | Battery (V) | Film, note |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 leaning left | yes / no |   |   | yes / no |   |   |   |
| 2 | 4 right side | yes / no |   |   | yes / no |   |   |   |
| 3 | 3 left side | yes / no |   |   | yes / no |   |   |   |
| 4 | 1 belly | yes / no |   |   | yes / no |   |   |   |
| 5 | 5 back | yes / no |   |   | yes / no |   |   |   |
| 6 | 6 back, nose down | yes / no |   |   | yes / no |   |   |   |
| 7 | 5 back | yes / no |   |   | yes / no |   |   |   |
| 8 | 4 right side | yes / no |   |   | yes / no |   |   |   |
| 9 | 3 left side | yes / no |   |   | yes / no |   |   |   |
| 10 | 2 leaning left | yes / no |   |   | yes / no |   |   |   |
| 11 | 6 back, nose down | yes / no |   |   | yes / no |   |   |   |
| 12 | 1 belly | yes / no |   |   | yes / no |   |   |   |
| 13 | 4 right side | yes / no |   |   | yes / no |   |   |   |
| 14 | 2 leaning left | yes / no |   |   | yes / no |   |   |   |
| 15 | 6 back, nose down | yes / no |   |   | yes / no |   |   |   |
| 16 | 3 left side | yes / no |   |   | yes / no |   |   |   |
| 17 | 1 belly | yes / no |   |   | yes / no |   |   |   |
| 18 | 5 back | yes / no |   |   | yes / no |   |   |   |
| 19 | 3 left side | yes / no |   |   | yes / no |   |   |   |
| 20 | 4 right side | yes / no |   |   | yes / no |   |   |   |
| 21 | 2 leaning left | yes / no |   |   | yes / no |   |   |   |
| 22 | 6 back, nose down | yes / no |   |   | yes / no |   |   |   |
| 23 | 1 belly | yes / no |   |   | yes / no |   |   |   |
| 24 | 5 back | yes / no |   |   | yes / no |   |   |   |
| 25 | 2 leaning left | yes / no |   |   | yes / no |   |   |   |
| 26 | 4 right side | yes / no |   |   | yes / no |   |   |   |
| 27 | 1 belly | yes / no |   |   | yes / no |   |   |   |
| 28 | 5 back | yes / no |   |   | yes / no |   |   |   |
| 29 | 3 left side | yes / no |   |   | yes / no |   |   |   |
| 30 | 6 back, nose down | yes / no |   |   | yes / no |   |   |   |

Type the numbers into `enter.html`, or into a copy of `templates/T3_righting.csv`.
