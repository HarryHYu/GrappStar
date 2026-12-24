# The garden pulls: the paper that could be finished first

**Nothing has been pulled.** This is a registered plan in the shape of a paper: everything is written down before the first pull, and red gaps wait for the numbers. Most of it was drafted by an AI helper. The students correct it, sign it, do the test, and write every sentence new.

**It is not a second paper.** The folder above already had one on the same question, "does a printed screw hold like its full width or like its core?" (`../paper/paper.pdf`, 120 to 168 pulls). This is its short first step with the pieces and the two mornings of the garden day: **36 pulls of three pieces** (thick stick, long screw, middle stick), and 24 more only if they do not decide. The other pieces of the plate come on a third day and are not in this paper. `../ONE_MORNING.md` is the still shorter version without the middle stick. The big plan stays for later.

| File | What it is |
|---|---|
| **garden_pulls.pdf** | the plan, 4 pages. Print it, date it and sign it before the first pull |
| [SOURCES.md](SOURCES.md) | the 12 papers, and what was really read of each |
| [WHERE_TO_SEND.md](WHERE_TO_SEND.md) | where it fits, what they say about AI and about authors under 18, cost, time |
| fill.py | after the test: `python3 fill.py my_pulls.csv` fills the gaps, tables and figure from the table of the phone page, and keeps the one paragraph of the discussion that fits |
| [WORTH_A_THIRD_MORNING.md](WORTH_A_THIRD_MORNING.md) | undecided after 12 rounds: go on, or use the morning for something else? With the odds. **It proposes a stricter rule, not decided yet** |
| two_steps.py, two_steps.txt | the rule, its two marks, and what it can find |
| test_fill.py | checks the filler with invented tables, and that this plan says the same as the garden sheets |
| garden_pulls.tex, make_paper.sh | the text, and how to make the PDF |

The table is read and cleaned, and the figure drawn, by the program of the garden team, `docs/next_version/anchor_tests/first_numbers`. The ranges and the two steps come from `two_steps.py`.

## The rule in two sentences

> **After 12 rounds the program works out the 97 % range of both ratios, and if the answer is yes, no or between, we are finished. If it is "not decided", we pull 8 more rounds on another day, work out the same range once more from all 20, and write down that answer, also if it is still "not decided".**

The eight extra rounds are numbered 41 to 48. Same pieces, same garden, fresh ground, order from the die, the same blind reader.

**Why 97 % and not 95?** Whoever looks twice is fooled more often by luck. With 95 % at both looks two equal pieces would look different in 8 of 100 gardens. With 97 % it is 5: a wrong yes in 2 or 3, a wrong no in 2 or 3. Calculated in two ways (`two_steps.py`).

## Before you sign: be ready for "not decided"

By our sums the wide stick holds only 1.21 times as much as the narrow one. So the test looks for a small step.

| One pull scatters by | Right answer | Not decided after both steps | Gardens that need step 2 | Smallest difference found in 80 of 100 gardens |
|---|---|---|---|---|
| 20 % (our hope for one small patch) | 76 of 100 | 22 | 52 | 1.22 times |
| 28 % (road posts, pulled by others) | 47 | 50 | 74 | 1.32 times |
| 40 % (wooden stakes, pulled by others) | 26 | 71 | 85 | 1.49 times |

**So plan the third morning from the start:** it is needed in half of all gardens or more. "Not decided" can still be printed: it says what is ruled out. A screw that is really 1.5 times better than the thick stick shows in 99 of 100 gardens. **After round 48 nobody pulls another one, however nearly good it looks.**

## What makes or breaks it

1. Signed and dated before the first pull.
2. The reader sees no form and decides which pulls count.
3. "A screw, turned in, against a stick, hammered in." Never "the thread" alone.
4. All pulls in the table, also the ugly ones.
