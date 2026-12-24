# The program tricks in numbers

23 December 2026. Calculated, never tried. Dart 2.5 N with the drills already printed (`kedge/out37`). Push = along **one** drill, on its first 2 cm. Scripts: `sit.py`, `tricks.py`, outputs beside them.

## 1. Every trick

| Trick | Push on one drill | Costs, limits | Verdict |
|---|---|---|---|
| Now, slack rope: nose and points, tail in the air | 0.18 to 0.22 N | | the start |
| Arm motor lifts the hull onto the points | that is the line above, it already happens. 0.10 to 0.11 of the motor's 0.21 N m | the drill stays at 19 to 24 degrees, because the tail goes up | nothing more to gain |
| Leg out in front of the nose | 0.34 to 0.43 N (second team, `attack_dart`) | arm motor 0.17 of 0.21 N m | doubles a small number, spare |
| **Rope, steady 1 / 2 / 3 N** | **0.6 / 1.3 / 1.8 N**, arms down | the nose lifts at 2.0 N, arms on the stops (2.7 N at 40 degrees, 4.0 at 30) | **first:** 1 N, then 2 N once 2 cm in |
| Rope in pulses of 3 to 10 N | peaks of 1.8 N and more, for moments | slides or tips the dart, the arm gear is safe only to 5 N before the stops | no, steady is better |
| **Sitting on the tail, slack rope** | **0.72 N at 0 mm, 0.96 at 10, 1.20 at 20, 0.96 at 46** | needs 2.0 N of rope to get there, and a bite | **second** |
| One drill at a time | 0.22 N at the start, no gain; 0.31 N once it is 10 mm ahead | both motors on DRV#2 A, needs new wires | no |
| Turning back and forth | none found, see 3 | loses the thread's pull | no |
| Bursts, reversal shocks, shaking with the arms | under 0.001 J a stroke | worm gear, 2 to 3 cm a second | no |
| Turning slower | the same push needed for each turn per mm | | full speed |
| **Turning longer, 90 s and not 25 s** | the same push, less needed | at most 0.05 Wh, motors rest 60 s after it | **third,** corrected: little gain |
| New spot: drag 10 cm, try again | the same, but a new chance | about 1 to 2 minutes each. Three tries with a 30 % chance each: 66 %, if the spots do not depend on each other | yes, at most 3 |

## 2. The two best ones by two ways

- **Rope 2 N:** my levers 1.34 N. The second team's own program gives 0.6 to 0.7 N at 1 N and 1.8 N at 3 N, mine 0.6 and 1.8 on the same newest dart.
- **Sitting on the tail:** by levers 0.72 N, by the work the weight does when the points sink a hair (no levers used) 0.72 N. At arms 40 and 45 degrees also equal.
- **Will it tip or slide?** It tips at 2.0 N. With plain rubbing of 0.4 / 0.6 / 0.8 it slides at 1.0 / 1.4 / 1.8 N. **So it slides first, unless the points have already bitten.**
- **Too far?** Slowly pulled it falls only 5 mm onto its tail. To go over onto its back it must climb 9 mm (0.02 J). A pull 1 N too strong over 5 cm brings 0.05 J. So the rope must be let go early.
- **Share of soils where one printed drill passes 2 cm** (my sum / second team's sum at 25 s / at 90 s). **Corrected:** the first version took too little turning for the 25 s, so 90 s looked much better than it is:

| | Now, slack | Rope 2 N | On the tail |
|---|---|---|---|
| Dug soil | 0 / 60 / 69 % | 0 to 8 / 95 / 98 % | 0 to 2 / 92 / 95 % |
| Settled moist soil | 0 / 48 / 57 % | 0 / 77 / 85 % | 0 / 72 / 79 % |
| Dry hard soil | 0 / 40 / 48 % | 0 / 50 / 59 % | 0 / 48 / 56 % |

In my sum **no trick is enough** in settled soil. The second team's columns count half of the gain seen in sand: guessed. **Newer: `../turning/TURNING.md`** uses what others measured. Whole dart, 90 s with the rope, first / second team: dug bed 39 / 79 %, settled soil 15 / 24 %. The second team's columns above are too kind for settled soil.

**One drill at a time, worked out** (`one_drill.py`), for the case that the left drill gets its own driver output. The dart stands on three points: the nose and the two drill points. So levers alone decide the weight on each point, whoever turns. **At the start the gain is nothing: 0.22 N, the same as now.** Only when the turning drill is already ahead does the dart roll towards it: 1.2 times at 5 mm ahead, 1.4 times at 10 mm, 1.75 times (0.39 N) at 20 mm. A steady rope gives 1.3 N without new wires. And one drill alone is not balanced: from about 25 N mm its twist can roll the dart, while the program allows a drill up to 87. **So it is not a reason to change the wiring.**

## 3. What others measured

| What | Result | Soil | Source |
|---|---|---|---|
| Cone turned steadily or back and forth, at 20 times more turning than advancing | **both 60 % less push**; 80 % less if the whole rod turns. The size of the swing did not matter | dry granular, laboratory | [2023](https://par.nsf.gov/servlets/purl/10468701) |
| Screw turned the right or the wrong way | 1 % of the push left, against 32 % the wrong way, at 133 times | dry sand, glass beads | [2023](https://par.nsf.gov/servlets/purl/10468702) |
| Tip that circles like a root | 50 to 80 % less push | sand | [2024](https://par.nsf.gov/servlets/purl/10574650) |
| **Slim cone (5 degrees) that turns** | rubbing fell by **more than half of the total push** in 15 of 16 cases | **five real soils, sandy loam to silty clay** | [1997, summary only](https://www.ovid.com/journals/ejss/abstract/00041465-199712000-00004~estimating-soil-frictional-resistance-to-metal-probes-and) |
| Shaking at 50 to 200 Hz, 0.01 mm | about 10 times less push in dry beads. Still less when damp, but stickiness brings some back | glass beads | [2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5395245/) |

- The 1997 test is the only one in real earth. It says that turning helps there too, and that a **slim** point gains more than a blunt one (30 degrees). That speaks for the gimlet.
- Hammering: search results speak of large gains in Moon dust. I opened no paper with numbers I could check, so none are given.
- **Not found:** a small screw rocked back and forth in garden soil.

## 4. A trap in today's program

`D_AFTER` stops the drills when the tilt is under 5 degrees for 0.5 s ("tail is down"). While the rope tips the dart from nose down to nose up, the tilt passes through 0. The rope end moves about 12 mm in that window: at 2.1 cm a second that is **about 0.6 s**. So the program can stop the drills and say ANCHORED while the dart stands on two points. Calculated, not seen.

## 5. The one row in the hand test

Same stand, upright, 150 g, but **90 turns and not 40**. It shows if patience helps in real soil. **Prediction, corrected before any try:** settled soil, past 2 cm: first team 21 % at 40 turns and 28 % at 90, second team 63 % and 69 % (third version, now with the measured turning gain). If the drill gains 5 mm or more between turn 40 and 90, time is the best trick. If it stands still, only more push helps. Rocking gets no row: the tests above say that it does not beat steady turning.
