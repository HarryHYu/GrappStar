# Why one hour, one piece, five to seven pulls

The page to print is [ONE_HOUR](ONE_HOUR.md) ([PDF](ONE_HOUR.pdf)).

## How sure is that? (all calculated or guessed)

From [one_hour.txt](one_hour.txt), 6000 invented hours for each line. One pull takes 4.5 to 8 minutes (guess, from five readers who played on paper), one in 10 is spoiled (guess). One pull scatters by 28 % (our assumption; our sum from pairs of one timber and one steel road post gives this, but these are not repeated pulls).

- **How many pulls:** at least 5 that count in 87 of 100 hours, 6 in 52, 7 in 4. The adult ten minutes late: 76. Late and slow: 60. Twenty minutes late: 8. Nothing done the day before: 0.
- **If one of the two sums is right** (settled soil): right answer in 80 of 100 hours when the high one is true, 61 when the low one is. Not decided 8 and 26. Too few pulls 13. Wrong: under 1. If the ground may be half or twice as strong as we assume, wrong in 1 to 3 of 100.
- **If the truth lies near the limit** the answer is "not decided" in 64 to 83 of 100. That is honest.
- **The kilos themselves:** with 6 pulls the typical hold is known to a factor of 1.34 up or down.

**Why not two pieces?** Of 100 gardens, the difference is found, and seen clearly, in:

| The one piece really holds | One hour, 4 pairs | One morning, 6 rounds | Two mornings, 12 rounds, first look |
|---|---|---|---|
| 1.21 times as much (our guess) | 10 | 11 | 25 |
| 1.4 times | 22 | 29 | 68 |
| 1.7 times | 46 | 63 | 97 |
| the same: false alarm | 5 | 3 | 3 |

So one hour does not replace the two garden mornings, and neither does one morning. It answers another question.

**Played on 24 December 2026 by two fresh readers with a clock** (invented pulls, the first version of the page). Quick pair: 4 good pulls at minute 50, 5 at the end, an answer. Slow student, adult ten minutes late: 2 at minute 50, 3 at the end, no answer. So the practice pull and the check of the scale went out of the hour, the film of pull 81 is played instead, and the page says what may be done alone and what "other" means. **Played again, slow and late, on the new page:** 3 at minute 50, 4 at the end, still one short, everything packed at minute 68. After that the page got the second stick, which already stands in the next place (it saves a minute or two a pull, guess, not played). Still too few? A second hour.

## The two sums, and which one is nearer: open

Both are rules of engineers for a post in the ground: the high one from Brinch Hansen, the low one from Broms. **Our best guess for every stick and screw uses the high one. It was fixed before what follows and does not change.**

**One term makes the low sum low: how much the stickiness of the soil (cohesion) counts.** The low rule was made for wet clay without friction and counts it 3 to 5 times. The high rule lets friction help and counts it 11 to 30 times. Put only this factor from the high sum into the low one, and 1.5 kg becomes 5.8, the same as the high sum. The weight of the soil changes nothing ([two_sums.txt](two_sums.txt)).

**What others measured points both ways.** (Corrected on 24 December: the first version of this table left out the second line, a test that fits the high sum and was already in our own papers.)

| Measured by others | How near to our pull | Which sum fits |
|---|---|---|
| 20 shafts, over 1 m deep, same proportions as our stick (`kedge/soil/stick.py`) | right shape, much bigger | **high** (0.8 to 1.4 times). The low one 3 times too low |
| Steel tines 25 to 102 mm wide, upright, 5 to 15 cm deep, pushed along, strength of the soil measured, 7 kinds (1984, [our table](../set_before/hold_checked/README.md)) | same depth, known soil, but wider than our stick and held upright | **high** (1.0 to 2.0 times). The low one 3 to 9 times too low |
| Steel tines 10 and 51 mm wide, upright, **15 cm deep, pulled sideways,** sandy clay loam, strength of the soil measured ([Manuwa and Ademosun 2007](https://cigrjournal.org/index.php/Ejounral/article/download/843/837/837), Table 3) | nearest in depth and width with a known soil. But a tine is held upright and goes on at 1 m/s, our stick tips over slowly | **low** (0.9 to 2.0 times). The high one 3 to 6 times too high |
| Tent stakes, 6 inch, pulled at right angles, loamy ground 83 N, sandy 32 N, mean of 6 places ([Jordan 2024](https://backpackinglight.com/how-do-tent-stakes-interact-with-soils-to-create-holding-power/)) | nearest in how it moves. But thickness, depth, water and strength of the soil are not written | **high,** if the ground was like our settled soil and damp sand. It can not be checked |

So more speaks for the high one, but one test speaks clearly against it. What the low one would change in our decisions: [LOW_END](LOW_END.md). In a short search we found nothing under 15 cm deep that was pulled over at the ground line, like our stick, in a soil with known strength. That is why the hour is worth it: nobody can say now what comes out. **Found after our guesses were fixed. After the test this table may stand beside the result, not before in place of a guess.** One reason that may lie behind the tines: strength measured under a heavy load often counts too much stickiness for the first few centimetres (our idea, not checked).

**Best in settled soil.** In a dug bed the two sums nearly touch at 1 kg, and a luggage scale reads badly there.

Sums: `one_hour.py`, `two_sums.py`. Page: `make_one_hour.py`. Rule in the programs: `hour_words()` in `garden_analyse.py` and `hourWords()` in `results/core.js`.
