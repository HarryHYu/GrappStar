# Stuck alarm: know that the rover is digging itself in

**Answer: watch the way that is lost (camera ground speed against wheel speed). The project's warning (`smart_rover/early.py`) can also call when half of the wheels' way is gone (`EarlyConfig.half=.5`, **off by default**: too many calls for the gain). On real dig-ins of a big robot 12 of 18 in place of 10, false alarms almost the same (0.55 in place of 0.51 in 10 minutes), but three times as many calls for slips that passed (116 in place of 38). On the 5 dig-ins never tuned on: 3, as before. In the simulation it hardly changes.**

**A learned detector is not worth it.** At the same number of alarms it beats a 10-line rule by a few points at most.

**"Half of the way lost, alone" is not new:** [REAL_SLIP](../REAL_SLIP.md) had it already (15 of 18, 4.1 false alarms in 10 minutes). It catches the most and calls the most.

**The eye (below) sees made ground pictures well, but on real pictures of another robot it is weak: half-lost then catches 9 of 18, with 8 false alarms.**

**All of it is SIMULATED or taken from another robot. Nothing was measured on our rover.**

**Try it with a toy car in sand: [TRY_IT.md](TRY_IT.md).**

## The eye: can one webcam see the speed?

**Yes on flat ground pictures, only half the time on the big robot's real pictures.** It is the project's own eye (`smart_rover/camera_motion.py`) set to look down, with its answer averaged over 1 s: `eye.py`.

**Put the webcam 20 cm up, looking 45 to 60 degrees down, beside or ahead of a wheel.** Light: a small lamp beside the lens. Up to 0.6 m/s.

| MADE pictures (20 cm, 60 degrees) | answers | wrong of the answers | middle error | stopped read as driving |
|---|---|---|---|---|
| sand, soil, gravel, grass, mud, raked even sand | 93 % | 0 % | 0.1 cm/s | 0 % |
| rough shaking | 90 % | 5 % | 0.7 cm/s | 3 % |
| wet glints / own shadow / dust / sun | 83 to 97 % | 0 % | 0.1 cm/s | 0 % |
| lens covered after 1 s | 39 % (only before) | 0 % | | 0 % |
| 10 lux / 3 lux / 1 lux | 93 / 88 / 53 % | 0 % | | 0 % |
| 0.6 / 0.9 / 1.3 m/s | 83 / 60 / 0 % | 0 % | | |

"Wrong" = off by more than a quarter and 2 cm/s. Straight down also works (2 to 4 % wrong). Real ground photos ([Poly Haven](https://polyhaven.com), CC0) moved at a known speed under a modelled webcam. **This is kind to the eye:** the ground is flat, grass and stones have no height, no rolling shutter, no autofocus, and the camera noise is a rough model (could be 3 times off, so trust no light under 10 lux). Blender was not used.

A simpler eye of its own was tried: 2.5 times faster, but wrong more often on wet and shaken pictures (4 and 15 % against 0 and 5 %), and it first read a covered lens as standing. Dropped.

**Speed:** 16 to 40 ms a picture on one 2.1 GHz server core. On a Jetson Orin Nano's CPU perhaps twice that, under the 66 ms of 15 pictures a second. **Not measured on a Jetson.**

### The 18 real dig-ins with the camera instead of the satellite

The robot's camera looks ahead from 90 cm, not down, 5.5 pictures a second (FoMo, CC BY 4.0). `fomo_eye.py`.

**The eye answers 45 % of the time, and 27 % of its answers are wrong. It does not know well enough that it is blind.** Demanding more points before it answers: 25 % answered, still 20 % wrong.

| In time, of 18 (false = an alarm before any slip) | Satellite | Camera |
|---|---|---|
| Project's warning, before | 8 | 4 (1 false) |
| Project's warning, with "half" | 10 | 6 (1 false) |
| Half of the way lost, alone | 12 (2 false) | 9 (**8 false**) |

So the numbers further up, made with the satellite, **are too kind**. Averaging over 1 s, which helps a camera looking down, hurt here (8 of 18).

## The project's warning, without and with `half=.5` (off by default)

| | As set | With half |
|---|---|---|
| Real, wheel speed measured: in time, of 18 | 10 | **12** |
| ... of the 5 never tuned on | 3 | 3 |
| Real: false alarms in 10 minutes | 0.51 | 0.55 |
| Real: calls for a slip that passed (583 minutes) | 38 | 116 |
| Real, only the order known (webcam alone) | 9 | 9 |
| Simulated, trained soils: warned before no return | 54 % | 56 % |
| Simulated, other soils | 39 % | 41 % |
| Simulated, other soils: nothing wrong and it called, per hour | 5 | 8 |

With the motor current as a second witness (`amps_more=1.3`, off as set): one more dig-in on the part tuned on, three times the false alarms. Not worth it.

**Why it stays far behind "half lost alone" in the simulation** (96 %): it compares with what is usual and waits until it has seen good driving. On ground that always slips it says nothing, on purpose.

## What to do when it calls

**Stop the wheels. Back straight out, slowly. No ground gained after 2 s: stop again, then the anchor.** Stopping costs nothing but time.

| Simulated: of the rovers that would get stuck | Backing out frees | With the anchor after it |
|---|---|---|
| Nobody calls, a person sees it stand (1.5 s late) | 49 % (new soils 42 %) | 73 % (75 %) |
| **Alarm "half of the way is lost", alone** | **78 % (55 %)** | **91 % (84 %)** |
| Stricter rule, fewer alarms | 57 % (48 %) | 80 % (80 %) |
| Learned detector | 59 % (48 %) | 82 % (80 %) |

**The anchor's share rests on a guess** (it catches 7 times in 10 and holds 10 to 38 N; 38 N is our sum for good soil with the drills all the way in). Do not fire it first: backing out is free and often enough.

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

from eye import Alarm                                # the same, straight from webcam pictures (needs OpenCV)
state = Alarm(height_m=0.20, tilt_deg=60).update(picture, t, wheel)     # or "blind"
```

`check` needs numpy only. Nothing commands anything, and never ran on a rover. `rule=False` takes the small net in `model.json`.

```bash
python3 -m pytest -q tests          # 26 tests
python3 present.py                  # the project's warning, before and after (results_present.json)
python3 study.py                    # everything simulated again, about 2 minutes (figures need matplotlib)
python3 ../tools/fetch_slip.py F && python3 real.py F      # the real recordings, 160 MB, needs OpenCV too
```

The eye again: `python3 eye_test.py F --fetch`, then `python3 eye_test.py F`; `python3 fomo_pictures.py F` (1146 pictures) and `python3 fomo_eye.py F`.

All numbers: `results.json`, `results_real.json`, `results_eye.json`, `results_fomo_eye.json`.
