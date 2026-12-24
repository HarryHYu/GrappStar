# How often do our yes / no rules fool us?

24 December 2026. **Nothing has been tried.** All numbers are calculated by [rules_checked.py](rules_checked.py) with a fixed seed ([rules_checked.txt](rules_checked.txt), checked by `test_rules_checked.py`), the garden line by [garden_pulls/two_steps.py](garden_pulls/two_steps.py). Nobody has changed a rule yet: this page says where one is weak, and what would mend it.

**Wrong yes** = the rule says yes although a try works only 5 times in 10, or although there is no difference at all. **Wrong no** = it does not say yes although a try works 9 times in 10, or although the difference is really as big as we guess. Of 100 times.

| Test | Rule on the sheet | Wrong yes | Wrong no | Weak? |
|---|---|---|---|---|
| **Garden, screw against sticks** | 97 % range after 12 rounds, once more after 20 | 2 to 3 | 24 / 53 / 74 at 20 / 28 / 40 % scatter, nearly all of them "not decided" | honest, but it often does not decide |
| **Small screw, first hour** | 2 of 3, then 8 of 10 | 3, with its three ways to pass 5 | 10 | no. Strict: a screw that works 8 times in 10 fails in 39 |
| **Drill by hand** | 2 of 3 at 45 degrees and 2 of 3 flat, then 5 of 10 on both, right way 1 cm deeper than wrong way | 10 | 6 | no, if the ten more tries are done. After the first tries alone a wrong yes comes in 25 |
| **One motor** | 82 g goes up in 3 of 3 | 12, and 23 when the second motor gets its chance too | **27** | **yes, in both directions** |
| **Scoop dropped from 1 m** | 5 or fewer: dead. 6: ten more | **17** | 1 | **yes.** And nobody wrote down how many of the ten more must work |
| **Hand winch** | 4 of 5 | **19** | 8 | a little. Nothing is built or cut after it |
| **Wheel test at the table,** 8 rounds | 7 of 8, middle one 1.2 or more | 3 | 6 (we guess 2.0; with 1.8 it is 14) | no |
| **Sand day, locked / turned** (the "5 of 5") | over 1 in 5 of 5, middle one 1.5 or more | 1 | 3 (we guess 2.9) | no, the best rule of the day |
| **Sand day, half speed / turned** | the same | 1 | 43 (we guess 1.8) | often "in between", the page says so |
| **Sand day, locked / free** | 5 of 5, middle one **2** or more | 0 | **75** (we guess 1.8) | **yes: the mark lies above our own guess** |
| **Sand day, scoop / locked** | 5 of 5, middle one 1.5 or more | 1 | 98 (we guess 1.1) | it cannot decide a tie. Expect "in between" in 6 to 7 of 10 mornings |
| **Sand day, door at 2.5 kg** for turned wheels | middle of five, 2.1 to 2.9 is too close | 1 (if it is really 3.3 kg) | 15 too close, 0 closed (we guess 1.7) | no |
| **Big scoop** | average of 5 is 4.3 kg or more | 7 (if it really holds 3.4 kg) | 2 (we guess 5.5) | no |

Sand and wheel lines: 30 % scatter of one pull. The other scatters stand in the text file.

## The three rules to mend, before the first try

1. **One motor.** A good motor that fails once by chance, a slipped clip for example, is thrown out in 27 of 100 cases. *New rule: "82 g goes up in 3 of 3: GO. One failure: three more tries, and all three must go up. Anything else: STOP."* Then a good one is lost in 9 instead of 27, and a bad one gets through in 17 instead of 12. Against that helps a number that is measured anyway: **the mA at level.** Near 83 the motor has strength to spare, near 149 it has almost none. After the GO a shaft is cut, and that cannot be undone. So with a high number try 150 g once before the saw.
2. **Scoop dropped.** *New rule: "8 or more of 10: passed. 6 or 7: ten more, and 15 of all 20 must work. 5 or fewer: dead."* The wrong yes falls from 17 to 6. A scoop that works 9 times in 10 still passes in 99.
3. **Locked / free wheels.** *Take 1.5 as the mark, as in all other lines of that day.* Then our own guess gives a yes in 57 instead of 25 of 100, and a wrong yes still comes in only 1. The sentence must change with it: "as much as an anchor half as strong again", not "twice as strong". Keep 2 as a second, higher step.

## Three things no rule can mend

- **One garden is one garden.** The sums take every try as a new throw of the dice. In one soil tries are alike: all go in, or none. Ten yes in one garden are ten yes *there*, and say little about the next garden.
- **"In between" is not "no".** On the sand day two equal things get a clear "no" in only half of all mornings. That is why the sheets have a third answer. Use it.
- **Many tests, many chances.** With ten rules that each fool us in 5 of 100, one wrong yes is no surprise. Count every test that was done, also the ones that failed.

## In one sentence for each

Trust a clear yes from the garden, the first hour, the wheels and the drill. Look twice at a yes from the dropped scoop and the winch. Do not trust a no from one motor after a single failure.
