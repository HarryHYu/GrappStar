# One machine worth building, or none?

The page: [WHICH_WAY.pdf](WHICH_WAY.pdf), one A4.

![Which way](which_way.png)

**Nothing has been tested. The shares are our guesses pushed through a sum, no chances measured in the world.** They are good for one thing: to see which test is worth doing first.

## What the sum found

1. **Do the small screw by hand first, then the sand day.** Together 7 hours. Then most of what can be decided is decided.
2. **The sand day removes most doubt for each hour,** and it needs an extra step: 8 pulls while a second person turns the wheels by hand.
3. **The table evening does not help this decision enough.** With it: 10.1 hours, 32 wrong "no" in 100. Without: 7.9 hours, 28. This is my own test, so I looked twice. It stays useful for a rainy day, or without dry sand in reach.
4. **"No machine" comes out 39 times in 100.** In 28 of them one would have been just strong enough. The doors are strict on purpose.
5. **The dart's drill test decides nothing here.** This follows from how the question is put: today's machine tips a 3 kg rover before it frees it, whether the drill bites or not. For the dart itself and for the first film it stays the first test.

## How the tree was changed, openly

| Version | What it said | Why changed |
|---|---|---|
| 1, inputs and doors fixed before the run (commit 9fe19918), [first_run.txt](first_run.txt) | "none" in 70 of 100, wrong in 58 of 100 | it judged freely turning wheels, but a rover drives them |
| 2 | step "wheels turned by hand" added, the table no longer closes the wheel door | |
| 3, this one | the table evening taken out of the main plan | longer and not better |

The inputs stayed the same. One was added (what the garden pulls say about the small screw).

## The inputs

**None of them was measured, by us or by others.** "Calculated" = by a team of this project. "Guess" = mine.

| Input | Value | Label |
|---|---|---|
| Free wheels, pull / weight | 0.55 (0.27 to 1.1) | guess, from a sum. Nearest measurement by others: one *blocked* wheel, 0.9 |
| Driven wheels need of that | 0.3 to 1.0 | guess |
| The small screw holds, at the depth it reaches | 60 N if the kind sums are right (55 of 100), 15 N if the harsh one | calculated; the 55 is a guess |
| 104 g scoop after 66 cm of digging | 30 N; in 15 of 100 sands nothing | calculated, two sums |
| 140 g scoop of the sand day, compared with it | 1.7 times | calculated |
| Two equal pulls differ by | 30 % | guess |
| One sand against another | 20 % | guess |
| Small table test against the big one | cart 35 % off, scoop right in 80 of 100 | guess |
| Police registry says yes | 50 of 100 | guess, we do not know the law |
| Hours of each test | on the page | guesses from the sheets, nobody has done one |
| Print hours and grams | on the page | slicer |

## If a guess is wrong

| Changed guess | Screw first | Thrown scoop | Laid out | No machine |
|---|---|---|---|---|
| as it is | 41 | 10 | 10 | 40 |
| kind sums right in 25 / 80 of 100 | 20 / 58 | 16 / 5 | 15 / 5 | 49 / 32 |
| free wheels need 0.35 / 0.80 | 50 / 28 | 12 / 7 | 12 / 7 | 26 / 59 |
| driven wheels need 0.6 to 1.0 of free ones | 35 | 8 | 8 | 49 |
| scoop slides in 40 of 100 sands | 41 | 7 | 7 | 45 |
| letter yes in 20 / 80 of 100 | 41 | 4 / 16 | 16 / 4 | 40 |

Rounded, so a row can add up to 101. For a 2 kg rover (door at 0.7): 49 / 12 / 12 / 28. **"No machine" stays between 26 and 59 whatever I change, and the screw stays before the scoop.**

## What is not in it

Slopes. Landing, breaking, knots. The rover's push that turns the screw in with a motor. Bad weather. That people stop when they are tired. Whether somebody needs such a machine: by [our reading of 25 real cases](../who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md) noticing the slip early would have helped most.

`tree.py` (sum), `tree.txt` (result), `inputs.txt`, `make_page.py`.
