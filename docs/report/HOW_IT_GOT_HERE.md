# How the machine got here

What was tried, what was wrong, and what changed because of it. State of 23 December 2026. No complete machine exists, nothing of the present design has been fired, and no drill has been in soil.

An AI tool (Claude) did much of the drawing, the programs, the sums and the checking. One student set the goals and rules, measured the parts, printed what was real and tried how it fits, and made the design calls. Reviews were mostly further runs of the same AI tool, which can share its blind spots: the two motors of step 11 passed several checks.

Dates are git's (UTC). The project's own papers use Sydney time and can say one day later. Dart versions before 29 are not in the repository, and 29 to 31 arrived in git together on 3 November (their notes say 1 and 2 November). Commit numbers are given as proof.

How we know, for each step:

- **Real plastic:** seen on a printed part.
- **Real measurement:** read off a bought part.
- **Calculation:** a sum, a simulation or a check of the drawing. Not tried.
- **Choice:** a design decision, not forced by a test.

## The steps

| # | Date | What we had | What showed the problem | What changed | Kind | Proof |
|---|---|---|---|---|---|---|
| 1 | 3 Nov | Dart versions 29 to 31: two drills on arms at the sides, a kicking leg on top. Motors had run on a breadboard | Starting point | | Choice | `kedge/CLAUDE.md`, a49cc435 |
| 2 | 7 Nov | Drills swinging sideways into the ground | A sum: sweeping them needs 0.56 N m in dry sand and 3.8 N m in moist loam, the motor gives 0.21 | Version 32: a motor inside each drill, the leg on the middle line, the rope on a tail boom | Calculation | `kedge/DART_V31_NOTES.md`, 9f9e2703 |
| 3 | 7 Nov | Version 32: thick drills | Estimate: unscrewing them again needed more than the motor has (margin 0.78) | Version 33: thin tapered drills with a pointed tip (margin about 2.2, estimated) | Choice, checked by calculation | `kedge/kedge_v33.py`, 7e353bfb |
| 4 | 8 to 9 Nov | A dart that could land on its back, about 123 mm tall folded | A simulation of landing and standing up again | Version 34: a righting leg that turns it over, drills at the tail, no boom. About 42 mm tall folded | Calculation | `kedge/sim_righting/results.json`, 7c55243f, 6a6d0517 |
| 5 | 11 Nov | Version 34: the drill tips pointed forward, and the rope pulled the arms off their stops | A sum: about 0.9 N m on an arm motor that drives 0.21 | Version 35: drills turned round to rake back toward the rope, like a tent peg. The simulated hold went down a little (55 to about 49 N; both numbers are withdrawn since 23 December, see section 7 of the report), but the load moved from a small gear to solid plastic | Calculation | `kedge/V35_PROGRESS.md`, `kedge/CLAUDE.md`, 34cfac8d |
| 6 | 8 Dec | A launcher base of 197 different printed parts (202 pieces) with separate aiming and reeling | Too much to build | One motor whose direction picks the job, fixed angle, no aiming. 55 printed parts | Choice | `base/spec/D51.md`, ccae4c87 |
| 7 | 16 Dec | A dart shell in two halves | New build of the same layout | Version 36: one carbon nylon frame carries all loads, clear covers slide on, narrower | Choice | `kedge/kedge_v36.py`, ffa9b331 |
| 8 | 20 Dec | The first full size dart, printed in plain plastic | Printing and assembling it: small tabs snapped off, a motor holder printed badly and sat loose, joints barely fitted, the nose was not held, the rope pulled on a removable end cap, it was hard to open | Version 37: more play in every joint, screws instead of clicks, the rope tied to the frame itself, fit test pieces | **Real plastic** | `kedge/V36_TEST_NOTES.md`, 4128dcc7 |
| 9 | 20 Dec | Rounded drill tips, thread stopping short of the end | Looking at the printed drill: the student judged it too blunt to get into soil | Sharp 0.6 mm point, thread run down to 1.2 mm from the tip. Still not tried in soil | **Real plastic** | `kedge/V36_PROGRESS.md`, 45ae92f0 |
| 10 | 20 to 22 Dec | The new rope bar, and drills held only by their own thread | Reviews of the drawing: the rope could not be threaded round the bar, and a drill could walk off its arm once it bit | A round post with a U shaped tunnel, checked with a swept threading tool. A wire ring locks each drill | Calculation | `kedge/V37_PROGRESS.md` rounds 2 to 4, 2d159633, 39a87d16 |
| 11 | 22 Dec | Two small motors drawn a quarter turn wrong, since version 36 | Photos of the real motors beside a caliper. Neither would have fitted its printed pocket | Both motors redrawn and their pockets rebuilt, with a gauge to print first | **Real measurement** | `kedge/V37_PROGRESS.md` round 6, e2a25229 |
| 12 | 22 to 23 Dec | A 20 cm gear wheel between the launcher's main gear and winch | The student saw it in the drawing: big, wobbly, likely to break | Three equal 7 cm gears. We first wrote that this pulls 11 % harder; a review showed it pulls about 9 % less, because three gears rub | Choice, then calculation | `base/spec/DECISIONS.md` D57, D58, 5492156d, 44071bab |
| 13 | 23 Dec | Springs counted at 18.1 J, a throw of 5.8 m | A second set of sums, written without the first ones' programs: the maker's own two numbers for the spring contradict each other | 14.8 J and 4.8 m, and lower pull limits near the launcher. The springs are still not weighed | Calculation | `docs/review/second_sums.md`, 9021a970 |
| 14 | 23 Dec | A launcher program that passed its own tests | A reviewer's second model of the machine: with a sticking contact, 112 of 610 draws ended in a shot nobody had ordered | Eleven weak places closed. Same fault afterwards: 0 of 2,440 | Calculation | `docs/review/firmware_base.md`, 3ba76b4c |
| 15 | 23 Dec | Launcher shapes that had passed the collision checks | Strength and print checks: a rear leg at 38 of 40 MPa in the light print, a corner loaded more than hand sums showed, and shapes that would have started printing in thin air | Side plates solid, rounder corners, stronger bridges, the floating pieces cut or supported | Calculation | `base/spec/DECISIONS.md` D62, D63, D67, 7f40496f, a1a8966c, ae35ab21 |
| 16 | 23 Dec | A dart that passed the collision check with its drills standing still | The same check with the drills turning: the thread touches the body's rear corner in 9 of 18 turns | File a 3 mm slope on both corners (written into the building sheets) | Calculation | `kedge/drillturn37.py`, 8f69d0e0 |

## Count

Of these 16 steps, 2 came from a printed dart, 1 from measuring bought parts, 8 from calculation alone, 2 were part choice and part calculation (3 and 12), and 3 were choices.

## What this does not show

- The printed dart was version 36. The fixes of step 8 are in the drawing of version 37 and have not been proven on a print.
- Steps 2 to 4 rest on rough soil and motor numbers.
- Nothing here has been confirmed by firing, by drilling into soil or by a pull test.
