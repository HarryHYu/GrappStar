# The black print files, opened once more

24 December 2026. The black parts of the dart (then on one plate), the drills and the first small piece, in the real Bambu Studio 02.09.02.65, settings as they are inside. The sizes are still the old ones: the five sizes are not in. **Nothing has been printed.**

**Answer: nothing had to be repaired.** One known warning, two places to watch.

| | Black parts (16 pieces) | Two drills | First small piece |
|---|---|---|---|
| Plastic | Generic PPA-CF, 290 / 100 / chamber 60 °C | the same | the same |
| Nozzle | the main one, 0.4 mm | main, 0.4 | 0.4, checked in December |
| Full | 100 %, every part 97 to 100 % by weight | 97 % | 100 % set |
| Supports | trees from the plate only, 5.5 g, no bridges | trees, almost none | none |
| Brim | body and leg 8 mm | 5 mm | 8 mm |
| On the plate of 256 x 256 mm | 12 to 248 mm, inside | in the middle | inside |
| Open edges | none, every part one closed body | none | none |
| Weight, time | 81.2 g, 5 h 33 | 12.8 g, 1 h 08 | 10.0 g, 43 min |

"97 to 100 %" is the plastic laid down against the volume of the drawing. The older slicer said 98.6 g and 6 h 34 for the black parts; the numbers here are the ones for this printer.

**Since then: three files instead of one,** the same shapes at the same places, sliced again: leg and small pieces 8.4 g, 51 min; small parts 24.4 g, 1 h 49 (arms with long tongues, evening of 24 December; the drills now 16.3 g, 1 h 17); body 49.7 g, 3 h 34. Same warning as below, nothing new.

## Do the layers lie as the strength sums say?

Found by laying each part of the print file over its drawing (they match).

| Part | Lies on the plate | The sums say | |
|---|---|---|---|
| Body | on its belly, layers flat | rope's post is loaded across the layers | same |
| Drills | standing, point up | sleeve pulled across the layers | same |
| Arms | on the inner side, layers in the plane they swing in | horn and neck loaded in the layers | same |
| Leg | crown down | ring pulled across the layers | same |
| Round shafts, six-sided pieces | lying | layers along the shaft | same |
| Hinge caps | outer side down | load in the layers | same |
| Trays, tail cover, motor holder | flat, holder upright | no strength sum hangs on it | |

## Watch

- **The known warning:** "Unsupported overhangs" for an arm. It is the ceiling inside the motor's tube, 9 mm at most (`checks/arm_overhang.py`). Not a fault.
- **The body's brim** is there on only 29 % of its edge, supports stand in the place of the rest. Look at its corners in the first hour. One lifts: stop.
- **No brim:** both trays (100 mm long, 1.2 mm thick), tail cover, and the four six-sided pieces that stand on only 15 mm2 each. Look at them in the first layers.
- **Print only the files in the folder `ready`.** Files elsewhere hold only shapes, no settings. The body has its own folder there, `LAST_only_when_1_and_2_fit`.
