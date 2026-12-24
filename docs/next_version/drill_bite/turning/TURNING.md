# How much does turning help in real earth?

24 December 2026. Marks: MEASURED = by others, in their soil. CALCULATED, GUESSED = by us. **None of our drills has been in soil.**

**1. Our kind sum is wrong for garden soil.** It let the push shrink towards zero, as for one screw in dry sand. In tests a turning cone keeps about 10 to 50 % of the push. (Bent tips went down to 4 %, the one screw to 1 %, all in dry sand.) With that, the drill in settled soil gets **4 to 11 mm** deep and not 53.

**2. Nearest to the measurements is the second team's sum.** For a slowly drilling core it leaves about 11 % of the push (5 to 25). Measured: sand 8 to 23 %, stiff clay 11 %, loam 13 to 50 %. Our careful sum leaves about 30 %: possible in loam, too strict in sand and clay. Still, the second team's 24 mm in settled soil was too kind: 11 now, because it counted the turning speed at the thread's edge.

**3. Sand is good, a dug bed is open, settled soil is still bad.** The test with one drill on real ground stays the only judge.

![Push left over against speed ratio](turning.png)

## The corrected factor

Push left over = c + (1 - c) / (1 + k x u), where u = speed of the core's surface divided by the speed downwards.

| Ground | c, what always stays | k | Where from |
|---|---|---|---|
| Dry sand | **0.14** (0.08 to 0.23) | 0.17 to 0.63 | MEASURED, many tests |
| Damp sand | 0.17 (0.08 to 0.35) | the same | GUESSED: all sand tests were dry |
| Moist loam, also the dug bed | **0.25** (0.13 to 0.50) | 0.3 to 1.1 | c from two field soil papers, k taken from clay and rubbing: partly GUESSED |
| Hard dry soil | 0.30 (0.13 to 0.70) | the same | **GUESSED, we found no test** |

- **Our own drill:** at full speed u is only 1.5 at the core. For 2 cm in 25 s it is 23, in 90 s 82. Our older sums used the outer edge of the thread, which is about 3 times faster. That was too kind as well.
- **A second way to check loam:** if turning only takes the rubbing away, then 35 to 65 % is left against a blunt cone (rubbing 0.3 to 0.5, CALCULATED). So the upper half of the band is as likely as the lower.

## Depth after 90 seconds, five soils

CALCULATED, printed dart, rope 1 N, then 2 N once the tail has sunk 5 degrees and stood still for 5 s. Middle (8 of 10 soils), then how many of 100 soils pass 2 cm: slack for 25 s, slack for 90 s, with the rope for 90 s.

| Ground | First team, mm | Pass 2 cm | Second team, mm | Pass 2 cm |
|---|---|---|---|---|
| Dry sand | 55 (54 to 61) | 95, 97, 100 | 54 (47 to 61) | 98, 99, 100 |
| Damp sand | 61 (51 to 61) | 100, 100, 100 | 54 (39 to 61) | 56, 72, 93 |
| Dug bed | **11 (4 to 56)** | 6, 15, 39 | **54 (12 to 55)** | 36, 48, 81 |
| Settled soil | **4 (3 to 27)** | 2, 3, 15 | **11 (6 to 32)** | 6, 14, 24 |
| Firm lawn, hard soil | 3 (3 to 19) | 1, 4, 10 | 6 (3 to 17) | 2, 4, 6 |

- **Pulling with 2 N from the start is worse than 1 N.** Settled soil: 6 and 25 of 100 against 15 and 26, dug bed 16 and 61 against 40 and 81, because the dart slides first (`expect.py`).
- **Past 2 cm is not all the way in.** Fully in: settled soil 0 and 1 of 100, dug bed 21 and 13, damp sand 69 and 29, dry sand 46 and 31. The 38 N for settled soil are for a dart that is all the way in.
- The two teams now use the **same** turning factor. What still differs is the pull of the thread and how hard and sticky the soil is.
- **If loam behaves like the stiff clay** (c = 0.11), the drill gets 26 to 27 mm deep in settled soil and 62 to 72 of 100 pass 2 cm. So this number still decides a lot.
- **The rope brings more than time,** but time is not worthless: up to 16 more in 100, in loose soil.
- **New: dry sand.** 2 N at 5 degrees, without the 5 s wait, slides the dart there in 56 to 60 of 100 cases. With the wait 5 to 8 slide, and no other soil loses anything.

## One cheap trick

**Test and show on moist ground, a day after rain or watering.** If that makes the soil half as hard (GUESSED), settled soil goes from 15 to 32 and from 24 to 57 of 100 (first, second team). It costs nothing, but must be said openly in the report.

