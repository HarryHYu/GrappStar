# Next round of the dart: candidate, ready except for five measurements

All numbers here are calculated. Nothing of this version has been tested in soil or fired.
The present dart (round 9) is untouched until the patch is applied. How to apply it: `APPLY.md`.

## In one minute

| | today (round 9) | next round |
|---|---|---|
| Drill thread, across | 16.0 | **13.0** |
| Drill length, axle to point | 102.6 | **106.6** (4 longer) |
| Core of the drill, angle of the arms | 9.6 to 6.0, 49.75 deg | the same |
| Body, tail corners beside the drills | the drill's thread can hit them on the way out | **sloped, free in every turn of the drill** |
| Cover hooks: sloped lead-in at the ends | on 4 of 8 ends (a slip in the CAD) | on all 8 |
| Tail, block with the two sockets | a slit of 0.2 beside it on both sides, 3 high; round corner r 3 on one side only (the same slip) | grown together with the walls, round on both sides |
| Thick end of the drill, inside | flat ring, tree of support 27 deep | one slope, no support |
| Ceilings where the leg motor and the drill motors sit | flat, full of support | raised in the middle, the motors touch clean slopes |
| Fits | hidden in the code | six named numbers at the top |
| Mass, balance point from the nose | 255.1 g, 82.3 mm | 251.7 g, 81.9 mm (a little further forward: good) |

Printed again for this round: body, both arms, both drills, both covers, wide tray, leg. That is the strong black set that has to be printed anyway, plus drills and covers. All other parts are the same files.

## 1 MUST, also for the dart that is printing now: the drill can hit the body on the way out

The arms start alone: the first 0.3 s the drills stand still (`firmware/dart/kedge_dart/kedge_logic.h:697` and `:1074` to `:1086`), and they stand still in any turn.
Between 1 and 9 degrees of the arm the thread near the point passes the outer front corner of the tail block (`kedge_v37.py:1460`, x 146 to 152, z 0 to 7).
In **9 of 18 turns** of the drill it hits that corner, by up to 1.7 mm (worst at 5 degrees, 4.9 mm3). Hand sum: point of the drill 97 from the axle, thread 3.9 from its middle, so its inner side is at 23 - 3.9 = 19.1 from the dart's middle; the body is there at 20.8.
`check37.py` did not see it, because it only turns the arm, never the drill, and the drawn turn happens to be a free one.

- Today's plastic print: fold an arm, turn the drill by hand in steps, swing the arm out by hand. If it catches: file a slope on both tail corners, 2.5 mm off at the front edge, running out to nothing 7 mm further back (the screw's brass insert keeps 1.2 of wall).
- Without filing: both drills are free when their small dimples point to the side of the drill with ONE dimple (80 degrees up or down from there still works; `checks/turn_marks_today.txt`). That helps for the first try only, the motors leave them in any turn.
- Next round: the slope is in the CAD, with a broken top edge. At least 0.3 free in every turn (`checks/drill_any_turn.py`, `checks/drill_turns.py`), 1.3 of wall round the insert, picture 8.
- `kedge/drillturn37.py` now turns the drill too; it is a step of the chain.

## 2 The drills: soil by soil, with the motor's limit

The software stops the drills at 67 % of the motor's stall torque (0.087 to 0.122 N m). The arms only hold the full pull when they lean on their printed stops. If the drills stop before that, the arms hang on the small arm motor and the rule is: 5 N at most (`kedge/soil/SOIL_CHECK.md` 4.2).
So a bigger drill can end up holding less. `soil/reach_and_hold.py` drills in step by step until the stops are reached, the torque is used up, or the thick part jams. 60 random soils a row, the same soils for every drill.

**Usable pull on the dart in N, average (in brackets: how often the arms reach their stops)**

