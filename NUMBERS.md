# The common numbers (23 Dec 2026, 13:15 UTC). They replace older ones in every text

**Holding force of the dart. Calculated, never tested.** The older 49 N (loam) and 17 N (dry sand) were not results: the simulation was given 25 N and 7 N for each drill (`kedge/sim_righting/index.html:260`) and gave them back. An independent soil calculation (kedge/soil/SOIL_CHECK.md) replaces them:

| Ground | Best estimate | Likely range | In plain words |
|---|---|---|---|
| Settled, moist garden soil (loam) | 38 N | 20 to 60 N | about 4 kg on a luggage scale, somewhere between 2 and 6 |
| Freshly dug garden bed | 17 N | 10 to 28 N | about 1.7 kg |
| Damp sand | 14 N | 8 to 25 N | about 1.4 kg |
| Dry sand | 6 N | 3 to 14 N | about half a kilogram |
| Hard dry ground, gravel | no value | | the drills stop part way or do not bite |

The 2025 university anchor (a plough of the same mass) held about 75 N in dry beach sand, **measured**. In dry sand it is far better than ours.
Pull limit in the program: 40 N normally, 50 N at most.

**Weight.** The launcher with motor and electronics, without battery and dart, is about 6.0 kg (5.5 to 6.4; printed parts alone 3.9 kg, motor guessed 1.1 kg); with battery and dart about 6.6 kg. Dart 255 g.
**What it can move** on a 30 degree slope with dead wheels, everything together (rover and launcher): about 5 to 6 kg with 38 N. So today it is a demonstrator and a measuring tool, not a rescue product. It helps a rover whose own wheels still push. **CORRECTED 24 Dec: the older line "turning wheels lower the need by 40 %" is wrong for us. The army manual gives it for vehicles on tracks and says it does not apply to wheels. Never use the 40 %. Say: turning the wheels slowly helps, how much must be measured.**
**The two levers for the next version:** less weight (goal 2 kg), deeper drills (twice as deep holds 2 to 3 times as much, but needs a stronger drill motor: about 0.31 N m against 0.18 at stall today).

**Unchanged:** throw about 2.0 / 4.4 / 6.0 m with 1 / 2 / 3 springs, 8.2 m/s, 18 J stored, about 8.5 J in the dart (all calculated). Launcher program base-3.0.6, 606 of 606 checks. The launcher's plain print set is now 7 + 4 plates (the first one is the whole winch).
**Cost** of one set: see the business case (agents/business/BUSINESS_CASE.md), about A$2,420 with work and failed prints; parts alone A$956.
**Never:** "first", "only one", "tells you that it holds" (a jammed drill can still report "anchored"; only the test pull shows it), "stuck every week" (nobody has counted).

## Rover tips forward (added 23 Dec, 13:33 UTC, calculated, agents/rover/ROVER_FIT.md)
The rope leaves the launcher 40 cm above the rover's plate, about 55 cm above the ground. With a 30 cm wheel base and the launcher in the middle the rover tips onto its nose at a pull of about 22 N (3 kg rover), 27 N (5 kg), 40 N (10 kg), 53 N (15 kg). The program does not notice it. Counter measures: tipping test with a luggage scale before any winch pull (limit = two thirds of it), launcher midway between the axles or up to 3 cm behind, two wooden sticks 20 cm ahead of the front wheels, wheels turning slowly while winding. A next version should let the rope pull from low down.
With 9 m of line on the drum (that is what goes on it): 2.0 / 4.3 / 5.8 m with 1 / 2 / 3 springs, 8.1 m/s, tow 50 N = 4.5 A.

## Stick test
(24 Dec 2026, before any pull. Calculated, never tested. Method and sources: kedge/soil/SOIL_CHECK.md section 7, kedge/soil/stick.py. Replaces 64 to 130, 19 to 45, 22 to 48 N and the 35 / 14 N of the next-version study.)
Round stick, upright, pulled level at the ground. Best guess (range) in N:

| Ground | 20 mm, 100 deep | 20 mm, 200 deep | 20 mm, 300 deep | 10 mm, 50 deep | 10 mm, 100 deep |
|---|---|---|---|---|---|
| Dry sand | 7 (3 to 16) | 34 (15 to 65) | 87 (38 to 150) | 0.9 (0.4 to 3) | 4 (2 to 11) |
| Damp sand | 33 (9 to 63) | 105 (29 to 195) | 210 (60 to 390) | 8 (1.6 to 15) | 23 (5 to 45) |
| Dug bed | 31 (9 to 55) | 85 (26 to 155) | 155 (50 to 280) | 7.5 (1.9 to 14) | 20 (5 to 37) |
| Settled loam | 90 (21 to 165) | 250 (57 to 460) | 450 (105 to 830) | 22 (5 to 41) | 61 (12 to 110) |
| Firm lawn | 230 (45 to 420) | 650 (115 to 1190) | 1160 (210 to 2150) | 58 (11 to 105) | 160 (27 to 295) |

