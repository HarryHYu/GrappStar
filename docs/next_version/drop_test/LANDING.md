# The landing as a hammer: can the throw drive a spike into garden soil?

23 December 2026. **Calculated. Nothing here was printed, dropped or pulled.** Numbers: best guess (likely range).

## 1. The answer first

- **As a hammer, yes.** 6.6 J (255 g at 7.2 m/s) drive a 10 mm spike about **70 mm into settled garden soil** and 50 mm under grass. The drills of today's dart mostly stop there after 4 to 11 mm. In a dug bed and in sand the spike goes in to its end (85 mm).
- **As an anchor, no, not alone.** The dart lands leaning back toward the rover. That is the worst lean: the pull draws the spike out like a nail. At 45 degrees the best shapes hold only **about 12 to 15 N** in settled soil (6 to 22). Upright the same blade would hold 39 N (11 to 92).
- **So the landing solves the start, not the hold.** The fork (the two long screws, `anchor_b`) needs about 85 mm before its threads pull by themselves. Slim points without thread would get most of the way there. That is the best use of these 6 J.
- **Throw steeper.** Landing at 75 degrees instead of 45 gives the blade 18 N instead of 11 N at the same depth, 59 mm. (At 45 degrees it goes about 5 % deeper by itself, that makes the 12 N in part 3.)
- **Dry sand: forget it.** The spike goes in deep, holds 1 to 6 N, and at 45 degrees it falls over.
- **The drop test costs one plate (under 3 hours) and an afternoon.** It can prove both halves wrong.

## 2. How deep (mm along the spike, 6.6 J)

| | Dry sand | Damp sand | Dug bed 0.4 MPa | Settled soil 1.0 MPa | Under grass 1.7 MPa |
|---|---|---|---|---|---|
| Spike 8 mm | 85, the end | 85 | 85 | **85** (64 to 85) | 62 (48 to 69) |
| Spike 10 mm | 85 | 85 | 85 (82 to 85) | **68** (52 to 77) | 49 (39 to 55) |
| Spike 14 mm | 85 | 85 (81 to 85) | 82 (60 to 85) | **48** (39 to 55) | 36 (30 to 40) |
| 10 mm with barbs | 85 | 85 | 85 (74 to 85) | **61** (48 to 69) | 45 (36 to 50) |
| Blade 26 x 4.4 mm | 85 | 85 | 85 (70 to 85) | **59** (47 to 66) | 44 (36 to 48) |

- **Way of the sum:** energy = force x way. Force = hardness x front area x speed effect + rubbing on the sides. Hardness from team B's table (`soil_hardness/HARDNESS.md`), the top 5 cm softer.
- **At 45 degrees** the way along the spike is about 5 % longer, because the soil above is thinner. So it reaches 7 of 10 of that straight down.
- **Speed hardly counts, energy does.** A hammer probe dropped from 20, 40 and 60 cm needed 3.62, 3.72 and 3.84 J for each cm in the same pasture, no real difference (MEASURED [1]). I add 12 % for each factor 10 in speed (5 to 20 %, a guess).
- **Rubbing on the sides:** 2.5 % of the hardness on every bit of side (1 to 5 %, a guess). For thin long spikes that is a big part.
- **Check in sand:** a printed dart with a wooden spike went 110 and 160 mm deep in two sands from 1.5 m. From 3.7 m it went about 1.3 to 1.8 times as deep (MEASURED [2], partly read off a figure). My sum says 1.4 times. Its weight is not given, so only this ratio can be checked.
- **A second sum:** team C wrote its own program for its scoop with the same energy rule (`anchor_c/landing.py`). It also finds that the landing gets the nose in: 36 mm in settled loam and 25 mm under a lawn with 1.5 J in the soil (calculated, softer ground assumed than here). In does not mean that it then bites, see part 3.
- **Lighter anchors** with 2.5 J (130 g): 10 mm spike 39 mm in settled soil, 28 mm under grass.

**When it goes wrong.** *Glancing off:* the points have half angles of 15 to 30 degrees, so at 40 degrees and more they bite. That is a rule of thumb; roots, a dry crust and stones can still throw it off. *Turning while it enters:* by my rough sum under 1 degree in 3 ms. *It does not arrive point first:* then most of this page is void. It needs a tail. *Falling over afterwards* at 45 degrees: the weight pushes with 1.8 N. Settled soil can take 4 N, a dug bed 1.6, dry sand 0.4. So in loose ground it tips.

