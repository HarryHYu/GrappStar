# How does a drill get in with almost no push?

23 December 2026. **All calculated, nothing printed or tested.** Hardness ranges from `../soil_hardness`. Every range here holds two open doubts: does the thread carry the soil of the core up, and is hard soil also stickier.

## 1. The answer first

- **No shape I found gets today's dart into settled loam for sure.** With 300 g on the rope each drill has about 1.6 N, that is 160 g. At 150 g the best new ends get in in 0 to 12 % of settled loams (today 0 %).
- **In a dug bed a new end can help a lot:** at 150 g from 0 to 38 % (today) to 0 to 87 % (two cutting lips).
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

## 5. Prediction before the test (form of T1, part A)

One drill on its motor, leaned 45 degrees, your hand pushes. **Yes** = it goes on by itself until 40 mm are in. Share of tries in %, lowest to highest of the four sums. Write it down, do not change it afterwards.

| End | Dug bed 20 g | 150 g | 300 g | 500 g | 1 kg | Settled loam 150 g | 300 g | 500 g | 1 kg |
|---|---|---|---|---|---|---|---|---|---|
| a today | 0 | 0 to 38 | 2 to 82 | 17 to 100 | 77 to 100 | 0 | 0 to 3 | 0 to 42 | 2 to 88 |
| c thin core | 0 | 0 to 58 | 2 to 90 | 37 to 100 | 85 to 100 | 0 to 2 | 0 to 33 | 0 to 62 | 8 to 92 |
| d two lips | 0 | 0 to 87 | 2 to 100 | 35 to 100 | 85 to 100 | 0 to 10 | 0 to 67 | 0 to 85 | 7 to 100 |
| e wire | 0 to 2 | 0 to 65 | 2 to 87 | 35 to 100 | 85 to 100 | 0 to 12 | 0 to 28 | 0 to 50 | 7 to 87 |

Damp sand: all four go in at 300 g in more than 80 % of tries. It cannot tell them apart, so do not spend time there.

**How to read it:**
- d clearly better than c in the same bed: the soil **does** ride up. Then make d the new drill.
- d and c alike, both stop at 10 to 20 mm: the core must push. Then only more push helps, and no shape of the last 40 mm will save today's dart in firm soil.
- e starts at once at 20 g and stops at about 10 to 15 mm: the picture in section 2 is right.
- Today's end goes into settled loam at 150 g: my hardness is too strict, throw this page away and be glad.

**Do it:** same hole pattern, 5 tries for each end and push, mix the order with a coin, new spot each time, note the depth where it stops. **That depth is worth more than yes or no.** Start with 300 g in the dug bed. No gloves, no loose sleeves, battery out before you touch the drill.

## 6. Printing and bending

- Files in `stl/`, a left and a right one each. For part A one hand is enough, take the **right** one. Print them standing on the hub, point up, brim 5 mm, 100 % full, PLA, like today's drill. Hub, nut pocket and lock wire hole are untouched. Weight 6.2 g each.
- **e:** cut 58 mm of 1 mm steel wire (the drawing needs 54). Push it through the small hole near the end until both sides stick out the same. Put the winding tool on the end, lay both ends into its two grooves with pliers, screw the tool out forward. Cut the ends at a slant with side cutters. Spring wire is better than a paperclip. Glasses on, the cut ends fly.

## 7. What was checked, what not

- Checked: all files closed and in one piece, the part above the last 40 mm the same as today, the steel shaft free, the wire free of the plastic, same length (106.6 mm) and same width (13 mm) as today, so folding should be unchanged. The program's result for today's end agrees with the earlier one in `../soil_hardness` (300 g in a bed: 2 to 82 % here, 0 to 78 % there, with the older, thicker drill).
- Not checked: the whole dart's collision run with the new ends, printing, the winding tool in the hand. On the dart the drill does not start at 45 degrees, it touches the ground at only about 18 degrees. That can be better or worse, no sum here covers it.
- Guessed: thread form in soft ground, how much turning helps, the width of a printed edge (0.5 mm).

**Files:** `bite.py` (the sum), `search.py` (how fast the thread should grow), `tips.py` (drawings and checks), `breaks.py`, `pictures.py`; the `.txt` files are their last output.
