# Why the nose lifts, and what stops it

29 December 2026. **Simulated, nothing measured.** Today's dart (258 g, drills of 13 mm all the way in), pulled through a box of grains. Program and limits as in [RESULT.md](RESULT.md).

**The rule: the rope pulls above the ground, the soil pushes back below it. The two together turn the nose up, and the dart levers its own drills out. Tie the rope low and let the tail reach far back.**

![Free and held](fig5_nose_free_held.png)

| One change at a time, best pull in N | Garden soil | Dry sand |
|---|---|---|
| **Today: rope at the tail, 18 mm high** | **36 to 44** | **5.1** |
| Held straight by force (the most there is to gain) | 103 | 7.1 |
| Rope 20 mm lower (this is 2 mm under the ground) | **79** | 7.8 |
| Body 80 mm longer behind, rope at its new end | **75** | **8.9** |
| Rope 10 mm lower | 56 | not run |
| Flat foot 60 x 60 mm under the tail | 54 | 6.6 |
| 100 g more at the nose | 40 | 7.3 |
| Rope level, or 15 degrees up in place of 6 | 37, 39 | 5.0, 5.6 |
| Rope tied at the middle | 25 | 4.0 |
| Rope tied at the drill pivots | 15 | 2.9 |

![Changes](fig6_nose_changes.png)

- **The angle of the rope hardly matters** when it is tied at the tail. The height does.
- **Tying the rope further forward is wrong.** It pulls on the side of the nose and lifts it.
- **Weight helps in dry sand, hardly in garden soil,** where the soil's forces are far bigger than any weight.
- Every free dart failed the same way: nose up by 1 to 12 degrees after 10 mm, then the whole dart rises and slides out. The tail stayed down; only with the flat foot it rose too, by about 1 mm.

## The balance by hand, written before the runs

Turning about the lower edge of the tail: pull x (18 mm height of the rope + about 33 mm depth of the soil's push) = weight x 76 mm + the soil's pull down on the drills x 51 mm.

| Change | Forecast, garden soil | Simulated |
|---|---|---|
| Rope 10 mm lower | + 24 % | + 50 % |
| Rope 20 mm lower | + 65 % | + 110 % |
| Longer body | 2.5 times | 2.0 times |
| Foot | + 40 % | + 50 % |
| 100 g | under + 10 % | + 9 % |
| Rope angle | nothing | nothing to see |

I expected the longer body to win. In garden soil the low rope is just as good (79 against 75 N, inside the spread), in dry sand the longer body wins. I also expected that drills standing steeper hold less. That was **wrong**: another program of the project (branch `film/moon`, `docs/report/paper/grains/hold/`) finds 85 N at 70 degrees against 38 N at 50 in the same kind of soil. The same program agrees on today's dart (34 to 44 N), on held straight (119 N) and on a rope 13 mm lower (52 to 68 N).

## What this does not cover

- **How stiff a hold must be** to get half or nearly all of the gain: not run. Also not run: two changes together, wider distance between the drills, pulls longer than 14 mm.
- One run for each change. Repeats of the same case differ by up to 20 %, so differences under 10 N in garden soil say nothing.
- A rope at or under the ground must cut through soil, stones and grass. A longer or lower dart must still be thrown, stand up and drill in. None of that is in here.
- Drilling in, water, roots, crust and layers are left out.

Files: `nose.csv` all runs, `nose_grains.py` the program, `nose_cases.txt` the commands, `nose.py` the figures.
