# Does the scoop dig in? The grain by grain sum, stopped at its first exam

24 December 2026. **Everything here is CALCULATED, except the forces marked measured, which others published. The scoop was not calculated. Nothing of ours has been fired or tested in soil.**

## The answer

- **The grain sum failed its exam, so it says nothing about our scoop.** The rule was: more than 30 % off against published forces means stop. It is up to 46 % off with the best founded friction, and up to 2 times off with the others.
- **A second program that is not ours gives the same forces within 5 %.** So it is not a mistake in our program: the balls are to blame.
- **The question stays open: nobody knows from sums whether the small scoop digs in or slides.** Only the pull on sand morning 2 can settle it. The prediction on that sheet stays as it is.

## The exam

A plate of 38 x 25 x 6.4 mm in glass balls of 3.2 mm: pushed straight down, and dragged about 5 cm under the top. The numbers are pressure for each cm of depth, in N/cm3. The balls are the same size and nearly as closely packed as in the experiment (0.62 instead of 0.63).

| | Measured [1] | Friction 0.10, balls turn | Friction 0.20, balls turn | Friction 0.10, balls do not turn |
|---|---|---|---|---|
| Pushed straight down | 0.293 | 0.157 (**46 % too low**) | 0.254 (13 % too low) | 0.325 (11 % too high) |
| Dragged upright, force back | 0.069 | 0.076 (10 % too high) | 0.103 (**49 % too high**) | 0.138 (**2 times**) |
| Dragged, nose up 30 degrees, force back | 0.073 | 0.072 (1 % too low) | not run | not run |
| the same, force up | 0.099 | 0.082 (17 % too low) | not run | not run |
| Dragged, nose down 30 degrees, force back | 0.033 | 0.044 (**33 % too high**) | not run | not run |
| the same, force down | 0.022 | 0.021 (5 % too low) | not run | not run |

![Calculated divided by measured](validate.png)

- **First column: friction 0.10 was measured on these very balls [2], not fitted.** Four of the six numbers are within 17 %.
- **Second column: more friction repairs the pushing and spoils the dragging.** So turning one knob does not help. I stopped there and did not hunt for a set that happens to fit.
- **Third column:** the lab that published [2] stops its balls from turning. They report less than 10 % error for a dragged rod. With this recipe my plate comes out 2 times too strong when dragged.
- The upright plate also gets a small push up (measured 0.006, mine 0.005 to 0.024). It is too small to judge.

**Why this matters for the scoop.** The push from straight below is what holds a thin edge up on the sand. A sum that gets it 46 % too low would tell us "it digs in" too easily.

## The slope test misled me

A deep bed is tilted slowly until it runs. The glass balls have a published slope of 21 degrees [1].

| Friction between balls, rolling friction | Starts to run | Slows down again below |
|---|---|---|
| 0.2, 0 | 8 | 13.5 |
| 0.3, 0 | 14 | 17 |
| 0.5, 0 | 15 | 20.5 |
| 0.5, 0.1 | 22 | 22 |
| 0.5, 0.2 | 25 | 25 |
| 0.5, 0.4 | 29 | 27 |
| 0.7, 0.4 | 34 | 28 |

For 21 degrees I took friction 0.5 with rolling friction 0.05, a value between two rows of the table, not run itself. That is 5 times the measured 0.10, and it makes pushing down 2.1 times too strong (0.623). **So "choose the friction until the slope is right" is not a safe way to set up such a sum.** The paper does not say how its slope was measured, and my tilted bed was looser (0.57) than theirs (0.63), so the two slopes may not be the same thing.

## What I am not sure of

- The paper does not say which side of the plate was upright. I took the long one.
- The friction between plate and balls is not published. I took 0.27, measured in [2] for another body.
- I pulled at 10 cm/s, they at 1 cm/s. They write that speed hardly matters this slowly.
- One ball size. Dragging was run once for each friction, pushing down with friction 0.10 with five packings. Nose up 30 degrees was not repeated in LIGGGHTS.

**Data I did not find:** the edge thickness and full shape of the plough that held 75 N, and forces on a thin blade that starts lying on top of dry sand. Without the second, even a sum that passes this exam would be untested where we need it.

## A second program says the same

I pushed and dragged the same plate through the same balls in LIGGGHTS, a program that is not ours and uses another contact law. What each result would mean was written down before the first run: [SECOND_PROGRAM.md](SECOND_PROGRAM.md).

