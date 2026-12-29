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

## How
`grains.cpp` (own program, build line at its top): round grains, linear spring contacts with friction, rolling resistance and a constant pull at each contact for moisture; rigid drill from a distance table; turned at fixed speed with 1.3 N of push at 45 degrees, then pulled horizontally.

## What this can NOT tell
Nothing is measured. The grains are coarse, the soil of these runs is softer than a settled garden bed, the motor is not modelled, and print, breakage and fit in the dart were not checked.
