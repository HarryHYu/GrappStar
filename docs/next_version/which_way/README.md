# One machine worth building, or none?

The page: [WHICH_WAY.pdf](WHICH_WAY.pdf), one A4.

![Which way](which_way.png)

**Nothing has been tested. The shares are our guesses pushed through a sum, no chances measured in the world.** They are good for one thing: to see which test is worth doing first.

## What the sum found

1. **Do the small screw by hand first, then the sand day.** Together 7 hours. Then most of what can be decided is decided.
2. **The sand day removes most doubt for each hour,** and it needs an extra kind of pull: a second person turns the wheels with sticks (`../which_ground/SAND_DAY.md`). In the sum these are 8 pulls, on the sheet 5, one in every round: that changes little (30 % scatter gives 13 instead of 11 % error of the middle).
3. **The table evening does not help this decision enough.** With it: 10.1 hours, 33 wrong "no" in 100. Without: 7.9 hours, 29. This is my own test, so I looked twice. It stays useful for a rainy day, or without dry sand in reach.
4. **"No machine" comes out 40 times in 100.** In 29 of them one would have been just strong enough. The doors are strict on purpose.
5. **The dart's drill test decides nothing here.** This follows from how the question is put: today's machine tips a 3 kg rover before it frees it, whether the drill bites or not. For the dart itself and for the first film it stays the first test.

## How the tree was changed, openly

| Version | What it said | Why changed |
|---|---|---|
| 1, inputs and doors fixed before the run (commit 9fe19918), [first_run.txt](first_run.txt) | "none" in 70 of 100, wrong in 58 of 100 | it judged freely turning wheels, but a rover drives them |
| 2 | step "wheels turned by hand" added, the table no longer closes the wheel door | |
| 3, this one | the table evening taken out of the main plan | longer and not better |

The inputs stayed the same. Three were added: what the garden pulls say about the small screw, the helper's error on the sticks, and how well a pram stands for the rover.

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

## Bigger rovers

Same two machines, doors moved with the weight (25 N / 1.5 / weight). Screw / thrown / laid out / no machine, of 100:

| Rover | Door for the wheel share | Ends | Pull needed, middle | 
|---|---|---|---|
| 2 kg | 0.69 | 49 / 12 / 12 / 28 | 8 N |
| 3 kg | 0.49 | 40 / 10 / 10 / 40 | 12 N |
| 5 kg | 0.31 | 24 / 6 / 6 / 64 | 18 N |
| **10 kg** | 0.16 | 7 / 2 / 2 / **90** | 35 N |
| **20 kg** | 0.08 | 1 / 0 / 0 / **98** | 69 N |

The small winch pulls 21 N, the light launcher 30. A stronger machine for 17 to 20 kg (goal 2 kg and 150 N) is only an idea, so it is not in the tree. **The sand day still counts for a big rover:** it gives the share of the weight.

## Without printing anything

A pram or toy truck with 5 kg, wheels tied, free and turned. It puts the wheel door on the right side in 84 of 100 cases, the printed cart in 89, freely turning wheels alone in 63. It takes away 15 % of the whole doubt, the full sand day 49: the scoop is missing.

## What is not in it

Slopes. Landing, breaking, knots. The rover's push that turns the screw in with a motor. Bad weather. That people stop when they are tired. Whether somebody needs such a machine: by [our reading of 25 real cases](../who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md) noticing the slip early would have helped most.

`tree.py` (sum), `tree.txt` (result), `inputs.txt`, `make_page.py`.
