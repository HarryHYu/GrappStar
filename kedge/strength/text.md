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
@@REPAIRS@@

## Mesh refinement check
@@MESH@@

## All results (shape as it is)
SF = strength / stress; under 2 is weak, under 1 breaks. PLA columns: the same stresses against PLA strengths (the test build).

@@TABLE@@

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
