# On the desk: the Jetson and only the webcam

No launcher, no dart, no battery. About an hour. The program only looks. It writes a picture every second into `desk_pictures/`; the newest is `newest.jpg`. Ctrl+C ends it. Close the operator page first: only one program can have the camera.

**Before you begin**

```bash
cd ~/GrappStar/jetson_smart
python3 -m pytest
ls /dev/video*
```

Put the camera on a box, looking a little down. Measure with a ruler from the table (or floor) to the lens, and the tilt with a phone. Say 0.30 m and 15 degrees:

| # | Do | Type | Good when |
|---|---|---|---|
| 1 | Nothing moves. Newspaper or a patterned cloth in front of the camera | `python3 -m smart_rover --height 0.30 --pitch 15` | "camera moves" stays under 0.02 m/s. **Write down the two times (ms)**: motion should be under 100, spot under 5000 |
| 2 | Push the camera forward 50 cm along a ruler in about 5 s, three times | the same | it shows about 0.10 m/s. Off by a quarter is normal, by half is not: measure height and tilt again |
| 3 | Pretend to be stuck: the wheels "turn", the camera stands still | add `--speed 0.2` | "stuck" after 3 to 6 s |
| 4 | The same, now push the camera at about 0.2 m/s | the same | it goes back to "moving" |
| 5 | Nod and turn the camera by hand, don't push it | without `--speed` | speed stays small |
| 6 | Cover the lens with a cloth | with `--speed 0.2` | "cannot tell" after 2 s, and no suggestion |
| 7 | Somebody walks through the picture, 1 to 8 m away. Also sitting, kneeling, from behind, half behind a chair | without `--speed` | "NO SUGGESTION: I see a person". **Count every miss, out of 20 tries for each distance** |
| 8 | A pet, a soft toy, a ball, a bottle | the same | write down what it says |
| 9 | Camera on the lawn, height and tilt measured again. Phone on the grass for the slope | add `--slope 2` (your number) | a ring on clear grass, never on a stone or on bare earth |
| 10 | The same place, camera carried forward 60 cm, slowly, at the same height | `--level`, no `--slope` | on flat grass the slope is under 4 degrees. Then try a real slope and compare with the phone |

**Keep:** the folder of pictures, the printed lines (add `| tee desk.txt`), and a list of what was wrong.

**Stop and think when** step 7 misses a person nearer than 5 m more than once in 20 tries, or step 3 or 4 is wrong. Then the smart part is not ready for the garden.

**Not in this plan on purpose:** anything with springs, the winch or a dart. A good desk test is no reason to leave out a safety rule.