| Other idea | What the tests say | Do it? |
|---|---|---|
| Short turns to and fro | in dry sand exactly as good as steady turning, not better | no, our thread would lose its pull |
| Turning before the point touches | in stiff clay a probe that did not turn got stuck at 150 N, a turning one went through | yes, the program already does it |
| Slimmer point | in real soils turning helps a slim cone (5 degrees) more than a blunt one (30) | yes, it speaks for the gimlet point |
| Smooth or polished drill | a rougher surface left less push in sand (34 against 48 %, flat end) | **do not sand or polish the print** |
| Water on the point | no test with a turning tip found | unknown |

## The measurements

u = speed of the surface / speed down. "Left" = push left over. Fitted = the paper's own curve.

| Tip | Ground | u | Left | Source |
|---|---|---|---|---|
| Cone, whole rod turns | loose dry sand | 4 / 10 / 40 | 48 / 27 / 19 % (read off the picture) | [2023 a](https://par.nsf.gov/servlets/purl/10468701) |
| Only the cone turns | the same | 4 / 10 / 40 | 54 / 44 / 32 % (picture) | the same |
| Cone swings to and fro | the same | 4 / 10 / 40 | 57 / 44 / 36 % (picture) | the same |
| **Screw**, right way | dry sand, glass beads | 133 | about 1 % | [2023 b](https://par.nsf.gov/servlets/purl/10468702) |
| Screw, wrong way | the same | 133 | 32 % | the same |
| Cone | loose / dense dry sand | endless | 11 / 23 % (fitted) | [2025, 585 tests](https://arxiv.org/pdf/2503.07886) |
| Cone, deeper | loose dry sand | endless | 12 % (fitted) | the same |
| Flat end, plastic / steel | loose dry sand | endless | 34 / 48 % (fitted) | the same |
| Bent tip | loose / dense dry sand | endless | 8 / 8 % (fitted) | [2024 a](https://par.nsf.gov/servlets/purl/10574650) |
| Bent tip | dry sand | 0.8 / 1.6 / 12.6 | 45 / 35 / 4 % | [2024 b](https://par.nsf.gov/servlets/purl/10574648) |
| Bent tip | four dry sands, one in layers | 0.8 | 46 to 65 % | [2025](https://www.issmge.org/uploads/publications/105/131/ICBBG2025-99.pdf) |
| **Bent tip** | **stiff wet clay** | 0.9 / endless | **54 / 11 %** | [2024 c](https://par.nsf.gov/servlets/purl/10574658) |
| Same bent tip | loose sand | 0.9 / endless | 44 / 9 % | the same |
| **Cone, 5 degrees slim** | **five field soils, sandy loam to silty clay** | not given in the summary | **under 50 % in 15 of 16 cases** | [1997, summary only](https://www.ovid.com/journals/ejss/abstract/00041465-199712000-00004~estimating-soil-frictional-resistance-to-metal-probes-and) |
| Slim point, rubbing taken off by sum, against a blunt cone | two sandy loams | none | 13 to 22 % (we worked it out from "4.5 to 7.5 times") | [1991, summary only](https://link.springer.com/article/10.1007/BF00010420) |
| **Cone that circles, does not spin** | **moist silt loam** | 0.5 / 2.4 / 4.7 (our sum) | 90 / 90 / 85 % (stiff shaft) | [2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11695795/) |
| Large screw pile model, shorter step than its thread | sand, in a centrifuge | half a thread step a turn | about 0, below that it pulls itself in | [2022](https://www.issmge.org/uploads/publications/1/120/ICSMGE_2022-185.pdf) |

## How sure

- **Weakest point:** nobody measured a small spinning screw in garden soil. The loam band rests on two summaries and one test in which the cone only circled. That last test helped much less than our band says.
- The bent tips stir the soil sideways. Our straight drill may gain less than they do.
- Not opened, because the site refused: the university copy of the circling test (the free copy above was read instead), two papers on screw piles, one on a turning probe in loamy sand and silty clay loam. The full 1997 paper costs money. It would be the best one to have.
- Files: `measurements.py` (picture), `turned.py` (depths), `expect.py` (fixed pulls and the hand test, read by the website), `checks.py` (softer soil, clay).
- **Our predictions, fixed before the test: [EXPECT.pdf](../expect/EXPECT.pdf).**
- **What would settle it:** the "Long turn" row of the hand test. Prediction there is corrected before any try: past 2 cm in ordinary ground after 40 / 90 turns, first team 21 / 28 %, second team 63 / 69 %.
