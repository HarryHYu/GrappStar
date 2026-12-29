# Stuck cart, three anchors: one weekend

**Question 1:** a small cart is stuck in dry sand. Can it wind itself out on a line, and on which anchor? **Question 2:** does our printed plough **dive** when dragged, or does it only **ride** on top?
**Status: drawn and calculated. Nothing here has been printed or tested yet.**

**Before you start** ([small tests card](../../docs/safety/SMALL_TESTS_CARD.md)). An adult is there for every pull. Beach (above the water line, never dunes): **ask the council or owner first and wait for a yes.** Not in a garden: the anchors go deeper than 5 cm. Glasses, gloves, closed shoes. Stand **beside** the cord, never in line, never the cord round a hand, no jerks. Before 10 or after 4, never at 35 °C or more. **Stop every pull at 3 kg.** Fill your holes.

## Print (one evening)

PLA, 0.4 nozzle, **0.28 mm layers, 2 walls, 10 % infill, 4 mm brim**, no supports. Open the file and leave the parts as they lie.

| File | Parts | Slicer estimate* |
|---|---|---|
| `plate_1_cart.3mf` | deck, 4 wheels, 2 axles, 2 winch sides, drum, spindle, crank, 3 washers | 3 h 55 min, 161 g |
| `plate_2_anchors.3mf` | A stick, B dart shape, C plough (blade, shank, cup) | 2 h 02 min, 80 g |

\*PrusaSlicer, not Bambu Studio: **5 h 58 min, 240 g** together. Check Bambu's own number before you press print. Single parts are in `stl/`.

<p><img src="img/plate_1_cart.jpg" width="49%"> <img src="img/plate_2_anchors.jpg" width="49%"></p>

**Also needed:** screws: 7× M3×10, 2× M3×16, 2× M3×12, 4 M3 nuts · 3 m cord that hardly stretches (under 2 mm, no nylon) · a luggage or fishing scale, 0.1 kg steps or finer · coins or small bolts (plough weight) · a small bag with up to 600 g of sand · 2 big rubber bands · a long ruler · a phone.

## Build the cart in 6 steps (about 30 minutes)

<p><img src="img/step1.jpg" width="32%"> <img src="img/step2.jpg" width="32%"> <img src="img/step3.jpg" width="32%"></p>

1. Push the two square axles through the square holes in the deck rails.
2. Push a wheel on each end (deep hole outwards). One screw each. The wheels **cannot turn**: that is the stuck rover.
3. Put the two winch sides into the deck slots. From below: one washer and one screw each.

<p><img src="img/step4.jpg" width="32%"> <img src="img/step5.jpg" width="32%"> <img src="img/step6.jpg" width="32%"></p>

4. Hold the drum between the sides, **small hole away from the crank side**, and push the spindle through all three.
5. Put the crank on, then a washer and a screw. Tighten only so far that it still turns freely.
6. Cord through the small drum hole, knot it outside. Lead it down through the deck slot and out of the front hole. Strap the sand bag on with the two bands (around the whole deck, in the notches). Winding: anticlockwise, seen from the crank.

A tight fit: sand it a little. A loose wheel: a strip of tape on the axle. The fits are drawn, not tried.

**The plough:** bolt the shank between the two cheeks: one screw through the back hole, one through the **upper** hole (32°) or the **lower** hole (22°). Put coins into the cup, set it on the point, screw it down with 2 nuts underneath.

## The sums

**The cart** (about 160 g printed, plus the bag). Dug in to the axles with locked wheels, dragging it takes about **0.8 to 2.3 times its weight** (guess, from our test cart notes). So you **set the weight**: add sand to the bag until dragging the cart by the scale takes **0.5 to 0.7 kg**. Say in your report that you chose it.

**Stick and dart**, pushed 80 mm, line at sand level. Short-pile formula (Broms): force = ½ × γ × d × L² × Kp, γ = 15.7 kN/m³, L = 0.08 m, Kp = 3.7 (sand weight and friction angle 35° are guesses). These can easily be half or double.

| Anchor | width d | calculated | with a 0.6 kg cart |
|---|---|---|---|
| A stick | 12 mm | 0.23 kg | should give way |
| B dart shape | about 40 mm | 0.75 kg | **open: may hold or not** |
| C plough | 110 mm | **no number** | dives: should hold · rides: may not |

