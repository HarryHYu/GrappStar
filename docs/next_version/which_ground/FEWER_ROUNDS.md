# Four rounds or six: what does each pull add?

24 December 2026. **Calculated from guesses, nobody has pulled.** 40,000 played mornings (`fewer_rounds.py`, numbers in `fewer_rounds.txt`). A second sum, written by another helper without this one, says the same.

**Answer: four rounds decide about the machine as well as six. Only TURNED decides it. LOCKED and FREE do nothing for that question.**

## 1. Is a machine for a 3 kg rover possible?

Rule: middle TURNED pull + the helper's push. Under 2.1 kg possible, over 2.9 none, between too close.

| TURNED pulls | Right | Wrong | Too close: no answer |
|---|---|---|---|
| 1 | 80 | 3 | 17 |
| 3 | 81 | 2 | 17 |
| **4** | **81** | **1** | **17** |
| 5 | 81 | 1 | 17 |
| **6** | **82** | **1** | **17** |
| 6, with no scatter at all | 82 | 1 | 17 |

Of 100 mornings. Rounded, so a line can miss 100 by one. If the pulls scatter 35 % and not 24 %, four and six differ by one or two in 100 as well. If one TURNED pull in seven goes wrong and reads 1.6 times too high, four give 80 / 2 / 18, six 81 / 2 / 17.

**More pulls do not make the 17 smaller.** What is left is the helper's push, and that comes from the dry run at home. Longer sticks or a scale on the sticks would make it smaller ([TURNED_DECIDES](TURNED_DECIDES.md)), rounds 5 and 6 do not.

## 2. Do free wheels help a stuck rover?

Rule: LOCKED divided by FREE over 1 in all rounds (six rounds: one may miss), and 1.5 or more in the middle one.

| Rounds | We miss the yes, if our guess is true | Wrong yes, if they are equal |
|---|---|---|
| 4 | 39 of 100 | 1.6 |
| 5 | 45 | 0.7 |
| 6 | **22** | 1.3 |

**Here six rounds are worth it.** Five are not better than four, because five allow no miss and six allow one. Never stop because it looks clear: who looks after rounds 4, 5 and 6 and stops at the first yes is wrong in 2.4 of 100.

## 3. What each kind of pull adds

| Kind | For the machine | For "free wheels help" | Else |
|---|---|---|---|
| **TURNED** | everything. Pulls 4, 5 and 6 add 0.3, 0.1 and 0.3 right answers of 100 | nothing | |
| **LOCKED** | **nothing** | half of it | shows that the cart was really stuck (we guess 4.3 kg, 2.5 to 11.5) |
| **FREE** | **nothing** | the other half | |

**LOCKED divided by TURNED decides nothing.** It says yes in 97 to 100 of 100 mornings if our guess is true, and no plan changes with it.

## What was decided from this (24 December, before any pull)

- **A round is now LOCKED and TURNED, 12 pulls and not 18.** Order: LT, TL, TL, LT, LT, TL. The sticks stay on all morning. Six rounds planned, four count.
- **FREE: three pulls at the end, if there is time. Only a hint.** Three pulls that do not stand in the rounds cannot answer part 2: even three full rounds would miss a true yes in about 4 of 10 mornings.
- By another helper's guessed clock 99 of 100 mornings get four rounds done, 87 if the helper comes an hour late.
- **The price:** "do free wheels help?" gets no answer on this morning. Who wants it needs six rounds with FREE in each, on another day.

**What this does not know:** all pulls come from our guesses. If pulls in real sand scatter much more than 35 %, or drift through the morning, four are worth less than here.
