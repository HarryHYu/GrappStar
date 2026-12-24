# Do the drills get into the ground? A second opinion

*Later, 24 December: the shares below are too kind for settled soil. With turning measured by others this way of counting gives 24 % and not 50 %, dug bed 81 %, damp sand 93 %: `docs/next_version/drill_bite/turning/TURNING.md`.*

23 December 2026, round 10 shapes, 252 g. Checked claim: `docs/next_version/soil_hardness/HARDNESS.md` on branch `helper/anchor-b`. **Nothing was tested.** My estimate was fixed and committed before I opened that file; I knew only its headline.

## The answer

**They are right about the danger, but too strict with their zeros.** With a slack rope the drills will mostly fail in loam and lawn: I agree. But "0 %" in loam and lawn at 3 N on the rope is more than anybody can know today.

- **We agree on the push a drill has.** They: 0.2 N slack, 1.6 N at 300 g. I: 0.17 to 0.25 N, and 1.3 to 1.8 N.
- **We differ on how much turning helps.** They take 20 to 60 % less push. The one test I found (dry sand) measured about **93 % less** at our ratio of turning to advancing. For loam nobody has a number.

**Share of soils where one drill gets past the critical first 20 mm** (my judgement from both runs below; no stones, no roots):

| | Slack rope | 3 N on the rope | They say (300 g, both drills) |
|---|---|---|---|
| Dry sand | nearly all | nearly all | 38 to 80 % |
| Damp sand | 50 % (10 to 80) | 95 % (60 to 100) | 42 to 93 % |
| Dug bed | 30 % (0 to 60) | **85 %** (40 to 100) | 0 to 35 % |
| Settled loam | 10 % (0 to 40) | **50 %** (5 to 85) | 0 % |
| Lawn | 5 % (0 to 20) | **30 %** (0 to 60) | 0 % |

Dry sand is easy to get into, but it holds almost nothing.

## 1. How much push does a drill really get?

![forces](fig5_push.png)

The points touch when the arms are 17.5 degrees down. From then on the arm motor does not push the drills in: **it lifts the tail**. It needs 0.11 N m for that and has 0.21, so the weight is the limit, not the motor. The dart then stands on its nose and the two points.

All CALCULATED, for one drill:

| | Rope slack | 1 N | 3 N |
|---|---|---|---|
| Straight down, leg folded | 0.55 to 0.63 N | 0.55 to 0.85 | 0.54 to 1.03 |
| **Along the drill**, leg folded | **0.17 to 0.25 N** | 0.3 to 0.7 | **1.3 to 1.8** |
| Along the drill, leg out, arms past 40 degrees | 0.34 to 0.43 N | 0.7 to 0.9 | about 1.8 |

By hand: 2.47 N x 60 mm / 131 mm = 1.13 N on both points, 0.56 each. The most possible is the whole dart on two points: 1.23 N each.

Three things that help or hurt:

- **The drill lies flat.** Because the tail goes up, it meets the ground at only 17 to 23 degrees, not 50. So only a third of the force on the point goes along the drill.
- **The rope gives far more than the weight.** 3 N of pull gives 6 to 8 times the push of a slack rope. But near 3 N the nose starts to lift, and a sideways pull of 3 N rolls the dart. So about 2 to 3 N is the end of it, and only after the dart has stood up.
- **The leg folded out doubles the push at slack rope.** It stands ahead of the nose, so more weight comes onto the points. Free, only a change in the program. But the arm motor then needs 0.17 of its 0.21 N m.

## 2. What do published tests say?

- **Turning helps a lot, if you give it time.** A 51 mm screw was pushed into dry fine sand at 50 turns a minute ([Geo-Congress 2023, figure 9](https://par.nsf.gov/servlets/purl/10468702)). MEASURED, read off the figure: about 6 % of the push is left when the rim moves 13 times as fast as the screw advances, about 1 % at 133 times. Turned the wrong way about 30 % is left. Our drill, going in within the 25 to 30 s the program gives, is at about 13 times.
- **A screw can pull itself in.** The same test found the push becoming negative at slow advance. Model tests with screw piles in sand say the same: less advance per turn lowers the push "or even generates some pull-in" ([summary of the paper](https://ora.ox.ac.uk/objects/uuid:ee3f491e-114d-4dcc-8621-cee79080dcee)).
- **All of that is sand, and mostly already buried.** The first 20 mm are the worst place: the thread has little soil above it to hold on to.
- **Not found:** push for small screws in loam, clay or lawn; ice screws; a planetary drill of our size with a measured push. A NASA text says only that such drills must work with very low push and that a hammer helps ([2011](https://ntrs.nasa.gov/api/citations/20110004875/downloads/20110004875.pdf)). So for loam **nobody has shown** that a thread which has bitten pulls itself in.

## 3. My own sum

Push needed = hardness x area of the core (33 mm2 at 20 mm) x what is left when turning, minus the pull of the thread. 20,000 random soils each. Percent of soils that work at slack rope / 1 N / 3 N:

| | My soils (hardness worked out from stickiness) | Their hardness, my turning help | Their hardness, their turning help |
|---|---|---|---|
| Dug bed | 37 / 68 / 99 | 21 / 39 / 76 | 0 / 0 / 12 |
| Settled loam | 9 / 24 / 64 | 13 / 20 / 43 | 0 / 0 / 0 |
| Lawn | 3 / 6 / 24 | 11 / 16 / 34 | 0 / 0 / 0 |

- With their inputs my sum gives nearly their result. So their arithmetic is fine; **the inputs decide.**
- Their hardness changes my answer little. My middle values for the top 2 cm are 0.08 MPa (bed) and 0.27 (loam); theirs, halved at the surface as they do, are 0.23 and 0.57. Theirs come from real measurements, so I trust them more, but those are averages over 20 cm, and nobody measured the top 2 cm.
- The turning help changes everything. In loam at 3 N: if a tenth of the push is left, nearly all soils work; if half is left, almost none.

**The one number that decides: the push at which a TURNING drill gets past 20 mm.** Hardness alone does not decide it.

- under 150 g: today's dart works with a gentle pull
- 150 to 300 g: a gamble
- over 300 g: they are right, today's drills do not get in

## 4. What I would do

1. **Their test T1 part A first. It decides this.** One drill in the hand on the kitchen scale, 20 degrees to the ground as in the picture, and also 45. Give it **30 seconds, not 5**, and note whether it is past 20 mm. 150 g and 300 g, ten tries each, in bed, loam and lawn.
2. **Do not change the drills or drop the design before that test.**
3. If it needs 150 to 300 g: leg out while drilling, 2 to 3 N on the rope once the dart stands, and more time in the program.
4. Do not write "the drills go in" anywhere, and not "they do not go in" either. Say: "the first 2 cm are the open question".

## How sure

The push on the points: 90 %, plain levers, and two teams agree. That they are too strict in the dug bed: 75 %. In loam and lawn: 60 %. My shares are guesses with a sum behind them; the turning help in loam (0.1 to 0.5 left) is GUESSED. In the ground two drills must both get in, so a whole dart does a little worse than my table.

**Files** in `evidence/`: `tip_push.py`, `bite_own.py` (before reading), `bite_compare.py` (after), each with its `.txt`.
