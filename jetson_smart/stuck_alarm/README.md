# Stuck alarm: know that the rover is digging itself in

**Answer: watch one thing, the way that is lost (ground speed from the camera against wheel speed). "Half of the way is lost" is the best rule we found. On real dig-ins of a big robot it came in time in 13 of 18, about 0.8 s ahead. In the simulation it warns 94 % of the rovers that would get stuck, in the middle 3 wheel turns (9 to 10 s) before there is no way back. The price: it also calls often (real robot: 17 an hour while really slipping but getting through, 4.5 an hour for nothing).**

**A learned detector is not worth it.** At the same number of alarms it beats a 10-line rule by a few points at most, and on the real recordings it is as poor as the strict rule.

**All of it is SIMULATED or taken from another robot. Nothing was measured on our rover.**

## What to do when it calls

**Stop the wheels. Back straight out, slowly. No ground gained after 2 s: stop again, then the anchor.** Stopping costs nothing but time.

| Simulated: of the rovers that would get stuck | Backing out frees | With the anchor after it |
|---|---|---|
| Nobody calls, a person sees it stand (1.5 s late) | 49 % (new soils 42 %) | 74 % (76 %) |
| **Alarm "half of the way is lost"** | **78 % (55 %)** | **92 % (85 %)** |
| Stricter rule, fewer alarms | 57 % (48 %) | 81 % (81 %) |
| Learned detector | 59 % (48 %) | 84 % (81 %) |

**The anchor's share rests on a guess** (it catches 7 times in 10 and holds 10 to 49 N). Do not fire it first: backing out is free and often enough.

## How good, at how many alarms

"Alarm that led nowhere" = no point of no return in the next 15 s. An hour of driving here is a hard one, full of soft patches.

| Soils never seen | Alarms led nowhere, per hour | of these with nothing wrong | Warned before | Half a turn ahead or more | Middle warning |
|---|---|---|---|---|---|
| **Half of the way lost** | 105 | 14 | 96 % | 89 % | 3.2 turns, 9 s |
| Strict rule | 79 | 0.5 | 72 % | 63 % | 2.5 turns, 7 s |
| Learned | 78 | 1.8 | 75 % | 66 % | 2.3 turns, 6 s |
| Strict rule | 57 | 0.3 | 35 % | 29 % | 2.4 turns, 6 s |
| Learned | 47 | 0.5 | 28 % | 23 % | 1.6 turns, 5 s |

Most alarms that led nowhere come while the rover really is slipping hard and gets through. Fewer of them is bought with many missed dig-ins.

![Warnings against alarms](figures/warning_vs_false.png)

## Which signal matters

**The camera's ground speed, set against the wheel speed.** Learned detector, new soils, warned before no return: all signals 75 %, without the camera 16 %, without wheel speed 17 %, without current 81 %, without pitch 77 %. Current alone 17 %, pitch alone 9 %.

- Without wheel counting, the ordered speed can stand in (not tried here).
- **Current may still help on a real rover:** on the real recordings it took away three of four false alarms ([REAL_SLIP](../REAL_SLIP.md)). The simulation does not show that.
- **A blind camera means no alarm.** Camera blind half of the time and three times as shaky (simulated): the strict rule still warns 69 %, the learned one 76 %.

![Signals](figures/signals.png)

## On real recordings

[FoMo](https://registry.opendata.aws/fomo-norlab/): a robot of about 1.6 m in snow, mud and a quarry, 51 drives, 9.7 hours of driving, 18 dig-ins (Boxan et al. 2026, Norlab, Université Laval, [paper](https://arxiv.org/abs/2603.08433), **CC BY 4.0**). The camera is stood in for by the satellite speed with our camera's scatter, so **the seeing is not tested**.

| | In time, of 18 | For nothing, per hour | While slipping but got through, per hour |
|---|---|---|---|
| **Half of the way lost** | **13**, 0.8 s ahead | 4.5 | 17 |
| 70 % of the way lost | 3 | 0.9 | 9 |
| Strict rules tuned on the simulation | 0 | 0 | 0.1 to 1.4 |
| Learned on the simulation | 0 to 3 | 0 to 27 | 0.5 to 4 |

**What was learned on simulated drives did not carry over.** The "half of the way" line was chosen after seeing this, so 13 of 18 is kinder than a fresh test would be.

## How the simulation works, and why to doubt it

Four wheels, two axles, on soft ground: pressure and sinkage after Bekker, push of the soil after Janosi and Hanamoto, digging in as a layer thrown out each turn (the project's own [second sum](../../docs/next_version/who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md)). Rovers of 3 to 15 kg, wheels 8 to 15 cm, hills, soft patches, stones, turns, stops, a camera that often cannot say. "No way back": backing straight out needs more than soil and motors give.

- Soil values: dry sand, Lete sand, loam, clay from [Shibly 2018, Table 1](https://yadda.icm.edu.pl/baztech/element/bwmeta1.element.baztech-03087d5e-2c1d-4101-ae8f-6919123aa1fd/c/shibly_Analysis_of_the_effect_of_soft.pdf) (after J. Y. Wong). "New soils" = clay and two **made-up** ones.
- **These sums were made for heavier wheels.** The project found them too deep for a light smooth wheel. How fast a small wheel digs in is not known.
- How steep the pit wall holds, how strong the motors are, how soft the patches are: guesses, drawn at random for every drive.
- No momentum, no ruts to the side, no steering out.

**How sure:** lost way is the signal to watch: 85 %. A learned detector does not help enough to be worth it: 75 %. An alarm and then backing out frees more rovers than waiting: 75 %. The number of turns of warning on our rover being within a factor of 2 of 3: 20 %.

**The cheapest next test:** a toy car in a tray of sand, filmed, five dig-ins ([DIG_IN](../DIG_IN.md)). Count the turns from "half lost" to "cannot back out".

## Use it

```python
from stuck_alarm import check
state = check(current, wheel, camera, pitch, cmd)   # arrays at 10 a second -> "ok", "warning" or "stop"
```

It needs numpy only, commands nothing, and never ran on a rover. `rule=False` takes the small net in `model.json`.

```bash
python3 -m pytest -q tests          # 11 tests
python3 study.py                    # everything simulated again, about 2 minutes (figures need matplotlib)
python3 ../tools/fetch_slip.py F && python3 real.py F      # the real recordings, 160 MB, needs OpenCV too
```

All numbers: `results.json`, `results_real.json`.
