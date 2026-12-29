# Grain simulation, part 5: Mars, Moon and bigger darts

29 December 2026. **Everything here is SIMULATED. Nothing was measured, no dart has been in soil.** Nearly 90 pulls through a box of grains.

## The answer first

"Best" is the highest pull of the rope, "late" what is left while the dart is dragged on. The numbers are the lowest and highest of all runs.

| Today's dart (258 g), whole and free | Moon | Mars | Earth |
|---|---|---|---|
| Dry, clean grains, best | **1.0 to 1.1 N** | 2.4 N | **5.1 to 6.0 N** |
| Sticky like Moon dust (0.4 to 1 kPa), best | **7.7 to 9.6 N** | 9.8 to 11 N | **15 N** |
| The same, late | 3.2 to 6.6 N | 5.9 to 7.5 N | 9.8 to 13 N |

| Bigger darts on Earth, best | 1 | 1.5 | 2.5 | 4 times as long |
|---|---|---|---|---|
| Settled, moist garden soil (about 3 to 5 kPa) | **3.7 to 4.4 kg** | 10.9 kg | **33 to 36 kg** | **99 to 107 kg** |
| The same soil, softer to firmer | 2.6 to 6.3 kg | | 29 to 42 kg | 88 to 125 kg |
| Dry grains | 0.5 to 0.6 kg | 2.0 kg | 7.9 to 9.1 kg | 31 to 34 kg |
| Our own sums, garden soil | 2.7 or 3.9 kg | | 19 kg (11 to 26) | 53 kg (32 to 72) |

1. **Gravity.** In dry grains the hold goes with gravity almost in step: power **0.93 ± 0.03**. In dust that sticks a little only with power **0.3 to 0.4** (best) or 0.5 to 0.7 (late). So the Moon has 1/6 of the gravity, but the dart keeps about half of its hold in sticky dust.
2. **Size.** Power **2.9** in dry grains, **2.35** in garden soil (2.1 in firm to 2.6 in soft soil). Twice as long holds about 7.6 times as much dry, about 5 times in garden soil.
3. **"2.5 times holds about 20 kg, 4 times about 50 kg": too low in this simulation,** by 1.7 and 2 times. Today's size agrees with our sums (38 N). The difference is the growth: our sums grow with power 2.15. **Do not raise the film's numbers because of this.** Nobody has shown that a big dart gets its drills in, and the simulation leaves out things that make it weaker (below). "Rather low than high" is what we may say.
4. **A rover on the Moon.** It weighs 1/6, the dart keeps half: in sticky dust the same dart helps a rover about **3 times heavier** than on Earth. In dry clean grains there is no gain at all.

![Gravity](fig1_gravity.png)

![Size](fig2_size.png)

## What it means for a rover

How much pull a stuck rover needs is taken from our older pages and is a guess: 1.3 times its weight dug in with dead wheels, 0.62 times on a soft 20 degree slope with slowly turning wheels.

| Heaviest rover that today's dart could free, in sticky dust | Moon | Earth |
|---|---|---|
| Dug in, by the best pull | 3.6 to 4.5 kg | 1.2 kg |
| Dug in, by the late pull | 1.5 to 3.1 kg | 0.7 to 1.0 kg |
| Soft slope, by the best pull | 7.6 to 9.5 kg | 2.5 kg |

- A **20 kg rover** on the Moon needs about 20 N on the slope and 42 N dug in. Today's dart does not reach that. Simulated in the same dust: 1.5 times as long 19 N, **2 times 37 N, 2.5 times 63 N** (late 10, 23 and 46 N). If everything simply grows, such darts have 2 and 4 kg, that is 10 and 20 % of the rover.
- On the Moon the hold drops by up to two thirds once the dust has broken. So pull slowly and stop at the first slip.
- This is a little kinder than [our older sum](../../../../next_version/moon_mars/MOON_MARS.md) (5 N, 2 to 6), but it says the same: **today's dart is too weak for the Moon.**

## Why the dart is weak: it rides up

