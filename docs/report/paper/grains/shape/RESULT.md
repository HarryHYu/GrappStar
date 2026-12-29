# Drill shape (grain simulation, part 7)

**Answer (SIMULATED, not measured):** a combined shape (mainly a much longer pitch, a little wider) gets the same depth with the same push in **16 to 30 % fewer turns** than today's drill. It does **not** clearly hold more. How large the gain is depends on the grain size in the simulation.

The exact sizes and the file of the new shape are deliberately not published here.

## One change at a time (coarse grains, 2 soil beds)
- **Goes in easier:** longer pitch (clearly), more cone-shaped, narrower. A longer point, thinner core or thinner wing change too little to count.
- **Goes in harder:** shorter pitch, straighter, blunter point, wider.
- **Holds more:** wider, straighter, blunter point. **Holds less:** narrower, more cone-shaped.
- Differences under about 10 % are noise (the soil beds alone differ by that much).

Figures: `fig1_turns.png`, `fig2_hold.png`. Every run with its settings: `results.csv` (case b = soil beds, fine = finer grains, dry = no stickiness, hard = stickier soil).

## Checks
| check (SIMULATED) | today: turns / hold N | candidate A: turns / hold N |
|---|---|---|
| coarse grains, 3 beds | 3.36 / 3.33 | 2.34 / 3.37 |
| finer grains, stickiness matched, 2 beds | 2.10 / 1.37 and 1.39 | 1.76 / 1.57 and 1.57 |
| stickier soil, coarse, 1 bed | 3.99 / 4.62 | 2.64 / 4.41 |
| dry soil, coarse, 1 bed | 1.61 / 1.09 | 1.58 / 1.26 |

## Re-run with SPIRIT's friction values, settled garden soil and dry sand (2 beds each)
Friction 0.5, rolling 0.25, settled at 0.3 (branch film/spirit). Stickiness for garden soil 0.036 N per contact (9000 Pa x grain diameter^2); dry 0. These are this program's linear contacts, not SPIRIT's LAMMPS law, and were not checked with a squeeze test or a buried plate here.

| soil, bed (SIMULATED) | today: turns / hold N | candidate A | candidate B |
|---|---|---|---|
| garden, 1 | 3.06 / 3.20 | 2.20 / 3.44 | 2.24 / 3.62 |
| garden, 2 | 3.07 / 2.98 | 2.18 / 3.15 | 2.27 / 3.22 |
| dry, 1 | 1.61 / 1.08 | 1.57 / 1.16 | 1.59 / 1.20 |
| dry, 2 | 1.59 / 0.94 | 1.56 / 1.10 | 1.58 / 1.23 |

Counted as a win only if better in both beds by more than 10 %:
- **Garden soil:** A and B go in with over 25 % fewer turns. Neither wins on hold.
- **Dry sand:** no gain in turns. B holds more (over 10 % in both beds, but only 0.1 to 0.3 N); A does not.
- The order of the shapes stays: the combined ones go in easier where the soil is sticky, and hold a little more in every bed.
These are a hint for a next version, not a reason to change today's print files.

## How
`grains.cpp` (own program, build line at its top): round grains, linear spring contacts with friction, rolling resistance and a constant pull at each contact for moisture; rigid drill from a distance table; turned at fixed speed with 1.3 N of push at 45 degrees, then pulled horizontally.

## What this can NOT tell
Nothing is measured. The grains are coarse, the soil of these runs is softer than a settled garden bed, the motor is not modelled, and print, breakage and fit in the dart were not checked.
