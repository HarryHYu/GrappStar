# Is the printed dart strong enough? (finite element calculation)

29 December 2026. **CALCULATED with a finite element program. Nothing was printed, loaded or broken to check it.** No part file was changed.

## Second round: the decisive pulls, with the team's strength values
**80 N straight and 60 N at 45 degrees; factor wanted: at least 2 against 60 MPa (along the layers) and 30 MPa (across).** Factor = strength / stress, the lower of the two. Under 1 = breaks.

| part | 80 N straight | 60 N at 45 deg | breaks at about (straight / 45 deg) |
|---|---|---|---|
| Arm, as drawn | **0.55** | **0.75** | 44 N / 45 N |
| Drill, as drawn | **0.8** | **0.8** | 63 N / 48 N |
| Frame, as drawn | 4.6 | **0.87** (0.8 with the finer mesh) | over 300 N / 52 N (47 N) |
| Drill with thicker neck | 1.95 | 2.9 | about 155 N / 170 N |
| Arm with +1 mm ring | **0.9** | **1.7** | 72 N / 100 N |
| Frame with walls 1 mm thicker | over 4 | **1.3** | over 300 N / 80 N |

**The soil is expected to let go at 30 to 60 N. At 60 N the arm and the drill as drawn are under 1 (they break), and so is the frame at 45 degrees; at 30 N they stand at about 1.5 to 2.**

### What to change (turn it on the plate, or make it thicker?)
| weak spot: file, place | turn on the plate? | thicker? |
|---|---|---|
| **Drill**: `drill_leg_L_auger` and `R`, outer face of the neck, 41 to 58 mm from the hinge axis (worst at 49.5) | lying instead of standing: 1.2 to 1.5. **Not enough** | **Yes, cheaper cure.** Outer radius 9.6 at 41 mm, 7.2 at 47, 6.2 at 54, 4.6 at 58 (inside unchanged), about 2 mm more than now: **1.95** at 80 N straight, 2.9 at 60 N 45 deg. Add 0.2 mm radius for a full 2 (estimate) |
| **Arm**: `drill_leg_L.step` and `R`, roots of the two tongues, 26.3 mm from the hinge axis, inner faces z = +5.85 and -4.6 | no: it is printed the best way already | **+1 mm on the outer radius (7.95 to 8.95) from 24 to 34.7 mm, as a full ring** (the drill bore must grow 1 mm). Tongues are then good; the next spot takes over: factor 0.9 at 80 N, 1.7 at 45 deg. **2 is not reached** |
| **Arm**, next spot: root of the stop lug (keel horn), about 8 mm from the hinge axis, z -6 to -9, y -4 to -10 | no | tried: a 3 mm slope on the lug's +x face: stress down only a quarter; a wider and thicker lug: the same. **No 1 to 2 mm cure found.** Needs a redesign of lug and neck root, or a stop face nearer the root (not calculated) |
| **Frame**: `frame.step`, keel strip bottom face z -19.5, at x 61 to 63 where it leaves the front block | no: it is printed the best way already | **not the keel** (taper and wider keel did not help). **Thicken the two side walls outwards** (outer faces at y = +-13.3, x 61 to 148, z -14 to +14). +1 mm: **1.3** at 60 N 45 deg. +2 mm: no better (1.24), because the next spot is where the walls meet the tail blocks, x 147, y = +-10.6, z -7.3: **2 is not reached**. Check that covers, folded legs and launcher still fit |

The repaired shapes were calculated once, with one mesh (no finer-mesh check; on the shapes as drawn it moved the arm, drill and frame by up to 10 %). The stop lug is held below z -15.5 in the model; the drawn stop face bears between 11 and 18.5 mm from the pivot.

Also tried for the arm: shaving the tongues so the drill bears only on the closed tube. It moves the load to the lug (arm 0.9) and the drill's mouth (drill 1.0): **do not do it.**

