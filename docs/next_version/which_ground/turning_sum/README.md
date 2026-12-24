# Can a sum say how hard one must pull when the wheels turn?

24 December 2026. **No, not this one. It failed its exam: 1 of 4 laboratories, 3 were needed.** So there is no new number for the rover. "0.3 (0 to 0.8), careful 0.6" stays what it was: a judgement.

## What was tried

The usual textbook sum for a wheel that turns in sand (Wong and Reece): how the sand presses and rubs under the rim. Two published repairs were added, one for small wheels and one for wheels that dig themselves deeper when they slip. The pass mark, the measured pulls and the sum were committed **before the first run** (84d6a052). Only the title and address of source A were written out in full later.

**Pass mark:** the middle error of the pull is 30 % or less at 3 of 4 laboratories. Slip 0.15 to 0.75 only. Slip 0.6 means: the rim runs 2.5 times as fast as the rover moves.

| Laboratory | Wheel, load on it | Pull measured, share of the load | Pull by the sum | Middle error | |
|---|---|---|---|---|---|
| A: [wheels on weak soil, i-SAIRAS 2010](https://k-nagatani.org/pdf/2010-iSAIRAS-STO-online.pdf), fine dry sand | 12, 20, 33 cm with short ribs, 3 kg | 0.07 to 0.34 | 0.05 to 0.30 | 19 % | pass |
| B: [arXiv 1901.10667](https://arxiv.org/pdf/1901.10667), builder's sand | 26 cm, smooth, 13 kg | 0.14 to 0.19 | 0.40 to 0.57 | 195 % | **fail** |
| C: [rover wheels, 2013](https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_IROS_2013/media/files/0376.pdf), soft test sand | 31 cm, smooth, 8 kg | 0.19 | 0.29 to 0.45 | 121 % | **fail** |
| D: [Moon rover wheel, 2025](https://link.springer.com/article/10.1007/s11214-025-01164-8), fine dry sand | 20 cm, long ribs, 2.5 kg | 0.30 to 0.52 | 0.20 to 0.27 | 34 % | **fail**, by little |

Pull here means: the wheel **pushes forward** by that much. Measured by the four laboratories, read off their figures by us.

## What we learn from it

- **It is most wrong where it matters for safety.** For the smooth wheels it promises two to three times the push that was measured. A rover would look easier to free than it is.
- **The smallest wheel is the nearest to ours, and there the sum goes wrong with slip:** 12 cm, slip 0.74, measured 0.21, sum 0.05. The laboratory passes only because of its bigger wheels.
- **No simple repair.** Afterwards we tried 64 other settings ([after.txt](after.txt)). None passes all four, or even three. Ribbed wheels want one setting, smooth wheels another.
- Wheels that turn too slowly (B and C, not in the mark): the sum holds back 1.5 to 2.4 times as hard as measured.
- **In all four tests the wheel started on top of the sand and found its own depth** (B and C: 1 to 3 cm, D: up to about 3 cm deeper than at the start, A: not given). None was dug in to the axle. Even a sum that passes here would not be tested for our case.

**So the question about the helper with sticks can not be answered by a sum.** Its guess for the sand morning (1.0 kg on the scale, 0 to 3.5, before the helper's push is added) stays as it is.

**The one measurement that would settle it:** the 5 kg cart, dug in to the axles, wheels turned with the sticks so that the rim runs 2.5 times as fast as the cart, pull read on the scale, in the same rounds as the locked wheels. That is "cart turned" of [SAND_DAY](../SAND_DAY.md), already planned. How often it gives the right answer: [TURNED_DECIDES](../TURNED_DECIDES.md).

## Weak points of this exam

- Paper A: M. Sutoh, J. Yusa, K. Nagatani, K. Yoshida, "Traveling Performance Evaluation for Planetary Rovers on Weak Soil", 2010, a conference paper. The year and the conference come from the file name and the date of the file, the paper itself does not print them.
- The table of laboratory A does not say its unit clearly. We chose the value with which our plain sum repeats **their own calculated** curves. D uses the same sand values, taken from A, not measured in D.
- For B we took the authors' second value for how far sand must be rubbed until it holds. They call their first one unrealistic.
- The way the two repairs are joined is ours. Without them the result is the same: only A passes (22 %).
- We knew before that A's own sum of this kind lies up to 30 % under its pulls.

Files: [wheel_sum.py](wheel_sum.py) the sum, [exam.py](exam.py) and [exam.txt](exam.txt), [after.py](after.py) and [after.txt](after.txt).
