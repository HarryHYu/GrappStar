# After how many turns can a small rover not back out of sand any more?

24 December 2026. **Nothing here was tested by us.** Measured = by the people in the source. Calculated = `src/dig.py`, all numbers in [src/dig.txt](src/dig.txt). The test for this week is one page: [TURN_TEST.pdf](TURN_TEST.pdf).

## 1. The answer in short

- **We do not know the number. By our sums it lies between a tenth of a turn and several turns. So stop at once, do not count.** For a motor that can push 0.3 times the weight:

| Wheel | Point of no return, best guess of sum 2 | Range of sum 2 | Sum 1 |
|---|---|---|---|
| **Smooth** (like the printed cart) | **1.0 to 1.5 turns** | 0.10 to 6.2 | under 0.1 turns, so at once |
| **Ribbed or rough** (like most rovers) | **0.1 to 0.2 turns** | 0.02 to 0.9 | at once |

- **It hangs most on how hard the motor pushes,** and 0.3 is only our guess. Sum 2, cart wheel, best guess:

| The motor pushes, share of the weight | 0.2 | **0.3** | 0.4 | 0.5 |
|---|---|---|---|---|
| Smooth wheel, turns | 0.3 | **1.3** | 3.7 | 8 |
| Ribbed wheel, turns | 0.04 | **0.2** | 0.5 | 1.1 |

- **So measure the push of your motor, best on the same day:** luggage scale tied *behind* the rover, wheels turning slowly on smooth, undug sand. Only with a rover that may get sand, never the good one: sand ruins its motors. On a hard floor it pushes more than on sand, so that number is too kind.
- *Changed on 24 December, before any test: this page said "about one turn or less". Another session worked it out again and showed that this number hangs on one guess.*
- **The two sums do not agree.** Sum 1 looks at the hardest moment on the way out, sum 2 spreads the work over the way. The truth should lie between them. That is why the test is worth doing.
- **Ribs dig much faster than smooth wheels.** This is the surest result, because it is in the measurements. A smooth wheel at 90 % slip had sunk only 7.5 mm. A ribbed one at 80 % slip had sunk 44 mm (bigger wheel and more load, but the same trend in all sources).
- **A real small rover stopped for good after about 3.5 turns** on loose poppy seeds, and it slipped from the first moment (measured by others, turns calculated by me from their graph).
- **For the warning:** at 0.2 m/s one second is 0.67 turns. **A 2 second warning is probably too late. 1 second is a toss-up with smooth wheels and too late by best guess with ribbed ones.** Driving slowly helps more than a faster program.

## 2. What others measured

Nobody we found has counted turns on the spot against sinkage, or measured the pull to back out after each turn. These come closest. "Read off" means: read by eye from a graph.

