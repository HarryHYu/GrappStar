# The smallest scoop that frees a small rover

23 December 2026. **Simulated and calculated. Nothing was printed or pulled.** Only for level, dry sand.

## The answer

| Rover, everything that has to move | 3 kg | 5 kg |
|---|---|---|
| Pull needed, wheels turning slowly (0.3 x weight) | 9 N | 15 N |
| **With a safety of 1.5** | **13 N** (1.3 kg on the scale) | **22 N** (2.2 kg) |
| **Smallest scoop** | blade 10 x 11 cm, **69 g with coins** | blade 12 x 13 cm, **104 g with coins** |
| Print, by Bambu Studio, no warnings | **2.8 hours, 60 g** | **3.6 hours, 90 g** |
| File | `scoop_3kg_rover_PLA.3mf` | `scoop_5kg_rover_PLA.3mf` |
| Coins near the nose and at the line end | 4 g each | 6 g each |
| Highest pull, 60 to 120 cm: sum C, filed edge / sum A | 24 / 31 N | 38 / 48 N |
| Share of the simulated sands that reach the pull needed: sum C, filed / sum A | 82 % / 82 % | 88 % / 73 % |

**So not "always".** In about 1 of 5 sands even this one skates or holds too little. It must also slip 60 to 120 cm first.

**The mass counts everything: rover, winch, launcher, battery.** Our launcher alone weighs 6.6 kg today. A 3 or 5 kg rover cannot carry it. These scoops only make sense with the light launcher.

**Changed later the same day:** the keel is 1.5 times as thick, so that the nose has a chance to survive a landing in sand ([NOSE.md](NOSE.md)). That added 8 and 11 g. The text and tables below still call them the 61 g and the 93 g scoop. The hold is the same within the noise of the sums.

## Where the pull comes from

- **Locked wheel, MEASURED by others:** a wheel of 2.5 kg (24.5 N), 17 cm across, was towed through loose silica sand. It needed about 24 N once it had sunk 4 cm [1]. I read that off their figure 10. So 0.9 to 1.0 times its weight is right.
- **Wheels that turn slowly: 0.3 times the weight is a judgement, not a measurement** (`../which_ground/PULL_SECOND_OPINION.md`, range 0 to 0.8). Careful: 0.6, two numbers of others ([PULL_TO_WEIGHT](../../report/PULL_TO_WEIGHT.md)). At 0.8 the need with safety is 35 N for 3 kg and 59 N for 5 kg. Then the 3 kg rover needs the 93 g scoop, and even that is barely enough. For 5 kg not even the 141 g one is safe.
- **Locked wheels, with safety 1.5:** 40 N for 3 kg (the 141 g scoop, probably), 66 N for 5 kg (none of ours).
- **So the wheels matter more than the scoop.** Turning them slowly saves more than any anchor we can print.

## Why not smaller

The hold falls with size x size x size, but the edge stays as thick as the nozzle makes it. So small ones skate more often. Dry sand, highest pull in N (middle), and share that reaches 13 N and 22 N:

| With coins | Sum C, edge 0.5 mm as printed | Sum C, edge filed to 0.3 mm | Sum A |
|---|---|---|---|
| 20 g | 1 N, 0 / 0 % | 7 N, 0 / 0 % | 11 N, 45 / 0 % |
| 31 g (quick piece) | 2 N, 30 / 0 % | 12 N, 28 / 0 % | 0 N, 18 / 9 % |
| 48 g | 19 N, 55 / 27 % | 19 N, 80 / 25 % | 11 N, 36 / 36 % |
| **61 g** | 25 N, **60** / 57 % | 24 N, **82** / 73 % | 31 N, **82** / 55 % |
| 76 g | 33 N, 65 / 65 % | 31 N, 85 / 85 % | 20 N, 73 / 45 % |
| **93 g** | 41 N, 67 / **67** % | 38 N, 88 / **88** % | 48 N, 91 / **73** % |
| 141 g (middle) | 65 N, 78 / 78 % | 60 N, 93 / 93 % | 70 N, 100 / 100 % |

- **File the edge.** For the small ones it is worth about 20 points out of 100.
- Sum A uses only 11 sands, so its shares jump (76 g looks worse than 61 g). Read them as "about 3 of 4", not finer.
- My rule for "smallest": at least about 3 of 4 sands in **both** sums.

## Does a small one land nose down more easily?

**No clear difference.** 200 simulated drops each from 1 m on hard flat ground, friction 0.4 / 0.6:

| With coins | 20 g | 48 g | 76 g | 141 g |
|---|---|---|---|---|
| Nose down after the drop | 68 / 64 % | 65 / 74 % | 68 / 72 % | 70 / 73 % |
| Onto nose and line end within 45 cm of pulling | 70 / 75 % | 74 / 80 % | 75 / 80 % | 74 / 82 % |

With 200 drops a difference under about 9 points means nothing. The simulation knows only hard ground. On real sand the small one may do worse: grains and ripples are larger for it, and it presses in less. **Do not drop these two on soil or a floor.** On deep dry sand they may survive with the thicker keel, see [NOSE.md](NOSE.md).

## Strength

Team A's solid model (`../anchor_a/sums/strength_joint.py`), run by me for these sizes. Worst pull is the nose caught, cord 15 degrees to the side: 23 MPa at 8 kg for the 61 g scoop, 17 MPa for the 93 g one. **So stop at 3 kg (factor 2.8) and at 4 kg (factor 3.0).** With the old thin keel a 1 m drop flat on the nose, ground giving 5 mm, gave the 61 g one 43 MPa: over the 25 that the layers can take.

## What would prove this wrong

Five pulls each in dry sand, filed edge: the 61 g one averages under 1.3 kg, or the 93 g one under 2.2 kg, between 60 and 120 cm. Before that, measure the need: pull the stuck rover with a luggage scale, wheels locked, then turning slowly. That one number decides more than all of this page.

[1] [Fujiwara and others, 2020, locked wheel in sand](https://link.springer.com/content/pdf/10.1186/s40648-020-00183-0.pdf), opened. **Files:** `smallest.py` (sums), `slice.py small` (plates).
