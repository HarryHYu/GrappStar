# How good were our guesses?

> **PRETEND. These numbers are invented to try the program. Nobody has measured them.**

**57 of 74 guesses were right: 77 of 100. Before the tests we said 61 of 100.** "Right" means that the measured middle lies in the range we wrote down.

- **Every sheet counted once** (many lines of one sheet come from one garden, so they are right or wrong together): 84 of 100, we said 62. **We were not sure enough.** Our ranges could have been narrower.
- 7 of these ranges were so wide (10 times or more from end to end) that being right there is easy. Without them: 75 of 100, we said 59.
- Not judged: 167 not measured, 0 with too few tries, 0 where you stopped at the limit before the pull could show who is right.

![Picture](result.png)

## Which sum was too kind, which too dark?

*Too kind = the real thing was worse for us than the sum said.*

| Sum | Lines | Right | |
|---|---|---|---|
| digging sum 2 | 5 | 0 | **too kind:** things were 5.7 times worse than it said |
| drill sum B | 5 | 1 | **too kind:** things were 2.7 times worse than it said |
| dart motor sum | 6 | 3 | **too kind:** things were 1.4 times worse than it said |
| digging sum 1 | 5 | 3 | **too kind:** things were 1.3 times worse than it said |
| both drill sums | 3 | 2 | **too kind:** things were 1.7 times worse than it said (only 2 lines, says little) |
| wheel rule | 4 | 3 | about right |
| drill sum A | 5 | 4 | **too kind:** things were 2.1 times worse than it said |
| stick formula | 6 | 6 | **too dark:** things were 1.3 times better than it said |
| screw sum | 7 | 7 | about right |
| cart sum | 3 | 3 | about right (only 2 lines, says little) |
| judgement | 10 | 10 | **too kind:** things were 1.2 times worse than it said |
| scoop sums | 2 | 2 | **too kind:** things were 1.4 times worse than it said (only 2 lines, says little) |
| cart sum, second | 3 | 3 | about right (only 2 lines, says little) |
| wheel model | 3 | 3 | **too kind:** things were 1.2 times worse than it said (only 2 lines, says little) |
| digging sums | 1 | 1 | about right (only 1 line, says little) |
| landing simulation | 1 | 1 | about right (only 1 line, says little) |
| launcher sum | 3 | 3 | can only be right or wrong |
| judgement, two sums disagree | 2 | 2 | about right (only 2 lines, says little) |

**Where two sums disagreed:** drill sum: the first was nearer 2 times, the second 0 times. digging sum: the first was nearer 5 times, the second 0 times.

## The guesses that were wrong, worst first

| | We said | Measured | How far out |
|---|---|---|---|
| 2 kg cart, two wheels turned 0 times on the spot, pulled back: highest pull? Sum 2 (TURN_TEST) | 0.1 to 0.4 kg | **2.17** | 5.4 times the top end |
| 2 kg cart, two wheels turned 2 times on the spot, pulled back: highest pull? Sum 2 (TURN_TEST) | 0.2 to 0.8 kg | **3.31** | 4.1 times the top end |
| 2 kg cart, two wheels turned 0.25 times on the spot, pulled back: highest pull? Sum 2 (TURN_TEST) | 0.15 to 0.6 kg | **1.95** | 3.2 times the top end |
| One drill by hand, leaning 45 degrees, ordinary garden ground, push 1000 g, 40 turns: how deep? Sum B (EXPECT) | 61 to 61 mm | **20** | 3.1 times under the low end |
| One drill by hand, leaning 45 degrees, ordinary garden ground, push 1000 g, 40 turns: how deep? Sum A (EXPECT) | 41 to 61 mm | **20** | 2.1 times under the low end |
| One drill by hand, leaning 45 degrees, bed dug that day, push 150 g, 40 turns: how deep? Sum B (EXPECT) | 46 to 61 mm | **23** | 2.0 times under the low end |
| One drill by hand, ordinary ground, 1 kg: how many of 3 tries get past 2 cm in 40 turns? (BITE_TEST) | 2 to 3 of 3 | **1** | 2.0 times under the low end |
| One drill by hand, leaning 45 degrees, bed dug that day, push 300 g, 40 turns: how deep? Sum B (EXPECT) | 61 to 61 mm | **36** | 1.7 times under the low end |
| 2 kg cart, two wheels turned 1 times on the spot, pulled back: highest pull? Sum 2 (TURN_TEST) | 0.2 to 0.8 kg | **1.32** | 1.6 times the top end |
| Leg motor lifts 82 g at 10 cm past level: how many of 3 tries? (ONE_MOTOR) | 3 to 3 of 3 | **2** | 1.5 times under the low end |
| 2 kg cart, two wheels turned 0.5 times on the spot, pulled back: highest pull? Sum 2 (TURN_TEST) | 0.15 to 0.6 kg | **0.9** | 1.5 times the top end |
| One drill by hand, leaning 45 degrees, ordinary garden ground, push 150 g, 40 turns: how deep? Sum B (EXPECT) | 10 to 61 mm | **7** | 1.4 times under the low end |
| Kitchen table: in how many of 5 rounds does the wheel with MATCHES come farther than the taped one? (WHEEL_CHECK) | 4 to 5 of 5 | **3** | 1.3 times under the low end |
| The same on floor and short grass: how many of 6 tries end on the belly? (ONE_MOTOR) | 5 to 6 of 6 | **4** | 1.2 times under the low end |
| Plastic dart on its back, one motor: seconds until it lies on its belly? (new guess of 24 December, before the test) (ONE_MOTOR) | 4 to 5 s | **5.93** | 1.2 times the top end |
| 2 kg cart, two wheels turned 0 times on the spot, pulled back: highest pull? Sum 1 (TURN_TEST) | 0.5 to 2 kg | **2.17** | 1.1 times the top end |
| 2 kg cart, two wheels turned 2 times on the spot, pulled back: highest pull? Sum 1 (TURN_TEST) | 0.8 to 3.2 kg | **3.31** | 1.0 times the top end |