Method: Brinch Hansen, middle soil (dry sand times 1.5). Low end = Broms, high end = 1.3 x Hansen in strong soil. Best check: 20 concrete posts of the same proportions in five soils (report of 1997), measured / Hansen 0.8 to 1.4, average 1.0; measured / Broms 2.9 to 3.5.
**Dart divided by stick (20 mm, 100 deep):** best guess 0.4 loam, 0.4 damp sand, 0.55 dug bed, 0.9 dry sand, but anything from 0.25 to 1.5. **Never write "the stick tells you what the dart will hold".** Write: the stick compares soils and days; after 5 or more pulls with both in the same soil you have your own ratio.
Sums wrong when: dug bed over 70 N, settled loam under 20 N. **The dart's own numbers above do not change** (38 N, 20 to 60).

## SPRINGS CORRECTED (23 Dec 2026, 15:00 UTC). Replaces every older throw, speed and energy number
An independent second calculation found that the project's spring law (7.0 N + 0.125 N/mm) contradicts the maker's own two limits (38.4 N at 302 mm). Correct is 4.0 N + 0.114 N/mm (docs/review/second_sums.md, DECISIONS D61). Not weighed yet: with the hang test everything can still move by about 10 %.

| Springs | 1 | 2 | 3 | was |
|---|---|---|---|---|
| Distance, launcher on the rover, line attached | **1.7 m** | **3.5 m** | **4.8 m** (4.4 to 5.2 for the springs alone) | 2.0 / 4.3 / 5.8 |
| Distance from the floor, line attached | 1.6 | 3.4 | 4.7 | 1.9 / 4.2 / 5.7 |
| From the floor without line | 1.8 | 3.9 | 5.4 | 2.2 / 4.9 / 6.7 |
| Speed | 3.9 m/s | 6.1 | **7.3** | 4.2 / 6.8 / 8.1 |
| Energy stored in the springs | 4.9 J | 9.9 | **14.8** | 6 / 12 / 18.1 |
| Energy in the flying dart | 1.9 J | 4.7 | **6.8** | 2.3 / 5.9 / 8.4 |
| Flight | 0.6 s | 0.8 | 0.9 | |

Highest point 1.3 m (3 springs). A drawn spring pulls with 34 N, that is under the maker's 38.4 N (the older "4 % over the limit" is gone). Draw with three springs: 3.9 N m at the main shaft, 2.0 N m at the white wheel, about 5.0 A (was 5.6). Line at the shot at most 7.1 N (was 8.3); if slack is not taken up 24 to 29 N. Bumpers up to 500 N, 640 N if the soft plastic is stiffer in a fast blow. Largest acceleration 21 g.
Pull limit near the rover: three springs 40 N from 2 m on, 50 N from 3.5 m on (as before); **two springs 27 N at 2 m, 35 N at 4 m; one spring half of that**. Launcher program is now **base-3.0.7**.
**Unchanged:** the safety zone 15 x 10 m (it was worked out with stronger springs, so it is on the careful side), all holding forces, the tipping numbers, weights, 40 N / 50 N pull limits, the tow (50 N = 4.5 A).
**In papers for the police and in the risk form** keep upper bounds: up to 16 J stored, up to 8 m/s, up to 7 m without line.
**Drills:** the motors turn 100 times a minute at 12 V, but the dart gives them 7.4 V: about 60 a minute, less in soil. Going in takes **9 to 15 s**, not 5.5 s.
**Dart program is now v4.7** (arms_on_stops, leg up to 20 s).
**Rival plough:** its 75 N come from five level pulls (20 pulls at four angles in all), after 60 cm of dragging.

## Standing up on slopes (24 Dec 2026, simulated, never tested with a real dart)
Smooth ground, level or up to 6 degrees: every one of 1440 simulated landings stood up and drilled in. 10 to 15 degrees: about half with program 4.7 (a rule in the program, being fixed in 4.8). Bumps of 20 mm: about half. More than about 2 N of pull on the line while it stands up: it fails. Source: kedge/sim_righting/ground_check/REPORT.md. Never write "stands up in every landing" without "on smooth ground up to 5 degrees, simulated".
## Newest state
Launcher program base-3.0.8. Dart round 10: 252 g, 160 mm long. Launcher 6.0 kg empty, 6.6 kg with battery and dart. Big plain PLA test print of the dart exists; nothing of the launcher is printed; nothing has been fired; no soil test done.
## The rival to beat (measured by its makers, published 2025 at a robotics conference, a Californian university with a space agency)
Launcher, winch and trigger 543 g + plough 250 g = 793 g in all. About 75 N sideways in dry beach sand after 60 cm of dragging. Ours: 6.6 kg, calculated 6 N in dry sand, 38 N in settled loam. So a next anchor has to be MUCH LIGHTER AS WELL AS STRONGER.
