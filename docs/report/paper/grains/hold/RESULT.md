# How much do the two drills hold? A simulation grain by grain

29 December 2026. **Everything here is SIMULATED unless a line says "measured by others". We have never pulled anything.**

## The answer

| Dart as it is: drills at 50 degrees, fully in (point 47 mm deep), rope 5 degrees upward | Highest pull | Left after 2 cm | Our own sum |
|---|---|---|---|
| **Settled moist soil,** 5 kPa of stickiness | **38 N** (34, 37, 44) | 11 N (8, 10, 15) | 38 N (20 to 60) |
| Dug bed, 2 kPa | 17 N | 9 N | 17 N (10 to 28) |
| Damp sand, 1 kPa | 16 N | 8 N | 14 N (8 to 25) |
| **Dry sand,** medium | **5.7 N** (5.4, 5.8, 6.0) | 4.8 N (4.1, 4.4, 5.7) | 6 N (3 to 14) |
| Dry sand, loose / dense | 5.1 / 6.4 N | 4.8 / 5.1 N | |

In brackets: three different fillings of the soil box. One filling where there are no brackets. "Highest" is the mean over 3 mm of way.

- **The grain picture agrees with our own sum in all four grounds.** That checks the formula. It does not check the ground: both use the same stickiness, and nobody measured it in our garden.
- **Tipping is the weak point.** The nose comes up over the tail. If the body could not tip, the same drills would hold 119 instead of 44 N in moist soil and 9.0 instead of 6.0 N in dry sand (same filling).
- **The rope should leave as low as possible.** Tied 5 mm above the ground instead of 18 mm, the dart holds about a third more in dry sand and half more in moist soil. This held in all three fillings.
- **Steeper drills hold more:** 70 degrees 85 N in moist soil, 7.4 N in dry sand. The point is then 64 mm deep, so most of this is depth.
- **Turning drills do not help.** They held less in all eight pulls.

![Pull against way](force_way.png)

## Drill angle and rope angle

![Highest pull for each angle](angles.png)

- **Drill angle, rope 5 degrees upward, mean of three fillings:**

| Drill angle | Point is deep | Moist soil | Dry sand | Half in: moist soil | Half in: dry sand |
|---|---|---|---|---|---|
| 35 | 27 mm | 20 N | 4.7 N | 11 N | 2.3 N |
| 45 | 41 mm | 34 N | 5.4 N | 18 N | 3.0 N |
| **50, today** | 47 mm | **38 N** | **5.7 N** | 22 N | 3.3 N |
| 70 | 64 mm | 85 N (74 to 104) | 7.4 N | 35 N | 3.9 N |

  The half-in numbers are single fillings, except at 50 degrees.
- **Rope angle: up to 30 degrees it hardly matters for today's dart with the drills fully in.** 0 / 5 / 10 / 20 / 30 degrees: 46 / 44 / 43 / 46 / 45 N in moist soil, 5.9 / 6.0 / 6.3 / 6.3 / 7.0 N in dry sand (one filling). The fillings alone differ by more than that.
- **A steep rope is bad when the drills are only half in.** At 30 degrees the dart holds 13 instead of 23 N in moist soil and 2.7 instead of 3.6 N in dry sand. Up to 20 degrees the loss is small. At 70 degrees fully in it costs too: 70 instead of 104 N in moist soil.
- **85 to 104 N at 70 degrees is more than the 80 N of our rope test.** There something on the dart may give way before the soil does.

## How the soil breaks

![A slice through the soil beside one drill](breaks.png)

- **Moist soil comes out as one plug** between drill and tail. After 2 cm the nose is 32 to 45 degrees up, the drill stands almost upright and more than half of the hold is gone. **When it slips in moist soil, stop pulling and shoot again.**
- **Dry sand is ploughed.** The nose comes up 15 to 18 degrees and most of the hold stays, but it was small from the start.

## What helps and what does not

![What helps](what_helps.png)

The bars show one and the same soil filling, the table all of them.

| Change, 50 degrees, fully in | Moist soil | Dry sand | Fillings |
|---|---|---|---|
| Dart as it is | 38 N (34 to 44) | 5.7 N (5.4 to 6.0) | 3 |
| Rope tied 5 mm above the ground, not 18 | **58 N** (52 to 68) | **7.6 N** (7.2 to 8.0) | 3 |
| Rope tied 40 mm further toward the nose, same height | 32 N (29 to 36) | 4.8 N (4.7 to 5.0) | 3 |
| Rope tied 20 mm further toward the nose | 39 against 44 N | 5.0 against 6.0 N | 1 |
| Body can not tip at all | 119 against 44 N | 9.0 against 6.0 N | 1 |
| The same, body does not touch the ground | 112 against 44 N | 9.0 against 6.0 N | 1 |
| Dart weighs 1 kg, not 255 g | 62 against 44 N | 14.4 against 6.0 N | 1 |
| Drills turn inward, 100 / 400 turns a minute | 40 / 25 against 44 N | 4.6 / 5.0 against 6.0 N | 1 |
| Drills turn outward, 100 / 400 turns a minute | 32 / 19 against 44 N | 4.3 / 4.3 against 6.0 N | 1 |

