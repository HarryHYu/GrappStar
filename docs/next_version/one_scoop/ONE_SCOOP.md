# One scoop for dry sand

24 December 2026, teams A and C together. **Everything is simulated or calculated. Nothing was printed, dropped or pulled.**

## 1. The answer first

<img src="img/scoop.png" width="720" alt="The scoop ready to dig, and how it prints">

- **One printed piece, no supports, nothing to buy.** 119 g by the slicer, about 140 g with its small coins, about 260 g with the 120 g on the blade that the sand morning uses ([COINS](../scoop_tips/COINS.md)). The rival plough weighs 250 g. The first drawing had 71 g, but its arm could break (section 4), so this one is thicker.
- **Dry sand, highest pull between 60 and 120 cm: best guess 55 N, range 30 to 90 N.** Rival, measured: 75 N (58 to 90). For each gram that is only about 1.3 times as much, and the ranges overlap. It is not stronger.
- **It lands with its nose down in about 70 of 100 simulated drops** from 1 m. The test stops the idea at 5 of 10 or fewer.
- **The front edge decides the rest.** In dry sand it digs in 78 % as printed (0.5 mm) and 95 % when filed to 0.2 mm. In a dug bed: 0 % as printed, 85 % only with a fresh 0.2 mm edge, and PLA wears.
- **So this is an anchor for dry sand.** Damp sand and a dug bed are a gamble. Never on lawn or settled soil.
- **Corrected 23 December, late:** team A found an error in my sum. Soil that sticks pressed the blade down after only 4 mm of cover. The garden numbers fell a lot, dry sand did not change.

**For the judges: why bother, if it is only about 1.3 times the rival per gram?** Not because it is stronger: it is not, and the ranges overlap so far that the rival may be better. The honest reasons are small. It is one printed piece without a kayak anchor, a metal rod or a screw. Anybody with a printer can make it again in an afternoon for the price of 120 g of plastic, in any size, and change one number in the drawing. That makes it a good test piece for a question nobody has answered for small rovers: how light can a thrown anchor be? Against it: the rival exists, was thrown, pulled 75 N and came back into its launcher. Ours has done nothing yet, and this print would break if it were thrown. It is bulky, does **not** fold flat, no launcher is drawn for it, and we have not checked how it comes home. Its edge must be filed and wears. It is for dry sand only. If its first ten drops and five pulls fail, the rival's plough is the better choice, and we should say so. For small rovers see [SMALLEST.md](SMALLEST.md).

## 2. Both anchors in both simulations

Same dry sand, same start (on nose and line end), same line, no soil hardness. N, middle and 10 to 90 %.

| | Sum of team A, after 60 cm | highest 60 to 120 | Sum of team C, after 60 cm | highest 60 to 120 |
|---|---|---|---|---|
| Wide head, team A, 148 g, 37 degrees | 194 (157 to 232) | 294 | 221 (174 to 284) | 333 |
| Light scoop, team C, 121 g, 25 degrees | **4 (1 to 9)** | **23** | **52 (39 to 55)** | **76** |
| Rival, 250 g, **measured 75** | 40 (2 to 59) | 55 (2 to 81) | 63 (57 to 69) | 80 (65 to 102) |
| **Joint scoop, first drawing, 92 g, 28 degrees** | 32 (26 to 57) | **77 (65 to 97)** | 41 (37 to 47) | **44 (40 to 53)** |

- **The wide head: they agree** (1.1 times). But both sums count its edge as sharp. With a 1.5 mm edge it skates in half of the sands in sum C, and lying flat it gets only about 20 N in sum A.
- **The light scoop: 13 times apart after 60 cm, 3 times at the highest.** I took it apart in sum A. The angle is the main reason: the same scoop at 37 degrees gives 110 N there. The arm fixed far forward on the blade is the second: moved back it gives 58 instead of 23 N at the highest. The height of the arm does not matter. **Nobody knows which sum is right for flat blades. So 25 degrees is the riskier choice.**
- **The rival:** both land near the measured value, but its size was read off a photo by both teams.
- With hardness in it, sum C pulls the other way: **steep blades skate in firmer ground.** 28 degrees is the best worst case of both.

