# Stuck cart, three anchors: one weekend

**Question:** a small cart is stuck in dry sand. Can it wind itself out on a line, and on which anchor?
**Status: drawn and calculated. Nothing here has been printed or tested yet.**

**Before you start.** An adult is there for every pull. Only on a beach (above the water line) or in a sand box: the anchors go 8 cm deep, so **not in a garden** (the limit there is 5 cm without cable plans). No test at 35 °C or more. Nobody stands in line with a tight cord. Fill your holes.

## Print (one evening)

PLA, 0.4 nozzle, **0.28 mm layers, 2 walls, 10 % infill, 4 mm brim**, no supports. Open the file and leave the parts as they lie.

| File | Parts | Slicer estimate* |
|---|---|---|
| `plate_1_cart.3mf` | deck, 4 wheels, 2 axles, 2 winch sides, drum, spindle, crank, 3 washers | 4 h 05 min, 167 g |
| `plate_2_anchors.3mf` | A stick, B dart shape, C plate | 1 h 25 min, 53 g |

\*PrusaSlicer, not Bambu Studio: **5 h 30 min, 220 g** together. Check Bambu's own number before you press print. Single parts are in `stl/`.

<p><img src="img/plate_1_cart.jpg" width="49%"> <img src="img/plate_2_anchors.jpg" width="49%"></p>

**Also needed:** 7 screws M3×10 and their hex key · 2 m thin strong cord (under 2 mm) · a luggage or fishing scale that shows 0.1 kg steps or finer · a small bag with up to 600 g of sand · 2 big rubber bands · a ruler · a phone.

## Build in 6 steps (about 30 minutes)

<p><img src="img/step1.jpg" width="32%"> <img src="img/step2.jpg" width="32%"> <img src="img/step3.jpg" width="32%"></p>

1. Push the two square axles through the square holes in the deck rails.
2. Push a wheel on each end (deep hole outwards). One screw each. The wheels **cannot turn**: that is the stuck rover.
3. Put the two winch sides into the deck slots. From below: one washer and one screw each.

<p><img src="img/step4.jpg" width="32%"> <img src="img/step5.jpg" width="32%"> <img src="img/step6.jpg" width="32%"></p>

4. Hold the drum between the sides, **small hole away from the crank side**, and push the spindle through all three.
5. Put the crank on, then a washer and a screw. Tighten only so far that it still turns freely.
6. Cord through the small drum hole, knot it outside. Lead it down through the deck slot and out of the front hole. Strap the sand bag on with the two bands (around the whole deck, in the notches). Winding: anticlockwise, seen from the crank.

A tight fit: sand it a little. A loose wheel: a strip of tape on the axle. The fits are drawn, not tried.

## The sums: why this should not fail by design

**The cart.** About 170 g printed and screwed, plus the bag. Dug in to the axles with locked wheels, dragging it takes about **0.8 to 2.3 times its weight** (guess, taken from our test cart notes). So you **set the weight**: add sand to the bag until dragging the cart by the scale takes **0.5 to 0.7 kg**. Expect 100 to 600 g in the bag. Say in your report that you chose it.

**The anchors**, all pushed 80 mm, line at sand level. Short-pile formula (Broms): force = ½ × γ × d × L² × Kp, with sand weight γ = 15.7 kN/m³ (guess), L = 0.08 m, Kp = 3.7 (friction angle 35°, guess).

| Anchor | width d | calculated | real value may be | with a 0.6 kg cart |
|---|---|---|---|---|
| A stick | 12 mm | 0.23 kg | 0.1 to 0.5 kg | should give way |
| B dart shape | about 40 mm | 0.75 kg | 0.4 to 1.0 kg | **open: may hold or not** |
| C plate | 90 mm | 1.7 kg; wide plates get less, so about 1.2 | 0.6 to 1.7 kg | should hold |

These can easily be **half or double**. Damp sand holds much more: use **dry** sand and do all pulls on one day.

**If it goes wrong:** stick holds the cart → add sand to the bag. Plate drags → take sand out of the bag, or push the plate 10 cm deep (thread the cord first; beach or deep box only). Report every change.

**The hand** turns about 0.15 kg at the knob. Only turn, do not push or lift: a pushing hand helps the cart and spoils the test. Never hold the cart: your hand would hide the result.

**Why new parts:** the repository's thick stick is 25 mm wide (too close to the dart to show a difference), the flat plough is only 43 mm high (cannot go 8 cm), the drill file is a drill and not the dart, the quick scoop is dragged in, not pushed in, and the big test cart alone needs 8 h.

## The test day

**Place:** the anchor about 40 cm in front of the cart. In a box: at least 70 × 40 cm and 12 cm of sand (about 50 kg of sand; a beach is easier).

<p><img src="img/setup.jpg" width="49%"> <img src="img/anchors.jpg" width="49%"></p>

**Order on the line:** cart drum → luggage scale → anchor. Zero the scale lying flat. **Stuck** means: wheels wriggled down until the rails touch the sand. **Holds** means: the anchor moves less than 2 cm while the cart moves 10 cm. New smooth sand for every anchor pull; dig the cart in the same way every time. Push the dart **in**: it does not drill here. The plate's flat face looks at the cart.

**Anchor pulls (rows 3 to 8):** no cart. Hook the scale to the anchor's cord and pull slowly, flat over the sand, until the anchor has moved 2 cm. Write the **highest** number. If your scale freezes its first number, film the display or use a spring scale.

| # | What | Highest kg | Moved: cart / anchor (cm) | Holds? |
|---|---|---|---|---|
| 1 | cart dragged by hand | | | |
| 2 | cart dragged by hand | | | |
| 3 | A stick alone | | | |
| 4 | B dart shape alone | | | |
| 5 | C plate alone | | | |
| 6 | A stick alone | | | |
| 7 | B dart shape alone | | | |
| 8 | C plate alone | | | |
| 9 | winch on A stick | | | |
| 10 | winch on C plate | | | |

## Film in 8 shots (20 seconds, phone sideways, no faces)

<p><img src="img/shot_stuck.jpg" width="32%"> <img src="img/shot_loose.jpg" width="32%"> <img src="img/shot_out.jpg" width="32%"></p>

| # | s | Shot |
|---|---|---|
| 1 | 3 | close: wheels sunk, crank at rest (picture 1) |
| 2 | 3 | cord end lying loose, crank turns: cord comes in, **cart stays** (picture 2) |
| 3 | 2 | three anchors beside the ruler, 8 cm marked |
| 4 | 3 | winch on the stick: **stick comes through the sand**, cart stays |
| 5 | 2 | plate pushed in to the mark |
| 6 | 3 | winch on the plate, from the side: **cart comes out** (picture 3) |
| 7 | 1 | scale close up during shot 6 |
| 8 | 3 | card: "cart needs __ kg · stick __ · dart __ · plate __" (the three anchor numbers, averages of rows 3 to 8) |

If something else happens, film what happens. That is the result.

## Say the result in one sentence

> "In dry sand our small cart needed **__ kg** to move; pushed 8 cm in, a stick gave way at **__ kg**, our dart's shape at **__ kg** and a flat plate at **__ kg** (two pulls each), so the cart wound itself out on the **__** — we chose the cart's weight ourselves, and the dart was pushed in, not fired or drilled."
