# The desk model of GrappStar

A small static model to hold in the hand: the launcher with the dart on its rail, on a piece of rover deck with the name on the front edge. **It throws nothing: no spring, no motor, nothing under tension.** The springs you see are ribbed bars.

**Nothing of it is printed yet.** The files are checked by the program that draws them, not on a printer.

![the model](pictures/hero.png)

## What moves

- The dart lifts off the rail (a small pin holds it).
- Both drills swing out, 90 degrees.
- The leg on its back unfolds, 60 degrees.
- The rail tilts and clicks softly at 24, 38 and 50 degrees.

## Size and scale

About 1 : 3, dart and launcher alike, so the dart sits on the rail as in real life. About 136 x 69 x 120 mm. The dart is about 55 mm long.

## The 12 parts

| Plate file | Parts |
|---|---|
| `plate_black.3mf` | deck with wheels, dart body, axle pin, leg |
| `plate_grey.3mf` | rail with the two springs, motor |
| `plate_blue.3mf` | A-frame, gear train (the pivot pin is one piece with it) |
| `plate_orange.3mf` | letters, nose, left drill, right drill |

Light grey, black, blue and orange (#E8622C) PLA. The same parts one by one are in `stl/`, each already lying the way it prints.

![exploded](pictures/exploded.png)

## Printing

Bambu X2D (256 mm bed), PLA, 0.4 mm nozzle, 0.2 mm layers, 2 walls, 12 % infill, **no supports**. A brim for the two drills and the pin.

About **72 g** and, at a guess, **3 hours** for all four plates. Both are estimates from the shapes: nothing was sliced. Let the slicer say before you start.

A few roofs are bridged without support: the dart's groove in the rail (it lies face down), and the small holes that lie flat.

![the plates](pictures/plates.png)

## Putting it together, no glue

1. Press the letters into the front edge of the deck.
2. Set the A-frame into its seat on the deck until both pegs click.
3. Push the motor's foot into its square hole.
4. Put the rail between the two sides of the A-frame. Push the pin of the gear train through side, rail and side until its split end clicks. The small second pin goes into the hole beside it.
5. Dart: push the nose into the body. Put the leg into the slot on the back, one drill on each side, and push the axle pin through left drill, body, leg and into the right drill, where it sits tight.
6. Set the dart into the groove of the rail.

Parts that slide or slot have 0.25 mm of room on each side. Meant to be tight: the axle in the right drill, the pegs under the A-frame, the barbs of nose and pivot pin, the tilt clicks. The hinges are made snug (0.08 to 0.12 mm), so that drills and leg stay where you put them.

**The weakest place** is the split end of the pivot pin: it is printed upright, so its layers lie across it. Push it in straight, once. If it breaks off, the pin still holds by friction.

**If something does not fit:** printers differ. Print the dart first (black and orange, small). Too tight: scale the hole part up by 1 %, or open the hole with a 3 mm drill bit. Too loose: scale the pin by 101 %.

## What the program checks

`check.json`, written by `make.py`:

- all 12 parts are closed, each one body;
- no two parts overlap, at tilt 24, 38 and 50 degrees, except the two meant press fits above;
- drills and leg swing without touching the body (0.2 mm³ at the leg's very end);
- the centre of mass lies over the deck, 27 mm from the nearest edge: it stands firmly.

Walls are at least 1.2 mm by design (the tips of the gear teeth, about 0.8 mm wide, are not walls). This is not checked by the program.

## Run it again

    pip install manifold3d trimesh numpy scipy lxml networkx
    python make.py                                    # checks, stl/, plate_*.3mf
    python make.py --dump parts.npz                   # then, with a Python that has Blender (bpy):
    python render.py parts.npz hero exploded plates   # pictures/

Shapes follow the dart in `kedge/` and the launcher in `base/`, much simplified and drawn new in `make.py`.
