# With the webcam alone: am I stuck, and am I about to be?

State 24 December 2026. The program knows only what the wheels are **told** to do and what the picture shows. No wheel sensor, no tilt sensor. **Never tried on a rover that really got stuck**, nor with our webcam.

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

## 2. The earlier warning: "You are beginning to dig in. Stop. Drive back the way you came."

It compares **now** (0.8 s) with **just before** (10 s): how far does the rover come for the same order? It warns when 42 % of the usual way is gone, or 28 % if the loss keeps growing. Grass that always slips a little is "usual" and no alarm. Speeds in wrong units don't matter either. It only warns the person who drives and never takes the wheel. In code: `smart_rover/early.py`; the desk demo shows it as **DIGGING IN** (orange).

**Can it give 2 seconds? Only when the rover digs in slowly.** Real camera noise from drives that were not used for choosing the limits, with a made-up digging in laid over it. "Stop" means less than 5 % of the way is left. Webcam alone:

| The slip grows from normal to everything in | Runs | Warned before the stop | At least 2 s before | Typical | Way left at 0.2 m/s | Before the word STUCK |
|---|---|---|---|---|---|---|
| 1 to 2 s | 71 | 27 | **0** | 0 s | 0 cm | 3.2 s |
| 2 to 4 s | 72 | 71 | **2** | 0.9 s | 2 cm | 3.7 s |
| 4 to 8 s | 66 | 65 | **58** | 2.6 s | 12 cm | 5.0 s |

48 whole clips with pictures say the same: 2 s reached in 24 of 24 when it takes 5 or 7 s, in 0 of 24 when it takes 1.5 or 3 s.

- **Why not sooner:** a loss must first be seen. If everything is over in 3 s, nobody can warn 2 s ahead without crying at every bump. More sensitive settings gave half a second more and about five times as many false alarms on rough ground.
- **The centimetres are few,** because the rover is already slow by then: 12 cm, not 40.
- **How fast our rover digs in, nobody knows.** That decides everything. Film it once: wheels turning, from the first slip to the stop, and count the seconds.
- With a wheel sensor the warning comes no sooner. A tilt sensor was not tried.

**False alarms in normal driving:**

| | Minutes | False alarms | In 10 minutes |
|---|---|---|---|
| Real drives, not used for the limits (3 min pavement and indoors with a camera, 6 min on a vineyard slope with satellite speed in place of the camera) | 9.3 | **0** | 0, but up to 3 would still fit so few minutes |
| The same drives made rough: always up to 30 % slip, and every 5 to 15 s a harmless slip of 15 to 40 % more | made up | | **4.8** |

So on rough gravel expect a false warning every two minutes or so. It says "stop" for nothing then, which costs time but does no harm.

## 3. Do it again

```bash
python3 -m smart_rover.sim.early_trials            # section 2, seconds
python3 -m smart_rover.sim.slip_clips --n 4        # section 1 on drawn ground, some minutes
python3 -m smart_rover.sim.slip_clips --dig --n 16 # whole clips for section 2
```

Results: `results/slip_*.json`, `early*.json`. The ground photos are not in the project; `tools/ground_photos.py` cuts them out of free COCO photos.

**Sources of `results/real_motion.json`** (numbers only, changed by us), both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): robot drives by Laura Gaspar, University of Coimbra ([1](https://zenodo.org/records/13874143), [2](https://zenodo.org/records/13873937), [3](https://zenodo.org/records/13873711)). Vineyard: [ROS 2 Bags acquired from AgRob Modular-e during the IV SCORPION Integration](https://zenodo.org/records/8083431) by Filipe Neves dos Santos, André Silva Aguiar, André Baltazar, Luís Santos, Daniel Sanchez de Pedro Rada, Adrian Cardenosa, Mateus Sanches Moura, Xavier Ruiz Vilda.
