# Appendix: the sums behind ANCHOR_A.md

Everything is calculated. Nothing was tested. Python 3 with numpy, scipy, numba, trimesh, manifold3d, shapely, mapbox_earcut, networkx, matplotlib, mujoco. The narrow head is called `firm` in the scripts and files.

## 1. Which script gives which number

| Script | Gives |
|---|---|
| `sums/dragsim.py` | the drag simulation (side view, slow) |
| `sums/check_drag.py`, `sums/fit_sand.py 0..3` | the fit to two measured tests |
| `sums/soils.py` | the five soils |
| `sums/ideas.py` | pegs, plate, screw, buried line: two methods, five soils, four depths, N per gram, push needed |
| `sums/folding.py 0..3` | why the folding anchor loses in dry sand |
| `sums/search2.py 1..4` | the shape search (random, about 100 s each). The shapes were chosen before error 2 was found, so the narrow head is not the best possible one |
| `sums/heads.py`, `sums/legs.py` | how sensitive the shapes are, tilted starts |
| `sums/final.py 0..3` | the final table, saved in `sums/final_results.txt` |
| `sums/hard.py 0..3`, `sums/check_hard.py 0`, `1` | the heads with measured hardness, and whether that hardness fits the measured drag tests |
| `sums/budget.py` | weight, throw, winch, stress, second opinions on the hold |
| `cad/anchor_cad.py`, `cad/launcher_cad.py` | drawings, STL files, weights, collision check |
| `cad/land_sim.py 200 11 wide::.6 firm::.4` | landings (number of throws, seed, head:changes:friction) |
| `cad/pictures.py 1`, `2`, `3` | the pictures |

## 2. The drag simulation

Blade and arm are cut into strips. A strip is loaded only on the face that moves into the soil: `p = N g z + M c`. N depends on where that face looks: up (lifting a lid of soil), level (pushing a wall), down (bearing). Friction acts along the strip. The line cuts into the soil and gets steeper at the anchor. For every 2 mm of pull the script finds the motion in which all forces and moments cancel.

**Fit.** Three numbers for sand are free. I tried 100 sets. 30 of them give both measured tests:

| Test in dry sand | Measured | Accepted |
|---|---|---|
| Steel model of a ship anchor, blade 71 x 90 mm | 25 to 27 N, dense sand 22 N | 20 to 35 N |
| Launched plough, 250 g | 58 to 90 N | 58 to 90 N |

11 of the 30 make the dry sand family. "Bites" is the share of the family that reaches the goal, with the nose 0.5 and 2 mm deep at the start. **It is not a chance of success.** It says how many plausible soils agree.

- The ship anchor paper gives its force at full scale. I divided by 24 cubed, as its text says for normal gravity. Its table prints a square instead. The square would mean 600 N on a palm sized blade, which is impossible. Its table also gives a model weight of 0.07 kg; 8.7 t divided by 24 cubed is 0.63 kg, which I used.
- The sizes of the plough are read off a photo.
- The other four soils use cohesion and friction from `kedge/soil/SOIL_CHECK.md` and textbook sized factors. Not fitted to anything.
- The simulation lets the anchor go too deep in loose sand: up to 30 cm. Real medium sand stopped the ship model at 0.7 blade lengths, at about the same force.

**Three errors I made and corrected.**

1. The first version started the anchor with its nose 3 cm deep. Everything looked wonderful, with 70 g. After the correction most light shapes did not bite any more.
2. The first published version let a skin of sticky soil 2 mm thick press the blade down with full strength. That gave "200 N in loam, bites in 100 %". Now the full strength counts only from 50 mm of cover: 39 % in soft loam. The dry sand numbers do not change, because dry sand has no cohesion.
3. While adding the hardness I shifted a parameter and lost the weight of the nose for a while. Found because dry sand changed when it should not. All tables here are from after the repair.

## 3. Final tables

Best pull in N on the way: middle (lowest tenth to highest tenth), with the share that reaches 75 N (dug bed 50 N). Files: `sums/final_results.txt`, `sums/hard_results.txt`.

**Soft soils** (nose resistance only from my soil factors, far below measured hardness in the garden):

| | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| Narrow, line 10 deg | 8 (1-52) 0 % | 70 (51-104) 46 % | 108 (60-161) 94 % | 174 (6-255) 67 % | 8 (5-11) 8 % |
| Narrow, line 20 deg | 5 (1-15) 0 % | 101 (60-125) 67 % | 86 (31-133) 72 % | 140 (6-229) 67 % | 10 (7-339) 33 % |
| Narrow, line 45 deg | 3 (1-13) 0 % | 12 (8-18) 0 % | 14 (8-19) 0 % | 31 (17-46) 0 % | 54 (40-90) 25 % |
| Narrow, lying flat 60 cm | 27 (2-70) 9 % | 60 (43-180) 29 % | 85 (65-128) 94 % | 172 (124-376) 100 % | 429 (208-836) 100 % |
| Narrow, biting pose, 100 cm | 32 (1-86) 14 % | 64 (46-107) 25 % | 98 (78-146) 100 % | 6 (4-217) 39 % | 8 (6-12) 0 % |
| Narrow, biting pose, 30 cm | 2 (1-10) 0 % | 48 (15-68) 4 % | 83 (27-94) 72 % | 6 (4-96) 39 % | 8 (6-12) 0 % |
| Narrow, biting pose, 60 cm | 18 (1-47) 5 % | 60 (44-103) 17 % | 85 (55-120) 89 % | 6 (4-167) 39 % | 8 (6-12) 0 % |
| Wide, line 10 deg | 167 (57-203) 86 % | 201 (4-234) 71 % | 124 (5-160) 67 % | 8 (4-14) 6 % | 19 (11-33) 0 % |
| Wide, line 20 deg | 112 (30-138) 86 % | 126 (3-162) 62 % | 92 (4-124) 67 % | 6 (4-11) 0 % | 15 (9-25) 0 % |
| Wide, line 45 deg | 3 (2-33) 0 % | 47 (10-73) 12 % | 62 (12-94) 67 % | 8 (6-99) 39 % | 10 (7-16) 0 % |
| Wide, lying flat 60 cm | 22 (2-33) 0 % | 159 (74-240) 83 % | 111 (54-246) 89 % | 294 (44-534) 72 % | 738 (66-1213) 83 % |
| Wide, biting pose, 100 cm | 285 (239-346) 100 % | 302 (13-364) 67 % | 178 (4-225) 67 % | 9 (4-17) 6 % | 23 (13-39) 0 % |
| Wide, biting pose, 30 cm | 118 (97-139) 91 % | 137 (4-178) 67 % | 98 (4-135) 67 % | 7 (4-16) 0 % | 23 (13-39) 0 % |
| Wide, biting pose, 60 cm | 205 (168-245) 91 % | 220 (9-271) 67 % | 141 (4-176) 67 % | 8 (4-16) 6 % | 23 (13-39) 0 % |

