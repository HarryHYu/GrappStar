# Is the printed dart strong enough? (finite element calculation)

29 December 2026. **CALCULATED with a finite element program. Nothing was printed, loaded or broken to check it.** No part file was changed.

## Short answer
- **Straight rope pull on the frame: strong** (80 N: 9 times, 120 N: 6 times).
- **Drill and arm are the weak parts under a rope pull, between the layers.** At 80 N: drill 1.2 to 1.5 times, arm about 1.0. At 120 N both are at or under 1. **At the team's limit of 40 N both have about 2 times or more** (stress halves). With one drill holding alone the stress doubles.
- **A rope 45 degrees to the side, frame held rigid:** 1.8 times at 80 N, 1.2 at 120 N, in the thin keel strip (with the finer mesh: 1.65 and 1.1).
- **A stone at 7 m/s:** nose first holds (2.1), nose corner is at the limit (1.1). On the side, under a cover, or against a drill, arm or leg that stands out: it breaks.
- **A 15 year old stepping on it:** the folded frame and caps hold; covers are at the limit (0.7 to 1.0); a drill, arm or leg that stands out breaks.
- Motors at full torque (drill blocked, leg), hinge cap, leg motor holder: no problem.

## Smallest repairs (all re-calculated except where marked)
| weak place | repair | result |
|---|---|---|
| **Drill**, neck behind the sleeve (across 1.5 at 80 N, 1.0 at 120 N) | **thicker neck:** outside a straight cone, radius 9.6 at 41 mm, 7.2 at 47, 6.2 at 54, 4.6 at 58 from the hinge; inside unchanged | **3.7 or more at 80 N, 2.5 or more at 120 N** |
| Drill, other way | print it lying instead of standing, same shape | 2.2 at 80 N, 1.45 at 120 N |
| **Arm**, roots of the two tongues (across 1.0 at 80 N) | **neck and tongues 1.0 mm thicker (radius 7.95 to 8.95) and side walls closing the gap between the tongues.** The drill's bore must grow 1 mm too (each drill 2 mm thicker, the dart wider) | **2.5 or more at 80 N**; 120 N: 1.7 straight, 2.4 at 45 deg |
| Arm, no size change | side walls only | 1.2 at 80 N: **not enough** |
| Arm and drill, nothing changed | keep the rope pull at 40 N or less | about 2 (arm), 2.3 or more (drill) |
| Frame, nose corner on a stone (1.1) | a nose that gives 8 mm, not 4 (scaled, force halves; soft nose shape not drawn) | 2.1 |
| Tail cover, stone tail first (0.35) | a soft pad that gives 5 mm on the tail (scaled; check the launcher's pusher) | about 2 |
| Frame, rope 45 deg (1.8 at 80 N) | keel taper and wider keel both tried: **no help**. Keep this pull under 65 N (scaled, with the finer mesh: 2.0) | |
| Covers, stepped on (0.7 to 1.3) | print in PPA-CF: top 3.8, belly 3.2, hatch 2.3. **But carbon fibre shields radio: check the antennas first.** PETG 0.8 and 1.6 mm thicker both calculated: **not enough** |
| Stone against side wall, side at hinge, under a cover, against drill / arm / leg; shoe on drill / arm / leg that stands out | **no small repair** (factors 0.04 to 0.5). The drill is meant to give way first; carry spares | |

Not checked for the repairs: that the folded dart and the launcher still fit, the motor wires' path, and the drill sleeve with the 1 mm larger bore.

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

**These are good-day values.** The dart team reckons with 60 / 30 MPa for PPA-CF as really printed. Then multiply "SF along" by 0.36 and "SF across" by 0.53, and the repaired drill and arm are near 1.3 to 2 at 80 N, not 2.5 to 4.

## Loads
- **Rope** 80 N (test) and 120 N (limit) on the frame's post. On each drill and arm: half the pull times 1.31 for the drill's lean (52 and 79 N sideways, 80 mm from the hinge).
- **Stone at 7 m/s:** a mass on a spring, F = 7 m/s x sqrt(k x m). k = how far the hit spot gives in the calculation; nose first and corner also have the soft nose (stops in 4 mm). m = 258 g, less for a hit away from the middle of mass. Forces: front 3.1 kN, corner 2.6, side wall 1.0, side at hinge 4.9, drill from the side 350 N, leg's foot 146 N, top cover 6.5, belly cover 1.3, hatch 2.6, tail 14.8. No crushing or yielding is allowed for: **the stiff cases are upper bounds.**
- **Drill blocked:** 0.2 N m and the thread's 52 N pull. **Leg motor:** 0.21 N m; leg held at 0.61 N m. **Shoe:** 500 N, on a cover over 30 x 17 mm.

## Limits of this calculation
- The drill's sleeve sitting on the arm is put in as two pressure bands worked out by hand (mouth and end of the neck), not as true contact. The team's contact sums for the sleeve wall (`round11/socket`) still apply.
- Screws, inserts, glued or clamped joints, and ringing after a hit are not modelled. The covers do not stiffen the frame (careful side).
- One part at a time; supports are idealised.
