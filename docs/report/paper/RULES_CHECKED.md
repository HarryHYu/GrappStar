# How often do our yes / no rules fool us?

24 December 2026. **Nothing has been tried.** All numbers are calculated by [rules_checked.py](rules_checked.py) with a fixed seed ([rules_checked.txt](rules_checked.txt), checked by `test_rules_checked.py`), the garden line by [garden_pulls/two_steps.py](garden_pulls/two_steps.py). Three rules were weak. **They were changed on 24 December, before any try,** in the sheets themselves; the table shows the new ones.

**Wrong yes** = the rule says yes although a try works only 5 times in 10, or although there is no difference at all. **Wrong no** = it does not say yes although a try works 9 times in 10, or although the difference is really as big as we guess. Of 100 times.

| Test | Rule on the sheet | Wrong yes | Wrong no | Weak? |
|---|---|---|---|---|
| **Garden, screw against sticks** | 97 % range after 12 rounds, from half way on once more after 20 | 2 to 3 | 26 / 54 / 75 at 20 / 28 / 40 % scatter, nearly all of them "not decided" | honest, but it often does not decide |
| **Small screw, first hour** | 2 of 3, then 8 of 10 | 3, with its three ways to pass 5 | 10 | no. Strict: a screw that works 8 times in 10 fails in 39 |
| **Drill by hand** | 2 of 3 at 45 degrees and 2 of 3 flat, then 5 of 10 on both, right way 1 cm deeper than wrong way | 10 | 6 | no, if the ten more tries are done. After the first tries alone a wrong yes comes in 25 |
| **One motor** (changed) | 82 g goes up in 3 of 3; one failure: three more, all must go; two failures: stop | 17, and 31 when the second motor gets its chance too | 9 | a little: a wrong yes. So look at the mA as well, see below |
| **Scoop dropped from 1 m** (changed) | 8 of 10. 6 or 7: ten more, 15 of all 20. Else dead | 6 | 1 | no. Strict: our own guess of 7 in 10 passes in 51 |
| **Hand winch** | 4 of 5 | **19** | 8 | a little. Nothing is built or cut after it |
| **Wheel test at the table,** 8 rounds | 7 of 8, middle one 1.2 or more | 3 | 6 (we guess 2.0; with 1.8 it is 14) | no |
| **Sand day, locked / turned** | over 1 in at least 5 of 6 rounds, middle one 1.5 or more | 1 | 0 (we guess 2.9) | no, the best rule of the day |
| **Sand day, locked / free** (changed twice) | the same | 1 | 21 (we guess 1.8) | a little: "in between" in 1 of 5 mornings |
| **Sand day, free / turned** (new) | the same | 1 | 41 (we guess 1.6) | often "in between" |
| **Sand day, scoop / locked** | 5 of 5, middle one 1.5 or more | 1 | 98 (we guess 1.1) | it cannot decide a tie. Expect "in between" in 6 to 7 of 10 mornings |
| **Sand day, door at 2.5 kg** for turned wheels | middle of six, 2.1 to 2.9 is too close | 1 (if it is really 3.3 kg) | 14 too close, 0 closed (we guess 1.7) | no |
| **Big scoop** | average of 5 is 4.3 kg or more | 7 (if it really holds 3.4 kg) | 2 (we guess 5.5) | no |

Sand and wheel lines: 30 % scatter of one pull. The other scatters stand in the text file.

## The three rules that were changed

| | Before | Wrong yes | Wrong no | Now | Wrong yes | Wrong no |
|---|---|---|---|---|---|---|
| One motor | 3 of 3, one failure is a no | 12 | **27** | 3 of 3, or one failure and then 3 of 3 more | 17 | 9 |
| Scoop dropped | 7 of 10; 6: ten more, without a mark | **17** | 1 | 8 of 10, or 6 or 7 and then 15 of all 20 | 6 | 1 |
| Locked / free wheels | 5 of 5 rounds, middle one 2 or more | 0 | **75** | 5 of 6 rounds, middle one 1.5 or more | 1 | 21 |

1. **One motor.** A good motor that fails once by chance, a slipped clip for example, was thrown out in 27 of 100 cases. The price is a few more wrong yes. Against that helps a number that is measured anyway: **the mA at level.** Near 83 the motor has strength to spare, near 149 it has almost none. After the GO a shaft is cut, and that cannot be undone. With a high number try 150 g once before the saw.
2. **Scoop dropped.** Our own guess is 7 of 10. Such a scoop passes in only 51 of 100 cases. That is meant: a big print of 4.4 hours follows.
3. **Locked / free wheels.** The words changed with the mark: "as much as an anchor half as strong again". 2 or more still means "twice as strong". **Changed once more on the same day:** with 1.5 and 5 of 5 rounds it still missed 43. Now there are 6 rounds of three kinds, and one may go the other way. That one round is worth more than extra pulls: with "all rounds" even ten rounds miss 60 (`docs/next_version/which_ground/morning_design.txt`).

## Three things no rule can mend

- **One garden is one garden.** The sums take every try as a new throw of the dice. In one soil tries are alike: all go in, or none. Ten yes in one garden are ten yes *there*, and say little about the next garden.
- **"In between" is not "no".** On sand morning 1 two equal things get a clear "no" in only a third of all mornings, on morning 2 in half. That is why the sheets have a third answer. Use it.
- **Many tests, many chances.** With ten rules that each fool us in 5 of 100, one wrong yes is no surprise. Count every test that was done, also the ones that failed.

## In one sentence for each

Trust a clear yes from the garden, the first hour, the wheels, the dropped scoop and the drill. Look twice at a yes from one motor and from the winch.