## All that were judged

| Guess | Range | Measured | Tries | |
|---|---|---|---|---|
| EXPECT-ordinary-150-A | 4 to 61 mm | 7 | 3 | right |
| EXPECT-ordinary-150-B | 10 to 61 mm | 7 | 3 | **wrong** |
| EXPECT-bed-150-A | 8 to 61 mm | 23 | 3 | right |
| EXPECT-bed-150-B | 46 to 61 mm | 23 | 3 | **wrong** |
| EXPECT-ordinary-1000-A | 41 to 61 mm | 20 | 3 | **wrong** |
| EXPECT-ordinary-1000-B | 61 to 61 mm | 20 | 3 | **wrong** |
| EXPECT-bed-300-A | 21 to 61 mm | 36 | 3 | right |
| EXPECT-bed-300-B | 61 to 61 mm | 36 | 3 | **wrong** |
| EXPECT-wrongway-A | 3 to 8 mm | 6 | 3 | right |
| EXPECT-wrongway-B | 5 to 14 mm | 6 | 3 | right |
| BITE-wrongway | 0 to 0 of 3 | 0 | 3 | right |
| BITE-ordinary-1000 | 2 to 3 of 3 | 1 | 3 | **wrong** |
| BITE-bed-300 | 2 to 3 of 3 | 3 | 3 | right |
| GARDEN-thick_stick-settled_soil | 1.5 to 11 kg | 7.95 | 6 | right |
| GARDEN-long_screw-settled_soil | 1.1 to 11 kg | 5.9 | 6 | right |
| GARDEN-middle_stick-settled_soil | 1.2 to 9.4 kg | 7.55 | 6 | right |
| GARDEN-long_screw_by_thick_stick-settled_soil | 0.6 to 1.1 times | 0.757 | 6 | right |
| GARDEN-long_screw_by_middle_stick-settled_soil | 0.8 to 1.5 times | 0.845 | 6 | right |
| GARDEN-thick_stick_by_middle_stick-settled_soil | 1 to 1.5 times | 1.04 | 6 | right |
| FIRSTHOUR-600-depth | 1.6 to 3.8 cm | 1.93 | 3 | right |
| FIRSTHOUR-900-depth | 2.4 to 5.6 cm | 3.81 | 3 | right |
| FIRSTHOUR-1500-depth | 3.6 to 10 cm | 4.24 | 3 | right |
| FIRSTHOUR-900-holds | 0 to 1 of 3 | 0 | 3 | right |
| FIRSTHOUR-hole-depth | 8 to 10 cm | 10 | 3 | right |
| FIRSTHOUR-hole-holds | 2 to 3 of 3 | 2 | 3 | right |
| FIRSTHOUR-turning | 0 to 100 g | 42 | 3 | right |
| SAND-locked | 4 to 11.5 kg | 5.6 | 10 | right |
| SAND-locked-end | 3.5 to 6 kg | 4.35 | 10 | right |
| SAND-free | 1.3 to 5.5 kg | 3.3 | 5 | right |
| SAND-free-end | 0.5 to 4 kg | 1.8 | 5 | right |
| SAND-turned | 0.7 to 4.2 kg | 1.6 | 5 | right |
| SAND-half-4cm | 2 to 7 kg | 2.7 | 5 | right |
| SAND-half-10cm | 2.5 to 8 kg | 5.7 | 5 | right |
| SAND-scoop | 3 to 7 kg | 4 | 5 | right |
| SAND-half_by_turned | 1 to 4 times | 1.47 | 5 | right |
| SAND-locked_by_free | 0.7 to 8.8 times | 1.68 | 5 | right |
| SAND-scoop_by_locked | 0.3 to 1.8 times | 0.772 | 5 | right |
| WHEEL5-locked | 3.5 to 9.5 kg | 5.6 | 10 | right |
| WHEEL5-locked-end | 3 to 6 kg | 4.35 | 10 | right |
| WHEEL5-free-old | 1 to 5 kg | 3.3 | 5 | right |
| WHEEL5-locked_by_free | 1.1 to 3.2 times | 1.68 | 5 | right |
| WHEEL-table-locked | 215 to 600 g | 371 | 8 | right |
| WHEEL-table-turning | 70 to 310 g | 246 | 8 | right |
| WHEEL-table-ratio | 1.2 to 3.5 times | 2.1 | 8 | right |
| WINCH-free | 0.3 to 2 kg | 1.5 | 5 | right |
| WINCH-works | 4 to 5 of 5 | 4 | 5 | right |
| WHEELCHECK-ribs | 4 to 5 of 5 | 3 | 5 | **wrong** |
| DIGIN-turns | 0.5 to 3.5 turns | 1.66 | 3 | right |
| TURN-0-sum1 | 0.5 to 2 kg | 2.17 | 3 | **wrong** |
| TURN-0-sum2 | 0.1 to 0.4 kg | 2.17 | 3 | **wrong** |
| TURN-0.25-sum1 | 0.75 to 3 kg | 1.95 | 3 | right |
| TURN-0.25-sum2 | 0.15 to 0.6 kg | 1.95 | 3 | **wrong** |
| TURN-0.5-sum1 | 0.75 to 3 kg | 0.9 | 3 | right |
| TURN-0.5-sum2 | 0.15 to 0.6 kg | 0.9 | 3 | **wrong** |
| TURN-1-sum1 | 0.8 to 3.2 kg | 1.32 | 3 | right |
| TURN-1-sum2 | 0.2 to 0.8 kg | 1.32 | 3 | **wrong** |
| TURN-2-sum1 | 0.8 to 3.2 kg | 3.31 | 3 | **wrong** |
| TURN-2-sum2 | 0.2 to 0.8 kg | 3.31 | 3 | **wrong** |
| SCOOPDROP-nose | 5 to 9 of 10 | 7 | 10 | right |
| HOOK-hits | 5 to 9 of 10 | 6 | 10 | right |
| ONEMOTOR-82g | 3 to 3 of 3 | 2 | 3 | **wrong** |
| ONEMOTOR-214g | 0 to 0 yes or no | 0 | 1 | right |
| ONEMOTOR-60g-mA | 60 to 115 mA | 84.7 | 3 | right |
| ONEMOTOR-82g-mA | 75 to 149 mA | 108 | 3 | right |
| ONEMOTOR-belly | 5 to 6 of 6 | 4 | 6 | **wrong** |
| SHOT-far-1-yes | 1.2 to 1.84 m | 1.41 | 6 | right |
| SHOT-far-2-yes | 2.55 to 3.91 m | 2.79 | 6 | right |
| SHOT-far-3-yes | 3.53 to 5.4 m | 3.6 | 6 | right |
| ONEMOTOR-seconds-2 | 4 to 5 s | 5.93 | 3 | **wrong** |
| WHEELCHECK-wide-2 | 3 to 5 of 5 | 4 | 5 | right |
| WHEELCHECK-cup-2 | 5 to 16 g | 11.3 | 1 | right |
| DIGIN-cup-2 | 5 to 16 g | 6.76 | 1 | right |
| DIGIN-SCOOP-30cm | 2 to 9 of 10 | 6 | 10 | right |
| DIGIN-SCOOP-1m | 2 to 9 of 10 | 6 | 10 | right |

**What this cannot say:** one garden, one sand, one pair of hands. A wrong guess is a result, not a failure. Write down what we should change in the sum, and why.
