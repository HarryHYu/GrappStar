# With the webcam alone: am I stuck, and am I about to be?

State 24 December 2026. The program knows only what the wheels are **told** to do and what the picture shows. No wheel sensor, no tilt sensor. Tried on pictures of a big robot that really got stuck (`REAL_SLIP.md`), never on ours, nor with our webcam.

## 1. "STUCK": right and wrong, counted

750 made-up clips of 7 s. The rover drives over a flat ground and loses a part of its way (slip). 500 clips use real photos of grass, soil, sand, gravel and paving as ground, 250 drawn ones. "Very bad" means strong shake, thick dust, dim light, camera height and tilt typed in wrong, and a stuck rover that rocks in its hole.

| Slip | What is right | Clips | said moving | unsure | said STUCK |
|---|---|---|---|---|---|
| 0 % | moving | 150 | **150** | 0 | 0 |
| 30 % | moving | 150 | **150** | 0 | 0 |
| 60 % | moving, badly | 150 | **150** | 0 | 0 |
| 80 % | nearly stuck | 150 | 7 | 39 | 104 |
| 100 % | stuck | 150 | 0 | 2 | **148** |

- Wrong in none of the 450 clips up to 60 % slip, and 148 of 150 stuck ones found. The two others were "very bad" clips and ended as "unsure".
- Shake or dust alone changed nothing. All 7 clips with 80 % slip that were called moving were "very bad".
- **Real videos** of another robot (4 drives, 411 s), webcam alone: no false alarm. That robot never got stuck.
- **Honest:** the clips are too kind. The ground is flat and still, dust is painted on, nothing moves in the wind, and the picture is never smeared by driving. Real grass will be harder. This test already found one fault: at first a rover rocking hard in its hole was called moving.

## 2. The earlier warning: "You are beginning to dig in. Stop. Drive back slowly, the way you came. If it does not move, stop again."

It compares **now** (0.8 s) with **just before** (10 s): how far does the rover come for the same order? It warns when 42 % of the usual way is gone, 28 % if the loss keeps growing, and at once (3 looks) when more than 70 % is gone. So half of the way lost already counts. Grass that always slips a little is "usual" and no alarm. Speeds in wrong units don't matter either. It must have seen the rover drive for about 4 s first; stuck from the start is for the STUCK judge. In code: `smart_rover/early.py`; the desk demo shows it as **DIGGING IN** (orange).

**Tested on real dig-ins of a big robot (`REAL_SLIP.md`): in time in 7 of 18, with real pictures in 1 of 8, also after a repair of the camera part. With the webcam alone in none of those 8. The table below is made up and too kind.**

**Can it give 2 seconds? Only when the rover digs in slowly.** Real camera noise from drives that were not used for choosing the limits, with a made-up digging in laid over it. "Stop" means less than 5 % of the way is left. Webcam alone:

| The slip grows from normal to everything in | Runs | Warned before the stop | At least 2 s before | Typical | Way left at 0.2 m/s | Before the word STUCK |
|---|---|---|---|---|---|---|
| 1 to 2 s | 71 | 59 | **0** | 0.2 s | 0 cm | 3.4 s |
| 2 to 4 s | 72 | 71 | **2** | 0.9 s | 2 cm | 3.8 s |
| 4 to 8 s | 66 | 66 | **58** | 2.6 s | 12 cm | 5.0 s |

**Don't mix them up: the 750 clips of section 1 test the word STUCK. The early warning rests on these 48 clips, 9 minutes of drives and the real data in `REAL_SLIP.md`.** 48 whole clips with pictures say the same: 2 s reached in 24 of 24 when it takes 5 or 7 s, in 0 of 24 when it takes 1.5 or 3 s.

- **Why not sooner:** a loss must first be seen. If everything is over in 3 s, nobody can warn 2 s ahead without crying at every bump. More sensitive settings gave half a second more and about five times as many false alarms on rough ground.
- **The centimetres are few,** because the rover is already slow by then: 12 cm, not 40.
- **How fast our rover digs in, nobody knows.** That decides everything. **Measure it in 30 minutes with one wheel in a tin of salt: `DIG_IN.md`.** With a toy car on sand: `FILM_IT.md`.
- In these made-up runs a wheel sensor brought the warning no sooner. On real dig-ins it did help: `REAL_SLIP.md`, and how to get one: `WHEEL_COUNT.md`. A tilt sensor was not tried.

**False alarms in normal driving:**

| | Minutes | False alarms | In 10 minutes |
|---|---|---|---|
| Real drives, not used for the limits (3 min pavement and indoors with a camera, 6 min on a vineyard slope with satellite speed in place of the camera) | 9.3 | **0** | 0, but up to 3 would still fit so few minutes |
| The same drives made rough: always up to 30 % slip, and every 5 to 15 s a harmless slip of 15 to 40 % more | made up | | **4.9** |

**Long grass in wind breaks it.** Another team drew harder films ([ATTACK_WEBCAM.md](../docs/review/attack_smart_rover/ATTACK_WEBCAM.md), simulated): 21 false alarms in 10 minutes, at 0.1 m/s even 77, at 0.3 m/s 1. Slow is right on sand and wrong in windy grass: **on sand believe the warning, in long grass with wind don't.** Hard shaking gave 2.5. Blur, sun, own shadow and plain sand hardly mattered. A camera only 25 cm high and 30 degrees down was blind half of the time. No curves were driven, by them or by us.

