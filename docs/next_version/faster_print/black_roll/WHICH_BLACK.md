# Which launcher parts must be black?

24 December 2026. Made by `which_black.py`. **Everything is calculated, nothing black has been printed.** No shape changes.

**Answer: 15 of the 19 stay black. The four parts on the wiper motor may stay ordinary plastic, but only after a heat test. Then dart and launcher need about 703 g instead of 852 g: one 750 g roll is just enough, about 37 g are left, not enough for a new sled (59 g). No heat test, or too hot: 750 g is 115 g short. One 500 g roll never covers both.**

**Corrected on 24 December after the launcher team's answer** (WHICH_BLACK_ANSWER, on helper/launcher-fix). The first version let the three winch parts stay ordinary too. That was wrong: see the next table.

## Black, always

How many times stronger than the load the part would be **in ordinary plastic**. The project asks for 1.5.

| Part | Black | In use | When the motor's fuse breaks | Why black |
|---|---|---|---|---|
| Sled, gear axle, four spring pins, two keys | 119 g | | | rule D64: no spring on ordinary plastic. The axle's rib and the keys are the brake that holds the drawn springs |
| Yoke and sleeve | 129 g | 0.97 | | the same rule: the yoke with one spring |
| Winch shaft | 63 g | 3.5 | 1.03 | its six sided end is only 16.8 mm across. The first version used 19.8 mm and said 1.7 |
| Winch collar | 27 g | 9.1 | 2.74 | strong enough on paper. But when it sticks, the sled can hang on the line, and nobody knows how ordinary teeth wear |
| Winch gear, 20 teeth | 31 g | 1.9 | 1.51 | just at the limit |
| Main shaft | 39 g | 3.4 | 1.54 | just at the limit |
| Small motor gear | 22 g | 1.5 | 1.90 | just at the limit, for hundreds of turns |

**Why the winch parts count as spring parts:** in one known fault the sled falls into the line and hangs there. Then the springs pull through line, drum, collar, winch shaft and gears, while an adult goes near to cut the line. If one of them breaks then, the sled shoots.

## May stay ordinary, 100 % full, if the heat test is passed

| Part | Saved | In use | When the fuse breaks |
|---|---|---|---|
| Motor shaft | 28 g | 3.8 | 1.7 |
| Drive disc on the white wheel | 18 g | 6.4 | 3.0 |
| Loose ring | 12 g | 18.4 | 8.8 |
| Cover on the gearbox | 88 g | 14.6 | 6.9 |

They lie in the same path as the winch parts, but they are strong enough. They are in the plain set already, so nothing extra is printed.

**The heat test** (from the launcher team's answer). Nobody has measured how warm the gearbox gets. Rubber bands or no load, **no spring**, ordinary motor parts on. Five full draws one after the other, plug out, thermometer on the gearbox beside the cover, once more after 5 minutes. Take off the air's temperature, add 35. **Under 45 degrees: ordinary is fine. More, or no thermometer: these four black.** Once more after the first five shots with one spring, plug out and sled at the front.

**What the sums leave out:** the blow when something slips, sharp corners, wear, a load that stays on for long, layers that stick badly.

## What one roll covers, in this order

| Print | Plastic | All together | Left on 750 g |
|---|---|---|---|
| Dart, with its three reprints | 214 g | 214 g | 526 g |
| Launcher's black fit test | 50 g | 264 g | 476 g |
| Sled, gear axle, four pins, two keys | 122 g | 386 g | 354 g |
| Yoke, sleeve, winch shaft, winch collar | 222 g | 608 g | 132 g |
| Main shaft, small motor gear, winch gear | 95 g | 703 g | 37 g |
| No heat test, or too hot: the four motor parts | 152 g | 855 g | **115 g short** |

**So:** weigh the roll before every print. Do the heat test before the last black print. The dart's three reprints are counted in: not needed, then up to 77 g more are left.

**On a 500 g roll:** the dart, the fit test and the sled print fit (386 g). Then it ends, and without the black yoke and sleeve no spring goes on.

Counted in: 3 g for every start and 10 g at the end of the roll, both guessed. How to weigh the roll: [BLACK_ROLL.md](../../../../kedge/round11/BLACK_ROLL.md).
