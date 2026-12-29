# The garden pulls: the paper that could be finished first

**Nothing has been pulled.** This is a registered plan in the shape of a paper: everything is written down before the first pull, and red gaps wait for the numbers. Most of it was drafted by an AI helper. The students correct it, sign it, do the test, and write every sentence new.

**It is not a second paper.** The folder above already had one on the same question, "does a printed screw hold like its full width or like its core?" (`../paper/paper.pdf`, 120 to 168 pulls). This is its short first step with the pieces and the two mornings of the garden day: **36 pulls of three pieces** (thick stick, long screw, middle stick), and 24 more only if they do not decide. The other pieces of the plate come on a third day and are not in this paper. `../ONE_MORNING.md` is the still shorter version without the middle stick. The big plan stays for later.

| File | What it is |
|---|---|
| **garden_pulls.pdf** | the plan, 4 pages. Print it, date it and sign it before the first pull |
| [SOURCES.md](SOURCES.md) | the 12 papers, and what was really read of each |
| [WHERE_TO_SEND.md](WHERE_TO_SEND.md) | where it fits, what they say about AI and about authors under 18, cost, time |
| fill.py | after the test: `python3 fill.py my_pulls.csv` fills the gaps, tables and figure from the table of the phone page, and keeps the one paragraph of the discussion that fits |
| [WORTH_A_THIRD_MORNING.md](WORTH_A_THIRD_MORNING.md) | undecided after 12 rounds: go on, or use the morning for something else? With the odds. The half way rule comes from here |
| two_steps.py, two_steps.txt | the rule, its two marks, and what it can find |
| eight_whole.py, eight_whole.txt | why 8 whole rounds of 12 are enough, on invented gardens |
| whole_way.py, whole_way.txt | how often the verdict is true, through the real program, with the usual mishaps |
| swap_and_rain.py, swap_and_rain.txt | two slips swapped, a reader who knows the piece, rain between the mornings |
| test_fill.py | checks the filler with invented tables, and that this plan says the same as the garden sheets |
| garden_pulls.tex, make_paper.sh | the text, and how to make the PDF |

The table is read and cleaned, and the figure drawn, by the program of the garden team, `docs/next_version/anchor_tests/first_numbers`. The ranges and the two steps come from `two_steps.py`.

## The rule in three sentences

> **After 12 rounds the program works out the 97 % range of both ratios, and if the answer is yes, no or between, we are finished. Under half way after round 12 = stop, answer: no clear difference in this ground. From half way on we pull 8 more rounds on another day, work out the same range once more from all 20, and write down that answer, also if it is still "not decided".**

**What is "half way"? You can check it with two numbers on the page.** The program multiplies:

| | Multiply | Half way or more if it is |
|---|---|---|
| Screw against **middle** stick | the ratio x the **low** end of its range | **1 or more** |
| Screw against **thick** stick | the ratio x the **high** end of its range | **1 or less** |

**One of the two is enough.** Example with made up numbers: middle stick 1.20 (0.90 to 1.60): 1.20 x 0.90 = 1.08, that is over 1, so go on. Middle stick 1.10 (0.80 to 1.51): 0.88, and thick stick 0.95 (0.70 to 1.29): 1.23. Both miss, so stop. *Very close to 1? The program decides, it has more digits.*

*Added on 24 December 2026, before any pull. Before, step 2 always followed when step 1 did not decide.* For the middle stick we expect a product of **0.92 (0.66 to 1.24)**, calculated from invented gardens, and we are 70 % sure of the range.

**Bad films.** The answer comes after 12 rounds, not earlier. At least 8 of them whole. Whole = all three pulls count. Fewer than 8: a third morning. Fixed on 24 December 2026, before any pull, and tried on 300 000 invented gardens of each kind (`eight_whole.py`, `eight_whole.txt`), 97 % range, both looks:

| Of 100 invented gardens, a wrong clear answer (scatter 20 / 28 / 40 %) | all 12 whole | 8 to 11 whole, bad by chance | 8 to 11 whole, bad more often at high pulls |
|---|---|---|---|
| Both pieces equal | 4.7 | 4.8 | 4.8 |
| One holds 1.2 times as much | 0.00 / 0.02 / 0.08 | 0.01 / 0.04 / 0.16 | 0.00 / 0.03 / 0.15 |
| One holds 1.5 times as much | 0.00 | 0.00 | 0.00 |

So 8 is not worse than 12 for equal pieces (the 0.1 is about what the dice give). At 1.2 it is a little worse, by less than 2 in 1000. The price is another one: a true difference is found less often. At 1.2 and 28 % scatter in 29 of 100 with 8 whole rounds, in 42 with 12. Down to 6 the numbers look the same, but then only 22 of 100 would find it, so we stay at 8.

