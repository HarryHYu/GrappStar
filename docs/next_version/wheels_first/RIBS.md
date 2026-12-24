# Ribs for the wheels you already have

24 December 2026. **Nothing here was printed or tested by us.** MEASURED = by others. CALCULATED = `ribs.py`, all numbers in [ribs.txt](ribs.txt), rule and sources in [WHEELS_FIRST.md](WHEELS_FIRST.md). One page to print: [RIBS.pdf](RIBS.pdf).

## The answer

- **A printed ring with 24 ribs is the cheapest thing we know that could keep a small rover from getting stuck in dry sand.** On paper the narrow cart wheel goes from 53 to about 8 of 100 crossings with help. How sure? 8 is the middle, the range is **8 to 46**. A wider ring, 3 cm, comes to about 2 (1 to 6).
- **A few ribs bring little, 24 bring a lot.** MEASURED at 12 degrees: a smooth wheel slipped 84 %, with 6 low ribs 75 %, with 12 59 %, with 24 34 %. (Corrected on 24 December: this line said "few ribs can be worse than none", from the points at 8 degrees. There the six rib runs scatter from 16 to 49 %, too wide to say that.)
- **Yes, this makes our own anchor even less needed.**

## What to print

| Wheel | Rib height, 5 % | Ribs | Free gap between ribs |
|---|---|---|---|
| 6 cm | 3 mm | 24 | about 6 mm |
| 8 cm | 4 mm | 24 | about 8 mm |
| 10 cm | 5 mm | 24 | about 11 mm |
| 12 cm | 6 mm | 24 | about 14 mm |
| 15 cm | 7.5 mm | 24 | about 18 mm |

