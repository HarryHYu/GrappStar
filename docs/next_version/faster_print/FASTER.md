# Printing the launcher faster

> **24 December 2026, evening: the plates F1, F2 and F3 below are replaced** by the smaller prints in [base/print_sets/ready](../../../base/print_sets/ready). Why and in which order: [PRINT_DOCTOR.pdf](doctor/PRINT_DOCTOR.pdf). The hours for PLA Basic and the sums below stay.

**Before: 105 hours (72 for the by hand part, 33 for the motor side). After: 82 hours with every part still full, if your roll is Bambu PLA Basic. With any other PLA it stays 105, or 103 with one lighter part.** Hours are calculated by Bambu Studio 02.09.02.65, nothing has been printed. PLA parts only.

## What I found

**The full infill is not the main brake. The words "Generic PLA" are.** All our files say "Generic PLA", because nobody knew your roll. The program then pushes out at most 12 mm³ of plastic a second. For the printer maker's own PLA Basic it allows 21. Tell it the right roll and everything together prints 23 hours faster. No wall, no infill, no layer changes.

**Part infill helps little.** Nearly every heavy part carries a gear, a spring, a screw or the flying sled. Only the big deck tile could be lighter, and even there my sum ends just under our limit. So I do not recommend it.

**A better order brings the first test 9 hours sooner.** The deck tiles and the dummy dart are not needed for the test without springs. Three newly sorted plates let them wait.

| Plates | Now | Proposed | Proposed, PLA Basic | What changes |
|---|---|---|---|---|
| By hand 1, 6, 4, 3 | 32.8 h, 1203 g | the same | 26.6 h | nothing, use the files you have |
| By hand 7 (rear rail, red bar, dummy) | 12.8 h, 505 g | **F1** 7.2 h, 255 g | 6.0 h | the dummy moves to F3 |
| By hand 5 (front rail, yoke, small tile) | 14.8 h, 549 g | **F2** 11.6 h, 407 g | 9.6 h | the small tile moves to F3 |
| New: small tile and dummy | | **F3** 8.9 h, 392 g | 6.4 h | only the place |
| By hand 2 (big tile) | 11.5 h, 552 g | the same | 7.6 h | nothing |
| **By hand, all** | **71.9 h, 2809 g** | **72.0 h, 2809 g** | **56.1 h** | all solid |
| Motor side, 4 plates | 33.5 h, 1279 g | the same | 26.3 h | nothing |
| **All** | **105.3 h, 4.1 kg** | **105.4 h, 4.1 kg** | **82.4 h** | |
| **Until it moves by hand, without springs** | **60.4 h** | **51.5 h** | **42.1 h** | 1, 6, 4, 3, F1, F2 first |
| *Option:* big tile lighter | 11.5 h, 552 g | 9.1 h, 406 g | 6.5 h | saves 2.4 h, or 1.1 h with PLA Basic |

The second slicer, PrusaSlicer with the project's own speeds, gives 73.0 h now, and for the option 8.8 h instead of 10.2 h.

## Recommendation

1. **Look at the label of your PLA roll.** "Bambu PLA Basic": open each file as before, choose **Bambu PLA Basic** instead of Generic PLA for the filament, change nothing else. By hand plate 1 must then say about 8 h 55 instead of 10 h 40. Any other brand: leave Generic PLA.
2. **Print 1, 6, 4, 3, F1, F2.** Test without springs. Then F3 and by hand 2. The dummy must be there before the first shot and weigh 255 g.

## Is it still strong enough?

**The other roll setting.** Shapes and infill stay. The maker's data sheet gives 39 MPa along and 35 MPa across the layers, for full test bars printed at 200 mm a second. Our sums use 35 and 15. The faster setting prints the inside at up to about 230 mm a second, a little above that test. So do all checks of AFTER_EACH_PLATE on the first plate, above all the screw that goes in and out three times.

**The option, big deck tile** (6 walls, 30 % "cubic", 5 closed layers, solid blocks round everything that is pulled). Factor = what it holds divided by the load. We want 1.5.

| Load | Solid | Option | Light without solid blocks |
|---|---|---|---|
| Sled hits the soft rings, 512 N | 2.4 | 2.4 | 1.3 |
| Kick of the shot, front screw | 6.2 | 3.4 | |
| Fuse breaks, 249 N on each of four screws | 1.6 | **1.4** | **1.1** |

The last load is on the careful side: all four screws get the pull of the worst one. The soft inside counts with only a tenth of the strength. **Note for START_HERE:** it already allows the deck tiles lighter, without solid blocks. The last column (only the walls counted) puts that under 1.5. The older weight study had 2.2 at the bridge for nearly the same load, so two models disagree. Until somebody has settled it, use the solid tile or this option file.

**Steady pull (creep):** in a 50 N tow each of the four screws pulls 53 N, about a fifth of the last row: at most 3.5 MPa. A study of printed tough PLA saw steady creep start between 7.5 and 10 MPa in its weaker samples. The springs do not pull on the tile.

**There is no guard on this launcher.** The front rail, the side plates and the bridges on the deck catch the sled. They stay solid, and so does everything that holds the springs.

## Looked at and not recommended

| Idea | Saves | Why not |
|---|---|---|
| Both rails, 6 walls and part infill (allowed today) | 2.6 h | they catch the sled and hold springs and red bar. In the older weight study the ears fall from 2.6 to 1.6 |
| Small deck tile lighter | 0.6 h | its bridge falls from 1.54 to 1.43 |
| Side plates, stands, gears lighter | up to 10 h | the weight study has them too weak or too soft |
| Layers of 0.28 instead of 0.2 | 6 h by hand part, 0.2 h on the big tile | the flow is the limit. All gaps and teeth would need new tests |
| No plain sled, yoke, axle, sleeve | 9.7 h | they prove the fit before 22 hours of black plastic |
| Box and lid with thin walls | 1.0 h | their walls are thin already |
| Turning parts, less support | 0 h | there are no supports, and the layers lie right for the loads |

## What you have to say yes to

- [ ] My roll is Bambu PLA Basic, and I choose it in the program.
- [ ] New order, with F1, F2 and F3 instead of by hand 7 and 5.
- [ ] Only if hours or plastic are short: the lighter big tile.

Until then the solid files in `base/print_sets/ready` stay the standard.

## Checked, and not checked

- **The four new files** (folder `plates`) were opened and sliced by the real program: no warnings, every shape the same as in the ready file and only moved, all brims complete, nothing floating. In the option the 15 solid blocks really print full.
- **Not checked:** a real print; the program's window (I used its command line, so choosing the filament is described, not tried); other brands; the tile loose on a table instead of screwed down. The cube model is good to about 20 to 25 %, so 1.4 and 1.6 are close together.
- Every part with load and class: `sums/PARTS.md`. Read for this: [data sheet of PLA Basic](https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf), [creep of printed tough PLA](https://acris.aalto.fi/ws/portalfiles/portal/128779050/s11665-023-08278-6.pdf).
