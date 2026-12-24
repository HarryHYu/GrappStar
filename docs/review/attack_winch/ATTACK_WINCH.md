# The hand winch, built on paper before it is printed

24 December 2026. Print files 11a and 11b, BOOK_1 pages 4 to 7, winch test sheet. MEASURED = in the print meshes, CALCULATED, GUESSED as marked. **Nothing is printed.** The files hold the same shapes as the drawing (MEASURED, 9 of 9).

## What it needs that may not be in the house

| For | Needed | In hand? |
|---|---|---|
| The winch itself | **4 screws M3 x 8** (round plate 1, soft fingers 2, crank 1). No insert, no nut, no steel bearing | yes |
| | The two soft fingers: file **09, soft roll**. Without them a finger on the collar does the same | print first |
| | 1 mm line, vaseline, hex key for M3 | yes, as far as the papers say |
| Bottle test, page 7 | **2 wood screws 3 x 20, a board 18 mm thick and 12 cm wide or wider**, heavy books, 2 litre bottle | **wood screws are not on his list of parts. Ask.** No? Strong string through the two holes and round the board (an older sheet of the repo says so, now also in the book), or leave the bottle test out: pull 1 of the winch sheet shows the same |
| Pull on the cart | 7 more screws M3 x 8, foot and short crank (1 h 55), the cart | 11 screws in all |

**Not needed for the hand winch:** the drive gear, both small keys, the steel bearings, and so also **file 10**. It decides about the launcher, not about the winch.

## Answers

1. **Does it go together in the book's order? Yes.** Every piece gets past the others, with fingers and a straight key at every screw.
2. **Bad print, holes 0.3 mm too small: everything still goes in.** If shafts are 0.1 mm a side too thick as well, **the round plate jams first**, in the big wall.
3. **5 kg on the line:** the plastic takes it at least 9 times over, 3 times if only one of six teeth carries. **First to give is not the winch: the crank slides off** if its screw is missing, and **the two wood screws** (129 N each).
4. **One real fault in the book, repaired:** it let him lift a 2 litre bottle with a crank that nothing holds on. The screw for it was drawn, but first named on page 17.

## 1. Step by step (MEASURED)

| Step | Way | Smallest gap | Watch |
|---|---|---|---|
| Fingers onto the front wall | frame empty, key straight from behind | 120 mm of room for the key | turned round they do not sit, a rib stops them |
| Drum and collar in, from above or behind | free | 0.5 mm to the rib, 3 mm if held 3 mm toward the round opening | with the soft fingers in place they bend them by about 2 mm |
| Shaft through the big opening | free, half a turn into the collar | 0.25 mm | **the drum hangs loose: 0.6 mm too low and the shaft stops.** Lift it |
| Round plate, peg, 1 screw | free | 0.20 mm | only one angle, not turned over: safe |
| Crank | free | 0.3 mm, 17 mm past the frame | **no stop on the six sides. Its screw meets the shaft's hole in 2 of 6 positions** |
| 2 wood screws | a thin screwdriver, shank up to 6 mm | the soft finger blocks an 8 mm one | from behind, under the shaft |

**What goes in the wrong way round?** Only the **collar**: it fits with its teeth away from the drum, and the winch then never takes the drum along. He notices it at test 2, not at the end. The book now says it before. Drum, plate and fingers do not go in wrongly.

## 2. Bad print

| Joint | Room on each side | Hole 0.3 too small | And the shaft 0.1 a side too thick |
|---|---|---|---|
| **Round plate in the big wall** | **0.20** | goes in | **jams** |
| Shaft in both walls, in the round plate; collar's screw | 0.25 (screw 0.27) | goes in | goes in, stiff |
| Drum on the shaft, crank on the six sides | 0.30 | goes in | goes in |

- **First layer 0.3 too wide** (0.15 a side) counts only at the lower edge, where the book has him cut round with the knife (red edges). Not cut, on top of a small hole: the round plate and the shaft in it jam at that edge.
- **What he does:** knife round the red edge, 2 minutes. Still tight: turn the two parts in each other, 5 minutes. Still: the book's setting (contour -0.05, hole 0.05) and print **only the round plate** again, about 20 minutes, 8 g. The others alone, by weight: collar 50 minutes, drum 70, crank and shaft 2 hours each (GUESSED from grams). **The frame is the dear one, about 3 h 45:** never file it, reprint the plate instead.
- **Steel bearing** (outer ring 47 mm, the maker's tolerance makes it thinner by about 0.01, from memory): sits only in the drive gear. Seat 47.3, so a hole 0.3 too small leaves nothing: **that is where the plate jams first of all, but the hand winch does not use it.**

## 3. Pull of 5 kg (CALCULATED, `evidence/sums.py`)

| | |
|---|---|
| Hand on the crank | 11 N on the long one, 20 N on the short one. For the bottle 4 N |
| Collar's teeth, across the layers | 1.8 MPa of 15 with three carrying, 5.3 with one |
| Shaft, twist across the layers | 0.8 MPa, factor 11 |
| Frame on the board | the line runs 45 mm above the board's edge, the screws sit 8.5 mm below it. **129 N on each wood screw, 51 N with the bottle.** In end grain a small screw holds 100 to 250 N (GUESSED) |
| Frame on the cart's foot | 27 N on each screw: the line runs low there. Fine |
| Crank without its screw | nothing holds it once the line is slack |

**So: on the board never more than the bottle. 5 kg only on the foot.**

## 4. The book as a stranger reads it

**Pictures that do not match: 3 of 7** on pages 4 to 7. Page 4, both: they still show one plate, it is now two files with another layout, the parts are the same. Page 5: the crank is drawn 5 degrees off the six sides. Not redrawn, nobody gets lost by them.

**Repaired in the book** (`base/tools/book_of_plates.py`, printed again, still 19 pages): crank's screw before the bottle, and off again for plate 3; collar the right way round; lift the drum; wood screws go through the two-hole wall into the **end** of the board (only the picture said so); glove only on the hand that guides the line, as on the winch sheet; names 11a, 11b and 09 of the student's folder.

## 5. Faults of the parts, for a decision. No part was changed

| | Part | Size | Proposal |
|---|---|---|---|
| P1 | Hand crank | one screw hole, fits in 2 of 6 positions | hole through both sides of the hub, or an arrow on hub and shaft |
| P2 | Hand crank | no stop: slides on past its hole | lip of 1 mm at the outer face, so the holes meet by themselves |
| P3 | Collar | goes in the wrong way round | raised word DRUM, 0.6 mm, on the toothed side |
| P4 | Round plate | 0.20 a side in the wall, tightest joint | ring 0.1 thinner in diameter |

None of them has to wait for the print. P1 and P3 are cured by the words.

## Not checked
Friction of the soft fingers in real life, the knot, creep, the drive gear with a real bearing, screws biting in printed holes.
