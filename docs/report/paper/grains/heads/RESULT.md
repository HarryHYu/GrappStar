# Which anchor head holds most for its weight?

29 December 2026. **Everything here is simulated, grain by grain. Nothing was measured by us. One run for each case, so there is no spread yet.** Dry sand only.

## The answer

- **Of the 80 g heads, the turning plate holds most: 56.8 N, 71 N for 100 g.** Then the big screw, 36.8 N (46 for 100 g), then two slanted screws like the dart's, 5.9 N (7.4). But all three were put into the ground first, and **none of them digs in deeper when it is pulled. All three come up.** After 10 cm the plate holds 10 N or less.
- **A head that lies on top can dig itself in, but not in dense sand.** Our 175 g sand head, started flat on top:

| Sand | Point under the surface at 10 / 20 / 30 cm | At 60 cm | Highest pull, first 30 cm | Highest pull, whole 60 cm | Rolled at 30 / 60 cm |
|---|---|---|---|---|---|
| Loose | 47 / 65 / 73 mm | 77 mm | 21.8 N | 33.8 N | 0 / 14 degrees |
| Medium | 33 / 48 / 53 mm | 55 mm | 15.0 N | 23.8 N | 8 / 45 degrees |
| Dense | 9 / 14 / 12 mm | 12 mm | 2.6 N | 5.8 N | 56 / 57 degrees |
| Dense, not allowed to roll | 28 / 38 / 43 mm | 57 mm | 11.8 N | 22.3 N | held at 0 |

**Trust the first 30 cm more.** Our bed of sand is one piece and its mirror image, joined together. The head reaches the join after about 33 cm, and there the pull jumps in every kind of sand. The highest pull in loose sand (33.8 N) falls exactly there, so it may come from the join and not from the head. The order loose, medium, dense is the same before the join.

- **Its weak side is rolling.** In dense sand it tipped over at once and only scraped along, mostly 1 to 2 N. The same head in the same dense sand, held so that it could not roll, did dig in. So something that keeps it upright is worth trying. How to do that on a real head was not simulated.
- With the point started 2 cm deep in medium sand it holds more at first (46.2 N, before the join) but tips sooner and comes up.
- **The forces are too low.** The published plough (250 g) really held 58 to 90 N. Rebuilt in the same box it holds 16.8 N when it may roll and 33.1 N when it may not. So take the order, not the newtons.

![Loose, medium, dense](packing.png)

The curves are smoothed; the numbers in the text are not.

![Pull and depth of the sand head and the plough](digging_in.png)

## The heads that start in the ground

![Pull and height](in_the_ground.png)

![Shapes](shapes.png)

The dart's 5.9 N is about the same as our earlier sums. That can be luck: the grains (8 mm) are far too coarse for a screw of 16 mm.

## The published plough: the only one with a measurement

[Schepelmann and others, 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf). From their text: 250 g, 36 cm long, rod 6.4 mm, blade 22 degrees to the rod. Read off their photo: blade about 150 mm. **Guessed: the width (100 mm), the thickness, where the weight sits.** They dragged it 60 cm to bury it, then took the highest pull of the next 60 cm.

| | Highest pull |
|---|---|
| Measured | about 75 N (58 to 90) |
| Simulated, held upright | 33.1 N, still going deeper after 1 m |
| Simulated, free | 16.8 N, tips onto its side after 60 cm |

The real one rolls upright by itself. Ours does not, so our guess of its weight or width may be wrong, not only the sand. The plough's bed has a join like the one above too, about half way.

## Not shown, and why

- **The 80 g scoop only skated** (less than 3 N), and so did other light blades. Their grains were 8 mm, as big as their points, so this says nothing about real sand. Not to be used.
- **Three small claws:** not run to the end.
- **Our sand head in medium sand, held upright:** stopped after 24 cm when the computer shut down. Left out.
- **Moist soil:** not run. **Lying on its back or side after a throw:** not run.

## How it was done

- Program: `docs/next_version/scoop_grains/grains.cpp`, with more bodies, free starting poses and stickiness added (`program/heads.cpp`).
- Friction 0.5, rolling 0.25, plastic 0.4 (guessed), settled with friction 0.3 (medium), 0.5 with rolling (loose) or 0.1 (dense): the values of `../proof/SETTINGS.md`. **Different from there:** a straight spring instead of Hertz, and no twisting resistance. So their check on a buried plate does not count fully for this program.
- Box 85 x 50 cm or longer, 19 cm deep. Sand more than 18 to 25 cm away from the head stands still. **That is less than the 5 widths we wanted.**
- Our sand head: grains of 4 mm along the track, 8 mm elsewhere, pulled level at 0.4 m/s. The others: 8 mm, 0.25 or 0.3 m/s, rope 3 or 7 degrees up.
- Depth = the lowest point of the head under the first surface of the sand.

All numbers and settings: [results.csv](results.csv). The sizes of our own head are not here on purpose.

## What it can and can not say

**It can say** which way a head tends to go: in, out or over, and in which order the heads come in the same sand.

**It can not say** how many newtons a real head will hold. Against the only measured head it was about 2 times too low or worse. It also can not say how a head behaves in moist soil, after a throw, or on grass.

One run each: another packing can change every number. One grain size for each head: we do not know how much finer grains would change it. The heads are stiff and can not break. Nobody asked how the plate or the screw gets into the ground, and what that weighs.