**One thing the rule cannot mend:** if only the high pulls of ONE piece get lost (a jerk, just when the screw lets go), equal pieces look different in 8 to 10 of 100 gardens. That is so with any number of rounds, and a round done again does not help. What helps: the reader does not know which piece it was, and we write down which films were lost.

The eight extra rounds are numbered 41 to 48. Same pieces, same garden, fresh ground, the printed order, the same blind reader.

**Why 97 % and not 95?** Whoever looks twice is fooled more often by luck. With 95 % at both looks two equal pieces would look different in 8 of 100 gardens. With 97 % it is at most 5: a wrong yes in 2 or 3, a wrong no in 2 or 3. Stopping early can only take such cases away. Calculated in two ways (`two_steps.py`).

## Before you sign: be ready for "not decided"

By our sums the wide stick holds only 1.21 times as much as the narrow one. So the test looks for a small step.

| One pull scatters by | Right answer | Not decided at the end | Gardens that need step 2 | Smallest difference found in 80 of 100 gardens |
|---|---|---|---|---|
| 20 % (our hope for one small patch) | 74 of 100 | 24 | 42 | 1.23 times |
| 28 % (assumed, from timber and steel road posts in pairs) | 46 | 52 | 48 | 1.33 times |
| 40 % (wooden stakes, pulled by others) | 25 | 73 | 43 | 1.51 times |

**Those are gardens where nothing goes wrong.** With what does go wrong (12 of 100 pulls lost, rain between the days, two slips swapped in every second garden, one lost decimal point in 100) the right answer comes in only 47 / 28 / 13 of 100 at 20 / 28 / 40 % scatter, and 51 / 70 / 85 stay undecided. False sentences do not become more: at most 4 of 100 for pieces that differ as calculated (`whole_way.py`, `whole_way.txt`: 2000 invented gardens for each line, through the real program). If one piece really holds 1.4 times as much as the thick stick, or the other way round, a false sentence comes in under 1 of 100, and the right side is found in 91 (stick better) and 64 (screw better) of 100 at 28 %, rough 65 and 46. **One case is worse than 5:** if all three pieces held the same, one of the two sentences would be false in about 7 of 100. We do not expect that.

**Two slips swapped in the garden** (`swap_and_rain.py`, 2000 invented gardens a line, scatter 28 %). One swapped round changes the verdict in 25 of 100 gardens if the screw holds as much as one of the two sticks, in 1 to 16 if one piece is better by 1.4. It mostly moves the verdict to or from "not decided": false sentences do not become more. Nobody can find it later in the kilos. So it must be seen at once:

| Habit | Sees a wrong slip | Sees a wrong piece | Does the reader stay blind? | Cost |
|---|---|---|---|---|
| Slip by the form (until today) | no | no | yes | none |
| Slips in a pile, always the top one | yes | no | yes | none |
| **T, L or M on the back, compared with the piece before the film** | **yes** | **yes** | **yes, the back is not in the film** | 5 minutes the evening before, 2 seconds a pull (guess) |
| Piece in the film, or its name said aloud | yes | yes | **no** | none |

We take the third. If each look is forgotten in 1 of 10 cases (GUESSED), 9 of 10 swaps are found. The last one costs too much: a reader who knows the piece and reads the screw 10 % too high makes false answers in 8 of 100 gardens instead of 4, with 20 % in 25.

**Rain between the two mornings: the same ground for the comparison.** In six loamy Danish soils the cohesion was 0.43 to 0.71 times as big at 30 hPa (very wet) as at 100 hPa (drained) ([Schjonning 1991](https://dcapub.au.dk/pub/S_beretning_2176_1991.pdf), Appendix 12). By our two sums all pulls then fall to 0.45 to 0.76, thick and middle stick alike: one through the other stays the same to 1 in 100. The verdict does not change at all. **What the sums do not know:** if wet soil hurts the turned screw more than the sticks. 8 % more, and false answers rise from 4 to 7 of 100 for a screw that equals the thick stick, 14 % more: 15. So: go on once nothing shines or sticks at 8 cm. Sand has drained after some hours, clay after 2 to 3 days (FAO, in `docs/next_version/dry_ground/DRY_GROUND.md`).

**So plan the third morning from the start:** it is needed in 4 to 5 of 10 gardens. "Not decided" can still be printed: it says what is ruled out. A screw that is really 1.5 times better than the thick stick shows in 98 of 100 gardens. **After round 48 nobody pulls another one, however nearly good it looks.**

## What makes or breaks it

1. Signed and dated before the first pull.
2. The reader sees no form and decides which pulls count.
3. "A screw, turned in, against a stick, hammered in." Never "the thread" alone.
4. All pulls in the table, also the ugly ones.
