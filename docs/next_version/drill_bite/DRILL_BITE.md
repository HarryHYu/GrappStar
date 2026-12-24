# How does a drill get in with almost no push?

*24 December: the turning gain below was guessed. `turning/TURNING.md` has it from tests by others. For today's drill that gives 29 and 62 of 100 settled soils at 150 g by hand (here 0 and about 50), so inside the range below. The other drill ends are not worked out again.*

23 December 2026. **All calculated, nothing printed or tested.** Hardness ranges from `../soil_hardness`. Every range here holds two open doubts: does the thread carry the soil of the core up, and is hard soil also stickier.

## 1. The answer first

- **Two teams disagree, and only the test can settle it.** The question is: at which push does a **turning** drill get past 20 mm? With a gentle pull on the rope each drill has about 150 g. For today's drill at 150 g in settled loam my sum says 0 %, the other team's sum 41 to 62 % (section 5).
- **Both sums agree on one thing: the wire corkscrew and the thin core with a slow thread beat today's end.** At 150 g in settled loam: wire 0 to 20 % (low case) and 61 to 83 % (high case), thin core 0 to 3 % and 54 to 80 %.
- **The cutting lips are the gamble.** In my sum they can be the best, in the other sum they are no better than today's end.
- **The point is not the problem, the core behind it is.** Any thin point gets in. Then the core arrives, 5 to 6 mm thick, before enough thread is in the ground to pull it.
- **A second, unexpected point:** the thread should get wide **slowly**, over 28 mm and not over 14, like a long wood screw. A thread that is wide at once pushes aside more soil than it can pull.
- **Print all four and test them the same day** (section 5). The test decides the question that no sum can: does the soil ride up the thread?

<img src="tips.png" width="640" alt="Today's point and the three new ends, from the side and from the front">

## 2. Does a corkscrew need no push?

**Yes, as long as there is no core.** A wire that runs along its own spiral only opens a hole as thick as the wire. The motor does that work, not the weight. In my sum a 1 mm steel wire needs under 0.2 N for its first 10 mm, even in settled loam.

**At 10 mm width in loam it is still true for the push, but not for the turning.** The width does not matter for the push. It costs turning force, because the soil inside and outside rubs on the wire. A printed corkscrew must be about 3 mm thick to survive, so it needs 1.0 to 1.4 N at 3 mm depth in settled loam, and up to 0.16 N m at 40 mm. The motor is stopped at 0.087 N m.

**And it ends where the drill begins.** The steel motor shaft reaches to 14.6 mm from the point. Behind that the plastic round it must be 4.9 mm thick. There every corkscrew becomes a normal drill again.

## 3. All ways side by side

Push one drill needs beyond the pull of its own thread, in N, middle soil. Leaned 45 degrees as in T1.

| End | Dug bed: 5 mm | 15 mm | 31 mm | Settled loam: 5 mm | 15 mm | 31 mm | Turning at 40 mm in loam (N m) | Breaks in hard soil? | Print |
|---|---|---|---|---|---|---|---|---|---|
| a today | 0.9 to 1.0 | 1.5 to 4.1 | 0.4 to 6.0 | 2.3 to 2.6 | 4.2 to 11 | 1.1 to 16 | 0.04 to 0.10 | no, 5 MPa | standing |
| b printed corkscrew, 14 mm | 0.3 to 0.5 | 0.8 to 3.6 | 0 to 3.9 | 0.7 to 1.2 | 2.3 to 9.4 | 0 to 10 | **0.08 to 0.16, too much** | likely, about 20 MPa across the layers | hangs in the air: needs support inside |
| **c thin core, slow thread** | 0.4 to 0.5 | 1.2 to 2.4 | 0.8 to 3.0 | 1.0 to 1.2 | 3.1 to 6.3 | 2.0 to 8.0 | 0.03 to 0.08 | the point can, 27 MPa if it jams on a stone | standing |
| **d two cutting lips** | 0.7 to 2.3 | 0.5 to 2.7 | 0 to 3.2 | 1.8 to 6.1 | 1.2 to 7.2 | 0 to 8.5 | 0.03 to 0.08 | no, 10 MPa | standing |
| **e steel wire, double corkscrew** | 0 | 1.0 to 2.2 | 1.0 to 3.1 | 0 to 0.1 | 2.6 to 5.9 | 2.5 to 8.2 | 0.04 to 0.09 | the wire bends if it jams, the plastic holds (11 MPa) | standing |
| f program only | as a | as a | as a | as a | as a | as a | as a | no | nothing |

Break values: motor at the program's stop, against about 25 to 30 MPa for PLA printed standing up (from memory).