- **As wide as the wheel, better wider,** if there is room beside it. Straight ribs, all the way across, 2 to 2.5 mm thick (a guess for the print).
- **Only 3 % high?** Then take about 36 ribs. **More than 5 % high** pushes harder, but digs faster when it slips.
- **Why 24:** MEASURED twice. With ribs of 6 to 11 % of the radius more ribs helped up to 24, with the lowest ones up to 48 ([2012, figure 11](https://publications.ri.cmu.edu/storage/publications/pub_files/2012/10/SkoniecznyIROS2012.pdf)). With 5 mm ribs on a 15 cm wheel 24 were better than 12, and 48 not better than 24 ([2012, figure 5](https://www.jstage.jst.go.jp/article/jsmermd/2012/0/2012__1A2-L06_1/_article/-char/en)). The rule of the first paper gives 18 to 35 for our case, depending on the slip.
- **Check first:** the rover needs 1 cm more height at every wheel. **The motor must turn harder.** On a hard floor ribs rattle.

**The ring to print is the one with screws:** [RIB_RING](rib_ring/RIB_RING.pdf), for our cart 4.0 h, 115 g, 8 screws M3 x 8. No glue, comes off again. It is tested on the second sand morning, in place of the hand winch ([SAND_DAY_PLAN](../test_days/SAND_DAY_PLAN.pdf)).

Older, kept as history: **one glued ring** for our printed cart wheel (9.5 x 1.4 cm): [ribs_ring_95mm_PLA.stl](ribs_ring_95mm_PLA.stl), 24 ribs of 5 mm, 108.6 mm over the ribs, 13.5 g if printed full. It slides on with 0.2 mm of play all round and is held with glue. **Drawn only: not sliced, not printed.** Other sizes: `ring(D, width)` in `ribs.py`. Print one, see if it fits, then the other three.

**No printer?** Cord wound round the rim first, see the box on [RIB_RING](rib_ring/RIB_RING.pdf). Or glue 24 match sticks or pieces of a drinking straw across the wheel. [A NASA classroom activity](https://www.nasa.gov/stem-content/gaining-traction-on-mars-hands-on-activity/) lets pupils do nearly this with straws and toothpicks in play sand.

## What the rule says

Rover of 3 kg, loose dry sand, gentle slopes. Help needed in 100 crossings, smooth, then with ribs. In brackets the lowest and highest of four fits.

| Wheel | 1.5 cm wide | 3 cm wide | 5 cm wide |
|---|---|---|---|
| 6 cm | 74 → **22** (22 to 91) | 60 → **10** (10 to 58) | 47 → **5** (5 to 25) |
| 8 cm | 61 → **12** (12 to 65) | 43 → **5** (4 to 21) | 30 → **2** (1 to 5) |
| 10 cm | 48 → **6** (6 to 35) | 30 → **2** (1 to 6) | 18 → **0** (0 to 1) |
| 12 cm | 38 → **4** (3 to 15) | 20 → **1** (0 to 2) | 10 → **0** |
| 15 cm | 24 → **1** (1 to 4) | 10 → **0** | 4 → **0** |

- **Trust the right side and the lower rows. The upper left corner is nearly a guess:** no smooth wheel so heavily loaded was measured, and only four ribbed ones. Nobody we found has measured smooth against ribbed on such a narrow, loaded wheel.
- MEASURED where both were tried: ribs lift the push from 0.18 to 0.27 (5 mm) and 0.36 (15 mm) of the weight, in another laboratory from 0.19 to 0.31 and 0.35. **The smooth wheels of the first one were covered with sandpaper.** Smooth plastic may be worse, so the ribs may bring more.
- **Not on steep sand:** over 10 to 15 degrees the narrow ribbed wheel gives up too.
- **Once it slips, a ribbed wheel digs in faster.** Stop early all the same.

## 30 minutes at the table: do ribs help a narrow, heavily loaded wheel?

**The luggage scale is too coarse,** the pull is a few grams. So the distance decides. Tray, motor, ruler and board as in [WHEEL_CHECK.md](../../../jetson_smart/WHEEL_CHECK.md), and set up before. **An adult is there. Battery out before a hand goes to the wheel. Glasses on.**

1. Two of the printed 4 cm wheels: **P** as printed (20 ribs, 0.8 mm), **T** with smooth tape round it until the ribs are gone. **170 g** on each, coins included: like 3 kg on the narrow cart wheels. The coins go on the pencil, right above the wheel, as in step 2 of [DIG_IN.md](../../../jetson_smart/DIG_IN.md). Else it tips over.
2. No cup, no thread. Stir and smooth the salt. **Battery out, then before every run scoop out a lane 2 cm deep in the salt under the motor, 3 to 7 cm beside the wheel.** Else the motor can touch the salt: we expect the heavy wheel to sink 11 to 17 mm, and there are only 14. Hold **forward** for 5 seconds or until 20 cm. Write the way in cm.
3. **Six rounds.** In each round both wheels, a coin says which goes first: 12 runs.
4. Both reach 20 cm every time? Hang a cup on both, 6 g, and start again. Motor touches the salt all the same? 100 g on both wheels, start again. It gets hot: stop, no result.

| Round | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| P, cm | | | | | | |
| T, cm | | | | | | |

| P farther than T | It means |
|---|---|
| **6 of 6** | Ribs help here. By luck in 2 of 100 |
| 5 of 6 | Probably. By luck in 11 of 100: six more on another day |
| 4 or fewer | Ribs of this height do not help such a wheel, or too little to see |
| Both stand still, always | **We were wrong:** low ribs do not save a narrow wheel. Print a wide one |

**Our guess, before any try: P goes farther in 6 of 6 (5 to 6), T comes less than 5 cm (0 to 12).**

**What it can see** (CALCULATED, if runs scatter by 3 % of the weight): a difference of 14 g of push is found with 6 of 6 in 83 of 100 tests, 7 g only in 32. We expect about 18 g. **What it can not show:** the 5 mm ribs of the ring, real sand, a slope, a whole rover.

## Is it new, and what about our anchor?

**The physics is not new.** That ribs help, how many and how high, was measured before 2012. A ring to put on is a small idea, and we did not search for patents. What is missing is a simple table like the one above, proved by a test.

**The honest line:** our anchor sum starts with a rover that is stuck. For a 3 kg rover "no machine" wins there in 58 of 100 places, 65 with narrow smooth wheels, 51 with the best ones ([wheels_new_fit.txt](../which_way/wheels_new_fit.txt)). Now count how often it gets stuck at all: **of 100 crossings one of our machines would be the answer in about 18 with narrow smooth wheels, in 4 with 3 mm ribs, in under 1 with 5 cm wide ribbed ones.** Rough, because two guessed sums are multiplied. So a few grams of plastic on the wheel take away most of the work of every anchor we have drawn.
