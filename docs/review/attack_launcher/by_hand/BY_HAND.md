# The launcher, built by hand once in the head

24 December 2026. In the order of BOOK_1 (pages 4 to 19), then BOOK_3 up to the first spring pin. No motor side. **MEASURED** = in the drawing's solids; the files of plates 1 to 8 hold the same solids (27 parts compared, volumes agree to 0.03 %). **CALCULATED** = own sum. **GUESSED** = judgement. Nothing was printed or built. Script `by_hand.py`, all lines in `out.txt`.

**Answer.** It can be built. Every part is on a plate that is printed by then, every screw is reached with the hex key, and no part had to change for that. But at five places the page did not say what the hands must do. All five are sentences, now in the books.

## What was wrong, worst first

| | Where | What happens | Repair |
|---|---|---|---|
| **1 MUST** | BOOK_1 p. 5, 8, 9; BOOK_3 p. 2 | **The steel bearing does not come out of the big gear.** Its pocket is closed behind: the only hole is as wide as the bearing's own hole (radius 10 mm), so no thumb or tool pushes on the steel (MEASURED, before the change below). No page said which side goes in, so one try in two is wrong, and then p. 9 said only "Bearing out". For BOOK_3 it has to come out in any case: the black key sits behind it. BOOK_3 did not mention that | p. 5 and 8: turn the inner ring **in the hand first**, the side that grips the right way looks at you. p. 9: push it out with a pencil through two new holes in the gear's back (last part of this report). BOOK_3: a step of its own, with a pencil cross on the steel. The drive gear is easy: its hole is 38 mm wide |
| **2 MUST** | p. 13 build 1, p. 17 build 2 | **The left plate does not pass over the crank or the extension** (MEASURED: they hit at 54 and 38 mm). Both are still on from the test before, no page said "off". On p. 17 the sled is still in the rail too, and the front rail does not go in past it (28 mm) | "Crank and extension off" and "Crank, extension and sled off first" |
| **3 MUST** | p. 15 build 2 and 6, p. 17 | **"Two equal piles of books": how high?** The drive gear comes up from below and passes 85 mm above the table: a higher pile on the left is in its way. On the right the sleeve comes in at 141 mm. And the left pile stands where the foot of the left plate has to go. Without it the plate with its gears falls to the left: its weight is 22 mm outside its foot (all MEASURED) | right up to 14 cm, left only 8 cm; left pile away just before the left plate; "the helper now holds the plate too, it falls to the left". The extra pile on p. 17: 27 cm high, right in front (the rail's underside is at 275 mm there) |
| **4 SHOULD** | BOOK_3, first spring, step 2 | **A spring pin also goes in upside down** (0 mm³ in the way). Its screw hole is blind, 2 mm of plastic close it below: then the screw from above finds no hole, with a spring already pulled over the pin | "the small hole in the pin looking up" |
| **5 SHOULD** | p. 7 build 2 | **A soft finger can be screwed on lying on its side** (1 to 3 mm³ in the way, soft plastic gives). Then it hardly rubs or does not rub at all. Upside down it can't be screwed on | "foot at the bottom, long side up" |
| 6 SHOULD | p. 7 test 3 | The crank goes 85 mm below the table top. "Crank past the side" did not say of what | "past the table's edge (it needs 9 cm below)" |
| 7 NICE | p. 17 build 6 | No finger reaches the right winch screw, the key does (turns 110 degrees) | "stuck on the hex key" |
| 8 NICE | p. 7 build 1; p. 3 | Shaft out: only without the crank. Heavy books are needed from plate 2 on, the list said plate 6 | both said |

## Screws and inserts

| | screws M3 x 8 | inserts |
|---|---|---|
| BOOK_1, by page 5, 7, 15, 17, 19 | 1 + 2 + 6 + 14 + 2 = **25** | 4 + 6 + 2 = **12** |
| BOOK_3: four pins, black yoke | 4 | 4 |
| **launcher by hand** | **29** | **16** |
| whole base with the motor, all inserts new | 57 | 27 |
| dart with its fit test, all new (from its own sheets) | 5 | 13 |

**27 + 13 = 40: exactly his 40, not one spare**, if he takes a new insert each time. The base alone gives 7 back when he pulls them out of the plain yoke and the plain motor cover. BOOK_3 left him the choice; it now says: pull them out first, new ones only when that fails. No other screw than M3 x 8 is used, apart from the wood screws for the boards.

## What I attacked and did not break

- Ways in: all that pages 5 to 19 ask for and the four spring pins are free, among them the front rail from above with the gears and rings in, sled from the front (p. 15) and from the rear with yoke and bumpers (p. 17), winch with both blocks, feet under the bridges with the crank on.
- Screws: all 29, some of them twice. The head gets to its seat, 3.7 to 5.0 mm bite, no tip hits the ground, the key turns at least 60 degrees in one go.
- Wood screws on p. 7: a screwdriver up to 6 mm thick reaches both, winch complete. **A bit in a thick holder (11 mm) does not.** The holes sit 9.5 mm above the table: a board 18 mm thick is right.
- Standing without deck: page 15 finished 36 mm inside its feet; page 17 with the left plate on 12 to 16 mm (that is why the front pile stays), with the winch 30 to 43 mm.
- Extension with its ends exchanged: 1495 mm³ in the way, can't. Side plates, rings, sled, gears, yoke, rails: tried in `../wrong_way/`, not again.

## Not checked

Whether the pencil is strong enough when the seat is printed too tight (GUESSED: yes, the drawn gap is 0.15 mm on each side). Real hands, real books, warped plates. The fit of the marks on the black parts was checked in an earlier job.

## The one part that changed afterwards: two holes in the back of the big gear

Decided by the lead session after the first version of this report. Two straight round holes, 8.5 mm wide, 38 mm apart, a quarter turn away from the key. **A pencil (7 to 8 mm) passes** and presses on the outer steel ring (MEASURED: 19 to 24 mm² of pencil on steel). Not an M3 x 8 on a stick: too thin, it slips. Wall round each hole at least 4.4 mm (MEASURED). They stand upright on the plate, so no support. The gear stays plain PLA.

**Strength, CALCULATED** (`gear_holes.py`, small cubes, with and without holes, three places of the sled's tooth):

| Load | round the holes, without | with | rest of web and hub |
|---|---|---|---|
| motor pulls until both filament fuses snap: 10.2 N m on the main shaft, 15.7 on this gear. The motor's guessed stall is 6 | 2.6 MPa | 2.7 MPa | 5.5 MPa |
| sled falls back hard: 426 N on one tooth, the limit of this brake | 4.5 MPa | **5.2 MPa** | 6.1 MPa |

To spare round the holes, for many pulls: PLA (15 MPa) **2.9 times**, badly dried black (16.7) 3.2 times; pull across the layers 1.2 MPa, 6 times. For one single pull 7.7 times. The wish was 2.5. The gear's weakest place stays its teeth: 25 to 32 MPa in the same hit (`../ATTACK_FIX.md`), the holes do not change that. No model of the slots between print lines; the allowed values are those of `base/spec/D51.md`, a third off for badly dried black.

After the change: build check 236 of 236, this walk again with the same result.
