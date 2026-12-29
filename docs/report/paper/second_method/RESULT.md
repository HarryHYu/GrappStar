# How much does the dart hold? A second method, made on its own

29 December 2026. **Every number here is SIMULATED or CALCULATED. The dart has never been in soil.** Black dart, 255 g, both drills, rope 6 degrees up. No result of the grain simulations was read before these numbers were fixed.

**Answer: with the drills all the way in, the simulated hold is about 28 N in settled moist loam (20 to 40 N, perhaps 50), 15 N in a dug bed, 11 N in damp sand, 5 N in firm and 4 N in loose dry sand. Our old sums stand: the soil program lies inside their range in all five grounds.**
**But the drills must be in. With the tips only 18 to 29 mm deep, the simulated dart gives way at 2 to 4 N and tips back onto its tail.** How deep the drills really get in hard ground, neither method can tell.

| Ground | (a) Force theory, scaled: low / middle / high | **(b) Soil program** | Old sum: middle (8 of 10 soils) |
|---|---|---|---|
| Dry loose sand | 3.7 / 5.6 / 7.5 N | **4.2 N** | 4 (3 to 5) |
| Dry firm sand | 8.0 / 11.6 / 17.7 N | **5.9 N** | 6 (5 to 8) |
| Damp sand, cohesion 1.25 kPa | 17.7 / 24.0 / 31.7 N | **11.8 N** | 14 (10 to 19) |
| Dug bed, 2 kPa | 13.9 / 18.7 / 24.5 N | **15.2 N** | 17 (12 to 23) |
| Settled moist loam, 5 kPa | 33.5 / 46.9 / 63.7 N | **28.4 N** | 38 (26 to 53) |

![The three answers side by side](compare.png)

Old sums: [SOIL_CHECK](../../../../kedge/soil/SOIL_CHECK.md), section 3.4. The other old sum in [HOLD_THERE](../../../next_version/drill_bite/hold_there/HOLD_THERE.md) (8, 15, 28 and 67 N at 60 mm) is higher than (b) everywhere, about twice as high in a bed and in loam.

## What we trust

- **(b) counts more than (a).** Without scaling (a) gives 10 to 172 N, far too much: for a small plate in dry sand it gives 3.6 to 6 times the force that others measured. So we multiply it by 0.17 to 0.55 (sand) and 0.17 to 0.35 (sticky soil) to meet published tests. After that it is only half independent.
- **Likely range of (b) in settled moist loam: 20 to 40 N** for a cohesion of 3 to 8 kPa. On published leaning blades (b) lies up to a quarter under the published sum, so up to about 50 N is possible.
- **In loam only the stickiness counts.** From 1 to 8 kPa the simulated hold goes from 10 to 40 N. A friction angle of 27 or 33 degrees instead of 30 changes nothing.

## Rope angle, soil program

| | 0 degrees | 6 | 15 | 30 |
|---|---|---|---|---|
| Settled moist loam | 27.3 N | 28.4 | 30.4 | 32.9 |
| Damp sand | 11.5 N | 11.8 | 12.3 | 13.2 |
| Dry loose sand | 4.1 N | 4.2 | 4.5 | 4.4 |

A flat or a steep rope makes little difference up to 30 degrees. (a) says the same.

## Drills only part of the way in: first it tips, then it may hold again

![Pull along the way](pull_way.png)

| Tips deep at the start | Loam: first 9 mm of way | Loam: best later | Dug bed: first / later | Damp sand: first / later |
|---|---|---|---|---|
| 38 mm | up to 7.3 N | 29 N, after about 27 mm | not run | not run |
| 29 mm | up to 3.9 N | 21 N, after about 30 mm | 3.2 / 12.9 N | 2.9 / 10.6 N |
| 18 mm | up to 2.6 N | 10 N at 37 mm, still rising | 2.5 / 6.3 N | 3.2 / 4.7 N |

- The old "2 to 3 N tips it back" comes out of the soil program on its own.
- **New:** if the pull goes on slowly, the dart tips back, the drills turn in the soil and it holds more again. This is the kindest case: the drills stand in unhurt soil, nothing crumbles, the pull is slow and steady. Do not plan with it before a test.

## Drilling in, method (a) only

![Way in against angle](drill_in.png)

If the thread grips from the first millimetre, it pulls itself in and the motor's limit (0.087 N m) stops it. Push 0.46 N, way along the drill in mm (60 is all in):

| Hardness of the ground | 27 degrees | 40 | 50 | 60 | 90 |
|---|---|---|---|---|---|
| Dug bed, 0.1 MPa | 60 | 60 | 60 | 60 | 60 |
| Dug bed, 0.3 MPa | 45 | 51 | 57 | 60 | 60 |
| Settled loam, 0.4 MPa | 30 | 42 | 48 | 51 | 54 |
| Settled loam, 0.6 MPa | 21 | 27 | 33 | 33 | 36 |
| Settled loam, 0.9 MPa | 15 | 18 | 21 | 24 | 24 |

