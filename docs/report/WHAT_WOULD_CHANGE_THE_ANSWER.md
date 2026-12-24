# What would change the answer

**Today, for a rover of 3 kg: most likely build none of our machines.** Our computer sum tries 100 imagined places: 58 end with none, 32 with a scoop laid out by hand, 10 with a small screw set before. "None" means that nothing would pass our own strict test marks: in about half of the 58 the scoop or the screw might still have held, by the same sum. In each place every number we had to guess gets one value. Nothing has been measured.

## On 11 January: your three numbers

| Your number | How you get it | Good if |
|---|---|---|
| **A. Cart** | [Sand morning 1](../next_version/which_ground/SAND_DAY.md): drag the 5 kg test cart (it stands in for the rover), sunk to its axles, while a helper turns its wheels. Take the middle of the six pulls from the sheet's table, which already counts the helper's own push | **under 2.5 kg** (our guess: 1.7) |
| **B. Screw** | [First hour](../next_version/set_before/machine/FIRST_HOUR.md): the small screw in the garden | **2 of the first 3 hold 2.5 kg, then 8 of 10 new ones** (if fewer than 2 of the first 3 hold, it has failed and you need no ten; we guess this happens in about 15 of 100 gardens, by our lower sum for the soil in at most 1) |
| **C. Scoop** | [Sand morning 2](../next_version/which_ground/SAND_DAY.md): the heavier scoop, laid out by hand. The middle of the five rounds | **holds 4.4 kg or more** (our guess: 5.5) |

**First check that you can read it at all.** Wait if a number is missing, or if a test stopped before all the rounds on its sheet were done. Wait too if it is close: the cart between 2.1 and 2.9 kg, or a scoop at 4.3 kg (its sheet's pass mark is 4.3, our computer sum's is 4.4). Do that test once more. Still close? Then write "too close to call". That is a result too.

Then take the first line that fits:

1. **A is not good:** build none. B and C do not matter.
2. **A good, B good:** go on with the small screw, set before the crossing.
3. **A good, B not, C good:** go on with the scoop, laid out by hand before the crossing.
4. **A good, B not, C not:** build none.

"Build none" still leaves work: better wheels, stopping as soon as they slip, and writing down what you measured.

## All eight cases

| Cart | Screw | Scoop | Answer |
|---|---|---|---|
| good | good | good | screw |
| good | good | not | screw |
| good | not | good | scoop |
| good | not | not | none |
| not | good | good | none |
| not | good | not | none |
| not | not | good | none |
| not | not | not | none |

Why does the cart come first? The pass marks for screw and scoop assume that pulling the stuck wheels out takes at most half of the weight (2.5 kg for the 5 kg cart). If it takes more, a screw or scoop that passes may still be too weak.

## One number alone

The sum can also be run with only one of the three measured and the others still guesses (of 100 imagined places):

| Measured | No machine |
|---|---|
| nothing | 58 |
| cart under 2.5 kg / 2.5 kg or more | 39 / 100 |
| scoop 4.4 kg or more / under | 32 / 90 |
| screw passes / fails | 32 / 63 |

So one good result is enough to change our answer: the report's first page would then say that a machine is more likely worth building than not.

## What this cannot tell you

- **The pass marks are ours.** A result just above or just below one says little.
- **One garden and one sandbox are one place.** A screw that passes in your garden is an answer for your garden, not for every garden.
- **Our guess for turning wheels may be too kind.** Numbers that other people found suggest about 3 kg for this cart, not 1.7. So do not be surprised if A is not good.
- **Two of our sums for the hold in soil do not agree.** The 58 / 32 / 10 use the high one. With the low one: none 63, scoop 37, screw 0 ([both ends](../next_version/anchor_tests/LOW_END.md)). "Most likely none" stands with both.
- **A cart with locked wheels does not decide anything here.** But how hard locked wheels drag stands behind the 58. Three laboratories measured 0.5 to 0.97 of the weight for one wheel. If a rover sunk to its axles drags no more than that, 46 of 100 places end with none. If it drags as much as we guess for our cart, 58, with our guess of this morning 64 ([sum](../next_version/which_ground/locked_from_half.txt)).
- The drill test of our thrown anchor is not here: it does not change any of these numbers.

The numbers come from the sum behind the answer (`docs/next_version/which_way`): `python3 docs/report/what_would_change.py`.
