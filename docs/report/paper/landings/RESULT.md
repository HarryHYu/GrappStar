# Thousands of simulated landings: can the drills start to work?

**All simulated. No real dart was thrown, and nothing here is measured.**

**Answer.** In 4898 of 5200 simulated landings, **94.1 % (93.5 to 94.8)**, today's dart ends with both drills able to touch the ground and the rope not round its body. High bumps close together and steep, stony ground beat it, and none of the ten small changes of the shape or the rope helped for sure.

"Good" only means that the drills *reach* the ground. Whether they bite and hold is a separate sum, and a much worse one ([NUMBERS.md](../../../NUMBERS.md)). Brackets are 95 % ranges (Wilson). They cover chance only, not mistakes in the model.

## How often

| Ground (simulated) | Good landings | Both drills 25 mm or more into the ground, if the soil lets them |
|---|---|---|
| flat | 999 of 1000, 99.9 % (99.4 to 100) | 100 % (99.6 to 100) |
| loose stones, 2 to 6 cm | 984 of 1000, 98.4 % (97.4 to 99.1) | 97.5 % (96.3 to 98.4) |
| smooth slope, 5 to 25 degrees | 1143 of 1200, 95.2 % (93.8 to 96.4) | 95.8 % (94.5 to 96.9) |
| bumps, 1 to 5 cm | 1092 of 1200, 91.0 % (89.2 to 92.5) | 84.7 % (82.6 to 86.7) |
| slope to 25 degrees with bumps and stones | 680 of 800, 85.0 % (82.3 to 87.4) | 78.5 % (75.5 to 81.3) |

The 94.1 % hangs on this mix of grounds, which we chose. Another mix gives another number.

- **How it lands:** the side touches first in 65 of 100, the nose in 31, the tail in 3. It comes to rest on its back in 48 of 100, on its side in 35, on its belly in 16.
- **Getting up:** of 2503 on the back, 2265 (90.4 %, 89.2 to 91.6) end with both drills reaching after **one** push of the leg, 79 more after two to four. Usual time 9 s from the back, 2 s from the side.
- **Rope:** 3/4 turn or more round the body at the end in 40 of 5200 (0.7 %, 0.5 to 1.1). It touches the leg or an arm in 10 of 100; whether that harms was not looked at.
- **Sliding and rolling after the first touch:** middle value 6 cm, 9 of 10 under 50 cm. On smooth slopes 9 of 10 under 1.7 m, the worst 16.5 m.

![Good landings on each ground](fig1_ground.png)
![Rest and moves](fig3_rest.png)

## Why it fails (302 of 5200)

| Reason | Count |
|---|---|
| **The program gives up although the dart lies under 45 degrees to the ground and both drills would reach** | 97 |
| slides or rolls away, about 1 m or more | 84 |
| gives up on its side, or leaning with a drill in the air | 52 |
| rope round the body | 29 |
| gives up on its back | 23 |
| program says "upright", but a drill hangs in the air | 17 |

**The three kinds of ground that beat it:** bumps over 3.5 cm less than 20 cm apart, 69 of 110 good (62.7 %, 53 to 72); slopes over 15 degrees with stones and bumps, 254 of 326 (77.9 %, 73 to 83); gentler slopes with stones and bumps over 3.5 cm, 131 of 161 (81.3 %, 74 to 87).

![Limits](fig4_limits.png)
![Three failed landings](fig5_poses.png)

## Which small change helps?

Ten changes were tried on the same 460 throws. Then the two most promising met fresh throws.

| Change (simulated) | Trial, 460 throws, points | Fresh throws, points |
|---|---|---|
| leg 105 mm instead of 125 | +1.9 (-0.5 to +4.4) | **-0.9 (-1.6 to -0.2)**, 5200 throws: slightly *worse*, the trial was luck |
| rope's eye on top of the tail | +0.2 (-2.1 to +2.5) | +0.2 (-0.6 to +1.1), 3925 throws: no gain, but on the back in 29 instead of 48 of 100 |
| leg 90 mm / 145 mm | -0.2 / -1.7, inside chance | not tried |
| eye at the belly; leg 105 and eye on top | -0.4 / +0.2, inside chance | not tried |
| rope brake just before landing (3 or 8 N) | -1.0 to -1.3, inside chance | not tried |
| flat sides on the round body rings | **-10.6 (-14.1 to -7.2)**, clearly worse | not tried |

- **Leave the leg at 125 mm and the rings round.**
- **The eye on top** makes the dart need its leg less: good without any leg push in 66 instead of 48 of 100. That is worth something only if the leg motor proves weak. Whether it fits the frame and the launcher was not checked.
- **Best hint: the program, not the shape.** If it drilled anyway where it now gives up lying nearly right, 4994 of 5200 (96.0 %, 95.4 to 96.6) would be good. This is counted from the last poses; such a program was not written or run.

![Ten changes](fig2_changes.png)

## How sure

**Speaks for it:** the dart's real program 5.2 runs unchanged inside, with the CAD shapes and weights (dart 37, 255 g). The throw agrees with the launcher's note within 0.1 m. Laid on smooth slopes it gets up in 120 of 120 up to 15 degrees, 32 of 40 at 20 and 25 of 40 at 25; the older simulation with another physics engine said 100, 86 and 64 %. Half the time step: 58 and 59 of 60 good on bumps, 59 and 57 on slopes, but single landings change.

**Friction and bounce** are guesses: friction 0.4 to 0.8, bounce (speed back after a hit) 0 to about 0.16. Both a third lower: 50 of 60 good on the hardest ground, both a third higher: 48, as before: 48. With only 60 landings each, a change of 10 points could hide there.

**What it can not do:** the ground is hard, so nose and leg do not dig in; no grass, roots or mud. Wind (0 to 6 m/s), spin and crookedness at the start are guessed. Only the last 0.5 m of the rope is modelled, heavier than the real one, and it can pass through itself. The motors have the strength of the papers, never measured, and nothing breaks or slips inside. The drilling is not simulated. **A real dart will probably do worse.**

**Three springs give 7.2 m/s, a little above the 5 to 7 m/s tried here.** Within that range speed made no difference: 93.9, 94.1 and 94.5 % from slow to fast.

## Do it again

`model.py` (models), `build.sh` and `landings.cpp` (simulation), `run.py` (all runs), `evaluate.py` (every number), `tables.py`, `figures.py`, `sens.py` (friction), `poses.py`. Counts: [by_ground.csv](by_ground.csv), [changes_trial.csv](changes_trial.csv), every landing in `all_landings.csv.gz`. The run with the eye on top was stopped by a time limit at 3925 of 5200.
