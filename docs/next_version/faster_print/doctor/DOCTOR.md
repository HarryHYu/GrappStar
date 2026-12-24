# Print doctor for the launcher

The page for the student is [PRINT_DOCTOR.pdf](PRINT_DOCTOR.pdf). This is what stands behind it. Everything is CALCULATED from the real Bambu Studio's own slices (`doctor.py`, `doctor.json`). Nothing has been printed.

## What was found

- **Nothing falls over easily.** 3 N at the nozzle move the top of the wide fork by 0.11 mm and the 14 cm winch shaft by 0.08 mm. All other launcher parts stay under 0.05 mm. The garden plate's drill had 0.6.
- **The danger is what a stop costs.** At half time of the black plate (10.9 of 21.8 hours) only the four pins and two keys are whole. On the front rail plate at half time (7.4 of 14.8 hours) nothing is whole.
- **Lifting corners.** Not calculated, only ranked by length, solid height and area on the bed. Assumed shrinking: PLA 0.3 %, black PPA-CF 0.5 % (GUESSED). Worst first: the black sled (lattice, 20 cm across, only 18 cm2 on the bed), the big deck tile (24 x 23 cm, solid, 9 mm from the edge of the bed, so no room for a brim), the two side plates (24 cm, no brim), the gear stand.
- **First layer.** The line is 0.5 mm wide in every file. Smallest feet: the two bearing keys, 23 mm2 each, about ten lines wide, held by an 8 mm brim.
- **Supports:** none on any launcher plate.

## Which plates were cut

The table `CUT` in `base/tools/ready_to_print.py` cuts six plates into 14 prints, in [base/print_sets/ready](../../../../base/print_sets/ready). The long plates lie in the folder `long_plates_only_if_you_want` there; which file came from which: [OLD_AND_NEW_NAMES.md](../../../../base/print_sets/ready/OLD_AND_NEW_NAMES.md). **Every part keeps its place on the bed and its shape,** so nothing new can touch and the pictures in the books stay true. All 14 pass the project's strict check with no fault.

| Plate | Before | After | Longest single print |
|---|---|---|---|
| Winch (by hand 1) | 10 h 48 | 2 prints, 10 h 59 | 6 h 37 |
| Front rail (by hand 5) | 14 h 47 | 3 prints, 15 h 45 | 8 h 46 |
| Big gear and sled (by hand 6) | 10 h 36 | 2 prints, 10 h 40 | 6 h 17 |
| Rear rail (by hand 7) | 12 h 45 | 2 prints, 12 h 50 | 7 h 10 |
| Motor side 4 | 9 h 28 | 2 prints, 9 h 34 | 4 h 56 |
| **Black plate** | **21 h 48** | 3 prints, 22 h 23 | **10 h 28** |

**The black plate gains most.** The parts for the motor (120 g, 5 h 41) are not needed before the first spring: BOOK_3 names the others. So they can wait until the motor side is tried in PLA.

**Not cut:** by hand 2 is one single piece. By hand 3 and 4 and motor side 1 to 3 are one big piece and a few small ones, all under 9 hours: a cut saves nothing.

These cuts replace the plates F1, F2 and F3 of [FASTER.md](../FASTER.md). F1 is the same print as 7a. BOOK_1, BOOK_3, HOW_TO_BUILD_2, HOW_TO_OPEN_AND_PRINT, START_HERE and TODAY_2 name the smaller prints.

## Plan for the dart's black plate of round 11 (no files, it still waits)

**Done on 24 December 2026, in three prints:** leg with the tiny pieces, small parts, body last. Files and order: [WHICH_BLACK_DART](../../../../kedge/round11/WHICH_BLACK_DART.md). Point 2 (a brim for the tiny pieces) is not done: a brim leaves an edge just where they must slide in. Watch their first layers, two of the four are spares.

Read from the round 10 plate (334 minutes, 81 g), the shapes of round 11 are not released.

1. **Two prints: the small pieces first (about 30 g without rims), then the frame alone (45 g).** Today the frame is the last to finish and has 7.6 of its 45 g at half time, while 9 of the 16 pieces are whole. In the small print the fit of the couplers on the motors can be tried before the frame is printed.
2. **The four tiny couplers need a brim.** They stand on 17 mm2 each, 2.8 mm wide, and have none today. The two motor couplers (86 mm2, 4.8 mm wide) too.
3. **The frame stands on three feet, one of only 2 mm2,** and is 116 mm long on a strip of 5.6 mm. The supports take the place of 70 % of its brim. For round 11: a wider foot in the drawing, or a brim of its own under the supports. Look at both ends after one hour.
4. **Supports:** 4.7 g on the frame, 0.2 to 0.3 g on the leg and on each drill leg. Break them off within two hours, gloves and glasses on, pull sideways.
5. The righting leg is 116 mm long on a foot of 4 mm: it can lift at the ends. Keep its 8 mm brim.

## Not checked

A real print. How far a corner really lifts. Whether the student's printer can skip a single piece. How long the black roll stays dry in a closed box.
