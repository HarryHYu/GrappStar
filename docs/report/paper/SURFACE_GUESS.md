# How hard is the surface? The one guess behind the drill numbers

29 December 2026. **Calculated, nothing tested.** The drill sum needs the hardness of the soil over depth. Nobody has measured how hard the first 5 cm of our garden are. We had guessed: the surface is half as hard as 5 cm down.

**Program:** `testkit/push_test/sweep.py` (stored result `curves.json`; run again on 29 December, every cell the same). It uses `docs/next_version/drill_bite/turning/expect.py`: the printed dart, 1 N on the rope, 90 s, the dart may slide. "First" and "second" are the two teams' sums in that program (160 imagined soils each).

**Settled garden soil, 1.2 MPa at 5 cm depth, of 100 places (first / second sum):**

| Surface | Hardness at the surface | Drill past 2 cm | All the way in |
|---|---|---|---|
| Full from the top | as at 5 cm | 0 / 12 | 0 / 1 |
| Half (our old guess) | half | 11 / 20 | 0 / 1 |
| Growing from zero | almost nothing | 99 / 43 | 3 / 1 |
| Hard crust | 1.5 times | 0 / 11 | 0 / 1 |

**The same with the sum's own spread of hardness** (settled soil 0.6 to 2.2 MPa), 1 N on the rope. Program `surface_guess.py`, result `surface_guess.txt`, which also has a slack rope, 3 N, and a dug bed:

| Surface | Drill past 2 cm | All the way in |
|---|---|---|
| Full from the top | 1 / 11 | 0 / 1 |
| Half | 15 / 26 | 0 / 1 |
| Growing from zero | 97 / 48 | 10 / 1 |
| Hard crust | 0 / 11 | 0 / 1 |

**What follows.** Past 2 cm: between hardly ever and nearly always (the second sum says at most about half). All the way in: rare in settled soil whatever the surface, at most 16 of 100 here (growing from zero, 3 N). In a dug bed all the way in runs from 0 to 54 of 100.

**How to find out:** a blunt stick and a kitchen scale, [the five minute push test](../../../testkit/push_test/README.md).
