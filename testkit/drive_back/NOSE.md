# Does a nose in the sand save the high line? (guess first, runs after)

29 December 2026. **All of this is a computer simulation; nothing is built or tested.** The guess below was committed before the runs (6e84f602). A reviewer's point: tipping was worked out as on a hard table. In sand the nose may sink and carry, and then a high and a low line could save the same.

## Our guess, written and committed before any run

Car of [FORECAST.md](FORECAST.md) (2 kg, balance point 11 cm behind the front axle, pressed to the axles), line at 40 cm, wheels turning freely. The lever rule with the nose tip as the new pivot says: free if (11 cm + nose) ÷ 40 cm is more than the pull needed (about 0.75 of the weight), so a nose over about 20 cm.

| Nose ahead of the front axle | Guess |
|---|---|
| 3 cm | still tips, at about 0.4 of the weight |
| 10 cm | still tips, at about 0.5; the nose dives 1 to 2 cm |
| 30 cm | comes free, at about 1.0 (the drag plus the rubbing of the nose) |
| round skid instead of flat | the same answers, a little less pull |
| soft / firm sand | soft: the nose dives more and 10 cm tips sooner; firm: nearer the lever rule |

**Guess for the last sentence:** "pull low" stands for short noses only.

## The answer

**"Pull low" stands, but only for short noses: up to 10 cm ahead of the front axle (half the axle distance) the high line still takes the car over, at 0.31 to 0.5 of its weight; from 15 cm on the car leans on its nose and is dragged out instead, at 0.5 to 0.7, which is no more than the 0.75 that the low line needs.**

On a rover with axles 30 cm apart: a nose up to about 14 cm still goes over, from about 20 cm it leans.

![High line: pull against the nose](nose.svg)

## The runs

Line at 40 cm, wheels turning freely, 40 runs a row (15 and 20 cm: only flat, only the sand as before). Sand as before: pressure = depth x 0.5 to 1.5 MN/m³ by chance; soft 0.3; firm 3.
**"Rear up first"** is the rule of the planned test: both back wheels 1.5 cm over the sand before the car has moved 5 cm. We then **went on pulling**: **over** = tipped past 34 degrees; **dragged out** = moved 15 cm without going over. Dive = how far the nose tip went under the old sand top, middle value.

| nose | sand | highest pull ÷ weight (lowest to highest) | rear up first | goes over | dragged out | dive cm |
|---|---|---|---|---|---|---|
| none | soft | 0.31 (0.31 to 0.31) | 40 | **40** | 0 | 0.0 |
| none | as before | 0.31 (0.31 to 0.31) | 40 | **40** | 0 | 0.0 |
| none | firm | 0.32 (0.32 to 0.32) | 40 | **40** | 0 | 0.0 |
| 3 cm flat | soft | 0.31 (0.31 to 0.31) | 40 | **40** | 0 | 1.3 |
| 3 cm flat | as before | 0.31 (0.31 to 0.31) | 40 | **40** | 0 | 0.6 |
| 3 cm flat | firm | 0.32 (0.32 to 0.32) | 40 | **40** | 0 | 0.3 |
| 3 cm skid | soft | 0.31 (0.31 to 0.31) | 40 | **40** | 0 | 1.3 |
| 3 cm skid | as before | 0.31 (0.31 to 0.31) | 40 | **40** | 0 | 0.6 |
| 3 cm skid | firm | 0.32 (0.32 to 0.32) | 40 | **40** | 0 | 0.3 |
| 10 cm flat | soft | 0.41 (0.41 to 0.41) | 40 | **40** | 0 | 2.1 |
| 10 cm flat | as before | 0.42 (0.42 to 0.43) | 40 | **40** | 0 | 1.2 |
| 10 cm flat | firm | 0.44 (0.44 to 0.45) | 40 | **40** | 0 | 0.6 |
| 10 cm skid | soft | 0.45 (0.45 to 0.45) | 40 | **40** | 0 | 2.4 |
| 10 cm skid | as before | 0.46 (0.45 to 0.47) | 40 | **40** | 0 | 1.2 |
| 10 cm skid | firm | 0.48 (0.48 to 0.48) | 40 | **40** | 0 | 0.4 |
| 15 cm flat | as before | 0.51 (0.50 to 0.53) | 40 | **0** | 40 | 1.2 |
| 20 cm flat | as before | 0.57 (0.55 to 0.59) | 40 | **0** | 40 | 0.7 |
| 30 cm flat | soft | 0.65 (0.63 to 0.67) | 0 | **0** | 40 | 0.8 |
| 30 cm flat | as before | 0.63 (0.61 to 0.65) | 26 | **0** | 40 | 0.4 |
| 30 cm flat | firm | 0.64 (0.62 to 0.66) | 40 | **0** | 40 | 0.2 |
| 30 cm skid | soft | 0.73 (0.71 to 0.73) | 5 | **0** | 40 | 6.2 |
| 30 cm skid | as before | 0.67 (0.66 to 0.71) | 17 | **0** | 40 | 0.2 |
| 30 cm skid | firm | 0.63 (0.63 to 0.63) | 40 | **0** | 40 | 0.0 |

## Guess against runs

| Guess | Run |
|---|---|
| 3 cm: tips at about 0.4 | **wrong:** 3 cm changes nothing (0.31); the nose does not carry |
| 10 cm: tips at about 0.5, nose dives 1 to 2 cm | about right: 0.42, 1.2 cm |
| 30 cm: comes free at about 1.0 | free, but **wrong pull:** 0.63. The front wheels still carry, the nose tip is not the only pivot |
| skid: a little less pull | **wrong:** a little more |
| soft: 10 cm tips sooner; firm: nearer the lever rule | barely: 0.41 and 0.44 |

## What this means for the test

- **A car can lift its back wheels and still not go over.** With a nose of 15 cm or more the planned rule writes "tips", while the car is in fact dragged out on its nose. Write down both: did the back wheels lift, and did it go over.
- At the low line a nose of 0, 10 or 30 cm changed nothing: 0.75, comes free, in all 40.
- With 15 cm the car hangs steeply (25 degrees, up to 32): treat the border between 10 and 15 cm as soft.

## Trust least

The nose has no weight of its own, is 10 cm wide and does not bend; the sand is a height line with a force law, pushed straight down by the nose, with nothing heaping in front of it. A pressed hole, as in FORECAST.md. The runs of one row hardly differ: real sand will scatter much more.
