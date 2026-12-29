# The early warning on real slipping wheels

State 24 December 2026. **Until today the warning had seen only made-up dig-ins. On real ones it is much worse than I had written.**

## In short

1. **Unchanged, it warned in time in 7 of 18 real dig-ins,** and never at all in 7. False alarms: 27 in 583 minutes of driving. That is with perfect sight and known wheel speed.
2. **With real pictures: 1 of 8.** The camera part is the weakest link. One fault in it is repaired now. It gives fewer wrong speeds, but **still 1 of 8**.
3. **One improvement, a memory for "normal":** 10 of 18. On the part I did not tune on: 3 of 5 in place of 2. That is too few to prove anything. It helps only if the wheel speed is **measured**. With the webcam alone: 2 of 5 as before.
4. **Real dig-ins are fast:** half of them took under 2.6 seconds from the first slip to the stop.
5. **Best next step: measure wheel speed and motor current.** Not a better camera program.

**29 December: one addition to the warning.** With a measured wheel speed it now also warns when half of the wheels' way is gone, even right after a change of speed. Same drives: **12 of 18** in place of 10, false alarms 0.55 in place of 0.51 in 10 minutes, warnings for a real slip that passed 116 in place of 38. **On the 5 never tuned on: 3, as before.** The tables below are without it. More: [stuck_alarm](stuck_alarm/README.md).

## The data

[FoMo](https://registry.opendata.aws/fomo-norlab/): a robot of about 1.6 m drives through a Canadian forest, a quarry and up to 1 m of snow. True path from satellites, wheel speed, motor current and camera. It really got stuck. Boxan et al. 2026, Norlab, Université Laval, [paper](https://arxiv.org/abs/2603.08433), CC BY 4.0. An open store made for programs.

- 51 of 60 drives used: 45 km. Nine left out: six have no satellite path, in three the clocks don't fit.
- **In three drives the satellite clock is wrong by 18 seconds.** Without correcting that I would have counted long "stuck" times that never happened.
- A dig-in here: wheels turn forward, the robot came along well, then at least 85 % of the way is lost for half a second or more. **This misses one place, the worst:** on 15 April 2025 the driver went back earlier, and the robot never got out. How long a driver may spin: [HOW_LONG_SPIN.md](HOW_LONG_SPIN.md).

## How often in time? (true speed in place of the camera, with our camera's usual scatter)

| Rule | All 18 | 13, tuned on | **5, never tuned on** | False alarms in 10 minutes |
|---|---|---|---|---|
| As it was, wheel speed known | 7 | 5 | **2** | 0.5 |
| As it was, only the orders known (webcam alone) | 7 | 5 | **2** | 1.2 |
| **With memory, wheel speed known** (now in the program) | 10 | 7 | **3** | 0.5 |
| With memory, only the orders known | 9 | 7 | **2** | 1.3 |

**Why it missed so many:** after each change of speed or turn it began from zero and wanted to see normal driving first. In deep snow the driver changes speed all the time. Now it remembers the last 30 seconds of normal driving.

## With real pictures

**First look, before the repair:** eight dig-ins, 469 pictures, about 5 a second. **With the wheel speed known: 1 in time, 7 never. With only the orders known: none in time, 1 too late, 7 never.** Motion was seen in 24 to 59 of 60 pictures.
- **Fresh snow has no pattern.** "Too few points on the ground" was the usual reason.
- **On hills it takes far trees for ground.** The robot tilts, the trees slip under the line where the program expects flat ground, and they hardly move. So it said 0 to 0.2 m/s where 0.5 to 1.6 were true (three cases looked at). **A small rover on a slope will have this too.**

**The repair.** Now only the lowest third of the picture counts as ground, with more contrast and more points there. Chosen on 3 dig-ins, then judged once on 8 others (3 of them new):

| | Chosen on: before, now | **Never used: before, now** |
|---|---|---|
| Pictures | 175 | 391 |
| Said a speed | 116, 107 | 248, **194** |
| Of these right | 42 %, 84 % | 76 %, **95 %** |
| Far too slow, while driving | 57, 14 of 111 | 33, **2** of 272 |
| Warned in time, wheel speed known | 0, 1 of 3 | 1, **1 of 8** |
| Warned in time, webcam alone | 0, 1 of 3 | 0, **0 of 8** |

- **It lies less and says "I can't see" more often. It does not warn more often.** One more warning came, 0.7 s too late.
- On our other real videos and made-up clips nothing got worse.
- Tried and not taken: the lower half (18 % far too slow in place of 7), only ground close to the camera (24 to 43 %), guessing the slope from the picture (77 %, worse than before).

## Fast dig-ins: can the motor current see them sooner?

**Calculated:** the current follows the force at the wheels, and that can't grow without end. For our 9.5 x 5 cm wheel with low ribs, 3 kg, dry sand: from rolling to full slip at most 1.5 times. A small hill does the same.

**Counted on the same drives** (current once a second):

| Rule | All 18 | 5 untuned | Of the 6 fastest (2 s or less) | False alarms in 10 minutes |
|---|---|---|---|---|
| Current 1.5 times the usual, alone | 7 | 1 | 1 | **38** |
| Half of the way lost, alone | 15 | 4 | 4 | 4.1 |
| **Half lost and current 1.3 times the usual** | 12 | **4** | 3 | **1.0** |

- **Current alone is useless:** every hill and every start raises it.
- **As a second witness it is good.** It takes away three of four false alarms.
- **"The wheels turn and I don't move" is the best sign.** It needs a wheel sensor: `WHEEL_COUNT.md` shows how without buying. Current read faster than once a second may do better; this data can't show it.
- **In under 1 second nobody warns in time.** Then only driving slowly helps.

## Honest

A big robot, mostly on tracks in snow, at 0.6 to 2 m/s. Not a small rover in sand. With tyres it took 0.1 to 3 turns from the first slip to the stop, in the middle 1.3 (8 cases). `DIG_IN.md` guesses 0.5 to 3.5.

## Looked at, not used

| Data | Why not |
|---|---|
| [BASEPROD](https://huggingface.co/datasets/UMASpaceRobotics/baseprod), rover in a semi-desert, and the Katwijk beach rover | their home at ESA is down today. The copy elsewhere has pictures, but no wheel speed. **Worth a second try** |
| [Slip in a sand box, 2026](https://doi.org/10.57760/sciencedb.29165) | slip made by slower front wheels, no digging in. The site forbids programs to read its file list, so I did not |
| [Beach robot TAIL](https://tailrobot.github.io/) | behind a cloud folder for people. Not opened |
| [Rover on a Mars test field](https://starslab.ca/enav-planetary-dataset/) | needs an account |
| BorealTC (motor currents, forest) | lies in a foreign code store that is blocked here |
| [Off-road recordings](https://huggingface.co/datasets/JitingCai/offroad-viwo) | no licence |

## Your own real data in ten minutes

1. A toy car with a motor, a tray of sand, the phone taped on top, looking forward and a little down. Sand fills the lower half of the picture. Newspaper or leaves beside it give pattern.
2. Drive 5 s on firm ground, then into the loose sand until it stands and the wheels turn. Five times.
3. Look at it with the lens height you measured, here 12 cm:

```bash
python3 ~/GrappStar/jetson_smart/start.py demo --camera film.mp4 --height 0.12
```

It should say DIGGING IN before the car stands. Write down the seconds, also when it says nothing.

## Do it again

`tools/fetch_slip.py FOLDER` (160 MB, `--pictures` 1.9 GB more), then `tools/real_slip.py FOLDER`. Numbers in `results/real_slip.json`. The data itself is not in this project.