| | Source and place | Ground | Wheel (diameter x width) | Load per wheel | Result |
|---|---|---|---|---|---|
| M | [Mini rover, 2020](https://crablab.gatech.edu/pages/publications/pdf/2020-ScienceRoboticsCombined.pdf), PDF pages 3, 7, 8, 9 | loose poppy seeds | 87 mm, 15 ribs, width not found | 3.4 N | Wheels turned at 2.1 rad/s for 30 s, that is 10 turns. It crept 16 cm and **stood still after about 10.5 s, or 3.5 turns** (read off, turns calculated). A single wheel was buried about 35 mm deep |
| G | [Wheel with ribs that move, 2026](https://arxiv.org/pdf/2605.24311), pages 4 and 14 | loose sand | 125 x 42 mm, ribs 24 mm | 12.1 N | Slip went from 12 % to 100 % in **about 2 seconds**, the last step from 60 % to 100 % in **0.4 seconds**. Turns not given |
| R | [Moon rover wheel, 2025](https://link.springer.com/article/10.1007/s11214-025-01164-8), Fig. 6 | dry Toyoura sand | 200 x 80 mm, ribs 20 mm | 24.5 N | Extra sinkage 4 mm at 0 %, 19 mm at 50 %, 26 mm at 60 % slip (read off) |
| H | [University thesis, 2016](https://publications.ri.cmu.edu/storage/publications/pub_files/2016/8/MSThesis_Hiroaki.pdf), page 32 | loose test sand | 320 x 150 mm | 66 N | Sinkage 8 mm at 5 %, 22 mm at 50 %, **44 mm at 80 % slip** (read off). Bigger than our range |
| A | [Three wheels, 2019](https://arxiv.org/pdf/1901.10667), pages 21 and 31 | dense poppy seeds | 203 x 51 mm, sandpaper | 20 N | Sinkage 18 mm at 0 %, 27 mm at 50 %, 33 mm at 70 % slip (read off) |
| I | [Smooth wheel](https://carleton.ca/mdl/wp-content/uploads/Irani_Dynamic-Wheel-Soil-Model-for-Lightweight-Mobile.pdf), pages 11 and 12 | dry sand | 200 x 75 mm, **smooth** | 14.9 N, 63.9 N | 14.9 N: 5.3 mm at 25 %, **7.5 mm at 90 % slip**. 63.9 N: 15.5 mm at 25 %, 24.5 mm at 95 % (read off) |
| L | [Locked wheel, 2020](https://link.springer.com/article/10.1186/s40648-020-00183-0) | dry silica sand | 17 cm x 4 cm | 7.5 to 24 N | Dragged, not turned: 0.84 to 0.97 times its load. Two other laboratories 0.5 to 0.8 (from our page [which ground](../../which_ground/WHICH_GROUND.md)) |
| W | [Folded paper wheels](https://arxiv.org/pdf/2310.00033), page 12 | soft sand, computed | 22, 38 and 72 mm wide | not used | The narrowest wheel went to the bottom of the bed, the wide ones were carried |

**About the theory.** The classic equations were made for heavy vehicles. The thesis H says itself that they miss the sinking by slip and are inaccurate for light, small wheels. It repairs them by making the sand softer as the slip grows. I use that repair in sum 1.

**Looked for and not used:** a well known review of slip sinkage (Lyasko 2010) and a newer thesis on wheels in deep sand. I could not open them, so no number comes from them.

## 3. Two independent sums

**Sum 1, classic.** Pressure under the wheel grows with depth (Bekker, Wong and Reece), and slip makes the sand softer: as measured in H for ribbed wheels, fitted by me to I for smooth ones. **The step from slip to turns is my own idea:** sand under a slipping wheel is rubbed over a certain length before the wheel has passed. A wheel on the spot rubs it over the length of its rim times the turns. Equal length, equal softness. Backing out: rolling, plus the steepest moment at the wall of the pit, at most 33 degrees.

**Sum 2, a hole and lifting.** Each turn throws out a thin layer of sand, and sand slides back from both sides. Layer 0.3 to 2 mm for smooth wheels and 2 to 13 mm for ribbed ones, chosen by me to fit I, A and R. Backing out: lifting the weight out of the hole, spread evenly over the way, plus rolling at 0.05 to 0.2 of the weight (guess).

**They share two things:** the depth at 0 turns comes from sum 1 in both, and both lean on source I. So they are independent in the digging and the pull, not in everything.

**Check of sum 1 against the measurements** (best value, range in brackets):

| | Measured | Calculated |
|---|---|---|
| H at 50 % and 80 % slip | 22 and 44 mm | 28 (19 to 39) and 43 (29 to 62) mm |
| A at 0 %, 50 %, 70 % | 18, 27, 33 mm | 13 (9 to 19), 25 (17 to 36), 34 (23 to 49) mm |
| M buried (width guessed) | 35 mm | 31 (20 to 46) mm |
| I, 63.9 N, 95 % | 24.5 mm | 34 (23 to 48) mm |
| **I, 14.9 N, 90 %** | **7.5 mm** | **14 (10 to 20) mm, too deep** |

The stiffness of the sand was chosen after seeing these points, so this shows that the sum can fit them, not that it predicts. **For the light smooth wheel it digs too deep, and that is the case closest to our cart.** Trust its low end more there.

### Results: best value, range in brackets

"Pull / weight" is the pull needed for each newton of load. **Over 0.3 our motor can not do it.** Sinkage stops where the belly lies on the sand.

**Printed cart wheel, 95 x 14 mm, smooth, 5 N**

| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |
|---|---|---|---|---|
| 0 | 13 (9 to 20) | 13 (9 to 20) | 0.5 (0.4 to 0.7) | 0.1 (0.1 to 0.2) |
| 0.25 | 17 (12 to 24) | 14 (9 to 21) | 0.9 (0.8 to 1.1) | 0.2 (0.1 to 0.3) |
| 0.5 | 18 (13 to 26) | 15 (10 to 23) | 1.0 (0.8 to 1.2) | 0.2 (0.1 to 0.4) |
| 1 | 19 (13 to 28) | 16 (10 to 25) | 1.1 (0.9 to 1.3) | 0.3 (0.2 to 0.4) |
| 2 | 20 (13 to 29) | 18 (11 to 29) | 1.1 (0.9 to 1.3) | 0.3 (0.2 to 0.5) |
| 5 | 20 (14 to 29) | 23 (14 to 36) | 1.1 (0.9 to 1.3) | 0.4 (0.3 to 0.7) |

**The same, 10 N**

| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |
|---|---|---|---|---|
| 0 | 21 (13 to 31) | 21 (13 to 31) | 0.7 (0.5 to 0.9) | 0.1 (0.1 to 0.2) |
| 0.25 | 25 (17 to 36) | 21 (14 to 33) | 1.2 (0.9 to 1.4) | 0.2 (0.1 to 0.3) |
| 0.5 | 27 (18 to 39) | 22 (14 to 34) | 1.3 (1.0 to 1.6) | 0.2 (0.1 to 0.4) |
| 1 | 29 (19 to 42) | 23 (15 to 36) | 1.3 (1.1 to 1.6) | 0.3 (0.2 to 0.4) |
| 2 | 30 (20 to 44) | 25 (16 to 40) | 1.3 (1.1 to 1.6) | 0.3 (0.2 to 0.5) |
| 5 | 31 (20 to 45) | 30 (18 to 48) | 1.3 (1.1 to 1.6) | 0.4 (0.3 to 0.7) |

**Wide wheel, 100 x 50 mm, ribbed, 5 N**

| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |
|---|---|---|---|---|
| 0 | 7 (5 to 11) | 7 (5 to 11) | 0.4 (0.3 to 0.4) | 0.1 (0.1 to 0.2) |
| 0.25 | 18 (13 to 25) | 14 (8 to 21) | 1.0 (0.9 to 1.1) | 0.4 (0.2 to 0.5) |
| 0.5 | 22 (15 to 31) | 18 (10 to 28) | 1.0 (0.9 to 1.1) | 0.4 (0.3 to 0.7) |
| 1 | 25 (17 to 36) | 25 (13 to 39) | 1.0 (0.9 to 1.1) | 0.6 (0.4 to 0.8) |
| 2 | 27 (18 to 39) | 35 (18 to 53) | 1.0 (0.9 to 1.1) | 0.7 (0.4 to 1.0) |
| 5 | 29 (19 to 42) | 53 (30 to 53) | 1.0 (0.9 to 1.1) | 1.0 (0.6 to 1.0) |

**The same, 10 N**

| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |
|---|---|---|---|---|
| 0 | 11 (7 to 16) | 11 (7 to 16) | 0.4 (0.4 to 0.6) | 0.1 (0.1 to 0.2) |
| 0.25 | 26 (18 to 36) | 17 (10 to 26) | 1.1 (1.0 to 1.2) | 0.3 (0.2 to 0.5) |
| 0.5 | 32 (22 to 46) | 21 (12 to 33) | 1.1 (1.0 to 1.2) | 0.4 (0.3 to 0.7) |
| 1 | 37 (25 to 53) | 28 (15 to 45) | 1.1 (1.0 to 1.2) | 0.5 (0.3 to 0.8) |
| 2 | 41 (27 to 53) | 38 (20 to 53) | 1.1 (1.0 to 1.2) | 0.7 (0.4 to 1.0) |
| 5 | 44 (29 to 53) | 53 (32 to 53) | 1.1 (1.0 to 1.2) | 0.9 (0.6 to 1.0) |

**Wide wheel, 100 x 50 mm, smooth, 5 N**

| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |
|---|---|---|---|---|
| 0 | 7 (5 to 11) | 7 (5 to 11) | 0.4 (0.3 to 0.4) | 0.1 (0.1 to 0.2) |
| 0.25 | 10 (7 to 14) | 8 (5 to 13) | 0.7 (0.6 to 0.8) | 0.2 (0.1 to 0.4) |
| 0.5 | 11 (7 to 15) | 9 (6 to 15) | 0.7 (0.6 to 0.9) | 0.2 (0.2 to 0.4) |
| 1 | 11 (8 to 16) | 11 (7 to 18) | 0.8 (0.6 to 0.9) | 0.3 (0.2 to 0.5) |
| 2 | 11 (8 to 16) | 14 (8 to 23) | 0.8 (0.6 to 1.0) | 0.4 (0.2 to 0.6) |
| 5 | 12 (8 to 16) | 20 (12 to 35) | 0.8 (0.6 to 1.0) | 0.5 (0.3 to 0.8) |

**The same, 10 N**

| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |
|---|---|---|---|---|
| 0 | 11 (7 to 16) | 11 (7 to 16) | 0.4 (0.4 to 0.6) | 0.1 (0.1 to 0.2) |
| 0.25 | 14 (10 to 20) | 12 (8 to 18) | 0.8 (0.7 to 1.0) | 0.2 (0.1 to 0.3) |
| 0.5 | 16 (11 to 22) | 13 (8 to 20) | 0.9 (0.7 to 1.1) | 0.2 (0.1 to 0.4) |
| 1 | 16 (11 to 23) | 14 (9 to 23) | 0.9 (0.8 to 1.2) | 0.3 (0.2 to 0.5) |
| 2 | 17 (11 to 24) | 17 (10 to 28) | 1.0 (0.8 to 1.2) | 0.4 (0.2 to 0.6) |
| 5 | 17 (12 to 24) | 23 (14 to 40) | 1.0 (0.8 to 1.2) | 0.5 (0.3 to 0.8) |

The cart wheel with ribs is in `src/dig.txt`.

**How the point of no return was counted:** a rover that could drive before has some push to spare. So I took its rolling share as 0.2 of the weight at most. By sum 1 alone, narrow wheels need more than 0.3 of their weight just to roll in this sand. Such a rover is stuck before it slips. That is a warning about narrow wheels, or about sum 1.

## 4. The test for this week

[TURN_TEST.pdf](TURN_TEST.pdf): a toy car or the printed cart, 2 kg, two wheels turned by hand, then a pull with the luggage scale. 15 pulls, about 30 minutes. Prediction for a 2 kg cart with smooth wheels, in kg on the scale:

| Turns | Sum 1 says | Sum 2 says | Lowest to highest of both | All four wheels, sum 1 | All four wheels, sum 2 |
|---|---|---|---|---|---|
| 0 | 1.0 | 0.2 | 0.1 to 1.3 | 1.0 | 0.2 |
| 0.25 | 1.5 | 0.3 | 0.2 to 1.8 | 1.9 | 0.4 |
| 0.5 | 1.5 | 0.3 | 0.2 to 1.9 | 2.0 | 0.5 |
| 1 | 1.6 | 0.4 | 0.2 to 2.0 | 2.1 | 0.6 |
| 2 | 1.6 | 0.4 | 0.3 to 2.0 | 2.2 | 0.7 |
| 5 | 1.6 | 0.5 | 0.3 to 2.0 | 2.3 | 0.9 |

- **Look at 0 turns first. 0.8 kg or more: sum 1 is better. 0.4 kg or less: sum 2 is better. Between: neither.** Before it, pull the cart once over a smooth table and take that off: it is the friction of its own axles.
- **How it grows does not decide.** From 0 to a quarter turn both sums grow about 1.4 times. An earlier version of this page and of the sheet used that as the sign, and that was wrong.
- **Only two wheels are dug in.** For all four: twice the pull, minus the pull at 0 turns. **0.6 kg there is the line** for a motor that pushes 0.3 times the weight of 2 kg.
- Both are wrong if the pull does not grow at all in three rounds. Then smooth narrow wheels do not dig themselves in, and the question must be asked again with ribs.

**What the test does not show:** a motor turns faster and shakes less than a finger, and a real rover backs out by its own wheels, which can dig again. The scale shows the pull that is needed, not that the wheels can give it.

## 5. What it means for the warning

At 0.2 m/s a 95 mm wheel makes 0.67 turns a second. If the rover suddenly stands still and the wheels spin on:

| | Smooth, best guess of sum 2 | Ribbed, best guess of sum 2 |
|---|---|---|
| Left when the wheels spin fully | about 1.2 turns, 36 cm of rim, **1.8 s** | about 0.17 turns, 5 cm of rim, **0.25 s** |
| Alarm after 1 s | just in time, if somebody stops at once | too late |
| Alarm after 2 s | too late | too late |
| Our program today, about 3.6 s (simulated) | too late | too late |
| The same at 0.05 m/s, a quarter of the speed | 7 s left | 1 s left |

The ranges are wide: from almost nothing to 9 seconds (smooth) or 1.4 seconds (ribbed). By sum 1 there is no time at all.

**But slip does not jump from 0 to 100 %.** In G it took about 2 seconds to build up, in M the rover crept on for 10 seconds at a slow wheel speed. While it still creeps, it reaches fresh sand and digs less. So the time is won **before** full slip.

**Findings for the people who write the detector, as questions:**
1. Can it say "half of the way is lost" and not only "I stand still"? Today a wheel that loses half its way counts as moving.
2. Can the rover drive slowly on sand? A quarter of the speed gives four times the time.
3. A person drives. If the person needs a second to react (guess), the alarm has to come a second earlier still. Could the wheels stop by themselves?
4. Stopping is always safe, backing out is not. Is "stop the wheels" the first step, and "think" the second?

## 6. How sure

- It is a matter of a few turns at most, not tens: 80 %.
- Ribbed wheels dig several times faster than smooth ones: 85 %.
- The best guess for smooth wheels is right within a factor of 3: 35 %. For ribbed ones: 35 %.
- 2 seconds at full slip is too late for a ribbed rover at 0.2 m/s: 75 %.