| ground | today | 60 deg | 7 longer | 60 deg and 7 longer | thread 13 | **thread 13, 4 longer** |
|---|---|---|---|---|---|---|
| dry firm sand | 6 (100 %) | 8 (100 %) | 7 (100 %) | 9 (100 %) | 6 (100 %) | **7** (100 %) |
| damp sand | 14 (100 %) | 14 (85 %) | 15 (100 %) | 17 (95 %) | 13 (100 %) | **14** (100 %) |
| dug garden bed | 16 (100 %) | 20 (100 %) | 19 (100 %) | 22 (100 %) | 16 (100 %) | **17** (100 %) |
| settled loam, softer (3 to 5 kPa) | 28 (97 %) | 28 (78 %) | 32 (95 %) | 26 (63 %) | 28 (100 %) | **30** (100 %) |
| settled loam, stiffer (5 to 8 kPa) | 20 (43 %) | 14 (20 %) | 20 (35 %) | 9 (8 %) | 38 (90 %) | **38** (85 %) |
| firm lawn (8 to 12 kPa) | 6 (2 %) | 5 (0 %) | 6 (2 %) | 5 (0 %) | 22 (32 %) | **18** (22 %) |

What it says:

- **60 degrees and 7 longer do not pay, alone or together.** In sand and dug ground they give the 15 to 40 % that was promised. In the stiffer half of settled loam the motor gives up earlier: with both changes the arms reach the stops in 8 of 100 tries instead of 43, and the usable pull falls from 20 to 9 N. Left out.
- At 60 degrees the thick part of the drill also goes in: 1.8 times the area in the ground (164 instead of 90 mm2). Its push goes through the axle, so the arm motor cannot help; only the thread pulls it in. In damp sand that alone stops 15 of 100 tries.
- **The third idea pays: a thinner thread.** Torque goes with the thread's diameter squared, the hold almost not at all (2 to 4 % less). 13 instead of 16 needs about a third less torque.
- 4 mm more length gives the lost hold back. The result is better than today in every ground in the table.
- 7 mm longer with the thin thread: a little more in loose ground (+5 %), less in settled loam. The point would also end level with the dart's tail end. 4 is the better middle.
- Thinner core: 13 % less torque, but the core carries the bending. Left out. Steeper pitch: 13 % less torque, but the thread bites worse at the point. Left out. Sharper point: it is already a 0.6 point. Less friction: nobody can promise a number for printed plastic. Left out.
- Thread 12 (with a thinner core): a bit better still in stiff ground, but the thread gets very low at the top. Not now; it is one number (`FLIGHT_D`).

**Arms not on the stops** (drills stopped early, or a stone): the arm motor alone holds about 60 to 70 N mm for each N of pull, so its gear (a guess, 0.6 N m, never measured) stands about 9 to 10 N. Keep the 5 N rule. In settled loam (5 to 8 kPa) this case falls from about 57 to about 15 of 100 tries.
**The arm motor while drilling in:** the push along the drill goes through the axle and does not load it. What is left is the dart's weight on the points, about 0.1 N m an arm.

**Strength** (`checks/drill_drive.py`, `checks/stop_sum.py`):

| at 75 N (what the winch parts are drawn for, not its stall) | today | next round |
|---|---|---|
| drill core beside the thick end, steel shaft inside counted | 6.7 MPa | 7.2 MPa (layers of PLA hold about 15) |
| force on one arm's stop, hand sum | 154 N | 159 N |
| horn of the arm at its root, hand sum | 27.9 MPa, 2.9 times safe | 28.8 MPa, 2.8 times safe |
| the same in the big check of round 9, scaled | 28.8 MPa, 2.8 times | 2.7 times |

## 3 The fits, by name

At the top of the CAD file, in the FIT table, each with one line "too tight / too loose":