## 3. The joint drawing

| Taken from | What |
|---|---|
| Team A | hoop, weight at the line end, longer arm, arm fixed near the rear |
| Team C | thin front edge, keel under the blade, no screws, real print plate |
| New | one piece that prints standing on its rear edge; a strut from the hoop to the arm; a bar along the rear edge |

- Blade 137 x 150 mm, 123 cm2, 28 degrees. Arm 215 mm, 12.5 mm thick at the root, 8 mm at the end.
- **The weight at the line end is worth it.** On hard ground with friction 0.4 it gets onto its nose while pulled in 77 % with it and in 11 % without (120 drops each).
- **What to expect,** highest pull between 60 and 120 cm in N (150 = or more), and how often it digs in. Sum C uses the published hardness of garden soils (sources in `../soil_hardness/HARDNESS.md`). Nobody measured this garden.

| | Dry sand | Damp sand | Dug bed |
|---|---|---|---|
| Sum C, edge as printed | 64, 78 % | 5, 11 % | 4, 0 % |
| Sum C, edge filed to 0.2 mm | 56, 95 % | 125, 75 % | 150, 85 % |
| Sum A, knows no hardness | 70, 100 % | 111, 100 % | 117, 100 % |

How thick the soil on top must be before it holds the blade down is a guess (5 cm). With 2 cm a 0.3 mm edge digs into 83 % of the dug beds, with 5 cm into 22 %, with 10 cm into 5 %. Dry sand stays at 93 % each time.

In the first 5 cm it holds 1 to 5 N in dry sand, up to about 15 N in the others. The row in section 2 is for the thinner first drawing; the thicker one holds about the same.

## 4. Does it break? And does it print?

It prints standing, so the layers lie across the arm and across the blade. Allowed: 25 MPa across the layers. Two sums, both CALCULATED: my beam model (`strength.py`) and a full solid model by team A (`../anchor_a/sums/strength_joint.py`), which I ran again with the same result. **Theirs is the better one and it is stricter.** Factor = 25 divided by the worst stress.

| Middle piece, 119 g | First drawing, beams | Now, beams | **Now, solid model** |
|---|---|---|---|
| Digging, 8 kg | 2.2 | 4.6 | **2.3** |
| Nose caught on a stone, 8 kg | 1.7 | 3.5 | **1.8** |
| Nose caught, cord 15 degrees to the side, 8 kg | 0.6 | 2.0 | **1.8** |
| 1 m drop on the hoop, ground gives 5 mm | 0.2 | 2.6 | **1.3** |
| **1 m drop flat on the nose, ground gives 5 mm** | forgotten | forgotten | **0.4: breaks** |
| The same, ground gives 15 mm | | | **0.7: breaks** |

- **So the stop is now 7 kg.** That gives a factor of 2.0 with a caught nose.
- **Never drop the middle piece.** I had forgotten the landing flat on the nose, and that is how most drops end.
- **The quick piece may be dropped,** but only on ground loosened at least 5 cm deep: factor 2.3 if the ground gives 15 mm, 0.9 if it gives 5 mm. Look at the front of the blade after every drop.
- **This print cannot be thrown** (for the small sizes see [NOSE.md](NOSE.md)). 7 m/s is like a drop from 2.5 m. It is a piece for testing the shape. A scoop that flies needs layers that run along the blade and arm (two flat parts, like the older scoop, but with a thicker arm), or another material. That is not drawn.
- A rib from the web to the nose does not help: the hit gets harder (team A tried 9 and 14 mm).
- Tilting the print so that the layers run along the arm does not work in one piece without supports: the wings then hang in the air.
- Not in either model: holes, notches, bad layers.
- **Print risk.** At the top a nozzle that pushes with 3 N moved the first drawing by nearly 5 mm. Now it is 0.4 mm, because the strut and the hoop work as a brace. The foot is 909 mm2 in the first layer instead of 388, plus 8 mm of brim. No breakaway braces needed. It can still fail: look at it in the last hour.
- **Real slicer** (Bambu Studio 2.9.2, X2D), no warnings, no supports, brim complete: middle 4.4 hours, 119 g; quick 1.35 hours, 27 g.

