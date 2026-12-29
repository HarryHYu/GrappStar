# How hard does the small dart hold? An independent check

23 December 2026. Dart v37, round 9. **Nothing here was tested.** No drill of this dart has been in soil. Every number for the dart is calculated. Numbers from other people's tests are marked "measured" and have a link.

## 1. The answer first

| Ground | Best estimate | Likely range | Project says | Verdict |
|---|---|---|---|---|
| Settled moist loam | **38 N** | 20 to 60 N | 49 N | possible, but in the upper part of the range |
| Freshly dug garden bed | **17 N** | 10 to 28 N | 49 N (counted as "loam") | about 3 times too high |
| Firm lawn, dry hard loam | **no single value** | 10 to 60 N | not given | drills probably stop half way in, see section 4 |
| Dry sand | **6 N** | 3 to 14 N | 17 N | 2 to 3 times too high |
| Damp sand | **14 N** | 8 to 25 N | not given | the project's 17 N fits this, not dry sand |

- **"Project says" is the project before this check.** Since then all pages use the best estimates of this table.
- The project's 49 N and 17 N are not results. They are inputs. The simulation caps each drill at 25 N in loam and 7 N in sand, and two drills plus belly friction give the answer back. The project report says this itself in section 7.5. I found no source for the 25 and the 7.
- The project's own older pile model, with its third drill in front switched off, gives 7 N in dry sand and 29 N in loam (kedge/out31/phys31/anchor.json, `F_without_foot_N`). That dart had thinner drills (13 mm), so it is only a hint, but it is close to my numbers and not to 17 and 49.
- With the project's own loam (cohesion 5 kPa, friction angle 28 degrees) my method gives 30 to 42 N. So the 49 N is not absurd. It is about 25 percent high for that soil, and the soil itself is the bigger doubt.
- Trust: a factor of 1.5 up or down in loam once the soil is known, a factor of 2 in sand.

## 2. What was measured in the drawing

Measured in the meshes of the drawing (geom.py).

| Item | Value |
|---|---|
| Dart mass, length | 255 g (2.5 N), 160 mm |
| Drill thread outside, core | 16.0 mm in the sums of this page (**since round 11 the drawing has 13.0 mm**, see below the table), 9.6 falling to 5.8 mm |
| Thread pitch, point | 12 mm, last 14 mm taper to a 0.6 mm point |
| Arm angle fully out | 49.75 degrees below level, tips lean back toward the rover |
| Drill length in the soil, depth of the tip | 61 mm, 46 mm (round 11: 65 mm, 50 mm) |
| Distance between the two drills | 46 mm |
| Rope leaves the dart | 18 mm above the ground, 3 to 8 degrees upward |
| Drill motor | stall 0.13 to 0.18 N m (worked out from current, never measured), 100 turns a minute at 12 V |

**The newer drill, summed again on 29 December 2026** (same soils, same program, 13 mm thread, 65 mm in the soil). It is thinner but deeper, and both nearly cancel. The best estimates of part 1 stay as they are.

| 10 % / middle / 90 %, N | Old drill, 16 mm | New drill, 13 mm |
|---|---|---|
| Dry loose sand | 3 / 4 / 5 | 3 / 4 / 5 |
| Dry firm sand | 5 / 6 / 8 | 5 / 7 / 9 |
| Damp sand | 10 / 14 / 19 | 10 / 15 / 20 |
| Dug loose bed | 12 / 17 / 23 | 13 / 18 / 24 |
| Settled moist loam | 26 / 38 / 53 | 27 / 39 / 54 |
| Firm lawn, if fully drilled in | 59 / 85 / 115 | 59 / 86 / 116 |

All other sums on this page still use the 16 mm drill. Run it: `docs/report/paper/grains/scale/thirteen.py`.

![One drill from the side with its sizes, the wedge of soil it pushes up, and the rope](wedge.png)

*Drawn to scale from the table, loam with cohesion 5 kPa and friction angle 28 degrees, the drill a third as rough as the soil. The slip angle is the one that gives the smallest force. Calculated, not seen in soil.*

## 3. Holding force

### 3.1 How it fails

The drills lean like a chisel. The rope pulls the dart back, and each drill pushes a wedge of soil up and back. The soil pushes the drill forward and **down**. The rope is above the ground and the drill force is below it, so the pair tips the nose up about the tail edge. This tipping sets the limit in every soil I tried.

### 3.2 Formulas