| name | what | today | next | drawn size |
|---|---|---|---|---|
| `leg_hex` | leg's six sided holes on the small pin, each side | 0.03 (shared with `snug`) | 0.06 | hole 5.62 over pin 5.50 |
| `cover_side` | long covers between the body's walls, each side | 0.05 | 0.15 | cover 26.00 wide |
| `deck1_side` | wide tray, each side | 0.15 | 0.20 | tray 21.90 wide |
| `cover_over` | covers over the body, up and down | 0.10 | 0.10 | stays: the hooks already give 0.3, and over 0.15 the body loses the flat strip it stands on |
| `camera` | camera in its square hole, each side | 0.20 | 0.20 | |
| `drill_can` | drill motor in the arm's tube, each side | 0.20 | 0.20 | |

`snug` 0.03 stays only where the small pin sits on the motor's shaft. If the hole prints exactly as drawn, the leg can wobble 2.9 degrees each way (today 1.4), about 6 mm at its far end. Printed holes come out smaller, so less is likely. If it does wobble: 0.04.
`checks/fits_from_test.py` turns the measurements into the numbers. Big values were tried too (`checks/fit_test.txt`): the CAD still closes.

## 3b Two slips in the CAD found on the way

- `prism_xy` (`kedge_v37.py:371 to 374`) pulls a shape DOWN instead of up when its corners are given clockwise. So 4 of the 8 hook ends of the covers have a square corner where a sloped one was meant (it can catch when the cover is pushed on), and one of the two round corners at the tail sockets is missing. Picture 9 and 10. Today's test print has this. If a cover catches: break the square hook corner with a knife.
- `kedge_v37.py:1171`: the block with the two sockets ends at 11.45 from the middle, but below z -10 the body's wall starts at 11.65. A slit of 0.2, 3 high and 8 long, on both sides, right where the rope's pull goes into the walls. It is closed now (`checks/tail_block_joint.py`).

## 4 Measure first (on the plastic test print)

1. Small six sided pin, flat to flat: drawn 5.50
2. Thick round shaft: drawn 9.00
3. Cover with the groove, width at the end that stood on the bed: drawn 26.20
4. The wider tray, width: drawn 22.00
5. Big body, between the two long walls: drawn 22.30

And: how much had to be filed out of the leg's six sided hole until the pin went in. And the new hand test: turn the drill, swing the arm out, does it catch?

    kedge/.venv/bin/python kedge/round10/checks/fits_from_test.py pin=5.50 shaft=9.00 cover=26.20 tray=22.00 body=22.30 hole_taken_off=0

Plastic tells the printer's error, black nylon shrinks a little different. Print the small pin and the leg first in black and try them before the body goes on.

## 5 Checks of the candidate

All run one at a time with small memory; the output is in `checks/*.txt`.

| check | result |
|---|---|
| Parts closed, one body each | all printed parts closed; 9 parts changed, 55 the same as today (`what_changed.txt`) |
| Parts against each other: folded, arms and leg every 5 degrees on the way, fully out, all assembly slides, wires, stops | **clean** (`check37_new.txt`, 48 positions) |
| Drill in every turn, arms 0 to stop, leg swinging too, drill made 0.3 bigger all round | touches nothing (`drill_way_out.txt`) |
| Launcher: only what sticks out of today's outside can touch. That is the drill's last 14 mm and some 0.1 mm bits | all 767 launcher states, 93 parts: touches nothing; the points still clear when made 1 mm bigger all round; at 2 mm they brush the small dart switch by 0.06 mm3 (`launcher_new.txt`) |
| Outside where rail, yoke, bumpers and pusher touch | unchanged or smaller |
| Thinnest wall at each changed place | arm tube 1.25, over the leg motor 1.40, round the tail insert 1.30, drill's thick end 1.20, over the wire's groove 0.56 (as today) (`walls_new.txt`) |
| Mass, balance point | 251.7 g, x 81.9, 0.1 off the middle (today 255.1 g, x 82.3) (`mass.txt`) |
| Fit numbers turned up to big values (cover 0.27, tray 0.25, leg 0.10, arms 0.50, camera and drill motor 0.30) | the CAD still builds, all 64 parts closed (`fit_test.txt`) |
| Drill turned by hand, the separate script `kedge/drillturn37.py` | round 9: touches in 9 of 18 turns; round 10: 0 of 18, both sides |
| Ring of the leg round the small pin, 0.31 N m a side (`legfe37.py`) | 13.3 MPa across the layers, 2.3 times safe (today 11.8, 2.5 times; wanted 2). The price of the wider hole (`legfe_new.txt`) |
| Flight (`flight37.py`) | nose first at 6.8 m/s and faster, as today; swings the same or up to 1 degree less (`flight_new.txt`) |
| Firmware tests with the new drill length | logic, 2 x 1000 random runs, web page: all pass. The 10 tests of the rover's client were skipped (it was not in the trial copy); the separate machine runs them |
| Trial of the chain `run_all38.sh` without its big steps | goes through: line threader, wires, fit test pieces, print files, sheets, run sheet, list of retired words |

