# The desk model of GrappStar

A small static model to hold in the hand: the launcher with the dart on its rail, on a piece of rover deck with the name on the front edge. **It throws nothing: no spring, no motor, nothing under tension.** The springs you see are ribbed bars.

**Nothing of it is printed yet.** The files are drawn by a program, checked by it and sliced with PrusaSlicer.

![the model](pictures/hero.png)

| | |
|---|---|
| To print and put together, one page | [desk_model_sheet.pdf](desk_model_sheet.pdf) |
| Scale | about 1 : 3, dart and launcher alike. 136 x 69 x 120 mm |
| Parts | 13, and the key ring dart. (One more than the 12 first asked for: the pivot pin had to become its own part, to print lying down) |
| What moves | the dart lifts off, both drills swing down, its leg opens up, the rail tilts and clicks at 24, 38 and 50 degrees |

## Print files

| File | Parts | Time | Grams |
|---|---|---|---|
| `plate_black.3mf` | deck with wheels, dart body, axle, leg | 2 h 01 | 38 |
| `plate_blue.3mf` | frame, gear train, pivot pin | 1 h 15 | 17 |
| `plate_grey.3mf` | rail with the two springs, motor | 48 min | 16 |
| `plate_orange.3mf` | letters, nose, two drills | 19 min | 4 |
| **the four together** | | **4 h 22** | **75** |
| `plate_all_one_colour.3mf` | all 13 on one plate | 4 h 04 | 75 |
| `keyring_dart.3mf` | the give-away, one piece | 19 min | 5 |

Light grey, black, blue and orange (#E8622C) PLA. The single parts are in `stl/`, each lying the way it prints.

## What the slicer said

PrusaSlicer 2.7.2, 256 mm bed, 0.4 mm nozzle, 0.2 mm layers, 2 walls, 15 % gyroid, **no supports**, 3 mm outer brim. **No warnings on any plate** (`slices.json`). These are PrusaSlicer's times with fast, Bambu-like speeds; **Bambu Studio will give its own numbers**.

**Thin places, as really printed** (`layers.py`, `layers.json`): in drills, leg, gears, pivot pin and axle every outline gets plastic; the narrowest line laid is 0.36 mm. The one exception is the very top layer of the two round pins, a sliver that is partly left out.

![sliced layers](pictures/layers.png)

## Nothing falls out

Turn it upside down: every joint has a stop or a catch.

| Joint | What holds it |
|---|---|
| frame in the deck | dovetail groove (cannot lift), stop at its end, click bump |
| letters, motor | click bumps into dimples |
| rail and gears on the frame | the pivot pin: head on one side, two hooks behind the other |
| drills and leg on the dart | the axle: head on one side, two hooks behind the other |
| nose | split stub with a ridge in a groove |
| dart on the rail | peg with a bulge in a groove |

Both pins **print lying on a flat side**, so their hooks bend along the layers and do not break off between them.

**The catches are small (0.1 to 0.35 mm) and untested.** Whether they click, or are too stiff or too loose, depends on the printer. Print the dart first (black and orange, small). Too tight: scale the part with the hole up by 1 %. Too loose: scale the pin by 101 %.

![exploded](pictures/exploded.png)

![the plates](pictures/plates.png)

## The give-away

A dart for the key ring, 65 x 22 x 13 mm, one piece, flat belly, no supports, any colour.

![key ring dart](pictures/keyring.png)

## Run it again

    pip install manifold3d trimesh numpy scipy lxml networkx pillow reportlab
    python make.py                      # checks (check.json), stl/, *.3mf
    python slice.py                     # needs prusa-slicer -> slices.json
    python layers.py                    # needs prusa-slicer -> layers.json, pictures/layers.png
    python make.py --dump parts.npz     # then, with a Python that has Blender (bpy):
    python render.py parts.npz hero exploded plates keyring
    python sheet.py                     # needs Liberation Sans -> desk_model_sheet.pdf

Shapes follow the dart in `kedge/` and the launcher in `base/`, much simplified and drawn new in `make.py`.
