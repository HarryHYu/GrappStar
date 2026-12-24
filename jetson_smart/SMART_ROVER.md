# A smarter rover: what the program can see, and what it can't

State 24 December 2026. This is the thinking part only. It **looks, counts and suggests**. It can't throw, pull or drive: the package has no connection to the launcher, the winch, the dart or any real motor, and a test checks that. **Nothing here has run on our rover.** The numbers come from drawn gardens, sums, free photos and videos of another robot.

## 1. In plain words

| Question | How it finds the answer | How good is it? |
|---|---|---|
| **Am I stuck?** | The wheels say "I turn". The camera watches small points on the ground. If the ground stands still, the rover is stuck. | Good. No false alarm in 411 s of real robot video, but that robot was never stuck. |
| **Where should the anchor go?** | It looks for flat, clear grass, 1.5 to 5 m ahead. | Useful, but it often says "I don't know". 30 of 32 suggestions were good in 100 drawn gardens. |
| **How hard may I pull?** | It begins gently, holds, looks, and only then pulls a little more. | Far fewer anchors torn out in the simulator. It frees the rover only a little more often than today. |

**A person decides every time.** The check for people is a help, not a guard. On real photos it missed 3 of 689 large figures, but **16 of 62 small far ones**. It sees only what is in front of the camera, never the whole zone of 15 x 10 m. Your eyes are the safety system.

![Real robot video. Blue arrows: ground points that agree with driving. The program finds paving and suggests nothing](pictures/1_real_robot.jpg)

*Real video of another robot, not ours: Laura Gaspar, University of Coimbra, "Outdoor_DEEC_withRamp_Segmentation", [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); arrows and text added by us. In this picture the camera reads 0.52 m/s and the wheels 0.33: a single look can be far off, so it needs many.*

## 2. Am I stuck?

- **Speed from the picture.** About 300 points are followed from picture to picture. The ground is taken as flat, and the camera's height is known, so the movement comes out in metres. Nodding and turning are worked out at the same time and are not mistaken for driving.
- **A chance, not a yes or no.** Every look makes "stuck" more or less likely. It says "stuck" after the chance has stayed over 95 % for 1.5 s. A wheel that loses half its way on grass still counts as moving.
- **When blind it says "cannot tell"** (dark, frozen picture, no ground).

| Test | Result |
|---|---|
| Real videos, 4 drives, 411 s | 0 false alarms. Two of the drives (160 s) were never used to improve the program. The other two were: at first they gave 2 false alarms |
| Real pictures of standing still, wheel speed made up | 8 of 8 called stuck, after 3.0 s. This is the easy case |
| 400 simulated drives, half of them stuck, with broken sensors | found 182 of 182 with a working camera, usually after 3.7 s. 0 false alarms in 195 moving drives |
| A simple rule, "seen speed under 30 % for 1 s", in the same drives | found 170 of 182, but faster (2.2 s). Also 0 false alarms |

**New: an earlier warning,** "you are beginning to dig in", and all tests with the webcam alone: `WEBCAM_ALONE.md`. **On real dig-ins of a big robot it warned in time in only 7 of 18, and in 1 of 8 with real pictures: `REAL_SLIP.md`.** When to set an anchor before a crossing: `WHEN_TO_SET.md`, who fetches it: `SCREWS.md`. Which wheel: `WHICH_WHEEL.md`. In short: 2 s before the stop if the rover digs in slowly. On sand drive at most 0.2 m/s with smooth wheels and 0.05 m/s with ribbed ones.

**Weak points.** I found no free video of a rover that is really stuck. The videos show paving and parquet, not grass. Camera speed was 4 to 19 % too high on average. Between 5 % and 95 % the chance is too careful: when it says 10 %, the rover in the simulator was mostly stuck already.

## 3. Where should the anchor go?

1. **Anybody there?** A small open model (YOLOX nano, free licence, 3.7 MB) looks three times at each picture. A person, animal or car: no suggestion. Too dark, too blurred or the model missing: no suggestion.
2. **What ground?** Simple colour limits. Then everything that stands out from its surroundings is marked: stones, roots, rubbish.
3. **How steep?** One camera can't see that while standing still. So it uses the pictures from the **last half metre of driving**. It works well to about 3 m and is weak past 4 m. Limit: 5 degrees.
4. It takes the best clear patch that 1, 2 or 3 springs reach and says how sure it is. Under 60 % it says nothing.

![Drawn garden. Red: stones, roots, doubtful places. Green: possible centres. Blue ring: suggestion](pictures/2_garden_suggestion.jpg)
![Drawn hill: the program measures about 9 degrees (true: 10) and refuses](pictures/3_hill_refused.jpg)

**Colour can't tell soil from gravel.** On real photos only 42 % of bare soil was called soil or grass, and 35 % of gravel was too. I also trained a small classifier on 611 photos. It was no better for soil, so I left it out. The answer: **on bare ground the program refuses until a person has pushed a stick into it** and says so. For grass alone: it called 57 % of real grass "grass", and none of 437 patches of soil, sand, gravel or paving passed completely as grass.

