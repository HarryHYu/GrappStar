# Does the scoop dig in? The grain by grain sum, stopped at its first exam

24 December 2026. **Everything here is CALCULATED, except the forces marked measured, which others published. The scoop was not calculated. Nothing of ours has been fired or tested in soil.**

## The answer

- **The grain sum failed its exam, so it says nothing about our scoop.** The rule was: more than 30 % off against published forces means stop. It is up to 46 % off with the best founded friction, and up to 2 times off with the others.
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

- **The mistake may be in my program.** I did not check it against a second program.
- The paper does not say which side of the plate was upright. I took the long one.
- The friction between plate and balls is not published. I took 0.27, measured in [2] for another body.
- My bed is 10 cm deep, theirs 15 cm. I pulled at 10 cm/s, they at 1 cm/s. They write that speed hardly matters this slowly.
- One run each, one ball size.

**Data I did not find:** the edge thickness and full shape of the plough that held 75 N, and forces on a thin blade that starts lying on top of dry sand. Without the second, even a sum that passes this exam would be untested where we need it.

## What it would take to go on

1. Run the same plate in a second, independent program. If both agree, the balls are to blame and not my program.
2. Then real sand: grains are not round, so balls may never get pushing and dragging right together.
3. **Cheaper and better: the pull on sand morning 2.** Look at the nose after 20 cm: under the sand or on top. That one look is worth more than this sum.

## Files

`grains.cpp` the program, `run.py` helpers, `repose.py` and `repose.txt` the slope test, `validate.py` and `validate.txt` the plate, `picture.py` the picture. **`scoop.py` (our scoop), `edge_slice.py` (edge 0.3 and 0.5 mm) and `film.py` (pictures) are written but were never run on sand, because the exam failed.**

## Sources, both opened

1. Li, Zhang, Goldman 2013, [A terradynamics of legged locomotion on granular media](https://arxiv.org/pdf/1303.7065), with its [table of raw data](https://crablab.gatech.edu/pages/movies/files/Terradyn_table_s5.xls).
2. Ding 2011, [thesis](https://crablab.gatech.edu/pages/publications/pdf/ding_yang_201112_phd.pdf), section 3.2 and table 3: friction 0.10 between the balls, 0.27 against a body.