### This part breaks first if ...
- **Frame:** the rope pulls 45 degrees to the side with about 50 N while something holds the front (keel strip just behind the front block).
- **Arm:** the rope pulls with about 45 N and the drill is stuck in the soil (a tongue cracks off at its root).
- **Drill:** the rope pulls with about 50 to 60 N on a stuck drill (it snaps just behind the sleeve, at the start of the thread).
- **Leg:** it stands out and is stepped on or hits a stone from the side.
- **Hinge cap:** a stone hits it from the side very fast (factor about 1.2 with the team values; not under a rope pull).
- **Leg motor holder:** not found in these loads.
- **Top cover:** a person steps on the dart or it falls on a stone top first.
- **Belly cover:** a stone hits it from below at speed (stepping: near the limit).
- **Hatch:** a person steps on it, or it falls on a stone.
- **Tail cover:** the dart lands tail first on a stone.

**Correction to the first report:** its variant "arm with side walls only" was modelled wrongly (the walls did not touch the tongues), so it says nothing. Its "about 2 at 40 N" for arm and drill was with data sheet values; with the team's 60 / 30 the arm is about 1.1 and the drill 1.6 at 40 N straight.

## First round (data sheet values): short answer
- **Straight rope pull on the frame: strong** (80 N: 9 times, 120 N: 6 times).
- **Stone at 7 m/s:** nose first holds (2.1), nose corner is at the limit (1.1). On the side, under a cover, or against a drill, arm or leg that stands out: it breaks.
- **A 15 year old stepping on it:** the folded frame and caps hold; covers are at the limit (0.7 to 1.0); a drill, arm or leg that stands out breaks.
- Motors at full torque (drill blocked, leg), hinge cap, leg motor holder: no problem.