**Support material, same slicer settings before and after** (`support.txt`, mm3)

| place | today | next | next, with "do not support bridges" on |
|---|---|---|---|
| inside the drill's thick end | 710, up to 27 deep | **15**, up to 3 deep | 15 |
| inside the arm's motor tube | 146 | 120 | **0** |
| hole of the leg motor | 938, up to the ceiling | 842, up to the ceiling | **476, ends 10 below the ceiling** |
| camera hole | 287 | 287 | 273 |

So switch on "Don't support bridges" for the black parts. The raised ceilings may then sag a little: nothing touches them.

**Not run yet, only in the full chain on the separate machine** (`APPLY.md`): the CAD with STEP files, parts against each other in 1 degree steps, `calc37.py` (stress in the full model), `walls37.py`, `edges37.py`, `stepcheck37.py`, the full `launcher_fit.py`, the righting simulation (one try run only), slicing of the whole plates, the viewer pictures.

## 6 Risks and what is open

- The soil numbers rest on one torque formula and on 67 % of a stall torque from a data sheet. The first drill test in real ground decides. The old drills run free in the new body (0 of 18 turns), so both can be tried on the same day.
- **Do not put the new drills on today's plastic body.** They are 4 longer and hit its corner in 14 of 18 turns, and still in 12 of 18 (0.75 mm3) when it is filed as the sheet shows.
- The thin thread carries less soil up. In wet clay a thin thread can clog and just turn. Not calculated.
- The point ends 3.4 mm before the dart's tail end (today 7.4). It is sharp: keep fingers away when the dart is loaded.
- The wall over the wire's groove in the drill is 0.55 to 0.6, as today. It cannot grow without a thicker drill end or a thinner arm tube.
- Not run yet: see the end of section 5.
- `CHAIN.patch` changes the drill length in the firmware's tests and simulator (102.6 to 106.6). The firmware itself does not use the length.

## 7 Left out on purpose

- 60 degree arms, 7 mm longer drills, thinner core, other pitch: see 2.
- Small ridges under the ceilings of the leg motor's hole: tried, sliced, hardly less support. The raised ceiling is there instead.
- A roof in the deep insert hole beside the camera: it would collide with the screw's end. Tell the slicer "no support" for that hole.
- Wrong way round: looked at every pair. Arms, caps and covers only fit one way. The two drills can be swapped by mistake; they carry one and two dimples. The upper tray can be turned over; its marks show the right side.

## Files

- `APPLY.md`: the steps, one by one
- `CANDIDATE.patch`: the CAD, against `kedge/kedge_v37.py`
- `CHAIN.patch`: `flight37.py`, `entry37.py`, `legfe37.py` can read and write other folders (without arguments they do what they did), and the drill length in the firmware's tests
- `run_all38.sh`: the whole chain with its own folders
- `checks/`: the small scripts; the .txt files beside them are their results; `run_checks.sh` runs them again
- `soil/`: `reach_and_hold.py` (uses the soil model in `kedge/soil/`) and its results
- `pics/`: before and after, same view
