# When should the rover set its anchor?

State 24 December 2026, for the machine in `docs/next_version/set_before/machine` (40 s for each screw, 4 m of line). Webcam only. **Nothing was tried on a rover.** Each number says where it comes from.

**Corrected the same day:** a screw set by a 3 kg rover holds in only 23 of 100 settled garden soils, not in 67. So setting screws helps much less than I first wrote, **unless a person screws them in by hand** (`SCREWS.md`).

## The answer

1. **The program can't see soft ground.** It sees that the ground looks *different*, and mostly only when green grass begins or ends.
2. **Safest: set it before every 4 m** you don't know. If the rover sets the screws in settled soil, that saves only every fifth rescue. If a person screws them in by hand, about 7 of 10. It costs 5 to 7 minutes on 20 m.
3. **A person with one button** who looks at the picture has time enough. In settled soil it helps little, because the screw then mostly doesn't hold. In damp sand it halves the rescues.
4. **The probe is a good check, not a scout.** It feels only the ground under the front wheels. With ribbed wheels it made things rather worse.

![Four habits: minutes lost against evenings with a rescue](pictures/6_when_to_set.png)

## 1. The probe: 15 cm forward, compare, back

- **Rule: stop as soon as 3 cm of way are missing, then set the screw.** 15 cm came with less missing: drive on. That is 20 % slip. In code: `Probe` in `smart_rover/backout.py`.
- **Why 20 %.** Calculated with the two sums of `point_of_no_return` and `own_wheels`, all wheels on the same sand (`results/probe_sums.json`):

| Wheels, 2 to 3.5 kg | Highest slip on 15 cm after which straight back still works: sum 1 | Sum 2, best guess | Sum 2, bad case |
|---|---|---|---|
| Smooth | 4 to 9 % | any | none |
| Ribbed | **none** | **20 to 23 %** | none |

- So 20 % is the friendly sum for ribbed wheels. **By sum 1 even the probe is too much.** Only a test decides: `TURN_TEST.pdf`.
- **Why stop early:** in the simulation, a probe that always ran its 15 cm got ribbed rovers stuck by itself: 42 evenings of 100 with a rescue, against 35 without any anchor and 38 with the early stop.
- **First probe on firm ground.** It teaches the program your camera height and motor speed.
- It takes about 10 s. The screw stands behind the rear wheels, so it still goes into the firm ground.

## 2. Can the picture say "the ground changes in front of me"?

Colour and grain of the strip ahead against the last metre (`smart_rover/ground_ahead.py`). Counted on 632 real free photos (labels of COCO-Stuff). Half were used to choose the limits, the other half only to count:

| Real photos, only counted | Seen |
|---|---|
| The ground changes, green grass on one side | **50 of 56** |
| The ground changes, no grass (sand, soil, gravel, paving) | **2 of 7** (both halves together 5 of 16) |
| Ground stays the same: false alarm | 13 of 287 |

- **For firm sand against soft sand: no.** They look the same, and no photo label says "soft".
- **Real robot drives, 84 m:** 17 alarms, about 2 in 10 m. The five I looked at were walls, a person's feet, a chair and tape on the floor. Things, but not soft ground. On 31 m of pavement 1 alarm.
- A photo is kinder than a rover: higher camera, better light. Made-up pictures were used only for the tests of the code.

## 3. A person with one button

How long does a soft patch of 1 m stand on the screen before the rover must stop for the screw, 0.4 m before it? Calculated: seen when it is 24 lines high in a picture of 720.

| Speed | Camera 42 cm high (seen from 3.3 m) | Camera 20 cm high (from 2.3 m) |
|---|---|---|
| 0.05 m/s | 59 s | 38 s |
| 0.1 m/s | 30 s | 19 s |
| 0.2 m/s | **15 s** | **10 s** |
| 0.3 m/s | 10 s | 6 s |

Enough for anybody who looks. **But a patch that looks like the rest gives 0 seconds,** to a person too. And nobody looks at a screen all evening. **Try it yourself, without a rover:** `PRESS_TEST.md`.

## 4. A whole evening, simulated

100 random courses of 20 m, each played 20 times, about 3 soft patches on each, 4 of 10 dig the wheels in. The early warning and backing out work in all four habits.

| | Smooth wheels: evenings of 100 with a rescue | Minutes lost | Ribbed wheels: evenings with a rescue | Minutes lost | Screws set |
|---|---|---|---|---|---|
| Never set | 20 | 1.4 | 35 | 2.3 | 0 |
| **Always, every 4 m** | **16** | 4.6 | **28** | 5.4 | 5 |
| Picture, then probe | 19 | 2.6 | 38 | 3.7 | 0.5 |
| A person presses a button | 18 | 2.7 | 32 | 3.5 | 2 |

Minutes include 5 for each rescue. This is settled garden soil, screws set by the rover, one try at each place. **The differences are small: the weak screw spoils all of them.**

**What it hangs on:**
- **All patches look like the rest:** the probe is worthless and the person nearly (22 and 18 with smooth wheels, against 20 for never). "Always" stays at 16.
- **All patches are bare spots in green:** person 16, probe 18, about as good as "always".
- **What the screw holds decides most.** Damp sand (94 of 100): "always" 5 and 8, person 10 and 19. Dug bed (56): "always" 12 and 20, person 14 and 26.
- **Probe limit 10 or 40 % slip in place of 20:** hardly any difference, 21 and 21 with smooth wheels.

**Honest:** number of patches, how many dig in, what a person sees (95 % in green, 60 % otherwise, awake 85 % of the time), detour and rescue times are **guesses**. How much rim may slip is calculated by others, with ranges of a factor 10. Trust the order of the habits, not the numbers. Who fetches the screws and how many go along: `SCREWS.md`.

## 5. On the table

```bash
python3 ~/GrappStar/jetson_smart/start.py probe
```

Newspaper with two lines 15 cm apart. The program counts down and says PUSH. Push the camera from line to line in 4 s: **FIRM**. Push it only half as far: **SET ANCHOR**. The motors are pretended.

Again: `python3 -m smart_rover.sim.evening`, `python3 -m smart_rover.sim.probe_sums`, `tools/change_photos.py`, `tools/change_videos.py`. Photos: COCO train2017 (images.cocodataset.org), only freely licensed ones, none copied into this project. Videos: Laura Gaspar, University of Coimbra, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