## 3. What holds a level pull (N)

![Hold upright and leaning](img/result.png)

| Settled soil, 1.0 MPa | Landed upright | Landed at 45 degrees |
|---|---|---|
| Spike 8 / 10 / 14 mm | 22 / 22 / 18 | 6 / 6 / 6 |
| 10 mm with small barbs | 31 (7 to 83) | **15** (7 to 22) |
| Blade 26 x 4.4 mm | **39** (11 to 92) | 12 (6 to 19) |
| 10 mm with a flat plate 40 x 3 behind it | 34 (12 to 77) | 12 (6 to 17) |
| 10 mm with two flukes that open | 22 (6 to 43) | 7 (4 to 11) |

- **Thicker is not better:** what you win in width you lose in depth.
- **Flat beats round:** the blade has about the same front area as a 12 mm spike, but shows the soil twice the width.
- **Barbs** help only when the pull draws along the spike. Here it does.
- **Flukes are out:** they open only after sliding back about 22 mm, and those are the best 22 mm.
- **Two ways** for the leaning spike: soil wedge and pile formula of Broms, with smooth sides. Upright: the project's stick method (`kedge/soil/stick.py`), so the wide range is the same as there.

**Against the others, settled soil:** today's dart about 1 N that can be used (its drills stay out). Fork with hammer 21 to 68 N (`anchor_b`, corrected in HARDNESS.md). Scoop of team C 334 N in its first simulation, but only if it bites. Team C has since corrected that: after a landing it bites in 30 % of its simulated settled soils, in none if the soil is twice as hard (nearer to published garden values), and never in a lawn. Under grass: fork 45 to 73 N, blade at 45 degrees 17 N. **The spike alone is weaker than a fork that gets in or a scoop that bites. Its strong side is the start: on paper it simply goes in.**

## 4. Does the plastic survive?

PLA printed lying down breaks at about 50 to 55 MPa along the layers, printed standing up at about 5 MPa in the same study (MEASURED [3]). **So every spike is printed lying down.**

| | Peak force, settled / grass | Bending at 45 degrees, settled / grass / hardest grass |
|---|---|---|
| Spike 8 mm | 122 / 174 N | 19 / 31 / 47 MPa |
| Spike 10 mm | 155 / 216 N | 14 / 23 / 35 MPa |
| Spike 14 mm | 222 / 309 N | 9 / 15 / 23 MPa |
| Blade 4.4 mm | 197 / 265 N | 24 / 39 / **59 MPa** |

Pressing is harmless. Bending is the danger, and it rests on a guess: a sideways push of 30 % of the force. **A stone breaks things:** stopped within 3 mm the force is over 2000 N. The 8 mm spike and the blade are at the limit under hard grass.

## 5. A warning that belongs to the whole project

A heavy thing with a point that flies and lands point first is, for the law in some countries, a **lawn dart**. The USA banned their sale in 1988 because of the risk that they go through a child's skull; the rule names the mix of weight, thin long shaft and speed [4]. I could not confirm the Australian rule. More, with numbers: `docs/safety/THROWN_POINTS.md`. **Before anyone throws a dart with a spike, this must be asked, together with the question to the registry.** The drop test is not a throw: the spike runs on two strings and nobody stands near.

## 6. What next

1. Do the drop test (`DROP_TEST.pdf`).
2. If the depth is right: give the fork smooth slim points of 40 to 50 mm in front of the threads, and a tail that lands it at 70 degrees or steeper. Then sum again.
3. If the leaning blade holds under 15 N, as I expect: no more work on a spike that must hold alone.

**Not checked:** wet clay, roots, frozen or cracked ground, the angle at which a real dart meets the ground.

**Files:** `hammer.py` (all sums, `hammer.txt`), `extra.py`, `parts.py` (print parts), `tests/`. **Sources:** [1] [Hammer probe, 2002](https://www.ars.usda.gov/ARSUserFiles/30501000/HerrickJones2002Penetrometer.pdf), table 2. [2] [Dart dropped from a drone](https://par.nsf.gov/servlets/purl/10219786), figure 8. [3] [Printed PLA in different directions, 2020](https://link.springer.com/content/pdf/10.1007/s00170-020-06138-4.pdf). [4] [US rule, 16 CFR 1306](https://www.gpo.gov/fdsys/pkg/CFR-2014-title16-vol2/pdf/CFR-2014-title16-vol2-sec1306-4.pdf).
