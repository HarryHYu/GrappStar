# After it slips: how much does the dart still hold?

29 December 2026. **Everything here is SIMULATED. We have never pulled anything.** Same grains and settings as in [hold](../hold/RESULT.md): today's dart, drills 50 degrees, rope 5 degrees upward.

## The answer

- **Stop early and drill in again on the spot, all the way.** In moist soil the dart then holds **about 90 % of the first pull if broken soil sticks again (75, 80, 112 %), and about 65 % if it stays loose (54, 57, 85 %).** Three soil fillings each. Without drilling in again, about 30 % is left after 2 cm.
- **Rule for the winch program: once the pull has been above 10 N, stop when it has fallen by 15 % within 3 mm of rope.** In 23 of 23 simulated slips in moist ground it stopped in time, in most of them 1 to 3 mm after the top with about 80 % of the pull still there (lowest 70 %). No false alarm in 34 pulls.

![Before and after](after.png)

## The four questions

| | Moist soil | Dry sand |
|---|---|---|
| **1. Drill in again on the spot,** all the way (point 47 mm deep) | 90 % if the soil sticks again, 65 % if not | 110 % (one run): sand forgets |
| Only to 28 mm deep | 41 % (one run, soil sticks again) | not run |
| **2. Move 5 / 10 / 15 cm,** soil stays loose | 99 / 68 / 85 % (one run each) | not run |
| **3. Short steps with pauses** | **not run** | **not run** |
| **4. Pull 1 / 2 / 5 mm after the top** | 95 / 87 / 54 % | 81 / 76 / 77 %, up and down, no clear fall |
| Pull at 1 / 2 / 5 mm of way, share of the top | 26 / 40 / 82 % | not usable, the start jerks |

- **From which distance is it like new? We can not say.** The three moves do not follow the distance, so the chance in the filling is larger than the effect. Moving was not clearly better than staying: 68 to 99 % against 54 to 85 %.
- In these runs the first pull ended when it was 20 % under its top, a little later than the 15 % rule.
- **Why the same spot works at all:** by then the dart has already slid 13 to 18 mm forward. It drills partly into fresh ground.
- **The rule stays silent in dry sand,** because the pull never gets to 10 N there. That does no harm: sand does not drop off.
- Steps with pauses: our grains do not creep and know no water. A pause would show almost nothing here, true or not.

## Against the forecast ([FORECAST.md](FORECAST.md), written first)

| Forecast | Came out |
|---|---|
| Same spot 60 % / 25 % | too low: 90 % / 65 % |
| Dry sand 90 % | about right: 110 % |
| Like new from 10 cm on | not shown |
| Falls 20 % within 4 mm after the top | right on average: 3 mm |

## What the drilling does that our grains do not show

- **The drills were forced in.** The soil pushed back with 6 to 16 N on the spot and about 25 to 30 N in the moved places. The dart weighs 2.5 N. Whether the real drills get in at all is the bigger question ([HOLD_THERE](../../../../next_version/drill_bite/hold_there/HOLD_THERE.md)): in settled soil they mostly do not.
- **The dart was laid down flat first.** After a real slip it stands nose up on its own plug.
- Real drills cut and carry soil up. Ours screw in without slipping and press the soil aside, which makes it firmer. Drilled into untouched soil, the dart held 39 N where broken soil stays loose, and 56 N where it sticks again. That second number is too kind.
- Real soil lies between "sticks again" and "stays loose". Wet soil is nearer to the first, dry crumbs to the second.
- The rule knows only the way at the dart. A long rope stretches, so the 3 mm must be tested on the real winch.

Files: `cycle.cpp` (program), `cyc.py` (the 12 runs of the batch; a 13th, same spot with filling 1, was the first try), `drop.py` (the rule, uses the pulls of `hold`), `after_curves.csv`, `fig_after.py`.
