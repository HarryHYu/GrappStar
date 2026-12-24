# Wheel test: how much easier does a stuck rover come out when its wheels turn?

**Nobody has pulled any of this yet.** The guesses were fixed before the parts and the sheet were made ([predict.txt](predict.txt), commits 2d98b115 and 641fc7cb).

- **Print:** `table_plate_common_PLA.3mf`. One plate, 3.4 h, 82 g PLA, no supports: this cart **and** the seven pieces of the [scoop test](../table_test/TABLE_TEST.md). Print this one *instead of* theirs. Opened and sliced with Bambu Studio 2.9.2.65, no warnings.
- **Do:** [WHEEL_TEST_SHEET.pdf](WHEEL_TEST_SHEET.pdf). Page 1 at the table, page 2 what the numbers mean. For the scoops, their own sheet. **Outside:** since 24 December these pulls are part 1 of the [sand day](../test_days/SAND_DAY_PLAN.md), 6 rounds instead of 8, with pins in while digging as here. The rule there: blocked higher in at least 5 of 6, and the middle one 1.5 or more. Without any real difference that happens in 1 of 100 mornings, but our guess of 1.8 is missed in 22 of 100. The guesses below did not change.
- **One evening:** set up 20 minutes, wheels 1 hour, scoops 1 hour (guessed). Wheels first: they decide more.

![The small cart](img/cart.png)

![A small cart in a tin of salt, a thread runs over the rim to a paper cup](../../../docs/media/table_test.jpg)
*Computer picture, not a photograph. How the test should stand on the table. Nobody has done it yet.*

## Why this test comes first

Every table of [SYSTEM_SUM.md](../SYSTEM_SUM.md) hangs on one number that I only judged: the pull a stuck rover needs when its wheels turn, 0.3 of its weight (0 to 0.8). Now every box there says how large that number may be. This test measures the careful side of it.

## Why 4 cm wheels and 185 g

Dry grains push back with depth times area, so forces grow with length cubed. A rover of 5 kg on 12 cm wheels becomes a cart of 5 kg x (4 / 12)³ = **185 g** on 4 cm wheels. Then blocked and turning wheels need the same *share* of the weight, small or big (checked with the same sum for both sizes). 10 cm wheels would need a box of about 75 cm and 35 kg of salt.

**What does not shrink:** a grain of salt (0.4 mm) is a tenth as thick as on the big wheel, and dry salt can stick together. So page 2 is still needed.

## The guesses

| Share of the weight, highest pull | Table: wide wheels, 185 g | Outside: 95 x 14 mm wheels, 5 kg |
|---|---|---|
| Blocked | 1.4 (0.9 to 2.5) = 340 g in the cup | 1.0 (0.7 to 1.9) = 5.0 kg |
| Turning freely | 0.7 (0.3 to 1.3) = 170 g in the cup | 0.55 (0.25 to 1.1) = 2.8 kg |
| Blocked divided by turning | 2.0 (1.2 to 3.5) | 1.8 (1.1 to 3.2) |

The narrow wheel of the outdoor cart carries, for its size, six times as much as the small one. In very soft sand my sum sees **no** difference for it: it ploughs, blocked or not. That would be a real result, not a failed test.

The sum behind the guesses gave only a third to a half of what a laboratory measured on one blocked wheel that sat shallow. So the guesses are partly judgement, and the ranges are wide on purpose.

## Is 16 pulls enough?

At the table: eight rounds, each with one blocked and one turning pull. Chance to see the difference, if it is really there (paired t test, `../../review/peer_review/sums/power.py`):

| Two equal pulls differ by about | True factor 1.3 | 1.6 | 2.0 |
|---|---|---|---|
| 20 % | 62 % | 98 % | 100 % |
| 30 % | 33 % | 77 % | 98 % |
| 40 % | 21 % | 53 % | 84 % |

**So: good for a factor of 2, not for 1.3.** That is the table, eight rounds. **Outside there are six rounds** (sand day, morning 1), and they see less. The same sum:

| Two equal pulls differ by about | True factor 1.3 | 1.6 | 2.0 |
|---|---|---|---|
| 20 % | 45 % | 90 % | 100 % |
| 30 % | 23 % | 59 % | 89 % |
| 40 % | 15 % | 38 % | 67 % |

So six rounds find a factor of 2 in about 9 of 10 cases, our guess of 1.8 in 7 to 8, and miss 1.3 in 3 of 4. "Not shown" outside does not mean "no difference". No rounds are added outside.

At the table: if the middle one lies between 1.2 and 1.6 and not 7 of 8 rounds agree, do eight more rounds on another day, decided *before* looking closer. Do not add single pulls.

## What makes it fair

- The order was drawn once by computer, four rounds of each kind, and stands on the sheet.
- **The wheels are blocked while the cart is pushed in, always.** Only then the pins come out for "turning". Else the two kinds would get a different bed.
- The thread over the guide eats the same part of both, so the division is safe even if the 1.3 for the thread is wrong.
- The cup gives the pull at which the cart starts and runs, so the highest one. **It cannot give the pull later on,** when a turning wheel has climbed out. Page 2 can.
- **Stop values:** 650 g in the cup at the table (that is 500 g on the thread). 15 kg outside.

## Weak points

- The thread climbs a little, 5 degrees at the start and 8 at the end. That lifts the cart by up to a seventh of the pull, blocked more than turning. It makes the difference look a bit smaller than it is.
- Salt can creep between wheel and frame and brake a "turning" wheel. That is why the check on the bare table comes first. Do it again after round 4.
- Freely turning is not driven by a motor. Free wheels should need more than slowly driven ones. If free wheels are already good enough, driven ones are too, as long as they do not spin and dig.
- The rear wheels stand 10 cm behind the front ones. After 4 cm of way they have not reached the front wheels' track. Same for blocked and turning.

## What it changes

The table "What the wheel test will change here" in [SYSTEM_SUM.md](../SYSTEM_SUM.md) was written before the test. In short: under 0.35 the light launcher is worth drawing on, 0.35 to 0.7 only for 2 or 3 kg, over 0.7 nothing drawn so far is enough.

## Files

`cart.py` draws the cart, checks for overlaps (only the screw threads touch) and makes the common plate from the scoop test's own pieces. `slicer.json` is the slicer's report. `predict.py`, `predict.txt`: the guesses. `pictures.py`, `make_sheet.py`. The outdoor cart is drawn by another team: folder `test_cart` on branch helper/anchor-a, commit a66264bc.
