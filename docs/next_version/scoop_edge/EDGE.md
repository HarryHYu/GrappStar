# The scoop's front edge: thin enough without a file

24 December 2026. **Nothing was printed or pulled.** The thickness of the edge is read out of the print path of the real slicing program (`slice_edge.py`), all else is CALCULATED or GUESSED. One page: [EDGE.pdf](EDGE.pdf).

## The answer

1. **You do not have to file any more. Print the new files.** They are drawn with a thinner edge, and only the outermost line is printed finer (0.35 mm instead of 0.42). **The edge comes out at about 0.32 mm, before it was 0.5.** Same shape, same time, same weight.
2. **It bites much better.** Our strictest sum: the 140 g scoop slides in 3 of 100 dry sands, before 62. The 104 g one in 10, before 78. The sum that fits the measured plough better: 0, before 0 to 26.
3. **Glasses on. No filing, no sandpaper, no finger along the edge.** Only pull off loose threads and blobs with scissors or tweezers. Every scoop must have the same shape in the test, and five strokes already round an edge of 0.3 mm.
4. **Sand does not blunt it much, stones do.** After every pull look at the edge.

| New file | Print | Edge, from the print path | Old file, stays |
|---|---|---|---|
| **`small_scoop_sharp_PLA.3mf`**, for the drop test in the tray | 42 min, 5 g | 0.36 mm | small scoop of the salt cart (`wheel_test`, no longer in the zip) |
| **`middle_scoop_sharp_PLA.3mf`**, the 140 g one for the sand morning | 4.4 h, 118 g | **0.32 mm** | `middle_scoop_PLA.3mf` |
| `light_scoop_104g_sharp_PLA.3mf`, only after the big one held | 3.7 h, 89 g | **0.32 mm** | `scoop_5kg_rover_PLA.3mf` |

**The table test keeps the old small scoop.** Its guesses were made for the thick edge. The shapes alone are there as `.stl`.

![Edge, old and new, and the check](edge.png)

## What else could make a thin edge?

| Way | Edge | Why not |
|---|---|---|
| Today's file | 0.49 mm | too thick |
| Drawn thinner, nothing else changed | 0.37 mm | good, but the edge ends 0.2 mm too early |
| **Drawn 0.3, outer line 0.35** | **0.32 mm** | **taken** |
| Outer line 0.30 | 0.29 to 0.32 mm | hardly thinner, and very fine for a 0.4 nozzle |
| Setting "find thin walls" | 0.36 mm | ragged end |
| Lying flat, edge = one layer | about 0.2 mm (not sliced) | sharper and stronger, but then arm and hoop hang in the air: supports or two parts. **Best for a scoop that is thrown** |
| Snap-off lip | not sliced | it breaks where it wants, and the break is rough |
| A strip of a drink can | 0.1 mm | cuts hands. **No** |

## You have the old scoop already? Then file it, about 10 minutes (a guess)

**Only the old, blunt one. Never one of the new files.**

1. Glasses on. Sandpaper 120, wrapped round a flat stick, for example an ice cream stick.
2. **From below only,** on the side with the rib. Hold the stick nearly flat on the blade, so that it only touches the last 2 mm.
3. Long strokes along the edge, away from your fingers. **About 40 on each side** (a guess), then look. Do not thin the rib in the middle.
4. Check. Not good yet: 10 more.

## Is it thin enough? No measuring

- **The photo.** Hold a stack of **3 sheets of copy paper** beside the edge, end on, and take a close photo with the phone. Zoom in. **Edge as thin as the stack, or a bit more: good. Nearly twice as thick: the old scoop, file it. A new one: do not file, tell us.** (Copy paper is about 0.1 mm: a pack of 500 is about 5 cm high.)
- **The lamp.** Turn the edge under a lamp. A thick edge shows a bright line all the way along. A thin one shows almost none.
- **Not the soap.** 0.3 and 0.5 mm look nearly the same in soap.

## What does a real printer make of it, and should he sharpen it?

*Added on 24 December.*

- **The 0.32 mm is read from the print path** for the X2D with its 0.4 nozzle and this file. **What really comes out nobody has measured,** and we found no published measurement for a single line of 0.35 mm. If the line gets 0.05 mm wider: about 0.37. A blob: 0.4 and more.
- **That difference counts only without coins:** by the strict sum the 140 g scoop holds in 86 of 100 with 0.32 mm, 40 with 0.36, 10 with 0.40. **With 120 g of coins on the blade it is 100 with all three** ([COINS](../scoop_tips/COINS.md)). So the coins replace the file.
- **New scoop: do not sharpen.** A few strokes round the edge easily, and then no two scoops are alike.
- **Only if the photo shows more than 4 sheets of paper and you want to pull without coins:** the steps for the old scoop above, 10 strokes on each side, then a new photo. About two minutes (a guess). Write "sanded" on the form. Try it on the small scoop first.
- **How do you see that it is sharp enough? Only the photo beside 3 sheets of paper.** No thumbnail, no finger: they can not tell 0.3 from 0.4 mm, and a thin edge scratches. Cutting paper with it says nothing either, a soft edge of 0.3 mm does not cut.

## How long does it last?

| | Edge 0.5, old | Edge 0.32, new |
|---|---|---|
| Push square to the blade, right at the rim, that breaks off 1 mm | 5 N | **3 N: do not bend it with your fingers** |
| 5 g scoop falls from 1 m on the corner of a stone | dent 1.2 mm | dent 1.4 mm |
| 104 g scoop, the same | 4.3 mm | 4.7 mm |
| 140 g scoop, the same. **Never drop it: the whole nose can break** | 4.9 mm | 5.3 mm |

- So the new edge is a little weaker, not much: 2 mm behind the rim both are nearly the same.
- **20 throws in clean sand:** the rim goes back between 0.000 and 0.24 mm, the edge gets 0.32 to 0.39 mm thick. How fast sand takes off PLA is a guess over a thousandfold range. [ONE_SCOOP.md](../one_scoop/ONE_SCOOP.md) guessed worse: "wears within a few pulls". The photo decides.
- **A dent from a stone is worse:** do not file it. Write "dent" beside the pull, photo, and take a new scoop for the next test.

**Slides in x of 100 dry sands** ([blunt.txt](blunt.txt); strict sum / the edge meets 0.7 / 0.5 of the hardness; the measured plough speaks for about 0.4)

| Edge | 104 g | 140 g |
|---|---|---|
| **0.32 mm, new** | **10 / 0 / 0** | **3 / 0 / 0** |
| 0.40, worn after 20 throws in the bad case | 51 / 0 / 0 | 32 / 0 / 0 |
| 0.50, old file, or very blunt | 78 / 26 / 0 | 62 / 7 / 0 |
| 0.60 | 93 / 55 / 4 | 86 / 39 / 0 |

## Careful

- **A thin edge can scratch.** Do not run a finger along it, never point it at anybody, and the rules for throwing stay as they are: no throw with a bare nose.
- The print path is not the print. Real lines are often some hundredths of a millimetre wider. If the photo shows a thick edge, tell us.
- In damp sand it slides all the same.
