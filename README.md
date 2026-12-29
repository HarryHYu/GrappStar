# GrappStar

![Computer animation: a dart flies from a rover on a thin line, its drills go into the soil, the rover winds itself toward it, and the springs throw the dart](docs/media/front_loop.webp)

*Computer animation. The drill film shows the good case: by our sums the drills seldom get so far.*

**GrappStar is a student's design for a rover that pulls itself out when its wheels spin: it throws a small anchor on a line and winds itself toward it.**
The moving pictures are made by computer. In real life no part of this machine has thrown, drilled or pulled yet. The drill film shows the good case: by our sums the drills seldom get so far.

## How it should work

1. A motor draws a sled back against up to three springs.
2. The springs throw the dart, and a thin line runs out behind it.
3. The dart turns itself upright and screws two drills into the soil.
4. The same motor winds in the line, and the rover pulls itself toward the dart.
5. The drills unscrew and the line brings the dart home.

## Where it stands

| | Today |
|---|---|
| **Exists** | Two darts printed in plastic: the parts of one tried for fit, the other not put together; neither has flown or drilled. Motors on a breadboard, bare circuit boards on a table. Drawings, programs and simulations. The launcher is only drawn. |
| **Only calculated** | Dart 160 mm, 255 g. Launcher about 6 kg empty, about 6.6 kg with battery and dart. Throw about 1.7, 3.5 or 4.8 m with 1, 2 or 3 springs. On smooth ground the dart turns upright after 1409 of 1410 landings (simulated). Hold about 38 N in settled, moist soil, **only with the drills all the way in** (rare: 0 to about 16 of 100 places; past the first 2 cm: hardly ever to nearly always, by how hard the top 5 cm are). |
| **Comes next** | Small trials by hand: does a dug-in toy car back out, how hard are the first 5 cm of soil, can one drill get in? Put the plastic dart together and weigh it. Weigh the springs and the motor, the two biggest guesses. |

**Changed 29 December:** in a newer sum for 5 to 10 kg rovers in dry sand, stopping early and backing out frees 12 to 29 of 100; a light thrown anchor, not built, adds 14 to 17.
Calculated from guesses. **Today's launcher is a test bench: by our own sums it is too heavy and pulls too high to free a small rover.** All numbers, and where each comes from: [docs/NUMBERS.md](docs/NUMBERS.md). The idea is not new: a [German patent of 1986](https://patents.google.com/patent/DE3617566A1/en) already has a thrown, screwed-in anchor and a winch, and a university team built a spring-thrown anchor. Dragged 60 cm to bury it, [it held](https://doi.org/10.1109/ICRA55743.2025.11128100) 75 N in dry beach sand.

## You want ... open ...

| You want | Open |
|---|---|
| new here and want to help: one hour, five kinds of job | [New here?](docs/NEW_TEAMMATE.md) |
| something to test today, no machine needed | [the test kit](testkit/README.md) |
| the whole story, with sums and mistakes | [the report](docs/report/GrappStar_Report.md), or [the short one](docs/report/short/SHORT_REPORT.md) |
| more pictures, films and details | [the long front page](docs/README_long.md), [a 17 MB film](docs/media/film/cut60.mp4) |
| the dart | [kedge](kedge) |
| the launcher | [base](base) |
| the programs | [firmware](firmware) (circuit boards), [jetson](jetson) (rover computer) |
| to run a pretend mission on your own computer | [four lines](docs/README_long.md#try-it-without-any-hardware) |
| to know if it is dangerous (it is, once springs are on) | [the page for a parent](docs/safety/FOR_A_PARENT.md) |
| all papers | [docs](docs) |

## How it was made

A student directs: sets the goals, chooses between designs, and does the printing and wiring by hand. AI tools (mostly Claude) drew, calculated, simulated, animated and wrote most of what is here, and did most of the checking, so the checks can share their blind spots.

## Licence

No licence has been chosen yet. Until there is one, normal copyright counts: you may look, but nobody has permission to copy, change or sell it. The library three.js in the `vendor` folders belongs to its authors (MIT). Found a mistake? Use the **Issues** tab on GitHub.