| N/cm3, friction 0.10 | Measured | Ours | LIGGGHTS |
|---|---|---|---|
| Pushed straight down | 0.293 | 0.157 | 0.159 |
| Dragged upright, force back | 0.069 | 0.076 | 0.073 |
| Dragged, nose down 30 degrees, force back | 0.033 | 0.044 | 0.043 |
| the same, force down | 0.022 | 0.021 | 0.020 |

**So the mistake is not in our program, and LIGGGHTS fails the 30 % limit too.** Therefore the scoop was not calculated in it either.

Pushing down again in our program, one thing changed at a time. Measured: 0.293.

| Change | N/cm3 | |
|---|---|---|
| As before | 0.157 | |
| Four other packings of the balls | 0.158 to 0.160 | chance is not the reason |
| Finer picture of the plate and its edge, 0.5 instead of 1 mm | 0.160 | not the reason |
| Box 15 cm deep, as in the experiment, instead of 10 | 0.164 | 4 % more, not the reason |
| Box 24 x 26 cm wide, as in the experiment, instead of 12 x 13 | 0.168 | 7 % more, a small part |

The size of the balls cannot be the reason: the experiment had the same ones. **What is left is the model itself: perfectly round balls with one friction number.**

## Why such sums miss the push from below

**The push from below grows very steeply with the inner friction of the grains.** Others pushed flat, pointed and round rods into five kinds of grains [3]. For each cm of depth the push is a number times the weight of the sand pushed away. That number was about 14 for glass balls that make a pile of 22 degrees, about 30 at 28 degrees, and about 120 for quartz sand at 36.5 degrees (the last two read off their figure). So it doubles about every 5 degrees. My balls with friction 0.10 flow at 10 to 13 degrees when the bed is tilted. The real ones are given with 21. A pile that is too slippery by that much must push back too little from below.

**Then why not take more friction? Because dragging does not forgive it.** With friction 0.20 pushing is nearly right and dragging is 49 % too high. One number for the friction of perfectly round balls cannot stand for everything real grains do: they are not quite round, they are rough, and they hinder each other from turning. This last sentence is the usual explanation, I did not test it. Real sand is much more angular than glass balls, so there it can only get harder. And one more limit would stay: **an edge of 0.3 or 0.5 mm is thinner than any ball I could afford to calculate, so such a sum could not judge the edge at all.**

## A small test in a tin instead?

The idea was: kitchen scale under a tin of dry sand, press the scoop's nose straight down, read the grams at 5, 10 and 20 mm. With the numbers of [3] I calculate for the 140 g scoop **about 5 to 10 g, 20 to 45 g and 105 to 225 g** (`edge_by_hand.py`).

**Honest answer: it is not worth 15 minutes.** It needs the scoop printed and dry sand. Whoever has both can simply pull it 20 cm and look. That answers the real question, this only answers half of it. Without the big scoop, the [table test with salt](../table_test/TABLE_TEST.md) is the better hour: it pulls a small scoop, and shows digging in or sliding directly.

**One look costs nothing, though.** Set the scoop on its nose and line end on loose dry sand, hold it upright without pressing, and measure how deep the nose sinks by its own weight. My guess before anybody tried: **15 to 25 mm.** If it stays under 5 mm, the sand pushes back much more than we think.

**And hold it until the cord is tight.** On hard ground its balance point lies about 8 mm behind the nose, so by itself it falls over backwards (calculated from the drawing). Loose sand may hold it, I am not sure.

## What decides now

**The pull on sand morning 2.** Look at the nose after 20 cm: under the sand or on top. That one look is worth more than this sum.

## Files

`grains.cpp` the program, `run.py` helpers, `repose.py` and `repose.txt` the slope test, `validate.py` and `validate.txt` the plate, `picture.py` the picture, `second.py` the plate in LIGGGHTS, `second.txt` its results, `more.py` and `more.txt` other packings, big box, finer plate, tilted bed, `edge_by_hand.py` the nose in a tin. **`scoop.py` (our scoop), `edge_slice.py` (edge 0.3 and 0.5 mm) and `film.py` (pictures) are written but were never run on sand, because the exam failed.**

## Sources, all opened

1. Li, Zhang, Goldman 2013, [A terradynamics of legged locomotion on granular media](https://arxiv.org/pdf/1303.7065), with its [table of raw data](https://crablab.gatech.edu/pages/movies/files/Terradyn_table_s5.xls).
2. Ding 2011, [thesis](https://crablab.gatech.edu/pages/publications/pdf/ding_yang_201112_phd.pdf), section 3.2 and table 3: friction 0.10 between the balls, 0.27 against a body.
3. Kang, Feng, Liu, Blumenfeld 2018, [Archimedes' law explains penetration of solids into granular media](https://www.nature.com/articles/s41467-018-03344-3), figures 2 and 5.