So on rough gravel expect a false warning every two minutes or so. It says "stop" for nothing then, which costs time but does no harm.

## 3. Is that before the point of no return?

The paper [point of no return](../docs/next_version/who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md) says how much a 95 mm wheel may still turn on the spot: 1.2 turns if smooth (36 cm of rim), 0.17 turns with ribs (5 cm). **Calculated there, with very wide ranges, never tested; its other sum says there is no time at all.** Against that, my warning at 10 looks a second (9 of 10 simulated runs were at least this quick), plus 0.25 s for camera and motor or 1 s for a person (guesses):

| Speed | Wheel | Left when the wheels suddenly spin fully | My warning needs | In time if the program stops the wheels? | If a person does? | If the slip grows in 2 s? (rim used, program stops) |
|---|---|---|---|---|---|---|
| 0.05 m/s | smooth | 7.2 s | 0.4 s | **yes** | **yes** | yes (5 of 36 cm) |
| 0.05 m/s | ribbed | 1.0 s | 0.4 s | **yes** | no | only just (4.9 of 5.1 cm) |
| 0.10 m/s | smooth | 3.6 s | 0.3 s | **yes** | **yes** | yes (10 of 36 cm) |
| 0.10 m/s | ribbed | 0.5 s | 0.3 s | no, by a hair | no | no (10 of 5 cm) |
| 0.20 m/s | smooth | 1.8 s | 0.3 s | **yes** | **yes** | yes (19 of 36 cm) |
| 0.20 m/s | ribbed | 0.25 s | 0.3 s | **no** | no | no (19 of 5 cm) |
| 0.30 m/s | smooth | 1.2 s | 0.3 s | **yes** | no, by a hair | yes (28 of 36 cm) |
| 0.30 m/s | ribbed | 0.2 s | 0.3 s | **no** | no | no (28 of 5 cm) |

- **Speed on sand:** smooth wheels up to **0.2 m/s**, ribbed wheels at most **0.05 m/s**, and there only if the program itself stops the wheels.
- **A person is too slow for ribbed wheels** at any of these speeds. Still, ribs are better: they slip much less often (`WHICH_WHEEL.md`).
- **What it did to the limits:** the 42 % stayed. New is the "at once" rule: for a sudden stop the warning used to need 0.75 s, now 0.3 s, with no more false alarms on the tuning drives.
- **Slower is harder to see:** at 0.05 m/s there were 10 false warnings in 600 simulated runs, at 0.1 m/s 1, faster none.
- The warning for the snow robot (17 field events) came 2.9 s and 1.8 m before the stop on average, 1.0 s and 0.4 m in the worst. It was measured; ours is simulated.

## 4. What the program does then

The rule comes from `docs/next_version/who_gets_stuck/own_wheels/OWN_WHEELS.md` (calculated, never tested) and is in `smart_rover/backout.py`:

1. Wheels **off at once**, wait 1 s.
2. All wheels straight back in the own track at 4 cm/s, for only **4 cm of rim**. Off. Look.
3. Came at least half of it? Again, until one rover length (30 cm). Then choose another way.
4. Came less? **One more try, then off for good: "Call a person."**
5. Camera blind: off, call a person.

- 4 cm, half and two tries are choices and can be set (`Rule`). **Two pushes for nothing are 8 cm of rim; ribbed wheels may have only 3 to 6 cm.** So it can already be too much there.
- By that paper it helps only in a shallow hole: a few millimetres deeper than the normal track.
- **Can the webcam see such a small way? Yes, in clean made-up clips** (34 tries each, on photos of real ground): 0 cm was read as 0.0, 2 cm as 1.9 to 2.1, 4 cm as 3.8 to 4.2. It compares still pictures before and after the push, so dust and shaking during the push don't matter. A camera height that is wrong by 20 % makes the way wrong by 20 %.
- It works only with **pretended motors**. With real ones it asks a person before the first push: way behind free, belly off the sand, wheels less than half under? The webcam sees none of that.
- See it on a table: `python3 ~/GrappStar/jetson_smart/start.py rescue`. Push the camera: MOVING. Shake it on the spot: DIGGING IN, MOTORS OFF. Pull it slowly back: FREE. Don't: GIVE UP.

## 5. Do it again

```bash
python3 -m smart_rover.sim.early_trials            # section 2, seconds
python3 -m smart_rover.sim.time_left               # section 3, seconds
python3 -m smart_rover.sim.small_way               # section 4
python3 -m smart_rover.sim.slip_clips --n 4        # section 1 on drawn ground, some minutes
python3 -m smart_rover.sim.slip_clips --dig --n 16 # whole clips for section 2
```

Results: `results/slip_*.json`, `early*.json`. The ground photos are not in the project; `tools/ground_photos.py` cuts them out of free COCO photos.

**Sources of `results/real_motion.json`** (numbers only, changed by us), both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): robot drives by Laura Gaspar, University of Coimbra ([1](https://zenodo.org/records/13874143), [2](https://zenodo.org/records/13873937), [3](https://zenodo.org/records/13873711)). Vineyard: [ROS 2 Bags acquired from AgRob Modular-e during the IV SCORPION Integration](https://zenodo.org/records/8083431) by Filipe Neves dos Santos, André Silva Aguiar, André Baltazar, Luís Santos, Daniel Sanchez de Pedro Rada, Adrian Cardenosa, Mateus Sanches Moura, Xavier Ruiz Vilda.