| Best pull, N | Pair held straight by force | Whole dart, free | Share |
|---|---|---|---|
| Earth, dry | 11 | 5.4 to 6.0 | half |
| Earth, sticky (0.4 to 1 kPa) | 45 | 15 | a third |
| Moon, sticky (0.4 to 1 kPa) | 34 | 8.5 to 9.6 | a quarter |

The free dart lifts its nose and slides up out of its holes. The screws could carry 2 to 4 times more. **Something that keeps the nose down is worth more than a longer screw.** Size also helps in this way: a big dart is heavy. At 4 times the length with half the weight it holds 90 kg in place of 99 to 107.

![Held or free](fig3_free_or_held.png)

![Cut](fig4_cut.png)

## How it was done

- LAMMPS with its grain package. Balls of 2650 kg/m3, sizes 0.8 to 1.2 of the middle, Hertz contacts, sideways friction, rolling resistance, and a constant pull at each contact for the stickiness.
- The drill as drawn now (round 11): thread 13 mm, core 9.6 to 6 mm, pitch 12 mm, 65 mm in the soil, 50 mm deep, 49.75 degrees, two of them 46 mm apart. **Our older sums used the older drill of 16 mm.** The dart is a round belly with 258 g that may rise, sink and tip. The rope pulls 6 degrees upward at the tail.
- Half of the pair, with a smooth mirror wall in the middle. Next wall 75 mm sideways (5.7 drill widths), 110 mm in front of the point, floor 50 mm below it (3.8 widths, less than the 5 asked for: the soil breaks upward, not down).
- Two kinds of ground. *Dense*: solid share 0.62, friction angle 37 degrees at the peak and 30 later. *Medium*: 0.60, 33 degrees, with the settings of branch `film/spirit` for garden soil (k = 9000 Pa, from 5000 to 15000). Checked with my own small shear box (`shear.csv`): it gives about 2.8 kPa at low and 4.7 kPa at high pressure there, theirs gives 5.
- For Moon and Mars the pull was slower by the root of gravity, for bigger darts faster by the root of the size. So nothing depends on speed.

## Checks

| Question | Answer |
|---|---|
| Finer grains, today's size (5.3, 4 and 3 mm; 2.5, 3.3 and 4.3 grains across the drill) | dry 5.9 to 6.0 / 6.0 / 5.4 N. Dense sticky 47 to 57 / not run / 45 N. Garden soil 37 to 44 / 37 / 38 N |
| Bigger dart in the **same** grains, not in bigger ones | 1 / 1.3 / 1.8 times as long: 37 to 44 / 74 / 143 N, power 2.2 ± 0.2. So the growth does not come from bigger grains |
| The same case in a freshly filled box | up to 20 % apart |
| Grains 4 times stiffer | today's size 44 in place of 37 N, 4 times as long 3 % more |
| Half the speed | changes it by 0 to 2 % |
| Smoother plastic (0.2 in place of 0.4) | 41 N, inside the spread |
| Loose ground in place of dense | 18 to 22 % less |
| Does it fit known rules? | dry, hard grains must give exactly power 1 for gravity and 3 for size. We get 0.93 and 2.94, because the simulated grains are softer than sand. **Take 1 and 3 for real dry sand** |

## What this can not say

- **Drilling in is left out.** The screws stand in the soil from the start. Real drills loosen it, and in firm soil they may stop half way.
- The grains are 10 or more times coarser than sand. Balls stand in for sharp Moon dust.
- No water, roots, crumbs, stones, crust or layers. Real ground gets firmer with depth, which helps a big dart. A crack in real fine soil runs more easily than in coarse grains, which hurts it.
- Broken soil sticks again when the grains touch. That is kind to the late pull.
- The angle of friction on the Moon is higher (42 degrees), the dust denser below 15 cm. Not in here.
- The ± is only the scatter of the line through these runs. The unknown soil is a much bigger doubt: count on a factor of 2 up or down.

## Files

`scale_grains.py` the program (its head says how to run it), `cases.txt` all runs, `results.csv` all pulls with their settings, `shear.csv` the shear box, `exponents.txt` the powers and the runs behind each, `analyse.py` and `slice.py` tables and figures.

**Why the free dart is weak, and what helps: [NOSE.md](NOSE.md).**