**With measured hardness** (`sums/hard.py`, three hardnesses per soil from team B's table). Kind = only a sharp edge of 0.4 mm must push soil aside. Strict = the full thickness. Sticky = cohesion as high as the hardness asks for (hardness / 25).

| | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| narrow, kind, as before | 1 (1-46) 6 % | 2 (2-56) 0 % | 2 (2-75) 20 % | 4 (2-6) 0 % | 7 (5-12) 0 % |
| narrow, kind, sticky | 1 (1-46) 6 % | 36 (10-135) 33 % | 22 (9-232) 33 % | 24 (14-49) 0 % | 33 (21-60) 0 % |
| narrow, strict, as before | 1 (1-1) 0 % | 1 (1-2) 0 % | 2 (1-2) 0 % | 3 (2-5) 0 % | 6 (4-9) 0 % |
| narrow, strict, sticky | 1 (1-1) 0 % | 8 (4-28) 0 % | 7 (5-17) 0 % | 18 (11-38) 0 % | 26 (16-49) 0 % |
| folding, kind, as before | 19 (6-31) 0 % | 52 (23-184) 39 % | 44 (19-211) 47 % | 100 (41-652) 53 % | 177 (117-1019) 89 % |
| folding, kind, sticky | 19 (6-31) 0 % | 1055 (373-4748) 100 % | 1008 (487-2611) 100 % | 2675 (1534-6352) 100 % | 2797 (291-8576) 100 % |
| folding, strict, as before | 30 (8-115) 33 % | 76 (38-219) 56 % | 63 (37-139) 80 % | 220 (115-331) 100 % | 462 (192-672) 100 % |
| folding, strict, sticky | 30 (8-115) 33 % | 415 (56-1851) 83 % | 208 (58-712) 93 % | 676 (324-2055) 100 % | 1060 (529-2704) 100 % |
| wide, kind, as before | 1 (1-4) 0 % | 3 (2-7) 0 % | 4 (2-7) 0 % | 8 (4-16) 0 % | 14 (9-39) 0 % |
| wide, kind, sticky | 1 (1-4) 0 % | 29 (17-129) 33 % | 24 (20-66) 33 % | 75 (40-171) 53 % | 113 (66-234) 78 % |
| wide, strict, as before | 1 (1-1) 0 % | 2 (1-3) 0 % | 3 (2-4) 0 % | 14 (4-59) 0 % | 48 (29-84) 33 % |
| wide, strict, sticky | 1 (1-1) 0 % | 17 (6-127) 33 % | 16 (8-60) 33 % | 63 (38-158) 47 % | 110 (50-199) 78 % |

- **The hardness does not fit dry sand.** `sums/check_hard.py 0`: with any hardness from 0.05 to 1.0 MPa the two measured anchors would hold 6 to 24 N instead of 26 and about 75 N. So in dry sand I use the fitted simulation without it, and ignore the dry sand column of this second table.
- **Folding, sticky: values in the thousands are nonsense.** They show where the model ends.
- **How deep must the nose be?** `sums/check_hard.py 1`, soft soils: the narrow head digs into settled loam in 33 to 44 % of the cases with the nose 0.5 to 10 mm deep, in 100 % from 15 mm on. Lawn: 0 %, then 67 % at 15 mm and 100 % at 25 mm.

**Second opinions.** Same force coefficient as the measured anchors, F / (g x area x length): wide 157 (ship model) and 173 N (plough), narrow 69 and 76 N, dry sand. Static, with the nose 10 and 15 cm deep, wedge / wall with half the force for the slope:

| N | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| Wide, 10 cm | 53 / 22 | 107 / 71 | 113 / 87 | 244 / 206 | 531 / 480 |
| Wide, 15 cm | 131 / 47 | 216 / 106 | 203 / 113 | 411 / 255 | 843 / 569 |
| Narrow, 10 cm | 39 / 14 | 77 / 43 | 79 / 51 | 171 / 121 | 371 / 279 |
| Narrow, 15 cm | 97 / 31 | 159 / 67 | 147 / 70 | 298 / 157 | 613 / 348 |

The best values in ANCHOR_A.md are my judgement between these rows and the simulation.

## 4. Hold per gram of simple ideas, 10 cm deep

Two methods, N per gram (`ideas.py` has 5, 10, 15 and 20 cm). Push = force needed at the point, from guessed soil hardness. The dart or anchor can give 1 to 2 N.

| Idea | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn | Push, dry sand to lawn |
|---|---|---|---|---|---|---|
| Steel peg 6 mm | 0.27 / 0.18 | 1.9 / 0.4 | 1.6 / 0.4 | 4.6 / 1.0 | 13 / 2.1 | 4 to 42 N |
| Four pegs 3 mm | 0.5 / 0.3 | 3.5 / 0.6 | 2.9 / 0.7 | 8.4 / 1.6 | 24 / 3.6 | 4 to 42 N |
| Upright plate 10 x 10 cm | 3.4 / 0.8 | 12 / 2.9 | 11 / 3.7 | 29 / 8.7 | 75 / 20 | 9 to 90 N |
| Wide head at 37 degrees | 0.38 / 0.16 | 0.8 / 0.5 | 0.8 / 0.6 | 1.7 / 1.5 | 3.8 / 3.5 | the pull does it |
| Screw 30 mm, pulled up | 0.03 / 0.06 | 0.17 / 0.21 | 0.26 / 0.26 | 0.6 / 0.6 | 1.4 / 1.4 | 1 to 8 N, and torque |

The upright plate is by far the best **holder**. Nothing light can put it there. An anchor that digs in like a scoop and then turns its blade upright would be the next idea to study.

**Energy to dig in:** the area under the pull curve. Wide head in dry sand, first 30 cm: about 17 J. The winch gives it, not the throw.

## 5. Landing simulation

Rigid anchor, hard flat ground, thrown at 4 m/s with random spin, then pulled at 10 cm/s with the line leaving 12 cm above the ground. Counted: nose and line end on the ground, right way up, for 1 cm of pull, within 45 cm.

| Final heads, 200 throws each | Friction 0.4 | 0.6 to 0.7 | 0.8 |
|---|---|---|---|
| Wide | **15 %** | 90 % | 88 % |
| Narrow (120 throws) | 100 % | 100 % | not run with the final arm |

An earlier wide head (150 throws each, friction 0.5): no weight at the line end 4 %, 12 g 93 %. Not in the simulation: sand that gives way, slopes, bumps, wind, the line in flight.

## 6. Weight in g

| Part | g | From |
|---|---|---|
| Printed launcher parts | 127 | volume of the drawing, solid |
| Two carbon tubes, 422 mm | 30 | volume |
| Winch motor | 47 | data sheet |
| Two springs | 94 | project |
| Servo 10, driver and wires 15, screws and pin 15, line and rubber band 4 | 44 | guess |
| **Launcher and winch** | **342** | |
| With wide head 148 / narrow head 112 | **489 / 454** | |
| With 20 % reserve | 587 / 545 | |

Without the battery, like the rival, which uses the battery of its rover. Computer board not counted. One head on the launcher; the second one is spare weight.

## 7. Throw, winch, stress

- Two springs, 4.0 N + 0.114 N/mm each, drawn 165 mm: 4.4 J, 46 N. Wide 5.1 to 6.1 m/s, 2.9 to 4.0 m. Narrow 5.6 to 6.7 m/s, 3.5 to 4.8 m. First number 40 % losses, second 15 % (guess).
- Winch: 0.49 N m on 4.9 mm radius is 100 N, on 6.4 mm with 4 m of line 77 N. 1.1 to 1.5 cm a second.
- Stress at 100 N, against about 80 MPa for flat printed carbon nylon (project value): arm in the pull plane 35 (wide) and 29 MPa (narrow); pull 6 degrees from the side 36 and 54, 12 degrees 73 and 107 MPa; blade wing 27 and 18 MPa without ribs.

## 8. Not checked

Print settings and strength across the layers, the trigger parts in detail, wear of the nose, the way home into the launcher, the strength of 0.6 mm line, stones, roots, slopes, and a side view only for the digging. The steel nose file is a template for cutting, not for printing.

## 9. Check of the joint scoop (team C, `one_scoop/`)

`sums/check_joint.py`, results in `sums/check_joint.txt`. Weights, blade area and balance of my wide head and of the joint scoop are carried over correctly (balance within 8 mm of the drawing). Their published table comes out again within a few percent. With the thin skin error (section 2) mended, share of soils in which it digs in, their program with measured hardness, 30 soils each:

| Front edge | Dry sand | Damp sand | Dug bed | Settled loam, lawn |
|---|---|---|---|---|
| 0.5 mm, as printed | 70 -> 67 % | 20 -> 3 % | 20 -> 0 % | 0 % |
| 0.3 mm | 90 -> 90 % | 70 -> 23 % | 83 -> 17 % | 17 to 27 -> 0 % |
| 0.2 mm, freshly filed | 97 -> 90 % | 87 -> 57 % | 100 -> 70 % | 83 to 90 -> 0 % |

The mended rule (full lid from 50 mm of cover) is a guess. In my own sum, which leaves hardness out, it still digs in everywhere in the first three soils.

## 10. Strength of the joint scoop (team C, version 749c27d, middle size)

`sums/strength_joint.py`: the real shape as a full solid body, blade on springy soil, nothing clamped, falling free in the drops. `sums/strength_hand.py`: hand sums. Results: `sums/strength_joint.txt`. A test bar gives 9.9 MPa, by hand 10.0. Allowed across the layers: 25 MPa (team C's number, careful, guessed).

| Case | Across the layers, MPa | Factor | Team C's beam sum |
|---|---|---|---|
| Digging, 8 kg | 11 | 2.3 | 4.6 |
| Nose caught, 8 kg | 14 | 1.8 | 3.5 |
| Nose caught, 15 degrees to the side, 8 kg | 14 | 1.8 | 2.0 |
| 1 m drop on the hoop, ground gives 5 mm | 19, and 20 shear between the layers at the strut | 1.3 | 2.6 |
| **1 m drop, nose lands flat, gives 5 mm** | **63** (hand sum 51 to 61) | **0.4: breaks** | not looked at |
| the same, gives 15 mm | 34 | 0.7 | |
| Quick piece, nose flat, gives 5 / 15 mm | 29 / 11 | 0.9 / 2.3 | |

- **The pulls hold.** The arm gives way more than in the beam sum, and the worst place is where its web ends on the thin blade, but in firm enough ground the factor stays at 1.8 or more. In ground ten times softer a caught nose gives 23 MPa, factor 1.1, so there is no reserve. That case is counted hard, because the nose is held rigidly.
- **The weak place is the thin front of the blade in a drop.** It is 3.5 mm thick at most and bends across the layers. Stress is about the same from the end of the web to 2 cm behind the nose. Three meshes give 62, 62 and 63 MPa.
- **A rib to the nose does not help.** I tried 9 and 14 mm: the blade gets stiffer, the hit harder (142 instead of 100 N), 69 MPa where the rib ends.
- **So:** drop only the quick piece, on ground loosened at least 5 cm deep, and look at the front of the blade after each drop. Do not drop the middle one.
- **My own heads:** 15 degrees to the side at 8 kg gives 71 MPa in the arm of the wide head and 104 in the narrow one. They print flat, so the layers are not the problem, but PLA breaks at about 50. Pull them straight.

Not checked: the real strength across the layers, holes, bad layers, repeated hits, how much sand really gives.
