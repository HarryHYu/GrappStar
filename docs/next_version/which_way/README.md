# One machine worth building, or none?

The page: [WHICH_WAY.pdf](WHICH_WAY.pdf), one A4.

![Which way](which_way.png)

**Nothing has been tested. The shares are our guesses pushed through a sum, no chances measured in the world.** They are good for one thing: to see which test is worth doing first.

**What is different from the sheet you have:** there "set a screw first" won with 41 of 100. With today's numbers it gets 10, and the scoop is in front.

## Today's answer, 24 December, 3 kg rover, level sand

| Of 100 imagined places | Old sheet | **Today** |
|---|---|---|
| Screw, set before the crossing | 41 | **10** |
| Scoop, thrown after getting stuck | 10 | **18** |
| Scoop, laid out by hand before | 10 | **18** |
| No machine | 39 | **54** |

1. **No machine wins, and the order below it has turned round.** The scoop holds in 36 of 100 places, the screw in 10. Which half of the 36 may be thrown depends only on the letter.
2. **Two reasons.** Turning leaves about half of the push (45 to 64 %), not almost nothing. And a 3 kg rover can press with 0.9 kg, not with the 1.5 kg of the test sheet. With the sheet as it is, the screw would get 30, but in only 23 of 100 of those places would it really be strong enough for a 3 kg rover.
3. **The better formula for the hold does not save the screw.** It holds well where it is deep, but it does not get deep.
4. **The order of the tests stays.** The small screw by hand is now the cheapest door: one hour, 18 % of the doubt. The sand day takes away 40 % in 6 hours.
5. **In 32 of the 54 "no machine" places one would have been just strong enough,** nearly always the scoop. The doors are strict on purpose.
6. **The dart's drill test decides nothing here,** as before: the machine tips a 3 kg rover before it frees it. New sums also give its drills only 4 to 11 mm in settled soil.

**One input at a time** (screw / thrown / laid out / none):

| Least certain input | One end | Other end |
|---|---|---|
| Free wheels need 0.35 / 0.80 of the weight | 13 / 22 / 22 / 43 | 7 / 12 / 12 / 69 |
| Driven wheels need 0.1 to 0.6 / 0.6 to 1.0 of that | 13 / 22 / 22 / 43 | 9 / 15 / 15 / 61 |
| Scoop never holds in 5 / 40 of 100 sands | 10 / 20 / 20 / 50 | 10 / 13 / 13 / 65 |
| Turning leaves 43 / 65 % of the push | 16 / 16 / 16 / 52 | 5 / 19 / 19 / 57 |
| Ground: settled soil / dug bed | 10 / 18 / 18 / 54 | 19 / 15 / 15 / 50 |

"No machine" stays between 43 and 69. The screw never gets ahead of the scoop as a whole.

**The one garden measurement that settles most: pull the screw at the depth it reached, three times, pressed as hard as your rover can.** If half of the gardens are settled soil and half dug beds, it takes away 43 % of the doubt about the screw for a 3 kg rover. The depth alone 34, a rod pushed in 13, the stickiness of the soil nothing. For a 5 kg rover the wheels matter more (30) than the screw (18).

My expectation, written down before the run ([today.txt](today.txt)): 30 / . / . / 50, "the order stays". The screw did worse than I thought, and the order did not stay.

*From here on: the first three versions, with their old numbers.*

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

Same machines, doors moved with the weight. Today's numbers, screw / thrown / laid out / no machine, of 100, pressed as each rover can (at most 1.5 kg):

| Rover | Ends | Pull needed, middle |
|---|---|---|
| 2 kg | 12 / 21 / 22 / 45 | 8 N |
| 3 kg | 10 / 18 / 18 / 54 | 12 N |
| 5 kg | 18 / 7 / 7 / 68 | 18 N |
| **10 kg** | 5 / 2 / 2 / **91** | 35 N |
| **20 kg** | 1 / 0 / 0 / **98** | 69 N |

The small winch pulls 21 N, the light launcher 30. A stronger machine for 17 to 20 kg (goal 2 kg and 150 N) is only an idea, so it is not in the tree. **The sand day still counts for a big rover:** it gives the share of the weight.

## Without printing anything

A pram or toy truck with 5 kg, wheels tied, free and turned. It puts the wheel door on the right side in 84 of 100 cases, the printed cart in 89, freely turning wheels alone in 63. It takes away 15 % of the whole doubt, the full sand day 49: the scoop is missing.

## What is not in it

Slopes. Landing, breaking, knots. The rover's push that turns the screw in with a motor. Bad weather. That people stop when they are tired. Whether somebody needs such a machine: by [our reading of 25 real cases](../who_gets_stuck/what_would_help/WHAT_WOULD_HELP.md) noticing the slip early would have helped most.

`places.py` and `today.py` (today's numbers), `places.txt`, `today.txt`. Older: `tree.py`, `tree.txt`, `inputs.txt`. Page: `make_page.py`.