The table is my sum, the low case.

- **d: a cutting edge does not make the soil vanish.** If the soil cannot go up the thread, d is no better than c, and at the first 5 mm it is worse. If it can go up, d is the best. That is why d and c must both be tested.
- **e:** one wire goes across the drill, and both ends are wound into a spiral. So it is balanced and cannot turn loose.
- **f, the program:** both arms sit on **one** axle, and both drills hang on **one** motor driver. So the weight cannot go onto one drill. Turning back and forth takes the thread's pull away each time. I found nothing that adds push. What does add push is the rope: about 0.5 N for each drill per 1 N of pull. 500 g on the rope would give about 2.5 N, **if** the dart does not slide. That is worth ten tries, it costs nothing.

**Chosen for the plate: c, d, e and today's end as control.** b is out: too much turning force, weak, and hard to print.

## 4. Could today's dart use the 6 J of the landing?

1. The energy would be enough: pressing a 6 mm core 30 mm into settled loam takes about 0.9 J a drill.
2. But the drills lie folded along the body and point to the tail. The dart lands on its nose and belly.
3. With the arms out before landing, the points would look back toward the rover, about square to the flight. The blow would bend the arms, not drive the drills.
4. The dart also bounces and rolls, so nobody knows which side is down.
5. So: no, not with this dart. Only a dart that lands on its drills can use it (the fork in `../anchor_b`).

## 5. Two sums, and the prediction before the test