## For the list only (stones, stepping, 120 N)
| weak place | what helps | result (data sheet) |
|---|---|---|
| Frame, nose corner on a stone (1.1) | a nose that gives 8 mm, not 4 (scaled; soft nose shape not drawn) | 2.1 |
| Tail cover, stone tail first (0.35) | a soft pad that gives 5 mm on the tail (scaled; check the launcher's pusher) | about 2 |
| Covers, stepped on (0.7 to 1.3) | print in PPA-CF: top 3.8, belly 3.2, hatch 2.3. **But carbon fibre shields radio: check the antennas first.** PETG 0.8 and 1.6 mm thicker: **not enough** |
| Stone against side wall, side at hinge, under a cover, against drill / arm / leg; shoe on drill / arm / leg that stands out | **no small repair** (factors 0.04 to 0.5). The drill is meant to give way first; carry spares | |

Not checked for any repair: that the folded dart and the launcher still fit, the motor wires' path, and the drill sleeve with a larger bore.

### Numbers of the repaired shapes
| repaired shape and load | along MPa | across MPa | SF along | SF across |
|---|---|---|---|---|
| drill now, 80 N straight | 23 | 38 | 7.2 | 1.51 |
| drill thicker neck, 80 N straight | 28 | 15 | 6.0 | 3.7 |
| drill printed lying, 80 N straight | 49 | 23 | 3.5 | 2.48 |
| drill now, 80 N 45 deg | 29 | 50 | 5.9 | 1.15 |
| drill thicker neck, 80 N 45 deg | 26 | 14 | 6.6 | 4.1 |
| drill printed lying, 80 N 45 deg | 61 | 26 | 2.77 | 2.18 |
| drill now, 120 N straight | 35 | 57 | 4.8 | 1.00 |
| drill thicker neck, 120 N straight | 42 | 23 | 4.0 | 2.46 |
| drill printed lying, 120 N straight | 73 | 35 | 2.30 | 1.65 |
| drill now, 120 N 45 deg | 43 | 75 | 3.9 | 0.76 |
| drill thicker neck, 120 N 45 deg | 38 | 21 | 4.4 | 2.75 |
| drill printed lying, 120 N 45 deg | 91 | 39 | 1.85 | 1.45 |
| arm, radius +1.0 and side walls, 80 N straight | 67 | 21 | 2.51 | 2.69 |
| arm, radius +1.0 and side walls, 80 N 45 deg | 46 | 16 | 3.6 | 3.6 |
| arm, radius +1.0 and side walls, 120 N straight | 100 | 32 | 1.67 | 1.79 |
| arm, radius +1.0 and side walls, 120 N 45 deg | 69 | 24 | 2.43 | 2.37 |
| arm now, 80 N straight | 110 | 55 | 1.53 | 1.03 |
| arm now, 80 N 45 deg | 75 | 54 | 2.25 | 1.06 |
| arm now, 120 N straight | 165 | 83 | 1.02 | 0.69 |
| arm now, 120 N 45 deg | 112 | 81 | 1.50 | 0.71 |
| cover_top 0.8 thicker, PETG, 500 N | 28 | 14 | 1.21 | 1.68 |
| cover_top same shape in PPA-CF, 500 N | 41 | 15 | 4.1 | 3.8 |
| cover_belly 0.8 thicker, PETG, 500 N | 27 | 10 | 1.25 | 2.30 |
| cover_belly same shape in PPA-CF, 500 N | 53 | 9 | 3.2 | 6.2 |
| hatch 0.8 thicker, PETG, 500 N | 14 | 17 | 2.41 | 1.33 |
| hatch same shape in PPA-CF, 500 N | 36 | 25 | 4.7 | 2.27 |
| cover_top 1.6 thicker, PETG, 500 N | 29 | 14 | 1.18 | 1.68 |
| cover_belly 1.6 thicker, PETG, 500 N | 34 | 10 | 1.01 | 2.35 |
| frame now, 80 N 45 deg | 92 | 20 | 1.82 | 2.87 |
| frame now, 120 N 45 deg | 138 | 30 | 1.22 | 1.91 |
| frame, keel taper, 80 N 45 deg | 97 | 20 | 1.73 | 2.87 |
| frame, keel taper, 120 N 45 deg | 146 | 30 | 1.15 | 1.91 |
| frame, wider keel, 80 N 45 deg | 91 | 20 | 1.84 | 2.80 |
| frame, wider keel, 120 N 45 deg | 137 | 31 | 1.23 | 1.87 |
| frame walls +1 mm, 80 N 45 deg | 60 | 22 | 2.78 | 2.65 |
| frame now, 80 N 45 deg | 92 | 20 | 1.82 | 2.87 |
| frame walls +1 mm, 60 N 45 deg | 45 | 16 | 3.7 | 3.5 |
| frame now, 60 N 45 deg | 69 | 15 | 2.43 | 3.8 |
| frame walls +2 mm, 80 N 45 deg | 64 | 23 | 2.61 | 2.53 |
| frame walls +2 mm, 60 N 45 deg | 48 | 17 | 3.5 | 3.4 |

## Mesh refinement check
| place, load | usual mesh: along / across MPa | finer mesh: along / across MPa | change |
|---|---|---|---|
| arm, tongue root, 100 N sideways | 0.9 mm, 118 000 nodes: 210 / 100 | 0.65 mm, 202 000 nodes: 220 / 103 | +5 / +2 % |
| drill neck, 100 N sideways | 231 000 nodes: 52.1 / 56.9 | 382 000 nodes: 52.2 / 56.9 | 0 % |
| drill, cut face moved from 52 to 62 mm | across 56.5 | across 56.9 | +1 % |
| frame side wall, 100 N (worst frame factor) | 342 000 nodes: 69 / 30 | finer round the spot, 348 000: 68 / 26 | -2 / -14 % |
| frame keel, rope 45 deg, 100 N | 115 / 25 | finer round the spot: 127 / 25 | +10 / 0 % |

So read the factors as about 10 % uncertain from the mesh (the 45 degree rope on the frame: 1.65 rather than 1.8 at 80 N). The raw peak at a sharp corner does grow with a finer mesh (arm: 565 to 653 MPa), which is why the 1 mm mean is used.


## All results (shape as it is)
SF = strength / stress; under 2 is weak, under 1 breaks. PLA columns: the same stresses against PLA strengths (the test build).

| part (material) | load | force N | along MPa | across MPa | SF along | SF across | PLA along / across |
|---|---|---|---|---|---|---|---|
| frame with rope post (PPA-CF) | rope 80 N straight | 80 | 13 | 6 | 12.6 | 8.8 | 2.92 / 5.4 |
| frame with rope post (PPA-CF) | rope 120 N straight | 120 | 20 | 10 | 8.4 | 5.8 | 1.95 / 3.6 |
| frame with rope post (PPA-CF) | rope 80 N, 45 deg sideways | 80 | 92 | 20 | 1.82 | 2.87 | 0.42 / 1.76 |
| frame with rope post (PPA-CF) | rope 120 N, 45 deg sideways | 120 | 138 | 30 | 1.22 | 1.91 | 0.28 / 1.17 |
| frame with rope post (PPA-CF) | stone, nose first | 3110 | 80 | 25 | 2.10 | 2.24 | 0.49 / 1.38 |
| frame with rope post (PPA-CF) | stone, nose corner 45 deg | 2554 | 110 | 53 | 1.53 | 1.07 | 0.35 / 0.66 |
| frame with rope post (PPA-CF) | stone, side wall | 981 | 680 | 291 | 0.25 | 0.20 | 0.06 / 0.12 |
| frame with rope post (PPA-CF) | stone, side at the hinge | 4885 | 336 | 209 | 0.50 | 0.27 | 0.12 / 0.17 |
| frame with rope post (PPA-CF) | stepped on, lying on its belly | 500 | 19 | 15 | 8.9 | 3.9 | 2.06 / 2.39 |
| frame with rope post (PPA-CF) | stepped on, lying on its side | 500 | 30 | 9 | 5.6 | 6.0 | 1.31 / 3.7 |
| drill (PPA-CF) | rope 80 N straight (both drills) | 52 | 23 | 38 | 7.2 | 1.51 | 1.68 / 0.92 |
| drill (PPA-CF) | rope 80 N, 45 deg (both drills) | 52 | 29 | 50 | 5.9 | 1.15 | 1.37 / 0.70 |
| drill (PPA-CF) | rope 120 N straight (both drills) | 79 | 35 | 57 | 4.8 | 1.00 | 1.12 / 0.62 |
| drill (PPA-CF) | rope 120 N, 45 deg (both drills) | 79 | 43 | 75 | 3.9 | 0.76 | 0.91 / 0.47 |
| drill (PPA-CF) | stone against the drill, side (arm out) | 349 | 155 | 252 | 1.08 | 0.23 | 0.25 / 0.14 |
| drill (PPA-CF) | stepped on, arm out, at 60 mm | 500 | 134 | 137 | 1.25 | 0.42 | 0.29 / 0.26 |
| arm (holds the drill motor) (PPA-CF) | rope 80 N straight (both drills) | 52 | 110 | 55 | 1.53 | 1.03 | 0.35 / 0.63 |
| arm (holds the drill motor) (PPA-CF) | rope 80 N, 45 deg (both drills) | 52 | 75 | 54 | 2.25 | 1.06 | 0.52 / 0.65 |
| arm (holds the drill motor) (PPA-CF) | rope 120 N straight (both drills) | 79 | 165 | 83 | 1.02 | 0.69 | 0.24 / 0.42 |
| arm (holds the drill motor) (PPA-CF) | rope 120 N, 45 deg (both drills) | 79 | 112 | 81 | 1.50 | 0.71 | 0.35 / 0.43 |
| arm (holds the drill motor) (PPA-CF) | stone against the drill, side (arm out) | 349 | 733 | 370 | 0.23 | 0.15 | 0.05 / 0.09 |
| arm (holds the drill motor) (PPA-CF) | stepped on, arm out, at 60 mm | 500 | 745 | 377 | 0.23 | 0.15 | 0.05 / 0.09 |
| drill (PPA-CF) | drill held by a stone, motor stalled | 0.2 N m + 52 N | 3 | 4 | >20 | 14.8 | 11.6 / 9.1 |
| arm (holds the drill motor) (PPA-CF) | drill held by a stone, motor stalled | 0.2 N m | 1 | 1 | >20 | >20 | >20 / >20 |
| hinge cap (PPA-CF) | stone, side on the cap | 4885 | 20 | 26 | 8.5 | 2.21 | 1.97 / 1.36 |
| hinge cap (PPA-CF) | stepped on the cap | 500 | 2 | 3 | >20 | >20 | 19.2 / 13.2 |
| leg motor holder (PPA-CF) | leg motor stalled | 0.21 N m | 0 | 0 | >20 | >20 | >20 / >20 |
| leg motor holder (PPA-CF) | landing: the motor's own weight | 123 | 1 | 0 | >20 | >20 | >20 / >20 |
| leg (PPA-CF) | motor stalled or held (0.61 N m at the hinge) | 5 | 28 | 14 | 6.1 | 3.9 | 1.41 / 2.42 |
| leg (PPA-CF) | stone against the foot, side (leg out) | 146 | 392 | 192 | 0.43 | 0.30 | 0.10 / 0.18 |
| leg (PPA-CF) | stepped on, leg out, foot unsupported underneath | 500 | 2770 | 1447 | 0.06 | 0.04 | 0.01 / 0.02 |
| top cover (PETG) | stepped on (heel, 30 x 17 mm) | 500 | 36 | 24 | 0.95 | 0.94 | 1.09 / 1.43 |
| top cover (PETG) | stone under it at 7 m/s | 6465 | 414 | 153 | 0.08 | 0.15 | 0.09 / 0.23 |
| belly cover (PETG) | stepped on (heel, 30 x 17 mm) | 500 | 47 | 14 | 0.72 | 1.70 | 0.83 / 2.59 |
| belly cover (PETG) | stone under it at 7 m/s | 1336 | 358 | 144 | 0.09 | 0.16 | 0.11 / 0.24 |
| hatch (PETG) | stepped on (heel, 30 x 17 mm) | 500 | 33 | 18 | 1.02 | 1.30 | 1.17 / 1.97 |
| hatch (PETG) | stone under it at 7 m/s | 2552 | 551 | 405 | 0.06 | 0.06 | 0.07 / 0.09 |
| tail cover (PPA-CF) | stone, tail first | 14771 | 262 | 162 | 0.64 | 0.35 | 0.15 / 0.22 |

## How it was calculated
- Part files of the newest drawing, `kedge/out39` (round 11 of the v37 dart).
- Meshes: gmsh, TetGen for the drill; 10-node tetrahedra. Solver **CalculiX**, linear and static. Stiffness differs along and across the layers, turned to each part's print direction from `pack37.py`.
- **Along** = von Mises stress lying in a layer. **Across** = sqrt(pull across the layers² + 3 x shear between layers²): shear strength taken as across strength / 1.73 (none published).
- **The number that counts is the mean within 1 mm** of the worst spot: a sharp inside corner has no finite peak in a linear sum. Raw peaks are in `results.json`. Points within 0.7 mm of a support or load patch are left out.
- The drill is modelled from the hinge end to 52 mm (62 mm for the check); the soil's push further out is put on the cut face as force and bending.
- Run again: `python units.py PART`, `python augmesh.py 1.1 52` (drill mesh, before its units), `python report.py --pictures`; repairs: `python variants.py NAME`, `python veval.py repairs_*.py`; then `python write_report.py`. Needs gmsh, tetgen, manifold3d, trimesh, numpy, scipy, matplotlib, calculix-ccx.

## Material (published values, 100 % infill, dry test pieces)
| | tensile along / across the layers MPa | stiffness along / across MPa | source |
|---|---|---|---|
| PPA-CF | 168 / 57 | 11800 / 4300 | [Bambu PPA-CF data sheet V1.0, copy at a reseller](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/916/product_id/2729) |
| PLA | 39 / 35 | 2680 / 2160 | [Bambu PLA Basic data sheet](https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf) |
| PETG | 34 / 23 | 1810 / 1540 | [Bambu PETG HF data sheet](https://cdn.shopify.com/s/files/1/0584/7236/6216/files/Bambu_PETG_HF_Technical_Data_Sheet.pdf) |

**These are good-day values.** The dart team reckons with 60 / 30 MPa for PPA-CF as really printed: then multiply "SF along" by 0.36 and "SF across" by 0.53 (done in the second round above).

## Loads
- **Rope** 80 N (test) and 120 N (limit) on the frame's post. On each drill and arm: half the pull times 1.31 for the drill's lean (52 and 79 N sideways, 80 mm from the hinge).
- **Stone at 7 m/s:** a mass on a spring, F = 7 m/s x sqrt(k x m). k = how far the hit spot gives in the calculation; nose first and corner also have the soft nose (stops in 4 mm). m = 258 g, less for a hit away from the middle of mass. Forces: front 3.1 kN, corner 2.6, side wall 1.0, side at hinge 4.9, drill from the side 350 N, leg's foot 146 N, top cover 6.5, belly cover 1.3, hatch 2.6, tail 14.8. No crushing or yielding is allowed for: **the stiff cases are upper bounds.**
- **Drill blocked:** 0.2 N m and the thread's 52 N pull. **Leg motor:** 0.21 N m; leg held at 0.61 N m. **Shoe:** 500 N, on a cover over 30 x 17 mm.

## Limits of this calculation
- The drill's sleeve sitting on the arm is put in as two pressure bands worked out by hand (mouth and end of the neck), not as true contact. The team's contact sums for the sleeve wall (`round11/socket`) still apply.
- Screws, inserts, glued or clamped joints, and ringing after a hit are not modelled. The covers do not stiffen the frame (careful side).
- One part at a time; supports are idealised.

## Worst spots (shape as it is)

### Frame: stone, side wall
![Frame](img/frame_1.png)

### Frame: stone, side at the hinge
![Frame](img/frame_2.png)

### Drill: stone against the drill, side (arm out)
![Drill](img/drill_leg_L_auger_1.png)

### Drill: stepped on, arm out, at 60 mm
![Drill](img/drill_leg_L_auger_2.png)

### Arm: stone against the drill, side (arm out)
![Arm](img/drill_leg_L_2.png)

### Arm: stepped on, arm out, at 60 mm
![Arm](img/drill_leg_L_1.png)

### Leg: stone against the foot, side (leg out)
![Leg](img/righting_leg_2.png)

### Leg: stepped on, leg out, foot unsupported underneath
![Leg](img/righting_leg_1.png)

### Top cover: stepped on (heel, 30 x 17 mm)
![Top cover](img/cover_top_2.png)

### Top cover: stone under it at 7 m/s
![Top cover](img/cover_top_1.png)

### Belly cover: stepped on (heel, 30 x 17 mm)
![Belly cover](img/cover_belly_2.png)

### Belly cover: stone under it at 7 m/s
![Belly cover](img/cover_belly_1.png)

### Hatch: stepped on (heel, 30 x 17 mm)
![Hatch](img/hatch_2.png)

### Hatch: stone under it at 7 m/s
![Hatch](img/hatch_1.png)

### Tail cover: stone, tail first
![Tail cover](img/tail_plate_1.png)
