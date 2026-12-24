# The life of the drill hole

23 December 2026. **Everything here is calculated or guessed. No drill has been in soil.** Printed dart, arms on their stops, start = the arms begin to move.

**New on 24 December 2026.** Picture and numbers now use what others measured about turning (`../turning/TURNING.md`). An older version showed a kind sum with 53 mm in settled soil and 38 N after 43 s. That was wrong.

![Depth and current against time](life_of_the_hole.png)

**What the picture says**

- **Damp sand: good.** All the way in after about 7 seconds by the first team's sum. By the second 54 mm after about 40 seconds. Hold passes 10 N after 5 or about 24 seconds.
- **Dug bed: open.** With the rope 11 mm (first team) or 54 mm (second). Past 2 cm: 39 and 81 of 100.
- **Settled garden soil: mostly no.** 4 and 11 mm. Past 2 cm: 15 and 24 of 100. All the way in: 0 and 1 of 100.
- **The rope helps most.** Settled soil, 90 seconds: from 3 to 15 and from 14 to 24 of 100. Dug bed: from 15 to 39 and from 48 to 81.
- **More time helps some.** 90 seconds and not 25: 0 to 16 more soils in 100, most in damp sand and a dug bed.
- **Hold where it stops** (first / second sum, middle): settled soil 2 / 10 N, dug bed 2 / 18, damp sand 14 / 14, dry sand 5 / 8. The dashed lines in the picture are for a dart that lies flat, so they are too kind for a drill that stops early. Better sum and comparison: `../hold_there/HOLD_THERE.md`.
- **Battery:** 2 to 14 mWh for the middle hole, 44 at most. It does not matter.

## The best order of events

| When | Do | Why this number | What could break |
|---|---|---|---|
| 0 to 3.4 s | arms down, drills turning, rope slack | points touch at 1.1 s, arms on the stops at 3.4 s | a pull now slides the dart |
| from 4 s | rope **1 N, steady** | push on each drill 0.2 to 0.6 N. On bare rubbing the dart slides at 1.0 to 1.8 N | jerks: the winch can peak at 5 to 7 N on a tight rope |
| tail has sunk **5 degrees** (about 18 mm in) **and then stands still for 5 s** (corrected) | rope **2 N** | push 1.3 N. At 2 degrees already, up to 53 % of the dug beds let the dart slide; at 5 degrees at most 5 %. In dry sand 2 N slides the dart in over half of the cases, with the 5 s rule in 5 to 8 % | it tips back at 2.2 N here: little room |
| tail has sunk **11 degrees** (about 35 mm in) | still 2 N, never over 2.5 | tips back at 2.5 N | |
| tail under 5 degrees for **2 s**, not 0.5 | drills off, rope slack, then the pull test | a tipping dart passes through "flat" in about 0.6 s and looks finished | says "anchored" too early |
| **45 s** without 1 more degree (was 30) | give up this hole | the holes go slower than we thought. Of 907 that would pass 2 cm, waiting 45 s loses 1, 30 s loses 10, 10 s loses 96 | tilt sensor noise: not measured |
| **90 s** | drills off in any case | heat; what more time would bring we did not work out | the motors |
| over **350 mA** for 45 s in total | drills off | see below | the plastic around the motor |
| nose points up more than 35 degrees | rope slack at once | it sits on its tail; more pull throws it on its back | |
| after giving up | rest 60 s, drag 10 cm, again; **3 tries** | 30 % chance each gives 66 %, if the spots differ | hard ground stays hard: then report it |

All angles count from the tilt when the arms are down, so a slope does not matter much.

## Is 90 seconds allowed for the motors?

**Yes at the usual current, no near standstill.** Hottest rise above the air, turning part / motor case. In brackets: if the parts weigh half of our guess. **All guessed:** nobody has measured a motor.

| Both drills together | 25 s | 90 s | 3 tries of 90 s, 60 s rest |
|---|---|---|---|
| 200 mA, a hard hole | 9 / 1 °C | 21 / 7 °C (30 / 14) | |
| 435 mA, just under the program's limit | 24 / 3 °C | 54 / 18 °C (78 / 36) | **83 / 43 °C (101 / 57)** |
| 650 mA, standing still | 41 / 4 °C | **92 / 30 °C (132 / 62)** | 140 / 73 °C (172 / 97) |

- PLA goes soft at about 55 to 60 °C. On a 25 °C day the case may rise by 30. **One try just under the limit is near the edge, three in a row are too much.** With 45 s each: 25 °C (37), just about right.
- PPA-CF does not mind these case temperatures.
- The hottest hole in the whole simulation gave 28 / 4 °C (43 / 11). So the 45 s rule should almost never be needed.
- **Measure it once:** hold both drills by hand at about 400 mA for 45 s, temperature sensor on the motor case. Stop at 50 °C.

## How sure

- Two sums, 160 soils of each kind, 0.25 s steps: `../turning/turned.py`. Giving up: `giveup2.py`. Heat: `heat.py`. Older, with the wrong kind sum: `life.py` (still used for pose and motors), `plan.py`, `giveup.py`.
- **Weakest points:** the gain from slow turning, the slide limit (rubbing 0.4 to 0.8 guessed), and that both drills go in alike.
- **The hand test decides which line of the picture is true.** Our predictions, to be signed first: `../expect/EXPECT.pdf`. Do that before the program is tuned further.