**Where I agree with the second opinion** (branch `helper/attack-dart`, `docs/review/attack_dart/SOIL_SECOND_OPINION.md`), **and where not.** We agree on the push a drill has: 0.2 N slack and 1.6 N at 3 N on the rope (mine), 0.17 to 0.25 N and 1.3 to 1.8 N (theirs). We disagree on what turning does: I took 20 to 60 % less push, they take 50 to 90 % less in earth. **I was wrong in one thing:** my sum lets the drill stop when the push is too small. A real drill gets slower instead, turns more for each millimetre, and then needs less push. In dry sand [a test](https://par.nsf.gov/servlets/purl/10468702) found about 1 % of the push left at 133 times more turning than advancing, and they read about 6 % at our ratio of 13. So my zeros are too strict. **I do not follow them in three things:** that test was a much bigger screw (51 mm), in sand, mostly already buried. Their own hardness for loam (0.27 MPa in the top 2 cm) is a sum and lies below what others measured in gardens. And they stop at 20 mm, while in my sum the core needs even more push at 30 to 40 mm. Their shares are for one drill, a dart needs both.

**Share of tries in which one turning drill passes 20 mm**, leaned 45 degrees, up to 40 turns. **Low** = my sum, lowest to highest of four. **High** = their sum, first with measured garden hardness, then with their own. No averages. Written before any test, do not change it afterwards.

| Settled loam | 150 g: low | high | 300 g: low | high | 1 kg: low | high |
|---|---|---|---|---|---|---|
| a today | 0 | 41 / 62 | 0 to 3 | 65 / 89 | 32 to 93 | 98 / 100 |
| c thin core | 0 to 3 | 54 / 80 | 2 to 42 | 81 / 98 | 83 to 100 | 100 |
| d two lips | 0 to 12 | 22 / 67 | 0 to 80 | 63 / 96 | 78 to 100 | 100 |
| e wire | 0 to 20 | 61 / 83 | 2 to 58 | 84 / 99 | 87 to 100 | 100 |

| Dug bed | 150 g: low | high | 300 g: low | high | 1 kg: low | high |
|---|---|---|---|---|---|---|
| a today | 0 to 38 | 75 / 98 | 8 to 82 | 93 / 100 | 95 to 100 | 100 |
| c thin core | 5 to 62 | 87 / 100 | 57 to 92 | 99 / 100 | 100 | 100 |
| d two lips | 2 to 92 | 74 / 100 | 53 to 100 | 96 / 100 | 100 | 100 |
| e wire | 7 to 72 | 90 / 100 | 60 to 93 | 99 / 100 | 100 | 100 |

Slack rope (20 g): low 0 to 2 % for all four, high 0 to 23 % in loam and 0 to 54 % in a bed. Damp sand: all pass at 150 g in both sums, so it cannot tell the ends apart.

My sum also says how many get 40 mm in (`bite.txt`): at 300 g in settled loam a 0 to 3 %, c 0 to 33, d 0 to 67, e 0 to 28. So do not stop the test at 20 mm.

**How to read it:**
- d clearly better than c in the same bed: the soil **does** ride up. Then make d the new drill.
- d and c alike, both stop at 10 to 20 mm: the core must push. Then only more push helps, and no shape of the last 40 mm will save today's dart in firm soil.
- e starts at once at 20 g and stops at about 10 to 15 mm: the picture in section 2 is right.
- Today's end passes 20 mm in settled loam at 150 g in half of the tries or more: the other team is right, my sum is too strict, and today's dart is fine with a gentle pull.
- It never does, not even at 300 g: my low case is right.

**Do it:** same hole pattern, at least 5 tries for each end and push (3 on the first day are fine), mix the order with a coin, new spot each time, note the depth after 10, 20 and 40 turns as on the garden team's sheet. **That depth is worth more than yes or no.** Start with 150 g in settled soil: there the two sums are furthest apart. No gloves, no loose sleeves, battery out before you touch the drill.

## 6. Printing and bending

- Files in `stl/`, a left and a right one each. For part A one hand is enough, take the **right** one. Print them standing on the hub, point up, brim 5 mm, 100 % full, PLA, like today's drill. Hub, nut pocket and lock wire hole are untouched. Weight 6.2 g each.
- **e:** cut 58 mm of 1 mm steel wire (the drawing needs 54). Push it through the small hole near the end until both sides stick out the same. Put the winding tool on the end, lay both ends into its two grooves with pliers, screw the tool out forward. Cut the ends at a slant with side cutters. Spring wire is better than a paperclip. Glasses on, the cut ends fly.

## 7. Three points in three soils: a ranking, not a promise

Push along **one** turning drill to pass the first 20 mm, in grams: middle (10 % to 90 % of random soils). TODAY is here the drill already printed (16 mm wide), GIMLET is c, FISH TAIL is d. **Way 1** = my balance of forces. **Way 2** = the second team's sum, rebuilt. The same random soil was used for all three points, so the order can be counted (`rank.py`).

| | | TODAY | GIMLET | FISH TAIL |
|---|---|---|---|---|
| Dug soil | way 1 | 353 (177 to 707) | **192** (95 to 363) | **170** (66 to 389) |
| | way 2 | 57 (1 to 214) | **52** (3 to 165) | 96 (39 to 228) |
| Settled, moist | way 1 | 930 (488 to 1705) | **501** (269 to 868) | **448** (177 to 966) |
| | way 2 | 150 (2 to 518) | **134** (7 to 397) | 246 (107 to 540) |
| Dry, hard | way 1 | 4200 (2300 to 7500) | **2200** (1240 to 3700) | **1800** (750 to 3800) |
| | way 2 | 740 (10 to 2500) | **660** (30 to 1900) | 1200 (550 to 2600) |

**Ranking: 1. gimlet, 2. and 3. open.**

- **Both ways agree:** the soil matters far more than the point. Dry hard ground needs about 5 times the push of settled moist ground. The gimlet is never clearly worse than today's point: in way 1 it needs less in all soils, in way 2 less in 43 to 61 %, more in 8 to 27 %, else equal.
- **They disagree on the fish tail.** Way 1 puts it level with the gimlet, and first if the soil rides up the thread. Way 2 puts it last: needs more than today's in 71 to 81 % of soils, because that sum gives nothing for cutting.
- **They disagree on the size by about 6 times.** So use the order, not the grams.
- **Most doubtful:** dry hard soil. Its hardness (2 to 5 MPa) is this project's own estimate and nobody measured it here.

The printed guide for this test (stand, turning rod, bottle as weight) is in `guide/`, how to use it is on pages 2 and 3 of `BITE_TEST`.

## 8. What was checked, what not

- Checked: all files closed and in one piece, the part above the last 40 mm the same as today, the steel shaft free, the wire free of the plastic, same length (106.6 mm) and same width (13 mm) as today, so folding should be unchanged. The program's result for today's end agrees with the earlier one in `../soil_hardness` (300 g in a bed: 2 to 82 % here, 0 to 78 % there, with the older, thicker drill).
- Not checked: the whole dart's collision run with the new ends, printing, the winding tool in the hand. On the dart the drill does not start at 45 degrees, it touches the ground at only about 18 degrees. That can be better or worse, no sum here covers it.
- Guessed: thread form in soft ground, how much turning helps, the width of a printed edge (0.5 mm).

**Files:** `bite.py` (my sum), `second.py` (both sums at 20 mm; for today's end it gives their published shares within 2 points of 100), `rank.py` (section 7), `search.py` (how fast the thread should grow), `tips.py` (drawings and checks), `breaks.py`, `pictures.py`; the `.txt` files are their last output.
