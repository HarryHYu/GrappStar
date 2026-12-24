# Why one hour, one piece, seven pulls

The page to print is [ONE_HOUR](ONE_HOUR.md) ([PDF](ONE_HOUR.pdf)).

## How sure is that? (all calculated or guessed)

From [one_hour.txt](one_hour.txt), 6000 invented hours for each line. One pull takes 4.5 to 7.5 minutes (guess, from three readers who played it on paper), one in 12 is spoiled (guess). One pull scatters by 28 % (road posts, pulled by others).

- **How many pulls:** at least 5 that count in 95 of 100 hours, 6 in 74, 7 in 27.
- **If one of the two sums is right** (settled soil): right answer in 86 of 100 hours when the high one is true, 65 when the low one is. Not decided 9 and 30. Too few pulls 5. Wrong: under 1. If the ground may be half or twice as strong as we assume, wrong in 1 to 3 of 100.
- **If the truth lies near the limit** the answer is "not decided" in 72 to 92 of 100. That is honest.
- **The kilos themselves:** with 6 pulls the typical hold is known to a factor of 1.34 up or down.

**Why not two pieces?** Of 100 gardens, the difference is found, and seen clearly, in:

| The one piece really holds | One hour, 4 pairs | One morning, 6 rounds | Two mornings, 12 rounds, first look |
|---|---|---|---|
| 1.21 times as much (our guess) | 10 | 11 | 25 |
| 1.4 times | 22 | 29 | 68 |
| 1.7 times | 46 | 63 | 97 |
| the same: false alarm | 5 | 3 | 3 |

So one hour does not replace the two garden mornings, and neither does one morning. It answers another question. The two sums are two rules of engineers for a post in the ground (Hansen and Broms). Our best guess for every stick and screw in soil uses the high one. In 20 published pulls of shafts with the same proportions the high sum was right on average (0.8 to 1.4 times), the low one 2.9 to 3.5 times too low (`kedge/soil/stick.py`). So a "high" is what we expect, and a small step. A "low" would be the big news: then all our kilos in soil are too high.

**Best in settled soil.** In a dug bed the two sums nearly touch at 1 kg, and a luggage scale reads badly there.

Sums: `one_hour.py`. Page: `make_one_hour.py`. Rule in the programs: `hour_words()` in `garden_analyse.py` and `hourWords()` in `results/core.js`.
