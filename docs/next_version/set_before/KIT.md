# The kit: how it goes together, and the sums

23 December 2026. **All calculated. Nothing printed, nothing tried.** Test: [TEST_SHEET.md](TEST_SHEET.md).

![The parts](img/parts.png)

## Put together

Screws M3 x 8 cut their own thread into the plastic. Turn slowly and stop when the head touches. Only the coupler gets two brass inserts, melted in level with the outside.

1. **Rails into the foot,** one screw from outside on each side (2).
2. **Motor into the box** under the tray, shaft down, wires out through the slot. Then its floor over the shaft, 2 screws (2). The motor hangs loosely by 0.2 mm. That is meant.
3. **Coupler on to the shaft** from below until it touches the floor, then back 0.3 mm. One screw through each brass insert against the shaft (2). They press on its thread: firm, not with force.
4. **Carriage over the rails** from above. It must fall by itself. If not, file the inside of the guides.
5. **Screw into the coupler,** flat side to flat side, one screw (1). The handle has one more (1). One spare. Together 9.

The weight never rests on the motor: the floor of its box presses on the coupler. A drop of oil or candle wax there helps.

![Pulling and turning by hand](img/pull.png)

## Two points

![Short and long point](img/points.png)

**Print the short one first:** it is stronger and may be pulled with 5 kg. The long one is the cure if the short one stays shallow.

| Settled soil, 1.5 kg of push, 60 soils | Middle depth, motor | All the way in | Bends with 2.5 kg pull | Stop pulling at |
|---|---|---|---|---|
| Short point, core full thick after 48 mm | 42 to 100 mm | 13 to 57 % | 16 MPa | 5 kg |
| Long point, after 68 mm, thread grows more slowly | 62 to 100 mm | 22 to 62 % | 30 MPa | 3 kg |

First number: the core must push all soil aside. Second: the thread carries it up. **The gain is only about 2 cm in the bad case, none in the good one.** Still thinner points go deeper, but the soil bends their lower end too: 40 to 73 MPa at 2.5 kg, PLA breaks at about 50 (`points.py`, `points.txt`).

## The parts

| Part | g | | Part | g |
|---|---|---|---|---|
| Screw, 11.5 x 100 mm, core 8.4, each | 8 | | Two rails | 36 |
| Eye | 6 | | Foot | 23 |
| Handle, hook hole 51 mm from the middle | 11 | | Carriage and motor floor | 30 |
| | | | Coupler | 13 |

All three files were opened and sliced by the real Bambu Studio 2.9.2 without a warning: by hand with a spare screw 1.2 hours, long point with a spare 0.8, slide 3.0 hours; 33, 15 and 101 g with brim, layers 0.28 mm. No two parts overlap, tried along the whole way of 110 mm in 12 steps (`kit.py`).

The screw prints lying on a narrow flat side, so the layers run along it. The flat side costs a piece of the thread. The core is thin at the point and thick above: thin to get in, thick where it bends most.

## The sums (`sums.py`, results in `sums.txt`)

- **Push:** full bottle and carriage 15.8 N. A 5 kg rover can give 23 N before its rear wheels lift, two thirds of that is 15.
- **Turning: stop at 0.13 N m.** By these sums that is about 0.25 A (0.21 to 0.28, depending on how good the gears are), by the electronics team's 0.19 A (0.16 to 0.25). Nobody has measured it: **evening D does, by lifting a water bottle** (`firmware/set_before/EVENING_D.pdf`). Its board runs at 8.0 V and stops at 0.19 A. Settled soil needs 0.074 N m, plus 0.010 for rubbing at the motor floor. Lawn needs 0.16: too much.
- **Why 0.13 and not 0.087:** 0.087 was two thirds of the stall on the small battery of the dart. At 12 V the stall is 0.26 to 0.36 N m and 0.52 A, worked out from the current measured at 8 V. So 0.13 is under half of it.
- **Which breaks first?** Not the plastic screw: at 0.13 N m it is twisted with at most 9 MPa (long point, jammed near its end), at the largest stall with 25. PLA gives way at roughly 30. **The two small screws on the motor shaft slip first,** at about 0.26. How much the gears of the motor can take is not known: we have no data sheet. So never let it stand still under power.
- **Getting in,** with the measured hardness of `soil_hardness/HARDNESS.md`: see the table above. Dug bed 90 to 100 % all the way in. With the old stop at 0.087 settled soil had only 3 to 23 %.
- **Pull at the depth it reached,** settled soil, middle of 60 soils, two formulas: short point 41 to 115 N or 10 to 23, long point 99 to 123 or 18 to 24. By the high formula 68 to 100 of 100 hold 25 N, by the low one 18 to 45. **So the sums cannot say whether it passes.** The high one fits measured posts better.
- **Bending,** short point, simple lever: at 60 N 28 to 44 MPa, at the 5 kg stop 22 to 36. PLA breaks at about 50 along the layers, black nylon at about 80.
- **Hold,** 10 cm deep, two formulas: settled soil 61 / 13 N, dug bed 22 / 6, damp sand 22 / 5, dry sand 4. The high one fits measured posts better.
- **Tipping:** with the bottle on top it falls over at 10 degrees or at a push of 2.2 N near the top of the bottle. Hence the hand round it. The motor can turn the slide with 2 N at each end of the foot: hence the stone.

## Not sure

- The hardness of this garden decides almost everything.
- The two small screws on the shaft: 0.26 N m of grip is a guess with friction 0.15. They may mark the thread of the motor shaft a little.
- If the screw stops half way, the cord round it at the ground is a makeshift. It can slip up the thread.
- A printed point gets blunt. File it again after every three screws.
- The turning force of this motor was never measured, only its current. The kit itself switches nothing off: the board of evening D does.
- A real rover would also have to turn the screw out again with the motor. This kit does that by hand.
