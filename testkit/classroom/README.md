# The classroom set

The whole idea on a table: **a rover pulls itself towards an anchor in sand.** A hand winch, no motor, no spring, nothing is thrown.

**Nothing of it is printed or tried yet.** The files are drawn by a program, checked by it and sliced with PrusaSlicer. All forces below are sums and guesses.

![the rover, high line](pictures/rover_high.png)

| | |
|---|---|
| For the table | [classroom_sheet.pdf](classroom_sheet.pdf), one page: "20 minutes, 4 people" |
| Rover | 12 cm long, four wheels that turn, a hand wheel with a catch (pawl), the line leaves 2 cm or 9 cm over the table |
| Anchors | round peg, screw, flat plate. Each 75 mm below the same kind of grip |
| To add at home | lunch box with 6 cm of dry sand or rice, 1 m of sewing thread, a book, a paper cup, coins, tape |

## Print

| File | Parts | Time | Grams |
|---|---|---|---|
| `plate_1_rover.3mf` | two sides, two wheel sets, winch, catch | 3 h 12 | 57 |
| `plate_2_anchors.3mf` | the three anchors | 1 h 25 | 21 |
| **both** | 9 parts | **4 h 38** | **79** |

PLA, 0.4 mm nozzle, 0.2 mm layers, 2 walls, 15 % infill, **no supports, no screws, no glue**, 3 mm outer brim. PrusaSlicer 2.7.2 gave **no warnings** (`slices.json`); Bambu Studio will show its own times.

## Put the rover together

1. Lay the side plate with the bars flat, bars up. Put the catch on the bar with the collar.
2. Press the other side plate on, all five bars, until they click.
3. Lift the catch and press the winch down into the middle slots, hand wheel outside the plate that carries the bars.
4. Press the two wheel sets up into the slots underneath.
5. Tie the thread through the hole in the drum. Turn the wheel so that the thread winds on from the top.

## Small parts

Every loose part is longer than 45 mm (the shortest: the catch, 46 mm). No screws, no small pins. A part that breaks could still make a small piece: check the set before children get it. The thread is 1 m long: watch small children with it.

## Every part

![every part](pictures/every_part.png)

![the anchors](pictures/anchors.png)

![the rover, low line](pictures/rover_low.png)

## The sums behind the sheet

- Rover about 55 g, its middle of weight about 30 mm behind the front axle.
- Wheels blocked by a book, the body turns about the front axle. The back lifts when pull x (height of the line over the axle) is more than weight x 30 mm.
- High line: about 80 mm over the axle, so **about 20 g**. Low line: under 10 mm, so **more than 150 g**. The height of the sand box changes both numbers.
- Anchors: pulled sideways in loose sand, mainly the width facing the pull counts (plate 28 mm, screw 14 mm, peg 9 mm), so we **expect** plate, screw, peg. Not tested. The table test (`docs/next_version/table_test/`) and `testkit/` go on from here with better numbers.

## Checked by the program (`check.json`)

All 9 parts closed, each one body; nothing overlaps, also with the winch turned; every loose part over 45 mm; the catch is heavier on its nose side, so it falls onto the teeth by itself.

**Not checked:** that the clicks (0.2 mm) are neither too stiff nor too loose, that the rover holds the pull, that the hand wheel is easy enough to turn.

## Run it again

    python make.py                        # check.json, stl/, the two .3mf   (manifold3d trimesh numpy scipy lxml networkx)
    python ../desk_model/slice.py $PWD/plate_1_rover.3mf $PWD/plate_2_anchors.3mf
    python make.py --dump parts.npz       # then, with a Python that has Blender:  python render.py parts.npz
    python sheet.py                       # reportlab, pillow, Liberation Sans