**The plough.** Others measured about 75 N (7.6 kg) with a bought 250 g plough anchor with a weighted point, after dragging it 60 cm, which buried it on all 20 tries in dry beach sand ([paper](https://aschepelmann.github.io/papers/ICRA2025.pdf), not our test). Ours is printed, much lighter and another shape, so **nothing is promised**. Damp sand holds much more: use **dry** sand, all pulls on one day.

**The hand** turns about 0.15 kg at the knob. Only turn, never push, lift or hold the cart. Stick holds the cart → more sand in the bag. Report every change.

**Why new parts:** the repository's thick stick is 25 mm wide (too close to the dart), its ploughs have no weight, ring or two angles, the drill file is not the dart, and the big test cart alone needs 8 h.

## Test A: does the plough dive? (20 times at each angle, beach, about 1.5 hours)

<p><img src="img/plough_put.jpg" width="49%"> <img src="img/plough_dived.jpg" width="49%"></p>

Set the plough on its keel on smooth dry sand, point toward you. Pull by the scale, **slowly (1 cm a second), hand at most 12 cm high**, up to 1.2 m. **Dives** = the blade goes right under. Cord slack first, then look and measure how deep the point is. Write the highest number. At 3 kg stop and write "3+".

**32°**

|  | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|:--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|
| dives? |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| cm deep |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| best kg |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

**22°**

|  | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|:--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|
| dives? |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| cm deep |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| best kg |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

**Reading it:** sort the 20 best pulls, take the middle (between the 10th and 11th). **Under 3 kg: the bad case.** Reaching 3+: good so far. The stronger pass line (over 6 kg in 18 of 20; 3 to 4.5 kg: change the angle and try again) is **above the card's stop**, so it waits until an adult and the card allow a higher one for this plough.

## Test B: the cart (10 pulls) and the film

**Stuck** = wheels wriggled down until the rails touch the sand. **Holds** = anchor moves under 2 cm while the cart moves 10 cm. Anchor about 40 cm in front of the cart. New smooth sand for every pull. The dart is pushed **in** (it does not drill here). Rows 3 to 6: no cart, scale straight on the anchor's cord. Row 10: first drag the plough by hand until it has dived, leave it, then hook it to the winch. A box (70 × 40 × 12 cm) is enough for the stick and dart only.

<p><img src="img/setup.jpg" width="49%"> <img src="img/anchors.jpg" width="49%"></p>

| # | What | Highest kg | Moved: cart / anchor (cm) | Holds? |
|---|---|---|---|---|
| 1 | cart dragged by hand | | | |
| 2 | cart dragged by hand | | | |
| 3 | A stick alone | | | |
| 4 | B dart shape alone | | | |
| 5 | A stick alone | | | |
| 6 | B dart shape alone | | | |
| 7 | C plough, middle of the 32° drags | | | |
| 8 | C plough, middle of the 22° drags | | | |
| 9 | winch on A stick | | | |
| 10 | winch on C plough (better angle) | | | |

## Film in 8 shots (20 seconds, phone sideways, no faces)

<p><img src="img/shot_stuck.jpg" width="32%"> <img src="img/shot_loose.jpg" width="32%"> <img src="img/shot_out.jpg" width="32%"></p>

| # | s | Shot |
|---|---|---|
| 1 | 2 | close: wheels sunk (picture 1) |
| 2 | 3 | cord end lying loose, crank turns: cord comes in, **cart stays** (picture 2) |
| 3 | 2 | three anchors beside the ruler |
| 4 | 3 | winch on the stick: **stick comes through the sand**, cart stays |
| 5 | 4 | plough dragged, from the side: **it dives** (or rides) |
| 6 | 3 | winch on the plough: **cart comes out** (picture 3) |
| 7 | 1 | scale close up |
| 8 | 2 | card: "cart needs __ kg · stick __ · dart __ · plough __" |

If something else happens, film what happens. That is the result.

## Say the result in one sentence

> "In dry sand our small cart needed **__ kg** to move; a stick gave way at **__ kg** and our dart's shape at **__ kg** (two pulls each), and our printed plough dived in **__ of 20** drags at the __ degree angle (middle pull __ kg), so the cart **did / did not** wind itself out on it. We chose the cart's weight, the dart was pushed in, not drilled, and the plough was dragged in by hand first."
