# Is the sand dry 18 cm deep tomorrow? What one can tell at home

24 December 2026, for a beach in the north of Sydney in January. Nothing was measured by us.

**Answer: expect no.** Sand that nobody has turned over is dry only a few centimetres deep some days after rain, and it rains there on about 12 days of a January. No rule at home can say yes. It can only say "surely not". **The hole decides: dig one with your hand the day before.**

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

## So what helps the sand morning? Three ways, for somebody to decide

1. **Ask for less.** 18 cm was written for the scoop and the stick. The wheels of the cart stand about 5 cm deep. My judgement: 10 cm would do for the cart alone. That needs the owner of the sand sums, and the programs say "damp" under 18.
2. **Make dry sand.** Scrape the dry top 3 to 4 cm of about 3 square metres into one trench 1 m x 40 cm x 20 cm. One trench is enough: the page already allows to turn an old lane over again. About 20 minutes (a guess). Its walls are damp, nobody knows how much that matters.
3. **Sand under a roof:** a covered sandpit or sand court. Ask.
