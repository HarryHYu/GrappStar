# Which anchor head holds most for its weight?

29 December 2026. **Everything here is simulated, grain by grain. Nothing was measured by us. One run for each case, so there is no spread yet.** Dry sand only.

## The answer

- **Of the 80 g heads, the turning plate holds most: 56.9 N, 71 N for 100 g.** Then the big screw, 36.8 N (45 for 100 g), then two slanted screws like the dart's, 6.0 N (7.5). But all three were put into the ground first, and **none of them digs in deeper when it is pulled. All three come up.** After 10 cm the plate holds 10 N or less.
- **A head that lies on top can dig itself in.** Our 175 g sand head did, from flat on the sand: its point was 6.6 cm deep after 40 cm, highest pull 23.9 N (13.6 for 100 g).
- **Its weak side is rolling.** After about half a metre it tips onto its side and comes up. With the point started 2 cm deep it holds more at first (46.2 N) and tips sooner.
- **The forces are too low.** The published plough (250 g) really held 58 to 90 N. Rebuilt in the same box it holds 16.9 N when it may roll and 33.2 N when it may not. So take the order, not the newtons.

![Pull and depth](digging_in.png)

## The heads that start in the ground

![Pull and height](in_the_ground.png)

![Shapes](shapes.png)

The dart's 6.0 N is the same as our earlier sums. That can be luck: the grains (8 mm) are far too coarse for a screw of 16 mm.

## The published plough: the only one with a measurement

[Schepelmann and others, 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf). From their text: 250 g, 36 cm long, rod 6.4 mm, blade 22 degrees to the rod. Read off their photo: blade about 150 mm. **Guessed: the width (100 mm), the thickness, where the weight sits.** They dragged it 60 cm to bury it, then took the highest pull of the next 60 cm.

| | Highest pull |
|---|---|
| Measured | about 75 N (58 to 90) |
| Simulated, held upright | 33.2 N, still going deeper after 1 m |
| Simulated, free | 16.9 N, tips onto its side after 60 cm |

The real one rolls upright by itself. Ours does not, so our guess of its weight or width may be wrong, not only the sand.

![The plough in the sand](plough_slices.png)

## Not shown, and why

- **The 80 g scoop only skated** (2 N at most), and so did other light blades. Their grains were 8 mm, as big as their points, so this says nothing about real sand. Not to be used.
- **Three small claws:** not run to the end.
- **Moist soil:** not run. **Lying on its back or side after a throw:** not run.

## How it was done

- Program: `docs/next_version/scoop_grains/grains.cpp`, with more bodies, free starting poses and stickiness added (`program/heads.cpp`).
- Friction 0.5, rolling 0.25, plastic 0.4 (guessed), settled with friction 0.3: the values of `../proof/SETTINGS.md`. **Different from there:** a straight spring instead of Hertz, and no twisting resistance. So their check on a buried plate does not count fully for this program.
- Box 85 x 50 cm or longer, 19 cm deep. Sand more than 18 to 25 cm away from the head stands still. **That is less than the 5 widths we wanted.**
- Our sand head: grains of 4 mm along the track, 8 mm elsewhere, pulled level at 0.4 m/s. The others: 8 mm, 0.25 or 0.3 m/s, rope 3 or 7 degrees up.
- Depth = the lowest point of the head under the first surface of the sand.

All numbers and settings: [results.csv](results.csv). The sizes of our own head are not here on purpose.

## What it can not say

One run each: another packing can change every number. One grain size for each head: we do not know how much finer grains would change it. The heads are stiff and can not break. Nobody asked how the plate or the screw gets into the ground, and what that weighs.
