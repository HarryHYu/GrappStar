# Is the printed dart strong enough? (finite element calculation)

29 December 2026. **CALCULATED. Nothing printed or broken to check it.** First version: mesh check and repairs still to come.

## Short answer
- **A straight rope pull is fine for the frame** (80 N: 9 times, 120 N: 6 times).
- **The arm and the drill are the weak parts under a rope pull.** At 80 N the arm has about 1.0 to 1.5 times, the drill 1.2 to 1.5 times; at 120 N both can be at or below 1. Drill: the neck behind the sleeve (about 50 mm from the hinge), across the layers. Arm: the root of the two tongues.
- **A rope 45 degrees to the side** loads the frame much harder (1.8 times at 80 N, 1.2 at 120 N). This assumes the dart can not turn into the rope's direction; if it can, the straight case applies.
- **A stone on the side, under a cover or against an arm, drill or leg breaks the part.** Nose first is survivable (about 2 times); nose corner is at the limit (1.1).
- **A 15 year old stepping on it:** the folded frame holds (4 to 10 times); the covers are at the limit (0.7 to 1.0); an arm, drill or leg that stands out breaks.
- The leg motor holder, hinge cap, leg drive and a blocked drill at full motor torque are no problem.

## How it was calculated
- True part files of the newest drawing (`kedge/out39`, round 11 of the v37 dart). No part file was changed.
- gmsh 4th generation mesher (and TetGen for the drill), 10-node tetrahedra, solver **CalculiX** (linear, static). Stiffness different along and across the layers, turned to each part's print direction (`pack37.py`).
- **Along** = von Mises stress lying in a layer. **Across** = sqrt(pull across the layers² + 3 x shear between layers²), so shear strength is taken as across strength / 1.73 (no published shear value).
- **The number that counts is the mean over a ball of 1 mm radius** around the worst spot; a sharp inside corner has no finite peak in a linear sum. Raw peaks are in `results.json`. Points within 0.7 mm of a support or load patch are left out.
- Run again: `python units.py PART` for each part, `python augmesh.py 1.1 52` for the drill's mesh first, then `python report.py --pictures` (needs gmsh, tetgen, manifold3d, numpy, scipy, matplotlib, calculix-ccx).

## Material (published, 100 % infill, dry specimens, tensile)
| | along layers MPa | across layers MPa | stiffness along / across MPa | source |
|---|---|---|---|---|
| PPA-CF | 168 | 57 | 11800 / 4300 | [Bambu data sheet V1.0 (copy at a reseller)](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/916/product_id/2729) |
| PLA | 39 | 35 | 2680 / 2160 | [Bambu PLA Basic data sheet](https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf) |
| PETG | 34 | 23 | 1810 / 1540 | [Bambu PETG HF data sheet](https://cdn.shopify.com/s/files/1/0584/7236/6216/files/Bambu_PETG_HF_Technical_Data_Sheet.pdf) |

**These are good-day values.** The dart team reckons with 60 / 30 MPa for PPA-CF as really printed: then multiply "SF along" by 0.36 and "SF across" by 0.53.

## Loads
- **Rope:** 80 N and 120 N on the frame's post. On arm and drill: each takes half, times 1.31 for the lean of the drill (52 and 79 N sideways, 80 mm from the hinge). One drill holding alone: double the stress.
- **Stone at 7 m/s:** force of a mass on a spring, F = 7 m/s x sqrt(k x m). k = how far the hit spot gives in the calculation; nose first and nose corner also have the soft nose (stops in 4 mm) in front. m = 258 g, less for a hit far from the middle of mass. Frame: front 3.1 kN, corner 2.6, side wall 1.0, side at the hinge 4.9. Drill from the side 350 N, leg's foot 146 N. No yielding or crushing is allowed for, so the stiff cases are upper bounds.
- **Drill held by a stone:** 0.2 N m and the thread's 52 N pull. **Leg motor:** 0.21 N m; leg held at 0.61 N m. **Shoe:** 500 N, on covers over 30 x 17 mm.
- **Not modelled:** the sleeve's touch on the arm is put in as two pressure bands worked out by hand (mouth and end), not as true contact; screws, inserts and glue lines; knocks that ring on.

## Results
SF = strength / stress. Under 2 is weak, under 1 breaks. PLA columns: the same stresses with PLA strengths (the test build; covers in PLA too).

| part (material) | load | force N | along MPa | across MPa | SF along | SF across | PLA along / across |
|---|---|---|---|---|---|---|---|
| frame with rope post (PPA-CF) | rope 80 N straight | 80 | 13 | 6 | 12.6 | 8.8 | 2.92 / 5.4 |
| frame with rope post (PPA-CF) | rope 120 N straight | 120 | 20 | 10 | 8.4 | 5.8 | 1.95 / 3.6 |
| frame with rope post (PPA-CF) | rope 80 N, 45 deg sideways | 80 | 92 | 20 | 1.82 | 2.87 | 0.42 / 1.76 |
| frame with rope post (PPA-CF) | rope 120 N, 45 deg sideways | 120 | 138 | 30 | 1.22 | 1.91 | 0.28 / 1.17 |
| frame with rope post (PPA-CF) | stone, nose first | 3109 | 80 | 23 | 2.10 | 2.47 | 0.49 / 1.52 |
| frame with rope post (PPA-CF) | stone, nose corner 45 deg | 2554 | 110 | 53 | 1.53 | 1.07 | 0.35 / 0.66 |
| frame with rope post (PPA-CF) | stone, side wall | 981 | 680 | 291 | 0.25 | 0.20 | 0.06 / 0.12 |
| frame with rope post (PPA-CF) | stone, side at the hinge | 4885 | 407 | 197 | 0.41 | 0.29 | 0.10 / 0.18 |
| frame with rope post (PPA-CF) | stepped on, lying on its belly | 500 | 16 | 14 | 10.5 | 3.9 | 2.43 / 2.42 |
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
| drill (PPA-CF) | drill held by a stone, motor stalled | 0.2 N m + 52 N | 3 | 4 | >20 | 14.8 | 13.5 / 9.1 |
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
| tail cover (PPA-CF) | stone, tail first | 14760 | 262 | 162 | 0.64 | 0.35 | 0.15 / 0.22 |

## Worst spots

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
