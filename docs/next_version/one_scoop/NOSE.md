# Can the light launcher throw a scoop? The nose

23 December 2026. **Calculated only. Nothing was printed, dropped or thrown.**

## The answer

- **As drawn before: no, not safely.** Landing flat on the nose at 7 m/s in normal dry sand, the 61 g scoop has a factor of 1.5 and the 93 g one 1.1.
- **With a keel 1.5 times as thick: on paper yes, but only into dry sand.** Factor 3.1 and 2.4. It costs 8 and 11 g and, in both drag sums, no hold. Both plates (`scoop_3kg_rover_PLA.3mf`, `scoop_5kg_rover_PLA.3mf`) now have it: 69 g and 104 g with coins.
- **Firm sand, a stone, a path: it can still break.** So the light launcher has an anchor on paper for loose and normal dry sand. Not more.
- **The middle and the quick piece are not changed.** Never drop or throw the middle one.

![The thicker keel](img/nose.png)

## Factors when it lands flat on the nose

25 MPa across the layers divided by the worst stress. Loose / normal / firm dry sand (hardness 0.05 / 0.24 / 1.0 MPa at 10 cm, published values).

| | Weight | 5 m/s | 7 m/s |
|---|---|---|---|
| 61 g scoop, before | 61 g | 4.5 / 2.1 / 1.0 | 3.2 / 1.5 / 0.7 |
| **The same, keel 1.5 x** | **69 g** | 9.4 / 4.3 / 2.1 | **6.7 / 3.1 / 1.5** |
| 93 g scoop, before | 93 g | 3.5 / 1.6 / 0.8 | 2.5 / 1.1 / 0.6 |
| **The same, keel 1.5 x** | **104 g** | 7.3 / 3.4 / 1.6 | **5.2 / 2.4 / 1.2** |
| 93 g scoop, keel 2 x | 115 g | 12.3 / 5.6 / 2.8 | 8.8 / 4.0 / 2.0 |

**Why better than the 0.4 of the middle piece?** That number was for ground that gives only 5 mm. Dry sand gives more: the nose of the 61 g scoop goes about 3 to 7 cm in. That is why these numbers are for sand only.

**Second way:** team A's solid model, run by me with the thicker keel, 2.5 m drop (7 m/s). Highest pull across the layers, MPa, if the ground gives 30 / 15 mm:

| Hits with | 69 g | 104 g |
|---|---|---|
| Nose, flat | 10 / 20 | 15 / 27 |
| Top of the hoop | 6 / 11 | 8 / 14 |
| Front of the hoop | 5 / 9 | 5 / 10 |
| Line end | 2 / 3 | 2 / 3 |

So at 30 mm of give both have a factor of about 2 or more (the 104 g one 1.7), at 15 mm not. My own beam sum is between 20 % too kind and 10 % too strict against their model.

## Which front costs the least hold?

Dry sand, highest pull 60 to 120 cm (middle), and share of the sands with enough hold (13 N, 22 N). Filed edge.

| Front | 61 g size, sum C | sum A | 93 g size, sum C | sum A |
|---|---|---|---|---|
| Before | 24 N, 79 % | 18 N, 73 % | 38 N, 85 % | 29 N, 64 % |
| **Keel 1.5 x thicker** | 24 N, 82 % | 33 N, 91 % | 38 N, 87 % | 25 N, 64 % |
| Keel 2 x thicker | 24 N, 83 % | 28 N, 82 % | 40 N, 92 % | 30 N, 82 % |
| Soft round nose, 10 mm wide, 3 mm thick | **2 N, 14 %** | 35 N, 73 % | **3 N, 24 %** | 33 N, 73 % |
| Snap-on spare tip, joint 6 mm thick | **1 N, 1 %** | 43 N, 91 % | **2 N, 3 %** | 35 N, 82 % |

- **The two sums disagree about blunt noses,** because sum A knows no hardness. If sand is as hard as published, a soft nose or a thick joint skates. That is a risk without need.
- **Landing on the coins side** cannot be chosen: it lands as it likes.
- **Printing flat, layers along the blade,** would double the factor again (50 instead of 25 MPa). But then it is two parts or needs supports.

## Not in these sums

The ringing of the blade after the hit, stones, notches from a file, what the thicker wedge costs in firm sand, and how the launcher holds it. A bad print has weaker layers. **First test:** print the 69 g piece, nose taped, drop it 10 times from 1 m, then from 2.5 m, on dry sand at least 15 cm deep. Glasses on, nobody within 2 m, look at the blade after each drop. A crack before the tenth high drop: this print cannot fly. Only after that, and after the three rules in ONE_SCOOP.md section 5, may anybody think of a throw.

**Files:** `nose.py`, `nose_cost.py`, `nose_picture.py`.
