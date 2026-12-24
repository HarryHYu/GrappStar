# The hand winch: is it worth printing, and the new parts

24 December 2026, second edition. **Nothing is printed.** MEASURED = in the print files, CALCULATED, GUESSED as marked. The first look, on the old parts, stands below from "First look" on.

## Is it better than a stick? For the sand morning, no

A line round an upright stick, turned with a second stick (a Spanish windlass), pulls a cart just as well. 5 kg on the line, 40 cm of way:

| | Winch, long crank | Winch on the cart, short crank | **Two sticks** | Pull by hand with the luggage scale |
|---|---|---|---|---|
| Force of the hand | 11 N | 20 N | 2 to 3 N, but the other hand holds the upright stick against 50 N | 50 N |
| Turns | 3 | 3 | 5 | none |
| **Printing** | **11 h** | 11 h + 2 h, and the cart | **0** | 0 |
| Setting up (GUESSED) | 1 h of building | the same | 5 minutes | 1 minute |
| Risk | crank hits the knuckles, 0.3 to 0.7 J | the same | the lever swings back with the same energy at a longer arm: face away, never let go | person leans back and falls |

**The stick wins, and for measuring the plain pull with the scale wins over both.** The winch is worth its 11 hours only because the launcher needs it: it tries the clutch, the drum and every gap before the long plates. One line in BOOK_1, page 5, says so.

## New parts (D70): the wrong way is gone

| | Before | Now | Tried on the new files |
|---|---|---|---|
| **P1** | the crank's screw met the hole in 2 of 6 positions | a hole in each of the shaft's six sides | fits in 6 of 6 |
| **P2** | nothing held the crank on without its screw | **a springy tongue on the crank, 2.2 mm thick, 12 mm tall, clicks into a groove round the shaft.** It holds by shape, not by a tight fit. Off: pull its round end aside. It also puts the two screw holes in line | pulled outward it stands behind an edge 0.85 mm high. On: about 30 to 40 N of push. Bending 25 to 33 MPa of 40 |
| **P3** | the collar went in the wrong way round | its smooth end is closed down to a ring: the coarse screw comes in only from the side with the teeth | the wrong way round the shaft stops about 14 mm short: it cannot go on |
| **P4** | round plate 0.20 mm of room, the first to jam | 0.30 mm | goes in with holes 0.3 too small and shafts 0.1 a side too thick |

- **Building order again** with the new shapes: every step free, smallest gap on the way as before. The project's own building check: 236 checks OK.
- **Holes 0.3 too small, shaft 0.1 a side too thick as well:** now all nine joints go in.
- **5 kg:** the shaft is thinnest in the new groove (14.5 mm): 5 of 15 MPa across the layers with a sharp edge counted in, factor 2.9. That is the new weakest place, and enough. Collar's teeth factor 9. The coarse screw now has 10 mm of collar on it when the drum is free (was 18) and 15 when it winds: factor over 20.
- **Print files made again with the real slicer** (Bambu Studio 2.9.2.65), no warnings: 11a 4 h 23, 146 g; 11b 6 h 42, 219 g. All other files of the student's folder are untouched.
- **The black pair too:** winch shaft and collar in `5_launcher_strong_parts_PPACF_b_tall_parts` are the same two parts, so that file was made again as well. Nothing else in it changed.
- **BOOK_1:** pages 4, 5 and 7 have new pictures and words.

**What you should know:**
- **On the launcher's extension the tongue stays bent** (0.95 mm, 27 MPa), because the extension has no groove. It will get a little tired there. The screw holds the crank on, as before.
  **A groove in the extension was asked for and is not done, because it is worse than the fault.** On the winch the crank carries 1.2 N m, on the launcher with three springs 4.0 N m (36 N at the handle). CALCULATED, twist across the layers, 15 MPa: six sides as today factor 2.1; groove all round 1.3; pockets in two flats 1.3; one pocket 1.4, all before the sharp edge is counted. If the extension breaks, the springs are drawn and fall back onto the backstop. A tired tongue only means printing a new crank. Repair: BOOK_1 says "crank off when you put it away".
- **The tongue is the one new thing that can break,** if somebody bends its end by force. Then the screw still holds the crank.
- The model outputs in `base/out/d51` (assembly page, STEP files, audit) still show the old winch: `run_all.sh d51` has to run on the other machine.
- **The short crank of `winch_rescue`** has no tongue, and its drawing stands 2 mm too far in for the shaft's holes. Its team knows.

---

# First look, on the old parts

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

## 5. Faults of the parts

P1 to P4 were found here. They are repaired, see the top.

## Not checked
Friction of the soft fingers in real life, the knot, creep, the drive gear with a real bearing, screws biting in printed holes.
