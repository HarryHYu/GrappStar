# The whole January, played 1,000 times

24 December 2026. **Nothing has been tested. This is a game on paper:** [january.py](january.py) draws a garden, a patch of sand and a 3 kg rover that nobody sees, lets the student do all tests by today's rules (sand morning 1 with 6 rounds of 3 kinds), and then compares every answer with the hidden truth. In 1 of 4 cases a truth comes from a pot where we are **badly wrong**. All shares are calculated from guesses; from one 1,000 months to the next they move by 1 or 2.

**Guessed:** 8 mornings are planned. Rain takes 1 of 4 (for sand 1 of 3), and 1 of 10 is skipped. **So only about 5 of 8 happen.**

## Short answer

1. **The month nearly always teaches something, but in the order of the calendar it seldom answers the big question.** Which machine, or none? A clear and right answer in 33 of 100 months, a wrong one in 5, **none in 62.**
2. **With 8 equal mornings it is better to do the two sand mornings before the two garden mornings: 59 right, 10 wrong, 30 without an answer.** Same tests, same hours.
3. **Most for each hour: the drill by hand** for a sure answer, **the first hour with the small screw** for the choice of the machine.

**The two real calendars** (garden stays on 28 and 29 December; guessed: 15 of 100 mornings at home and 40 of 100 trips to the sand do not happen): with both competitions and one sand morning on 10 January the machine question ends 14 / 1 / 84 (right, wrong, open), with only Diamond and sand on 2 or 3 and on 9 or 10 January 31 / 4 / 65.

## How the month ends, of 100 months

| Question | Calendar order: right / wrong / no answer | Sand before garden |
|---|---|---|
| **Which machine, or none?** (all tests together) | **33 / 5 / 62** | **59 / 10 / 30** |
| Does the drill get in? Plan YES, HALF or NO | 97 / 3 / 0 | 97 / 3 / 0 |
| Can a 3 kg rover set the small screw? | 82 / 3 / 14 | 82 / 3 / 14 |
| Does the thread count? (garden) | 34 / 1 / 65 | 14 / 0 / 86 |
| Do free wheels help? (sand 1) | 46 / 1 / 53 | 64 / 1 / 34 |
| Do turned wheels need under half of the weight? (sand 1) | 56 / 1 / 42 | 79 / 2 / 20 |
| Does the scoop hold more than the locked cart needs? (sand 2) | 21 / 3 / 76 | 51 / 6 / 43 |
| Right answers of the last six | 3.4 | 3.9 |

- **Wrong answers are rare because the rules prefer to say nothing.** Still, at least one of the six is wrong in 11 to 15 of 100 months.
- **Which way is it wrong?** "Build it" is nearly never wrong (2 of 30). **"No machine" is wrong in 9 of 40:** then a machine would have held one and a half times what the rover needs.
- **If we are badly wrong everywhere,** the month still works: 35 right, 6 wrong (calendar). Big errors are easy to see.
- *97 for the drill: a few tries find the same plan as endless tries would. It does not say that our drill sums are right.*

## Which test gives the most for each hour?

| Test, done to its end, no rain | Hours | Clear and right / wrong | Doubt about the machine it takes away, for each hour |
|---|---|---|---|
| **Drill, first lines** | 0.5 | **94 / 3** | 0 |
| **Small screw, first hour** | 1 | 63 / 0 | **9 %** |
| Small screw, with ten more sticks | 1.2 on average | 82 / 3 | 8 % |
| Sand morning 1 (two questions) | 3.4 | 67 / 1 and 82 / 2 | 6 % |
| Sand morning 2 | 3.5 | 65 / 8 | 4 % |
| Garden, two mornings | 5.5 | 36 / 1 | 0 |

## What could be dropped?

- **The third garden morning: nothing is lost.** In this month it is hardly ever reached (5 of 100).
- **Dug bed and ten more tries of the drill: do not give them a morning of their own.** Without them the drill's plan is still right in 94 instead of 97. The saved morning brings 5 to 12 more right answers about the machine. **What the count does not see:** the bed also chooses between road A and road B. So do it at the end of another day, or last.
- **The garden mornings** add nothing to the choice of the machine. They are the garden paper and film shots, so they stay.
- **Never drop** the small screw or a sand morning: each costs 13 to 41 right machine answers.

## Only three mornings are free?

Rain and skipping still take one of the three. Then:

| Three mornings | Machine: right / wrong / open | Right answers of six |
|---|---|---|
| Calendar order | 0 / 0 / 100 | 1.7 |
| **Drill and first hour, sand 1, sand 2** | **18 / 2 / 79** | **2.6** |

**So with three mornings: no garden.** Even then the big question stays open in 4 of 5 months: say so, do not guess. With 6 planned mornings, sand first, it is answered right in 44 of 100.

## How sure is this?

- **"Sand first" won in each of the nine changed games** (no rain, twice the rain, more scatter, more broken pieces, more errors of ours). Without any rain the gain is small: 69 instead of 65. **The gain comes from the bad days.** What stands last is what gets lost.
- **Checked against older programs:** the shares of garden and small screw agree with `two_steps.py` and `one_rule.py`.
- **The game does not know:** hand-in dates and film days. The garden comes first in the real calendar because it needs one print of 3 hours and no trip, the cart 8 hours of printing and dry sand (a pram works too). It also does not know tired arms, and that rain comes several days in a row.
- **The weakest guesses:** 8 mornings, the rain, and "badly wrong in 1 of 4". All numbers: [january.txt](january.txt).