- In sand it goes all the way in at every angle. Steeper is better than flat.
- **This is the kindest end, not a forecast.** If the thread finds no grip, 0.46 N presses the bare point only about 1 mm into 0.4 to 0.9 MPa (sum by hand: push over hardness). (a) cannot say which of the two happens. Our old sums say 5 to 13 mm in settled soil. Only a hand test settles it.

## Map: strength of the soil and moisture

![Map](map.png)

Soil program, drills all the way in, numbers cut and not rounded (`map.csv`). The rows change only the cohesion, with the factors of [HOLD_THERE](../../../next_version/drill_bite/hold_there/HOLD_THERE.md): rain and dry days measured by others (we take one value inside each range), **dry summer guessed**. The striped cells are the trap: most hold on paper, but the motor stops before the drills are in. In clean sand it is the other way round: damp holds, dry does not.

## Checks

| Check | Result |
|---|---|
| Wide smooth wall, sand, exact answer 225 N per metre | (b) 217 at the end |
| Same, 10 kPa and 30 degrees, exact answer 3689 | (b) 3194 at the end, 13 % low; at 38 degrees 26 % low, because our soil keeps its volume |
| Steel plate 30 mm wide in dry sand, 10 / 20 / 30 / 40 mm deep, measured by others 0.3 / 0.9 / 1.9 / 2.9 N at first | (b) 0.2 / 0.6 / 1.7 / 3.0 N. Not checked: their 25 cm of way (0.6 to 6.5 N) |
| Blade 50 x 100 mm in 10 kPa soil, sums by others: 60 degrees 290 N, 45 degrees 140 and 230 N | (b) 234 and 173 N |
| Same blade upright, sums by others 660 and 700 N | **(b) 377 N, much too low, not explained** |
| Grid 5 / 4 / 3 mm | loam 26.9 / 28.4 / 28.4 N, loose sand 4.9 / 4.2 / 4.6 N |
| Pull half as fast, or less than half as fast with the drills half in | no real change |
| Drill smoother or rougher (friction 0.2 / 0.55 instead of 0.35) | loam 26.3 / 30.6 N |
| Soil three times stiffer | loam 30.7 N, loose sand 4.7 N |
| Stickiness halved within 5 mm of the drills | loam 26.6 instead of 28.4 N, bed 14.5 instead of 15.2 N |

Plates: thesis on wheel lugs, blades: Chi and Kushwaha 1989, both linked in the two papers above.

## How it was done

**(a) Resistive force theory.** Force on every small piece of the true drill mesh = strength of the ground x depth x a published function of direction. Function and coefficients: [Agarwal, Goldman and Kamrin, PNAS 2023](https://arxiv.org/abs/2205.14920), supplement, table S3 and figure S4. Compared with the coefficients measured in poppy seeds and glass beads by [Li, Zhang and Goldman, Science 2013](https://arxiv.org/abs/1303.7065), table S2: a plate pressed down agrees within 13 %, a plate pushed along is half as strong in the newer one. Then weight, belly, rope and drills are balanced.
**The cohesion in it is our own addition** (stickiness counted as extra pressure). The papers are only for dry grains.

**(b) Our own soil program** (`mpm.cpp`, material point method). Elastic soil that yields by friction and cohesion. Half the dart with its true weight, free to slide, lift and tip, pulled slowly by the rope. Hold = the largest mean over 3 mm of way, between 3 and 14 mm.

## What the methods cannot do

- **(b) puts the drills into unhurt soil.** What drilling loosens is not simulated. The ring check above is only a guess at it.
- (b) takes the drill as a smooth 16 mm rod, soil between the threads. It does not turn.
- No roots, stones, crust, cracks, layers, or water that moves. One soil everywhere, also in the top 2 cm that the older paper counts as loose.
- No jerks, no swaying rope, no pull from the side, no second pull in the same hole.
- (a) knows neither the surface nor that the two drills help or disturb each other.
- **What settles it:** pull a drill at the depth it reached, three times, with the luggage scale.

One drill by hand: [FORECAST_ONE_DRILL.md](FORECAST_ONE_DRILL.md).

Files: `second_method.csv` (table), `map.csv`, `rft_hold.csv`, `rft_drill.csv`, `runs.json` (all runs of b), `report.txt`. Programs: `rft.py`, `run_rft.py hold` and `run_rft.py drill`, `mpm.cpp`, `runs.py`, `report.py`. Python with numpy, scipy, trimesh, fast-simplification, matplotlib.
