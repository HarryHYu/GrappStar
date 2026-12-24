# The life of the drill hole

23 December 2026. **Everything here is calculated or guessed. No drill has been in soil.** Printed dart, arms on their stops, start = the arms begin to move.

**Corrected on 24 December 2026.** Others have measured what turning does (`../turning/TURNING.md`). **The kind sum below is wrong for garden soil: read its green lines as "not true".** Middle depth after 90 seconds with the rope is now, first / second team: settled soil 4 / 11 mm (was 3, 24 and 53), dug bed 11 / 53 mm, damp sand 61 / 54 mm. The picture and the list under it still show the older three sums.

![Depth and current against time](life_of_the_hole.png)

**What the picture says**

- **Damp sand: easy.** Fully in after about 7 seconds, in every sum. Hold passes 10 N after 5 to 6 seconds.
- **Garden soil: nobody knows yet.** It hangs on one question: how much does slow turning help in real earth? If only half as much as in sand (careful), the drills stay at 3 mm. If as much as in sand (kind), they reach about 5 cm. The second team is in between. We do not average.
- **More time helps little.** 90 seconds and not 25: at most 2 more soils in 100 pass 2 cm. One good case: the kind sum in settled soil goes from 42 to 54 mm. **This corrects our earlier advice,** which ranked it first. *With the measured gain: 0 to 16 more in 100, most in a dug bed and damp sand.*
- **The rope helps more.** Second team, past 2 cm: 89 to 99 % in a dug bed, 58 to 66 % in settled soil.
- **Hard soil ends by turning force.** In about half of the settled soils that the kind sum and the second team try, the motors reach the program's limit before the drill is in.
- **Hold with the rope plan** (middle soil): dug bed 10 N after 7 to 11 s (careful sum: never), 20 N not reached. Settled soil, kind sum: 10, 20, 38 N after 14, 20, 43 s; other sums never. Damp sand: 20 N never. Counted for a dart that lies flat; tail up it holds less.
- **Battery:** 1 to 13 mWh for the middle hole, 42 at most. It does not matter.

## The best order of events

| When | Do | Why this number | What could break |
|---|---|---|---|
| 0 to 3.4 s | arms down, drills turning, rope slack | points touch at 1.1 s, arms on the stops at 3.4 s | a pull now slides the dart |
| from 4 s | rope **1 N, steady** | push on each drill 0.2 to 0.6 N. On bare rubbing the dart slides at 1.0 to 1.8 N | jerks: the winch can peak at 5 to 7 N on a tight rope |
| tail has sunk **5 degrees** (about 18 mm in) **and then stands still for 5 s** (corrected) | rope **2 N** | push 1.3 N. At 2 degrees already, up to 53 % of the dug beds let the dart slide; at 5 degrees at most 5 %. In dry sand 2 N slides the dart in over half of the cases, with the 5 s rule in 5 to 8 % | it tips back at 2.2 N here: little room |
| tail has sunk **11 degrees** (about 35 mm in) | still 2 N, never over 2.5 | tips back at 2.5 N | |
| tail under 5 degrees for **2 s**, not 0.5 | drills off, rope slack, then the pull test | a tipping dart passes through "flat" in about 0.6 s and looks finished | says "anchored" too early |
| **30 s** without 1 more degree | give up this hole | of all holes that would pass 2 cm, waiting 30 s loses 1 in 1,087, 10 s loses 8 | tilt sensor noise: not measured |
| **90 s** | drills off in any case | later there is almost nothing to win | heat |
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

- Three sums, up to 160 soils for each, 0.25 s steps: `life.py`. Rope plans: `plan.py`. Giving up: `giveup.py`. Heat: `heat.py`.
- **Weakest points:** the gain from slow turning, the slide limit (rubbing 0.4 to 0.8 guessed), and that both drills go in alike.
- In settled soil a third plan, 1.5 N already at 2 degrees, gives the second team 75 and not 66 %. We leave it out: nobody has shown that the winch can hold a pull to half a newton.
- **The row "Long turn" in the hand test decides which line of the picture is true.** Do that before the program is tuned further.
