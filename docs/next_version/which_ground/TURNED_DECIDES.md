# Will "cart turned" give the right answer?

24 December 2026. The pull with turned wheels is the one measurement that can settle "how hard must one pull when the wheels turn?". Here we play the morning 20,000 times for each truth. **Calculated from guesses. Nobody has pulled yet.** The rule is the one on the page: middle one of six pulls plus the helper's push, **under 2.1 kg "possible", over 2.9 "none for a 3 kg rover", between "too close to call"**.

Of 100 mornings, the page says possible / too close / none:

| If the truth is | 1.0 kg | 1.7 kg (our guess) | 2.5 kg | 3.0 kg | 4.0 kg | More work |
|---|---|---|---|---|---|---|
| **As on the page before the change** | **92** / 6 / 2 | **70** / 24 / 6 | 8 / 60 / 33 | 0 / 27 / **73** | 0 / 0 / **100** | |
| 12 rounds, not 6 | 92 / 7 / 1 | 71 / 23 / 6 | 6 / 63 / 31 | 0 / 26 / 74 | 0 / 0 / 100 | a second morning |
| Sticks twice as long | 99 / 1 / 0 | 78 / 21 / 1 | 6 / 69 / 25 | 0 / 28 / 72 | 0 / 0 / 100 | new sticks, hands must go twice as far in 4 seconds |
| **Push = half way between the own number and 0.7** | 100 / 0 / 0 | 82 / 18 / 0 | 5 / 74 / 22 | 0 / 27 / 73 | 0 / 0 / 100 | **none. This is the rule now** |
| Half way and long sticks | 100 / 0 / 0 | 92 / 8 / 0 | 4 / 82 / 14 | 0 / 30 / 70 | 0 / 0 / 100 | sticks |
| A second scale on the sticks, in the sand | 100 / 0 / 0 | 97 / 3 / 0 | 3 / 89 / 8 | 0 / 33 / 67 | 0 / 0 / 100 | a scale and one person more, not tried |

- **For 1.0, 3.0 and 4.0 kg the morning is good.** The wrong side comes in 2 of 100 mornings or fewer. For our guess of 1.7 the old rule says the right thing in 70 and the wrong thing in 6, the new one 82 and 0.
- **A truth of 2.5 kg is hopeless, and has to be:** it is the line itself. The honest answer is "too close", and the old rule gives it in 60 of 100, the new one in 74. The old one says "none" in 33 and "possible" in 8, the new one 22 and 5. No extra makes 2.5 decidable. An extra can only make the false certainty rarer.
- **More rounds do not help.** The doubt sits in the helper's push, not in the pulls, and it is the same in every round.
- **Most help for least work:** half way between the number from the dry run and 0.7. It costs nothing. It rests on our guess that helpers push about 0.7 kg. If the dry run shows over 1.3, practise again, as the page says.
- **Why the push is so uncertain:** the dry run counts 4 x (S - D) / D. The 4 is a calculated number, the true one may be 1.5 to 5.5. And one step of the scale (0.1 kg) in S already moves the push by 0.27 kg.

**What this does not show:** sand that differs from one place to the next, a helper who gets tired, wheels turned too slowly. If single pulls scatter 35 % and not 24 %, the first line changes by 6 of 100 at most.

*Decided on 24 December, before any pull: the half way number is used, and it is halved **once**. Own number of the dry run 0.2 / 0.7 / 1.6 gives a push of 0.5 / 0.7 / 1.2 kg. The table above shows the page before this change in its first line. Sum: [turned_decides.py](turned_decides.py), all lines: [turned_decides.txt](turned_decides.txt). The scatter and the push are the guesses of [push_needed.py](push_needed.py).*