| 100 drawn gardens, new to the program, 69 with a good spot | Suggested | Good | Bad |
|---|---|---|---|
| Today: straight ahead, 2 springs, whatever lies there | 100 | 28 | 72 |
| Smart, grass only | 32 | 30 | 2 (a stone or root) |
| Smart, a person tests bare ground with a stick | 51 | 49 | 2 (a stone or root) |

**Where it is worse:** it refused in 37 gardens (with the stick 18) that had a good spot. "Today" has no person in this table; a person who looks does better than 28. Glass is only found when it looks like a bottle or a cup: **broken glass is not seen**. The drawn gardens are tidier than real ones, and people were not part of this test.

## 4. How hard may I pull?

- Start at 8 N. Hold 2 s and look. Then 4 N more, and so on. So every step is a test pull.
- Never over the present limits: 40 N, two thirds of the tipping test, and **15 N when no tipping test was done**.
- The nose goes down by more than 1.2 degrees while the rover stands still: **stop**. My tipping sums agree with the table in `docs/rover/ROVER_FIT.md` to about 1 N.
- The line comes in but the rover doesn't, or the pull falls, or the dart says that it moves: the anchor slips. A small slip lowers the limit for good, the second one ends the pull.
- Wheels only "slow" or "off". No news from the winch for 1 s: stop.

## 5. The comparison: 400 simulated stuck situations

Rovers from 3 to 15 kg, slopes, four kinds of soil, ground from firm to half dug in, a person who watches well, badly or not at all. In most of them something is broken: wrong current reading, frozen camera, silent dart, lost connection. Only in 180 of the 400 could any pull work.

![Bars: rover free 28, 36, 33 percent. Anchor torn out 41, 23, 6 percent. Rear wheels lifted 0.8, 0.5, 0 percent](pictures/4_pull_compared.png)

**Honest reading:**

- **The smart guide mainly prevents harm** (41 % to 6 % torn anchors). A torn anchor means a new throw.
- **A cheap trick does much of it.** The present program with *one number changed*, first pull 8 N and not 15 N, frees the rover about as often as the smart guide, or a little more (36 against 33 %, inside the noise).
- **Where the smart guide is worse than today:** in settled soil it frees 36 %, today's program 42 %, because it stops too early. With a noisy current reading 28 against 42 %. In 17 situations only the old way got free. In 2 only the smart one did harm.
- Half dug in: neither works (1 %). Dig by hand first.
- Tipping is rare in all three because of the 15 N rule and the tipping test. Keep both: my first version ignored the 15 N rule and lifted the wheels more often than today's program. I changed that and counted again with new situations.
- How soil gives way, how stretchy the line is and how well the dart feels its own slip are **guesses**. The order of the three bars is worth more than their height.

## 6. What would have to change in the present programs

Nothing was changed. If the desk and garden tests go well:

1. `jetson/grappstar/mission.py`: `check_n` 15 to 8 N, and watch the dart's `moving` also during the check pull. **Worth doing even without the rest**, but test it: 8 N must still be well above the friction.
2. `mission.py`, `tow()`: raise `max_n` step by step as `PullGuide` advises. "Stop" may act at once. "More" only inside a pull that a person has started.
3. `app.py` and the web page: show the suggestion as a ring in the camera picture. It may fill in the target. **It must never press "Fire".**
4. `rover.py`: today the computer knows nothing about the wheels. It needs at least the command (forward, turn), better the wheel speed.
5. Tilt: nothing on board measures it. The camera sees nodding, and those small steps can be added up, but they drift, and I tested that only in sums. A tilt sensor (a few dollars, **next version only**) would be better. Until then a person lays a phone on the plate.

Not tested: speed on the Jetson. On a rented computer one look at the motion takes 0.01 to 0.06 s, one spot 1 to 2 s.

## 7. Run it, and sources

```bash
cd jetson_smart
python3 -m pytest                          # 184 tests, about two minutes
python3 -m smart_rover demo                # also: check, box, rescue, probe, watch, digin. See HOW_TO.md
python3 -m smart_rover.sim.compare         # section 5
python3 -m smart_rover.sim.stuck_trials    # section 2
python3 -m smart_rover.sim.spot_trials     # section 3, some minutes
```

Needs only what is on the Jetson already (numpy, OpenCV); it also passed with the same Python and numpy versions. All results: `results/`. Scripts for the real pictures: `tools/`.

- Robot videos: **Laura Gaspar, University of Coimbra**, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): [Outdoor_DEEC_withRamp_Segmentation](https://zenodo.org/records/13874143) (outdoors), [ISRsea_Seq123](https://zenodo.org/records/13873937) (indoors 1 and 3), [MRL_Seq123_withSegmentation](https://zenodo.org/records/13873711) (indoors 2). Picture 1 is one frame of the first, changed: larger, with arrows and text.
- Photos: 1279 freely licensed ones of COCO val2017 with their labels, from images.cocodataset.org. None is copied into this project.
- Model: [YOLOX nano](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.onnx), Apache 2.0, details in `models/README.md`. Trained by its makers on other COCO photos, so a garden may be harder.
