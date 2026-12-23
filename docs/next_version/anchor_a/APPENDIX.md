# Appendix: the sums behind ANCHOR_A.md

Everything is calculated. Nothing was tested. Python 3 with numpy, scipy, numba, trimesh, manifold3d, shapely, mapbox_earcut, networkx, matplotlib, mujoco.

## 1. Which script gives which number

| Script | Gives |
|---|---|
| `sums/dragsim.py` | the drag simulation (side view, slow) |
| `sums/check_drag.py`, `sums/fit_sand.py 0..3` | the fit to two measured tests |
| `sums/soils.py` | the five soils |
| `sums/ideas.py` | pegs, plate, screw, buried line: two methods, five soils, four depths, N per gram, push needed |
| `sums/folding.py 0..3` | why the folding anchor loses in dry sand |
| `sums/search2.py 1..4` | the shape search (random, about 100 s each) |
| `sums/heads.py`, `sums/legs.py` | how sensitive the shapes are, tilted starts |
| `sums/final.py 0..3` | the final table, saved in `sums/final_results.txt` |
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

**An error I made and corrected.** The first version started the anchor with its nose 3 cm deep. Everything looked wonderful, with 70 g. After the correction most light shapes did not bite any more. So results that look too good depend on the start.

## 3. Final table

Best pull in N on the way: middle (lowest tenth to highest tenth), with the share that reaches 75 N (dug bed 50 N).

| Head, start | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| Wide, biting pose, 30 cm | 118 (97-139) 91 % | 150 (13-182) 79 % | 123 (67-192) 89 % | 115 (25-256) 50 % | 39 (29-58) 0 % |
| Wide, biting pose, 60 cm | 205 (168-245) 91 % | 235 (13-273) 83 % | 172 (134-207) 100 % | 246 (26-415) 61 % | 48 (34-58) 8 % |
| **Wide, lying flat, 60 cm** | **22 (2-33) 0 %** | 76 (2-391) 50 % | 116 (50-304) 89 % | 298 (17-1126) 78 % | 487 (5-3085) 50 % |
| Wide, line 20 degrees | 112 (30-138) 86 % | 157 (126-200) 100 % | 120 (88-179) 100 % | 179 (20-300) 61 % | 28 (17-46) 0 % |
| Wide, line 45 degrees | 3 (2-33) 0 % | 63 (22-108) 33 % | 86 (44-135) 72 % | 128 (16-210) 67 % | 25 (15-35) 0 % |
| Firm, biting pose, 30 cm | 2 (1-10) 0 % | 85 (67-109) 79 % | 100 (58-158) 100 % | 238 (156-332) 100 % | 483 (347-736) 100 % |
| Firm, biting pose, 60 cm | 18 (1-47) 5 % | 101 (68-156) 83 % | 122 (82-176) 100 % | 239 (190-332) 100 % | 483 (348-736) 100 % |
| Firm, lying flat, 60 cm | 27 (2-70) 9 % | 38 (2-106) 29 % | 90 (41-175) 78 % | 114 (30-234) 61 % | 357 (4-983) 75 % |
| Firm, line 20 degrees | 5 (1-15) 0 % | 102 (50-131) 75 % | 88 (54-132) 89 % | 224 (136-323) 100 % | 469 (324-664) 100 % |
| Firm, line 45 degrees | 3 (1-13) 0 % | 42 (21-67) 0 % | 62 (31-96) 67 % | 153 (68-243) 83 % | 365 (244-546) 100 % |

Values over about 300 N are not to be trusted: the soil factors were not made for that, and the parts would break.

**Second opinions.** Same force coefficient as the measured anchors, F / (g x area x length): wide 157 (ship model) and 173 N (plough), firm 69 and 76 N, dry sand. Static, with the nose 10 and 15 cm deep, wedge / wall with half the force for the slope:

| N | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| Wide, 10 cm | 53 / 22 | 107 / 71 | 113 / 87 | 244 / 206 | 531 / 480 |
| Wide, 15 cm | 131 / 47 | 216 / 106 | 203 / 113 | 411 / 255 | 843 / 569 |
| Firm, 10 cm | 39 / 14 | 77 / 43 | 79 / 51 | 171 / 121 | 371 / 279 |
| Firm, 15 cm | 97 / 31 | 159 / 67 | 147 / 70 | 298 / 157 | 613 / 348 |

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
| Firm (120 throws) | 100 % | 100 % | not run with the final arm |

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
| With wide head 148 / firm head 112 | **489 / 454** | |
| With 20 % reserve | 587 / 545 | |

Without the battery, like the rival, which uses the battery of its rover. Computer board not counted. One head on the launcher; the second one is spare weight.

## 7. Throw, winch, stress

- Two springs, 4.0 N + 0.114 N/mm each, drawn 165 mm: 4.4 J, 46 N. Wide 5.1 to 6.1 m/s, 2.9 to 4.0 m. Firm 5.6 to 6.7 m/s, 3.5 to 4.8 m. First number 40 % losses, second 15 % (guess).
- Winch: 0.49 N m on 4.9 mm radius is 100 N, on 6.4 mm with 4 m of line 77 N. 1.1 to 1.5 cm a second.
- Stress at 100 N, against about 80 MPa for flat printed carbon nylon (project value): arm in the pull plane 35 (wide) and 29 MPa (firm); pull 6 degrees from the side 36 and 54, 12 degrees 73 and 107 MPa; blade wing 27 and 18 MPa without ribs.

## 8. Not checked

Print settings and strength across the layers, the trigger parts in detail, wear of the nose, the way home into the launcher, the strength of 0.6 mm line, stones, roots, slopes, and a side view only for the digging. The steel nose file is a template for cutting, not for printing.