Wedge in front of a narrow leaning blade, after [McKyes and Ali 1977](https://doi.org/10.1016/0022-4898(77)90001-5), written from memory. **Checked on 24 December:** the paper itself is closed to us, but its equations are printed in an [open thesis](https://theses.hal.science/tel-00563690v1/file/ABO_ALKHEER.pdf) (pages 15 and 16), and they are the same. [Six forces](https://library.csbe-scgab.ca/docs/journal/31/31_2_135_ocr.pdf) that others worked out with the paper's method: four within 1 %, one within 7 %. The sixth (blade at 45 degrees, 200 mm deep) misses by 40 %: there the slip angle runs into its end, as the authors say. **One difference:** `soil.py` looks for b only up to b + phi = 89 degrees. It matters only for a nearly smooth drill (one drill alone: 19.5 N, should be 12.4) and for smooth plates at 45 degrees (up to 10 % too much). In the 200 random soils of 3.4 no middle value moves by more than 0.1 N ([wedge_check.txt](wedge_check.txt)):

```
H = (W + C) / ( cot(a + d) + cot(b + phi) )
W = g z r/2 (w + 2 s/3)          weight of the wedge
C = c z (1 + cot b cot(b + phi)) (w + s)     cohesion on its base
r = z (cot a + cot b),   s = z sqrt(cot^2 b + 2 cot a cot b)
```

z depth, w width, a lean of the drill, d friction on the drill, b slip angle (the one that gives the smallest H), c cohesion, phi friction angle, g soil weight. The two drills share one wedge if that is weaker than two separate ones. A pile formula (Brinch Hansen 1961) caps the pressure. Then the whole dart (weight, belly, tail, drills, rope) is balanced with a linear program. It finds the largest rope pull that the soil can still carry (dart_hold.py).

### 3.3 Every way to fail, one soil at a time

Rope pull in N. Loam: c 5 kPa, phi 28. Dry sand: phi 32.

| Way to fail | Loam | Dry sand | Limit? |
|---|---|---|---|
| Nose tips up, wedge formula, nose 0 to 10 degrees up | 41 to 30 | 6.6 to 3.2 | **yes** |
| Same with the Broms pile formula | 41 to 28 | 7.4 to 4.8 | about the same |
| Same with Brinch Hansen (upright pile, too high for a leaning drill) | 147 to 87 | 6.2 to 3.9 | sand only |
| Dart and soil wedge slide off together | 114 to 82 | 13.5 to 9 | upper bound |
| Straight pull out along the drill, soil shears round the thread | 26 | 1.4 | only if pulled along the drill |
| Cone lifts out (Mitsch and Clemence type) | 62 | 2.7 | only if pulled upward |
| Shallow anchor (Meyerhof and Adams) | 25 | 1.4 | only if pulled upward |
| Printed drill bends at the ground line, 25 N a drill | 9 MPa | small | no |

The last three rows of formulas (cone, shallow anchor, Brinch Hansen) are textbook forms from memory. They do not set the answer.

### 3.4 Ranges

200 random soils per class, nose 0 to 10 degrees up, up to 8 mm of drill not in the soil (ranges.py).

| Ground | Cohesion kPa | Friction angle | Weight kN/m3 | 10 % / middle / 90 % |
|---|---|---|---|---|
| Dry loose sand | 0 | 30 to 34 | 14.5 to 15.8 | 3 / 4 / 5 N |
| Dry firm sand | 0 to 0.3 | 35 to 40 | 15.8 to 17 | 5 / 6 / 8 N |
| Damp sand | 0.5 to 2 | 32 to 38 | 16 to 18 | 10 / 14 / 19 N |
| Dug loose bed | 1 to 3 | 25 to 31 | 11 to 14 | 12 / 17 / 23 N |
| Settled moist loam | 3 to 8 | 27 to 33 | 14 to 18 | 26 / 38 / 53 N |
| Firm lawn, **if** fully drilled in | 8 to 18 | 28 to 35 | 15 to 18 | 59 / 85 / 115 N |

**Moist means a day or two after rain.** After long rain 25 N, in a dry summer perhaps over 100, but then the drills do not get in: [wet and dry](../../docs/next_version/drill_bite/hold_there/wet_dry.txt).

In loam the force follows cohesion almost one to one. In sand it follows depth. The ranges in section 1 are wider, because the formulas are not exact.

Where the soil values come from: sandy loams 1.4 to 4.8 kPa and one at 13.8 kPa, dry sand 1.0 to 1.3 kPa ([table of field soils, ESA report](https://sci.esa.int/documents/33745/35957/1567254263502-14_LutzRichter.pdf)). Firm field soil under the loose top layer: 9.7 to 16.8 kPa ([seven Danish soils](https://dcapub.au.dk/pub/S_beretning_2176_1991.pdf)). The class limits are my choice between these.

### 3.5 Do the formulas meet real tests?

The first two rows are sums by others, not tests.

| Compared with | They got | My formulas | Reading |
|---|---|---|---|
| Finite elements and McKyes for a 50 mm blade in c 10 kPa soil, 60 degrees, 100 deep ([Chi and Kushwaha 1989](https://library.csbe-scgab.ca/docs/journal/31/31_2_135_ocr.pdf)) | 290 / 290 N (calculated by them) | 277 N | good |
| Same blade at 45 degrees | 230 / 140 N (calculated by them) | 190 N | between their two |
| Rod 16 mm in glass beads at 46 mm depth ([Albert 1999 fit](https://www.barabasi.com/media/pub_imports/files/59.pdf)) | 2.1 N | 1.8 to 4.3 N | within a factor of 2 |
| Leaning 21 mm spike in dry beach sand, 150 deep ([spike anchor, 2022](https://arxiv.org/pdf/2205.00840)) | 300 N | 50 to 200 N | **formula low, 1.5 times or more**; a second small spike helped them |
| Tent peg 152 long, sideways, loamy ([Backpacking Light](https://backpackinglight.com/how-do-tent-stakes-interact-with-soils-to-create-holding-power/)) | 83 N | 77 to 104 N for a middle loam, 16 to 197 N with the full range (section 7) | fits, but thickness and soil were not stated |
| Same peg, sandy | 32 N | 32 to 42 N in damp sand, 8 to 11 N in dry sand | "sandy" there was not dry clean sand |
| 20 concrete posts, 5 soils, 203 to 229 thick, 1219 deep ([test report, 1997](https://vtechworks.lib.vt.edu/items/4d3d27ca-242d-4ee4-a8ca-c74bcabd1077)) | 16.5 to 20.7 kN | Hansen: measured is 0.8 to 1.4 of it, average 1.0. Broms: measured is 2.9 to 3.5 of it | **the best check for the stick**, see section 7 |
| 102 mm beach auger, 229 deep, straight up ([US 9,366,051](https://patents.google.com/patent/US9366051B1/en)) | 173 N | 175 to 234 N without cohesion | good |

The spikes are why I give dry sand up to 14 N and not 8 N. The peg thickness was not stated. One shop gives 6.4 mm for a peg of that name, so I used 6.4 and 10 mm (before 24 December: 13 mm).

A useful comparison: a 250 g **plough** anchor thrown by a rover held up to about 75 N in dry beach sand, but only after it was dragged 60 cm to bury itself ([ICRA 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf)). In dry sand a plough that digs deeper beats a short screw. A 300 g root type anchor held 119 N upward, with roots 45 cm deep ([2025](https://arxiv.org/pdf/2511.10901)). Depth is what pays.

## 4. Going in

> **Newer than this section, 24 December:** the table below looks only at the turning force. If the point gets into the ground at all was summed later, with hardness measured by others: in settled garden soil the drills get all the way in in 0 or 1 of 100 places. What the dart holds at the depth it really reaches: [HOLD_THERE](../../docs/next_version/drill_bite/hold_there/HOLD_THERE.md). So "fully in" below means only: the motor would be strong enough.

### 4.1 Torque

Torque to turn one drill: `T = (0.8 c + g z tan phi) x pi D^2 L / 2`. The firmware stops at 67 percent of the stall current, about 0.087 N m. "Loosened" means the turning screw halves the cohesion.

| Soil | Torque at full depth, loosened to not loosened | Where the 67 % stop leaves it | Dart then holds |
|---|---|---|---|
| Dry or damp sand | 0.005 to 0.03 N m | fully in | 5 to 15 N |
| Dug bed, c 2 | 0.02 to 0.04 | fully in | 19 N |
| Loam, c 5 | 0.05 to 0.09 | fully in, just | 37 N |
| Settled loam, c 8 | 0.07 to 0.14 | full, or only 21 mm deep | 58 or 18 N |
| Firm lawn, c 12 | 0.11 to 0.21 | 14 to 32 mm deep | 13 to 53 N |
| Dry or rooted, c 18 | 0.16 to 0.31 | 9 to 19 mm deep | 11 to 29 N |

**So harder soil does not simply mean a better hold.** There is a best soil at about 5 to 8 kPa. Above that the drills stop early, and the hold can fall below the hold in soft loam. Stopping at 100 percent of the stall instead would go deeper, but then the drills may not come out again. That is why the limit is there, and I would leave it.

### 4.2 Danger found: the pull lands on the small motor if the arms stop early

If the drills stop early, the arms are at 26 to 39 degrees and not on their printed stops at 50. The pull then tries to swing the arms further down. Nothing but the worm gear of the one arm motor resists. I get about 60 to 70 N mm of turning moment for each newton of pull (extra.py). At the 15 N check pull that is about 1.0 N m. The motor stalls at 0.21 N m, and the project assumes its gear holds about 0.6 N m (dart_anchor.py:31, a guess from shop pages). That is reached at **9 to 10 N of pull**. If the gear or its shaft socket strips, the arms cannot fold and the dart cannot let go.

The mission program does ask "Tow anyway, or release and reshoot?", but its text only says that the anchor may be weak. Smallest fix, software only: after "drills stopped early" or "arms not all the way down", allow at most 5 N and advise release and a new shot. A bench test can lift this: hold the arms half way, pull at a drill tip with the luggage scale, and see what the gear carries.

### 4.3 Will the point bite?

Push needed for 4 mm of depth, where the thread first grips: soil hardness x 3.5 mm2, half of that if turning helps. The dart gives 0.2 N a drill with a loose line, 1.3 N at a 200 g pull and 1.8 N at 300 g (project's own calculation, I agree with it).

| Ground | Hardness (my estimate) | Push needed | Slack line | 200 to 300 g pull |
|---|---|---|---|---|
| Dug bed | 0.1 to 0.3 MPa | 0.2 to 1.1 N | hardly | **yes** |
| Moist lawn | 0.5 to 1.5 MPa | 0.9 to 5 N | no | **half of the tries** |
| Dry hard crust | 2 to 5 MPa | 3.5 to 17 N | no | **no** |
| Gravel | stones | the point slides off | no | **no**, except between stones |

Roots stop growing at about 2 MPa ([Penn State](https://extension.psu.edu/diagnosing-soil-compaction-using-a-penetrometer-soil-compaction-tester)), so 2 MPa is hard ground. I found no good table for the top 5 mm of a lawn. Once three turns grip, the thread pulls with about 2 N (bed) to 4 N (loam), which is more than the push. After that the drill feeds itself.

### 4.4 Turning over and stalling

- Before the drills hold, a sideways line pull of about 3 N rolls the dart. The gentle wind-in may reach 6 N. So keep the line within about 30 degrees of straight behind the dart. After about 10 mm of depth this is no longer a problem.
- If one drill jams on a stone and the other runs on, the dart feels up to 0.10 to 0.15 N m. The part that rolls it is up to about 0.08 N m, its weight resists with about 0.06. It can rock, but two drills 10 mm in the soil need only 1.4 N each to stop it. The firmware switches the drills off at a stall. No change needed.

## 5. What to change, ranked by gain for the effort

Same random soils for every row (changes.py, combo.py). Gains in percent of today's hold.

| Change | Dry sand | Dug bed | Loam | Effort | Verdict |
|---|---|---|---|---|---|
| **Rover turns its own wheels gently while winching** | need falls, amount not known | same | same | none | **do it, and measure it** |
| **Arms swing to 60 degrees, not 50** | +23 % | +23 % | +22 % | new stop faces on the black frame, not printed yet | **do it if the checks pass** |
| **Drills 7 mm longer** (all that fits folded) | +19 % | +14 % | +14 % | two small prints | **do it with the 60 degrees** |
| Both together | +42 % | +35 % | +36 % | | depth 46 to 63 mm |
| Drills 20 mm longer | +46 % | +35 % | +36 % | does not fit folded | no |
| Rope 10 mm lower | 0 | +8 % | +18 % | new rope post and launcher part | not now |
| Dart 100 g heavier | +9 % | +9 % | +3 % | less range | no |
| Wider thread, 20 or 24 mm | +3 to 6 % | +5 to 9 % | +5 to 10 % | torque grows 1.6 to 2.3 times | **no** |
| Drills 80 mm apart | +7 % | +6 % | +4 % | does not fit the launcher | no |
| Tooth on the leg or tail, 10 mm deep | +4 % | +9 % | +10 % | catches on the way home | no |
| Tail 20 to 40 mm longer | -10 to -19 % | -2 to -6 % | about 0 | | no |
| Two darts | up to +100 % | up to +100 % | up to +100 % | second launcher | later idea |
| Pulling and letting go many times | -15 to +10 % | not known | not known | none | no |
| Shaking (vibration) | helps going in only | same | same | a new motor | no |

- Corrected on 24 Dec 2026: an earlier version promised 40 percent for driving wheels. That number comes from an army recovery rule for vehicles on TRACKS, and the same manual says that these factors do not apply to wheeled vehicles ([FM 4-30.31, page 2-5](https://archive.org/download/MManuals/Fm4-30-31RecoveryAndBattleDamageAssessmentAndRepair.pdf)). So for a rover on wheels nobody knows the number. Wheels that push must help a little. Test it: the same slope with wheels off, then on. Spinning wheels dig, so turn them slowly.
- The 60 degrees needs three checks first: the thick part of the drill goes 4.5 mm into the ground (now 2 mm), the arm motor must push that in, and the torque at full depth rises about 10 percent (25 percent with the longer drill).
- The 7 mm longer drill ends 0.4 mm before the tail face when folded. The launcher fit must be run again. I did not run it.
- Repeated pulls: small screw anchors in sand kept between 85 and 110 percent of their strength after many load cycles ([model tests, 2022](https://www.mdpi.com/2077-1312/10/10/1338)). That is no gain to count on. Short tugs help a plough, which digs deeper. A screw does not.

## 6. What the rover needs

`pull = m x 9.81 x (sin(slope) + f cos(slope))`, wheels giving no help. f is 0.04 to 0.08 on solid ground and 0.2 to 0.4 in loose sand ([Engineering Toolbox](https://www.engineeringtoolbox.com/rolling-friction-resistance-d_1303.html), car tyres). Sunk to the hubs the pull is the full weight, f = 1 (FM 4-30.31). "Half dug in", f = 0.6, is my value in between.

| Pull needed (N) at 0 / 15 / 30 degrees | 5 kg | 10 kg | 20 kg |
|---|---|---|---|
| Firm ground, f 0.08 | 4 / 16 / 28 | 8 / 33 / 56 | 16 / 66 / 112 |
| Loose sand, f 0.3 | 15 / 27 / 37 | 29 / 54 / 75 | 59 / 108 / 149 |
| Half dug in, f 0.6 | 29 / 41 / 50 | 59 / 82 / 100 | 118 / 164 / 200 |
| Sunk to the hubs, f 1.0 | 49 / 60 / 67 | 98 / 120 / 134 | 196 / 240 / 268 |

| Heaviest rover (kg) at 0 / 15 / 30 degrees | 6 N, dry sand | 17 N, dug bed | 38 N, loam | 49 N, project |
|---|---|---|---|---|
| Loose sand under the wheels, f 0.3 | 2.0 / 1.1 / 0.8 | 5.8 / 3.2 / 2.3 | 12.9 / 7.1 / 5.1 | 16.6 / 9.1 / 6.6 |
| Half dug in, f 0.6 | 1.0 / 0.7 / 0.6 | 2.9 / 2.1 / 1.7 | 6.5 / 4.6 / 3.8 | 8.3 / 6.0 / 4.9 |
| Sunk to the hubs, f 1.0 | 0.6 / 0.5 / 0.4 | 1.7 / 1.4 / 1.3 | 3.9 / 3.2 / 2.8 | 5.0 / 4.1 / 3.7 |

**49 N frees** a 5 kg rover in nearly every case. Sunk to the hubs on the flat is right at the limit, and sunk to the hubs on a slope is too much. It frees 10 kg only on firm ground up to about 25 degrees, or in loose sand on the flat (up to about 12 degrees). It frees 20 kg only on firm ground up to about 10 degrees. The winch stops at 40 N by default and 50 N at most, so a better anchor alone does not lift this limit. With slowly driven wheels, multiply the masses by about 1.6.

## 7. Three cheap garden tests, predictions first

Write the prediction down before pulling. Pull slowly, note the peak.

**Test A, no dart, today: the stick.** Push a round stick, 20 mm thick, 100 mm deep, upright. Pull it sideways at ground level with the luggage scale. This compares soils.

*Changed on 24 December 2026, before any pull.* The first version gave 64 to 130 N in settled loam. The best guess stays, but that range was too narrow: it held only the doubt about the soil, not the doubt about the formula.

| Ground | Stick 20 mm, 100 deep: best (range) | 200 deep | 300 deep | Stick 10 mm, 50 deep | Dart divided by the 100 deep stick |
|---|---|---|---|---|---|
| Dry sand | 7 N (3 to 16) | **24 (10 to 65)** | **61 (27 to 150)** | 0.9 (0.4 to 3) | 0.9 (0.25 to 1.5) |
| Damp sand | 33 N (9 to 63) | 105 (29 to 195) | 210 (60 to 390) | 8 (1.6 to 15) | 0.4 (0.25 to 1.5) |
| Dug bed | 31 N (9 to 55) | 85 (26 to 155) | 155 (50 to 280) | 7.5 (1.9 to 14) | 0.55 (0.25 to 1.5) |
| Settled loam | 90 N (21 to 165) | 250 (57 to 460) | 450 (105 to 830) | 22 (5 to 41) | 0.4 (0.25 to 1.5) |
| Firm lawn | 230 N (45 to 420) | 650 (115 to 1190) | 1160 (210 to 2150) | 58 (11 to 105) | drills stop early, no prediction |

*Changed once more on 24 December 2026, before any pull: dry sand, 200 and 300 deep. Before: 34 (15 to 65) and 87 (38 to 150). 24 published lines, sticks and bars 14 to 50 cm deep in dry sand ([Christensen 1961](https://www.geo.dk/media/1390/geodgibulletinno12.pdf), [Jugdernamjil 2021](https://cot.unhas.ac.id/journals/index.php/ialt_lti/article/download/1074/855)), lie at 0.7 of our old best guess in the middle. With the new one 22 of the 24 lie inside our range. Loose sand holds 0.5 to 1.4 of it, dense sand 0.9 to 2.8. The 100 deep stick stays: no published pull there speaks against it.*

**One method for all upright sticks** (stick.py): a stiff free stick with the soil pressure of Brinch Hansen (1961). Best = middle soil of the class. Dry sand: 1.5 times that down to 10 cm, because the formula is low there, and 1.05 times from 14 cm on. High end = 1.3 times Hansen in the strong soil of the class (90 %). Low end = Broms in the middle soil.

Why Hansen and not Broms:

- **The 20 concrete posts in section 3.5** have the same proportions as our stick (5 to 6 times as deep as thick), stand in soils with cohesion 7 to 19 kPa and friction 30 to 40 degrees, and were pulled in under 25 minutes. My script gives the report's own Hansen sums again within 2 %. (It says 8 or 9 inches thick, not which site has which. I took what fits its sums: 9 at the last two.) Measured / Hansen: 0.82, 0.85, 1.04, 1.37, 1.00. Measured / Broms: 2.9 to 3.5. The report advises 0.85 times Hansen for safe design. For a best guess I use 1.
- Broms does not let friction help the cohesion. That is right for soaked clay pulled fast, not for garden loam.
- Finite elements for an upright 50 mm blade in c 10 kPa soil give 660 N ([Chi and Kushwaha 1989](https://library.csbe-scgab.ca/docs/journal/31/31_2_135_ocr.pdf)): 0.78 of Hansen, 3.1 of Broms.
- Road posts 178 mm thick ([report 405-1](https://library.ctr.utexas.edu/hostedPDFs/tti/405-1.pdf), [343-1](https://library.ctr.utexas.edu/hostedPDFs/tti/343-1.pdf)): measured / Hansen 0.7 to 2.1 in wet clay, 1.4 to 2.2 in crushed stone. Rods in glass beads: 1.0 to 1.6. So dry ground gets the factor 1.5, but only down to 10 cm (see the change above).

The low end is unlikely. I keep it for two reasons: the top 10 cm of a garden can be dry, cracked or loose, and I found no published pulls of a 10 to 20 mm stick with the soil values beside them.

**What the stick can tell:** which soil is stronger, what a day or rain changes, and which formula is right. About 90 N in settled loam speaks for Hansen, about 20 N for Broms.

**What it cannot tell:** the number for the dart. The ratio depends on the formula. With the blade wedge for the dart and Hansen for the stick (ratio.py) it is 0.36 to 0.49 in loam. With Broms for both it is about 1.5. The ends 0.25 and 1.5 hold both, and posts that held 1.4 times Hansen. That is wider than the dart's own range. Only pulls with stick and dart in the same soil give a useful ratio, at least 5 of each.

**The dart's own numbers in section 1 stay.** Its drills lean at about 50 degrees, so the soil breaks out as a wedge. There the two methods agree: middle loam 41 N with the wedge, 34 N with Broms. Only the upright formula of Hansen would give 97 N, and it is not made for leaning drills. If the 38 N is wrong, the tests above say it is more likely too low than too high.

A dug bed over 70 N or settled loam under 20 N: my soil values are wrong for this garden.

**Test B, one printed drill with its motor, in the hand.** It is test 1a of the yard test sheet. Lean it about 45 degrees.

| Ground | 20 g push | 150 g | 300 g |
|---|---|---|---|
| Dug bed | bites in fewer than half of the tries | bites within 3 s | bites at once |
| Moist lawn | no | about half of the tries | most tries |
| Dry hard dirt | no | no | no |

Also note how deep it goes before it stops. Prediction: all the way in the bed, 20 to 60 mm in a firm lawn. Wrong if it bites in dry hard dirt at 150 g, or fails in the bed at 150 g.

**Test C, the whole dart and the luggage scale**, three pulls in each soil. On a plastic (PLA) frame stop at 4 kg.

| Ground | I predict | The project predicts | What decides |
|---|---|---|---|
| Dug bed | 10 to 28 N (1.0 to 2.9 kg) | 45 to 52 N | over 35 N: I am wrong |
| Settled loam | 20 to 60 N (2 to 6 kg) | 45 to 52 N | under 20 N: both wrong |
| Dry sand | 3 to 14 N (0.3 to 1.4 kg) | 17 N | 16 N or more: the project is right |

The nose should rise 5 to 15 degrees before the dart lets go. If the dart slides back flat, my picture of the failure is wrong.

## 7b. The same exam for the scoop

24 December 2026. The stick's formula was too hopeful in dry sand (part 7). Is the scoop's too? **For a level pull: no. The pulls of others give no reason to lower the 5.5 kg (3 to 7) of the 140 g scoop. For a line that pulls steeply upward: yes, one of the two sums is 2 to 4 times too hopeful.** None of our scoops has been pulled.

Two sums stand behind the scoop's hold: [sum C](../../docs/next_version/anchor_c/dragsim.py) and [sum A](../../docs/next_version/anchor_a/sums/dragsim.py). Both had to foresee 25 lines from 5 sources, all in dry sand or dry grains ([scoop_exam.py](scoop_exam.py), [scoop_exam.txt](scoop_exam.txt)). 20 of them neither sum had seen before. **Number = our sum divided by what was measured. Over 1: too hopeful.**

| What others pulled | Measured | Sum C | Sum A |
|---|---|---|---|
| Upright steel plate, 30 mm wide, 1 to 4 cm deep, dry sand, 4 lines ([thesis on wheel lugs](https://ritsumei.repo.nii.ac.jp/record/10657/files/k_%201021.pdf)) | 0.6 to 6.5 N | 0.4 to 0.8 | 0.1 to 0.2 |
| Upright plate 38 x 25 mm, 5 cm deep, poppy seeds and glass beads, 5 lines ([2013](https://arxiv.org/pdf/1303.7065)) | 3.5 to 8.9 N | 1.2 to 2.4 | 0.15 to 0.8 |
| **The same plate, 28 degrees, nose down, like our blade,** 5 lines | 2.5 to 6.3 N | **0.4 to 0.85** | **0.1 to 0.6** |
| **Small fixed anchor,** blade 152 x 152 mm, buried 15 and 23 cm, loose dry sand, 2 lines ([thesis 2014](https://digitalcommons.uri.edu/theses/365), table 14) | 272 and 945 N | **1.5 and 0.7** | **0.8 and 0.35** |
| Buried plates 15 and 30 cm wide, pulled steeply **up** (40 degrees off straight up), 4 lines (same thesis, table 13) | 102 to 621 N | **2.5 to 4.6** | 0.6 to 1.8 |
| Thrown plough, 250 g ([2025](https://aschepelmann.github.io/papers/ICRA2025.pdf)), its size read off a photo | 75 N | 1.1 | 0.9, fitted to it |
| Ship anchor model, blade 71 x 90 mm, 4 lines ([2025](https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n)) | 22 to 27 N | 0.9 to 1.55, fitted to it | 1.0 to 1.35, fitted to it |

**Marks**

| Only what the sum had not seen | Within 1.5 times | Within 2 times | Middle |
|---|---|---|---|
| Sum C, pulled level, 16 lines | 8 | 12 | 0.8 |
| Sum A, pulled level, 16 lines | 3 | 5 | 0.3 |
| Sum C, pulled up, 4 lines | 0 | 0 | 3.1 |
| Sum A, pulled up, 4 lines | 2 | 4 | 1.0 |

- **Neither sum is good on small plates, but level they err on the careful side.** Sum A does not know that sand also pushes from beside a narrow plate, so it is far too low there. On whole anchors, which is what the scoop is, 13 of 14 answers lie within 2 times, but 9 of those 14 come from tests that a sum was fitted to.
- **The loose sand of the 2014 thesis has an unusually high friction, 42 to 43 degrees.** With the 33 degrees that we would have taken, sum C gives 0.9 and 0.45 for the small anchor and still 1.7 to 3.0 for the plates pulled up.
- **What stays:** 5.5 kg (3 to 7) and the pass mark 4.3 kg on sand morning 2. A sum that errs by 1.5 times gives 3.7 to 8 kg, nearly the range that stands on the sheet. We also do not raise it.
- **The 2.1 and 2.9 kg on sand morning 1 have nothing to do with the scoop.** They are the border for the cart with turned wheels.
- **Be careful with one table:** [the scoop checked](../../docs/next_version/scoop_checked/README.md) says that a line 10 degrees up costs nothing and 20 degrees costs 10 to 30 %. That comes from sum C and from a third sum. Sum C is too hopeful when plates are pulled steeply up. So keep the line low.
- **Not examined: how often it digs in when laid by hand.** The old "86 to 100 of 100" is now [10 to 100, we plan with 85](../../docs/next_version/scoop_tips/THROWN.md). We found no published count for so light a blade. The plough went under in 20 of 20 pulls and the ship anchor model dug in in all four sands, but they weigh 2 and 5 times as much for each cm2 of blade. Only the sand can say this.
- **Weak points of this exam:** seeds and glass beads are not sand. For the 38 x 25 mm plate we used the smooth curve that its authors laid through their measurements, not the single points. The thesis gives one pull for each line. A third sum (83 N for the 140 g scoop) was not examined.
- **Left out:** a flat blade in sand made like Moon soil ([2021](https://arxiv.org/pdf/2111.01523)): forces are shown, but we did not find its width.

## 8. Errors in the existing model

| Where | What is wrong | How bad | Smallest fix |
|---|---|---|---|
| firmware/dart/kedge_dart/kedge_logic.h:742, jetson/grappstar/mission.py:1130 and 142 | arms stopped early, then a 15 N check pull lands on the arm motor's gear (section 4.2) | MUST, before the first pull with the winch | at most 5 N after these warnings, advise a new shot |
| kedge/DART_PULLTEST.md:51 and 65 | "garden bed" is used as "moist loam", 45 to 52 N. A dug bed should give 10 to 28 N | SHOULD | add the ranges of section 7 |
| kedge/DART_PULLTEST.md:91 | says under 30 N in loam means the drills do not hold the dart down. In a dug bed that is normal | SHOULD | say which soil |
| kedge/sim_righting/index.html:260 | 25 N and 7 N have no source | SHOULD | loam 10 to 30, dry sand 2 to 7, marked as input |
| same file, 538 to 576 | force acts at the tip, same strength in every direction, no push down, no wedge | NICE | say so, do not tune it |
| kedge/dart_model.py:323, 324 | one loam only (c 5 kPa). Real topsoil is 1 to 17 | SHOULD | three soils: 2, 5, 12 kPa |
| kedge/dart_anchor.py:44 to 60 | made for an upright pile, no shared wedge of two drills. The errors cancel: put into my balance, its formula gives 41 N in loam (mine 41) and 7 N in sand (mine 5 to 7) | NICE | keep it, name it as a check |
| docs/report/GrappStar_Report.md:27, 28, 264, 420 | 23 to 157 N is from an older dart with a third drill in front, which gave a third of the hold (45.5 N with, 29 N without). The 157 N end needs 0.26 N m a drill, more than the motor has | SHOULD | use section 1 |

## 9. What I could not check

Real drill torque, soil hardness of the top 5 mm, the strength of the arm motor's gear, how much the turning screw loosens the soil, stones and roots, and the launcher fit of a longer drill. Tests A, B and C settle the first two and the main number.

Scripts, same folder: geom.py (drawing), soil.py (formulas), check_published.py (section 3.5), dart_hold.py (balance), ranges.py, drill_in.py, changes.py, combo.py, extra.py (4.2, tooth; its stick numbers are the old ones), need.py (section 6), stick.py (test A), ratio.py (dart against stick).
