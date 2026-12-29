# Five minute push test: how hard is the top 5 cm?

**Nothing here was tried. The drill numbers are calculated.** Sheet: [PUSH_TEST.pdf](PUSH_TEST.pdf). Phone page, works offline: [push_test.html](push_test.html). Picture: [how.png](how.png).

It builds on [the hardness study](../../docs/next_version/soil_hardness/HARDNESS.md), [its nail test](../../docs/next_version/soil_hardness/NAIL_TEST.md) and [the newest drill sum](../../docs/next_version/drill_bite/turning/TURNING.md). The sum was run again (`sweep.py`, result `curves.json`) with four shapes of hardness over depth, defined here: **full** from the top, **half** at the surface and full at 5 cm (the guess we had used), growing from **zero**, a **hard crust** (1.5 times at the surface).

**The guess does decide.** Settled soil, 1.2 MPa at 5 cm, places of 100 where the drill passes 2 cm (first team / second team):

| full | half | zero | crust |
|---|---|---|---|
| 0 / 12 | 11 / 20 | 99 / 43 | 0 / 11 |

So "almost never" holds for full and crust, is "seldom" for half, and is wrong for zero. Until someone has pushed the stick in, say it with that condition.

**Two ways to read the force, on paper.** Scale on a small board on the stick (chosen): error about 15 % (guessed: hand wobble 10 %, stick thickness 6 % in area, board weight 10 g). Water poured into a tray on the stick: the tray tips and widens the hole, steps of 50 g or more, and 40 spots take hours.
