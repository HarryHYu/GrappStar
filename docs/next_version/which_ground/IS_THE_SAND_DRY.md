# Is the sand dry 18 cm deep tomorrow? What one can tell at home

24 December 2026, for a beach in the north of Sydney in January. Nothing was measured by us.

**Answer: expect no. For the cart that no longer matters, see the end.** Sand that nobody has turned over is dry only a few centimetres deep some days after rain, and it rains there on about 12 days of a January. No rule at home can say yes. It can only say "surely not". **The hole decides: dig one with your hand the day before.**

## The rule for home (CALCULATED, then rounded)

1. **Add up the rain of the last 7 days** (bom.gov.au, nearest station). **1 mm wets about 1.6 cm of dry sand.** More than 5 mm: damp below the top, not tomorrow.
2. **No rain since:** the dry layer on top grows slowly.

| Days without rain | 1 | 2 | 4 | 7 | 14 | 28 |
|---|---|---|---|---|---|---|
| dull | 1 | 2 | 2 | 3 | 4 | 6 cm |
| **sun, middle** | **3** | **4** | **6** | **7** | **10** | **15 cm** |
| full sun and wind, the best | 5 | 7 | 10 | 13 | 19 | 26 cm |

3. **Where:** the highest part of the beach, loose, in the sun, trodden by many feet. Not below the line of seaweed: the sea wets that. (My judgement.)
4. **The hand test there:** squeeze a handful from 18 cm down. It keeps its shape: damp. It runs away: dry. (Common knowledge, no source.)

Sum: [dry_sand.py](dry_sand.py), all lines [dry_sand.txt](dry_sand.txt). It is a plain sum for vapour through dry sand, with guessed help from sun heat and wind. It can be wrong by a factor of 2.

## Does anybody's measurement agree?

- **Dunes, measured** (Au 1974, [drawing shown by a university in North Carolina](https://people.uncw.edu/hosier/BIE/bieimages/dunslkfigure18.htm)): 3 days after rain about 1 % water in the top 5 cm and about 2 % at 13 to 18 cm. After two weeks still 1.5 to 2 % there. Read off a small drawing by eye.
- **Dry country in Spain, measured** ([Balugani and others 2023](https://doi.org/10.1029/2022WR033878)): a 15 cm dry layer forms by about the middle of May, after the wet season, with grass and good drainage. That is weeks, not days.
- **Rain:** the Bureau of Meteorology's monthly summaries of [2018](https://www.bom.gov.au/climate/current/month/nsw/archive/201801.sydney.shtml) and [2020](https://www.bom.gov.au/climate/current/month/nsw/archive/202001.sydney.shtml) give 12 rain days as the January average, and about 100 mm (2018). Taken from search results: the tables themselves did not open for us.
- **Not found:** any measured depth of dry sand on a Sydney beach.

## What we do about it (decided 24 December, before any pull)

- **The cart needs 12 cm, not 18.** Under the printed cart the sand gives way about 9 cm deep, under a toy with 2 to 3 cm wide wheels 10 to 13 ([how_deep.txt](how_deep.txt), calculated). 10 would only just do.
- **One trench for all pulls:** 120 x 50 x 12 cm = 72 litres, about 110 kg. Dry top aside first, damp sand out, then filled with the dry top sand from around it: 1 to 2 square metres when the dry top is 3 to 4 cm thick. 20 to 40 minutes for two (a guess), and 2 x 72 litres moved, not 8 x 80 turned over.
- **It is the better test too:** every pull has the same sand. What differs is only how well it was stirred.
- **What it may say:** "12 cm of dry sand over damp sand". The damp floor is firmer, so the cart comes out a bit easier, if at all (a guess). **A "none" is worth more than a "possible".**
- **So the rule for the cart is: is the TOP dry?** Rain in the night: no. One sunny day after a little rain is enough for 2 to 3 cm.
- **The scoop needs 18 cm.** No scoop in shallow sand: for the scoop the answer above stays "expect no".
