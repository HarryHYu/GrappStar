# The toy car pulled forward out of its hole by a line: a forecast, written before the test

29 December 2026. **All of this is a computer simulation. Nothing was built or tested.** MuJoCo moves the car; **the sand is our own force law** (not grains). Same law as in [PREDICTION.md](PREDICTION.md), nothing changed. Code: [sim/forecast.py](sim/forecast.py), numbers: [forecast.csv](forecast.csv).

The test is the one planned in `docs/report/paper/where_it_helps/experiment/PLAN.md` (branch `film/launch`, commit 84ce636a): car 2 kg, wheels 9.2 cm, axles 22 cm apart, balance point in the middle, pressed into sand up to the axles (4.6 cm), a level line at 5, 18 or 40 cm, pulled about 1 cm a second.

**About the heights.** 2, 5 and 9 cm do not keep the ratio of 8, 18 and 55 cm. What counts for tipping is height ÷ axle distance. On a rover with axles 30 cm apart, 5 / 18 / 40 cm here stand for about **7 / 25 / 55 cm**.

## The forecast

![Pull for each case](forecast.svg)

Highest pull ÷ weight (times 2 = kg on the scale), 40 runs each. "Free": 5 cm forward. "Tips": both back wheels 1.5 cm above the sand first.

| line | wheels turning (no motor) | taped | driven slowly | spinning fast |
|---|---|---|---|---|
| low, 5 cm | 0.75, free | 2.4, free (2 of 40 tip) | 0.51, free | about 0, free |
| middle, 18 cm | 0.75, free | 0.78, **tips** | 0.52, free | about 0, free |
| high, 40 cm | 0.31, **tips** | 0.33, **tips** | 0.34, **tips** | about 0, free |

**The spread in the simulation is far too small** (mostly under 3 %). A pressed hole is climbed by geometry, and every run has the same shape. On real sand expect 15 % or more; the counts below assume 15 %.

## Which difference shows in ten tries

| Compare | pull | tipping |
|---|---|---|
| low turning against high turning (0.75 / 0.31) | yes | yes |
| middle turning against high turning (0.75 / 0.31) | yes | yes |
| low turning against low taped (0.75 / 2.4) | yes | no |
| low turning against low driven (0.75 / 0.51) | yes | no |
| middle turning against middle taped (0.75 / 0.78) | **no** | yes |
| low turning against middle turning (0.75 / 0.75) | **no** | no |

"Yes": seen (p < 0.05) in all of 2,000 imagined experiments of ten tries a side. "No": in 7 of 100 or fewer.

## If you have two hours: two cases, ten tries each

1. **Low line, wheels turning.** We say: comes free at about 1.5 kg.
2. **High line, wheels turning.** We say: tips at about 0.6 kg, before the car has moved.

**Our forecast fails if** the high line frees the car in more than 3 of 10, or its pull is not clearly under the low line's (we say less than half), or the low line tips the car.

**This is not the test of the paper.** What would prove the paper wrong is fixed beforehand in `experiment/PLAN.md`, section 5 (branch `film/launch`); only that rule counts. Twenty tries in sand are about 100 minutes, at a guessed 5 minutes each; the plan has its own shorter version on a table.

**Time left? Middle line, turning.** It is the closest call: free at 0.75, tipping at about 0.78, so on real sand it may well go either way. It also separates the paper's three input sets (free rolling 0.67 / 1.57 / 1.00 against tipping at 0.70).

## Beside the paper's own sums

| | paper, sets 1 / 2 / 3 | this simulation |
|---|---|---|
| free rolling | 0.67 / 1.57 / 1.00 | 0.75 |
| driven slowly | 0.43 / 1.00 / 0.68 | 0.51 |
| taped, low | 1.49 / 3.22 / 1.49 | 2.4 |
| tips at, 5 / 18 / 40 cm | 3.42 / 0.70 / 0.29 | not reached / 0.78 / 0.31 |

We had seen these sums when we ran it; the sand law was not touched. The tipping numbers agree partly because tipping is simple mechanics, not sand.

## Trust least

- **Spinning fast drives the car out by itself.** In real sand it would more likely dig in; our walls do not crumble and a pressed hole has no loose sand in it.
- **A pressed hole.** We said in PREDICTION.md that our pressed cases are the weaker ones, and this whole test is pressed. With the hole 0.7 radius deep, a balance point 2 cm further back, or the sand law without its fitted extra drag, no free/tips answer changed (10 runs each, cases low, middle, high turning and low taped).
- Both sides of the car alike; the line stays on the mast; a level line, no anchor.
