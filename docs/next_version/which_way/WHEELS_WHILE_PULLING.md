# What do the wheels do while the winch pulls?

24 December 2026, written **before any pull**. Everything is calculated or guessed. **This is no third sheet: it is one more kind of pull inside the [sand day](../which_ground/SAND_DAY.md),** proposed to the owner of the plan.

**Why it matters.** For a 3 kg rover "no machine" comes out in 98 of 100 imagined places if its wheels are blocked, and in about 40 if they turn. No other guess moves the answer so much for so little work.

## The test: two people, the printed 5 kg cart, the same afternoon

| Pull | What the helper does with the sticks | Rim against cart | Our guess, highest kg |
|---|---|---|---|
| **Locked** (in the plan) | nothing, pins in | 0 | **5.0** (4 to 11.5) |
| **Slow** (new) | tops from 11 to 1 o'clock while the cart is pulled **10 cm in 10 seconds** | half as fast | **4.2** (2.5 to 8) |
| Free (in the plan) | nothing, pins out | nearly as fast | 2.8 (1.3 to 5.5) |
| **Fast** (in the plan as "turned") | tops from 10 to 2 o'clock while the cart is pulled **4 cm in 4 seconds** | 2.5 times as fast | **1.7** (0.7 to 4.2), helper's push added |

- Once per round, five rounds, order from the cup. **Slow adds 5 pulls, about 35 minutes.**
- **Slow:** the sand turns the wheels on, so the helper must hold the sticks back. That puts about 0.3 kg too much on the scale. Take it off.
- **Pull 1 cm a second in every kind,** wheels sunk to the axles, fresh sand, stop at 6 kg while the helper is near. Film the tops of the sticks and the ruler in one picture: the film shows which speed it really was.

## What counts as proof (fixed now)

Divide round by round.

| | Yes | No |
|---|---|---|
| **Turning helps:** locked / fast | over 1 in all 5 rounds, middle one 1.5 or more | over 1 in 2 rounds or fewer |
| **They must turn faster than the line:** slow / fast | the same | the same |

If two equal pulls differ by 30 %, five rounds see our guessed differences in 97 and 91 of 100 cases. A real factor of 1.5 they see in only 27. If there is no difference at all, a false yes comes in 1 of 100. In between means "not settled", not "no".

## What the number for "fast" does to the answer

| Fast needs, share of the weight | On the scale, 5 kg cart, push added | 3 kg rover: no machine, of 100 | Then |
|---|---|---|---|
| under 0.35 | under 1.75 kg | **40** | wheels are not the problem any more, the anchor is |
| 0.35 to 0.5 | 1.75 to 2.5 kg | **57** | as now |
| 0.5 to 0.7 | 2.5 to 3.5 kg | **86** | no machine for 3 kg |
| over 0.7 | over 3.5 kg | **99** | turning does not help. We were wrong |

**If slow is as bad as we think, one line goes into every rover program:** the wheels must run faster than the line comes in. Never pull with standing wheels.

**How we got the guesses.** The shape between locked and fast comes from [one wheel measured by others](WHEELS_MEASURED.md) (31 cm, not dug in). The two ends are older guesses for our cart. That wheel even pushed by itself when it turned 20 % too fast. **At 2.5 times the speed and dug in we do not count on that.**

**What it does not show:** only the first 4 to 10 cm, hands instead of motors, one sand, 5 kg.

Sums: `wheels_while.py`, `wheels_while.txt`.
