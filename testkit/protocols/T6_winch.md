# T6 How strong and how fast is the winch?

**Why:** the launcher feels the pull only through the motor's current, so a scale has to teach it what the current means.

**Now?** No. Part A needs the winch of the first launcher set and its hand crank. Parts B and C need the motor side and its bench test. Part C also needs two springs on the launcher, they hold the sled in place, so it needs the written answer about the law too.

![Sketch](sketches/T6.svg)

## You need
- A: the winch on its board, a table, bottles
- B: a box or a sledge with bottles in it, on grass
- C: a post, 5 m of rope, a bungee cord, safety glasses
- luggage scale checked with T0, tape measure, phone

## Safety
- No feet and no hands under a hanging bottle. Never let go of the crank while it hangs: it spins back.
- Beside the rope, never in line with it.
- Never over 4 kg.

## Do it
1. **A. By hand crank.** Screw the winch's board to a table, as in the first building sheet, part A, test 4. Lift 0.5, 1, 1.5 and 2 kg by 20 cm, 3 times each. Write if the drum slipped. Not more than 2 kg.
2. **B. Speed.** Launcher on the ground, rope to the scale, scale to the box, box 4 m away. Two marks of tape on the rope, 1 m apart. Wind in as in `firmware/base/CALIBRATION.md`, section 3b. Film scale and rope. Write the load the scale shows most of the time, and the seconds from mark to mark. First without a box, then an empty box, then with bottles until it shows about 1, 2 and 3 kg. 3 times each.
3. **C. Scale against current.** In a row: launcher, 5 m of rope, scale, bungee, post. Measure the current with a loose rope first. Then `tow` with 10, 15, 20, 25, 30 and 35 N as in section 4 of that file, always from a loose rope. When it stops, write the current, the number on the screen and the scale.
4. Mix the order of the six pulls. Do all six 5 times.
5. For B and C write how many metres of rope are on the drum. A full drum pulls less for the same current.

## How many, and why
- C: 6 loads x 5 gives a line, and shows if it is straight.
- Speed: 3 a load is enough, the motor changes little.

## What spoils it
- No bungee: the rope goes tight with a jerk.
- A cold motor and a warm one differ. Write the order.
- The battery sinks. Note its voltage at start and end.

## Photos and film
- One film with the scale and the screen in the picture.
- The drum after each part: does the rope lie side by side?

## Stop when
- The scale shows 4 kg, or twice what the screen says.
- A gear jumps, the frame bends, or the motor is too hot to touch.

<!-- below: made by tools/make_sheets.py, do not edit -->

## Table to fill in

Same for all lines: Date: ______, Place: ______, Battery at start (V): ______, Battery at end (V): ______, Current, loose rope (A): ______, Rope on the drum (m): ______.

**A. By hand crank: lifted 20 cm without a slip?**

| Bottle (kg) | 1 | 2 | 3 | Note |
|---|---|---|---|---|
| 0.5 | yes / no | yes / no | yes / no |   |
| 1.0 | yes / no | yes / no | yes / no |   |
| 1.5 | yes / no | yes / no | yes / no |   |
| 2.0 | yes / no | yes / no | yes / no |   |

**B. Speed: seconds for 1 m of rope**

| Load wanted | The scale shows (kg) | 1 (s) | 2 (s) | 3 (s) | Rope on the drum (m) | Note |
|---|---|---|---|---|---|---|
| no box |   |   |   |   |   |   |
| empty box |   |   |   |   |   |   |
| about 1 kg |   |   |   |   |   |   |
| about 2 kg |   |   |   |   |   |   |
| about 3 kg |   |   |   |   |   |   |

**C. Scale against current**

| tow (N) | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 10 | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg |
| 15 | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg |
| 20 | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg |
| 25 | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg |
| 30 | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg |
| 35 | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg | current ............ A screen ............. N scale .............. kg |

Type the numbers into `enter.html`, or into a copy of `templates/T6_winch.csv`.