## 5. The test

**Changed on 24 December, before any drop:** the big piece now waits for [ten drops of the small sharp scoop](../which_way/DOES_IT_DIG_IN.md) (42 minutes): does it bite? And it is now printed from [`middle_scoop_sharp_PLA.3mf`](../scoop_edge/EDGE.md), 4.4 hours, 118 g, with an edge that needs no file. The quick piece below only answers how a scoop lands. That matters for throwing, not for a scoop laid down by hand.

**One page: TEST_SHEET.pdf.** First the **quick piece** (1.35 hours, 27 g, same shape at 58 % of the size): ten drops from 1 m on loose ground, nose taped. In the simulation it behaves like the big one (70 % against 71 %). Only if it passes, print the middle one and pull it five times with a filed edge. **Dead if** the nose is down in 5 or fewer of 10 drops, or if it averages under 4.3 kg in dry sand. That is the rival's hold for each gram. If 70 % is right, there is still about 1 chance in 7 that it gets only 5 or fewer by bad luck. We keep the rule anyway. **Passed: 8 or more of 10. With 6 or 7 do ten more: 15 of all 20 must be a yes, or it is dead** (changed on 24 December, before any drop: with "7 of 10 passes" a scoop that works only 5 times in 10 got through in 17 of 100 cases, now in 6, `docs/report/paper/RULES_CHECKED.md`). **So our own guess of 70 % passes in only about half of all tries.** That is meant: the big piece costs 4.4 hours.

**Before anybody throws it** (rules from `docs/safety/THROWN_POINTS.md`, branch helper/moon-mars). At 7 m/s it has 3.5 J on a nose of about 0.02 cm2, that is about 170 J/cm2, and more once the edge is filed (CALCULATED). Rubber rounds went through skin from about 33.
1. No bare point in front in flight. If it must lead, a soft cap of at least 40 mm for every throw that does not test digging. The cap does not make it safe for people. Only an empty zone does.
2. The least energy that does the job. Start with one spring.
3. Nose first or not at all: 10 of 10 throws with a capped or blunt dummy of the same weight before the first bare edge.

An adult asks the authority in writing before any throw. The US ban on lawn darts describes something close to this in weight and purpose.

**The older two-part scoop (anchor C, middle size)** digs in 84 % in dry sand, 11 % in damp sand and never in a dug bed in sum C, and hardly holds in dry sand in sum A. Its arm is only 4 mm thick: with the cord 15 degrees to the side it sees 37 MPa at 5 kg. So its stop is now 5 kg, not 10, and the cord must be straight.

## 6. Why it will probably fail, if it fails

1. **The edge.** PLA filed to 0.2 mm is soft and wears within a few pulls. Measure it with a caliper before and after each pull.
2. **It stays on its side or back.** The drops were simulated on hard flat ground. Sand is softer, and the hoop may dig in and hold it there.
3. **Flat blade, no bite.** Two honest sums differ by 3 to 13 times for flat blades. That is how little we know about the first centimetres.

**Files:** `quick_scoop_PLA.3mf` (print this first), `middle_scoop_PLA.3mf`, two STL files, `strength.py`, `scoop_cad.py`, `swap.py`, `shape.py`, `final.py`, `land.py`, `old_c.py`, `predict.py`, `slice.py`, `pictures.py`. Python packages: `../anchor_c/requirements.txt` and mujoco.