- **Moving the tie toward the nose makes it worse, not better.** The rope rises toward the rover. Tied further forward at the same height, its line passes higher above the tail edge, over which the dart tips.
- **Does a flat body that braces help?** Yes, but not by touching the ground: only by not tipping. With and without ground contact the held-flat dart gives nearly the same.
- **Turning inward in moist soil needs up to 0.13 N m on each drill** at 100 turns a minute. Our firmware stops at about 0.087 N m. So the drills would stop anyway. One thing speaks for it: after 2 cm 20 N were left instead of 8 (one filling).
- The simulated pull runs at 80 mm a second. If the real winch is slower, 100 turns a minute there is more like the 400 here.

## How sure

| Check | Result |
|---|---|
| Finer grains, 5 / 3.3 / 2.5 mm, same smaller box | moist soil 45 / 45 / 43 N, dry sand 7.2 / 6.0 / 5.7 N. **Grain size changes the moist answer by 5 %, the dry one by 20 %** |
| Slower and faster pull, 40 / 80 / 160 mm a second | 43 / 44 / 53 N, 5.8 / 6.0 / 6.8 N: at 80 slow enough |
| Grains 2.5 times stiffer | 47 N, 5.8 N |
| Friction on the drill 0.2 / 0.4 / 0.6 (0.4 is GUESSED) | 42 / 44 / 45 N, 5.5 / 6.0 / 6.3 N |
| Flat plate pulled up from 2 widths deep, dry sand loose / medium / dense | breakout number 4.4 / 6.6 / 7.3. **Measured by others:** 3.8 / 5.2 / 8.3 (Fadl 1981) |
| Upright plate, 30 mm wide, dragged level at 20 / 30 / 40 mm depth | 1.3 / 2.7 / 6.2 N over the first 12 mm. **Measured by others:** 0.9 / 1.9 / 2.9 N at first, 1.8 / 3.7 / 6.5 N after 25 cm ([HOLD_THERE](../../../../next_version/drill_bite/hold_there/HOLD_THERE.md)). **We are 1.4 to 2 times too high at the start** |
| Strength of the dry grain mix against LAMMPS | highest friction angle 37 against 36 to 37 degrees, for an older filling in rows. At large squeezing LAMMPS gave 29 and we 35 degrees |
| A smoother moist soil, friction 0.35 | 36 N at 50 degrees, 71 N at 70 (one filling) |

- **Trust the comparisons more than the numbers.** Dry sand may be up to 2 times too kind. In moist soil the stickiness decides, and that differs from garden to garden.
- **The moist soil was never checked on a tool,** only in a squeeze test: 5.4 kPa, but a friction angle of 39 degrees, more than the 27 to 33 of our loam. The smoother soil above shows that this matters little at 50 degrees.
- **Two fillings differ by up to 30 %.** Do not read differences smaller than that out of a single pull.
- **We threw away our first pulls.** Their grains lay almost in rows, which holds too much. We saw it because two squeeze tests did not agree.

**What this can not do**
- The drills are put in place without drilling. Real drills loosen the soil, so the real hold is probably lower.
- "Half in" means: half the drill in the ground, body flat on it. The real dart would stand with its nose or tail up.
- No water, roots, crumbs, stones, crust or loose top layer. Broken moist soil sticks again when grains touch, which is kind to what is left after slipping.
- The arms are rigid. The real arm motor may give way first if the arms are not on their stops ([SOIL_CHECK](../../../../../kedge/soil/SOIL_CHECK.md), 4.2).
- Use the forces, not the ways: the grains are softer than real ones.
- At 10 degrees of rope only the 50 degree drills were pulled.

**What would settle it:** push the dart in by hand to full depth, pull it level with the luggage scale, three times with the rope at 18 mm and three times at 5 mm.

## How it was made

- Soil settings from [SETTINGS.md](../proof/SETTINGS.md) (branch film/spirit): friction 0.5, rolling 0.25, 2650 kg/m3, sizes 0.8 to 1.2 of the middle size. Stickiness as pull / diameter squared: garden soil 9000 Pa, dug bed 3000 Pa (filled loose), damp sand 1300 Pa.
- **Different from there:** own program `hold.cpp`, straight springs instead of Hertz contacts, no twisting resistance. It lets the whole dart tip and lift, uses the drill's true shape from `kedge/out37` and can turn the drills.
- Half the dart is computed, with a mirror in the middle. Box 240 x 111 x 105 mm, about 27,600 grains of 5 mm. Walls 80 mm (5 drill diameters) away at the side and in the direction of the pull, 62 mm or more behind the drill, the floor 41 mm below the point at 70 degrees. A smaller box gave 45 instead of 44 N in moist soil and 7.2 instead of 6.0 N in dry sand (one filling each).
- Dart 255 g, turning point, tie and tail edge as in `kedge/soil/dart_hold.py`.
- `pulls.csv`: every pull with all its settings. `curves.csv`: pull against way. Files: `hold.cpp` (program), `sdf.py` and `plate.py` (shapes), `runq.py` and `pulls.txt` (the list), `sum.py`, `table.py`, `figs.py`, `fig_break.py` (numbers and figures), `lammps_check.py`.
