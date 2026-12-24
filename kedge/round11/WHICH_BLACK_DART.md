# Which parts of the dart must be black?

24 December 2026. Everything is CALCULATED, nothing was printed or loaded. Same strict numbers as the launcher team: plain plastic at 100 % holds 35 MPa along the layers, 15 across, 7.5 when layers slide on each other. We ask 1.5 times. Sums: `which_black.py`, results in `checks/which_black.txt`.

**Answer: nothing changes, the dart stays black. But print it in three goes, not one: then a wrong size costs 8 g, not 81.** Three parts would hold in plain plastic by the numbers (about 9 g together). That is not worth a mixed dart: the black roll has 275 g to spare.

## Part by part

"Times" = how many times stronger the plain part is than it must be.

| Part | Black, g | Rope, 4 kg in the ground | Hard landing | Warm shed, 35 degrees | Plain? | When it breaks, whose hand is near? |
|---|---|---|---|---|---|---|
| **Body** | 50 | rope's post 2.4. **At the 8 kg test: 1.18** | nose on a lawn **1.35**, flank on a dug bed **0.5** | holds the battery cells | **No** | 8 kg test: the hand that holds the body. Landing: nobody, but the next hand picks up cracked cells |
| **Arms** | 9 | 2.3, **one drill alone 1.16** | not summed | **the drill's motor sits inside: up to 45 degrees warmer after 150 s of drilling** | **No** | nobody, all stand 2 m to the side |
| **Drills** | 13 | **1.5 to 1.9, one alone 1.1 to 1.4** (new, stronger drill; the printed one 0.75 to 1.15) | black holds | the same motor | **No** | the same. The dart then flies back |
| **Leg** | 5 | no load | rocks back on it: **0.8.** Motor alone: 3.3 | brief | **No** | nobody. The dart stays lying |
| **Six-sided pieces** | 0.6 | no load | **0.3 to 0.5** (black 0.8 to 1.2, made to give first) | brief | **No** | nobody |
| **Round shafts** | 3 | 11 | **twist 0.86** | near the arm motor | **No** | nobody |
| **Lower tray** | 3 | no load | 2.7 | lies on the battery cells, boards on top | **No, cells** | the hand that opens the dart |
| **Upper tray** | 3 | no load | 3.1 | **carries the video sender, nobody has measured how warm it gets** | **No, heat** | nobody |
| **Tail cover** | 4 | no load | 5 | nothing warm on it | could be. But a plain one is the mark for "TEST, never a cell" | nobody |
| **Hinge caps** | 2.5 | 8 | 8, pressed only, bending not summed | far from the boards | could be | nobody |
| **Holder of the leg motor** | 2.5 | no load | 3.3 | motor runs only for seconds | could be | nobody |

- **Heat.** Plain plastic gets soft from about 45 degrees and is soft at 55 to 60. In a shed of 35 degrees only 10 are left, in the sun or in a car nothing. That alone speaks against a plain dart in January.
- **The rule stays: never a battery cell in a plain body.** Even a perfect number would not change it.
- **The black numbers count only with good layers.** So the small black piece and the peel test come first, as before.

## Three goes instead of one

New black parts fit into the plain dart that is already printed, and old ones into the new body: measured in the drawings, all 14 kinds, both ways. So the plain dart is the gauge.

| Go | Parts | Grams | Printer | What it tells |
|---|---|---|---|---|
| 1 | leg, four six-sided pieces, two round shafts | **8.4** | 0 h 51 | Does a black piece go into the black leg by thumb? Do black shafts turn in the plain dart? |
| 2 | arms, caps, trays, tail cover, motor holder | 23.0 | 1 h 43 | Do they go into the plain body? |
| 3 | body | 49.7 | 3 h 34 | |
| | together | 81.1 | 6 h 08, in one go 5 h 33 | about 6 g more for two more starts (GUESSED) |

**Three ready files** in `pack_v39/WAIT_for_the_five_sizes/ready`, with all settings inside, opened and sliced in the real Bambu Studio: `round11_black_1_leg_and_small_pieces`, `round11_black_2_arms_caps_trays`, and in a folder of its own, `LAST_only_when_1_and_2_fit`, `round11_black_3_LAST_the_body`. The old file with everything on one plate is now only the source of the shapes (`source_shapes_do_not_print`).
**One go does not fit? Stop, send the size.** The numbers in the drawing are changed before go 3, so the body is printed once.
**Dry the roll again** if more than a day lies between two goes.

Plain plastic can not answer this: black comes out a little different in size. So the try must be black, only small.

## If the five sizes never come

The sizes change some black parts and not others (from the drawing's own table, `fits_from_test.py`).

| Black parts | Which size do they need? | Print without it? | If it does not fit |
|---|---|---|---|
| **1. Drills** | none | **yes** | |
| **2. Round shafts and six-sided pieces** | none, they are what is measured | **yes** | they show by themselves what is wrong |
| **3. Tail cover and upper tray** | none | **yes** | file the edge |
| Arms, hinge caps, motor holder | round shaft | after go 1: shaft turns in the plain dart, then yes | hole too tight: sandpaper round a pencil |
| Lower tray | tray and body | the plain one went in by thumb: yes | file the edge |
| **Not: leg** | how much was filed out of its hole | **no,** only as go 1, as a try of 5 g | too tight: file. **Too wide can not be repaired,** the piece slips |
| **Not: body** | all of them | **no** | 50 g and 3 h 34. Every other part must fit into it |

**No caliper is no reason to wait for ever.** "Went in by thumb", "stiff" or "filed" for each of the five is enough (`WHEN_THE_FIVE_SIZES_COME.md`, part 1).

## What these sums can not say

The landing numbers are the worst corner on a coarse grid, the ground's hardness and the heat of motors and video sender are guessed or summed. Trays: a simple bar with half of it cut away. Nobody has tried any of it.
