# One scoop for loose ground

24 December 2026, teams A and C together. **Everything is simulated or calculated. Nothing was printed, dropped or pulled.**

## 1. The answer first

<img src="img/scoop.png" width="720" alt="The scoop ready to dig, and how it prints">

- **One printed piece, 71 g by the slicer, no supports, nothing to buy.** With 20 g of coins about 92 g. The rival plough weighs 250 g.
- **Dry sand, highest pull between 60 and 120 cm: best guess 55 N, range 30 to 90 N.** Rival, measured: 75 N (58 to 90). For each gram that is about twice as much. It is not stronger.
- **It lands with its nose down in about 72 of 100 simulated drops** from 1 m. The test stops the idea at 5 of 10 or fewer.
- **The front edge decides the rest.** As printed, 0.5 mm thick, it digs into a dug bed only about 1 time in 4. Filed to 0.2 mm nearly always. So: file it.
- **Never on lawn or settled soil.** The sums sometimes say yes there, but they know no roots, no crust and no stones.

## 2. Both anchors in both simulations

Same dry sand, same start (on nose and line end), same line, no soil hardness. N, middle and 10 to 90 %.

| | Sum of team A, after 60 cm | highest 60 to 120 | Sum of team C, after 60 cm | highest 60 to 120 |
|---|---|---|---|---|
| Wide head, team A, 148 g, 37 degrees | 194 (157 to 232) | 294 | 221 (174 to 284) | 333 |
| Light scoop, team C, 121 g, 25 degrees | **4 (1 to 9)** | **23** | **52 (39 to 55)** | **76** |
| Rival, 250 g, **measured 75** | 40 (2 to 59) | 55 (2 to 81) | 63 (57 to 69) | 80 (65 to 102) |
| **Joint scoop, 92 g, 28 degrees** | 32 (26 to 57) | **77 (65 to 97)** | 41 (37 to 47) | **44 (40 to 53)** |

- **The wide head: they agree** (1.1 times). But both sums count its edge as sharp. With a 1.5 mm edge it skates in half of the sands in sum C, and lying flat it gets only about 20 N in sum A.
- **The light scoop: 13 times apart after 60 cm, 3 times at the highest.** I took it apart in sum A. The angle is the main reason: the same scoop at 37 degrees gives 110 N there. The arm fixed far forward on the blade is the second: moved back it gives 58 instead of 23 N at the highest. The height of the arm does not matter. **Nobody knows which sum is right for flat blades. So 25 degrees is the riskier choice.**
- **The rival:** both land near the measured value, but its size was read off a photo by both teams.
- With hardness in it, sum C pulls the other way: **steep blades skate in firmer ground.** 28 degrees is the best worst case of both.

## 3. The joint drawing

| Taken from | What |
|---|---|
| Team A | hoop, weight at the line end, longer arm, arm fixed near the rear |
| Team C | thin front edge, keel under the blade, thin arm, no screws, real print plate |
| New | one piece: it prints standing on its rear edge, so blade, arm and hoop all rise steeply |

- Blade 137 x 150 mm, 123 cm2, 28 degrees. Arm 215 mm. Middle size only: the large one would be 28 cm high and does not fit the printer.
- **The weight at the line end is worth it.** In sum A the highest pull in dry sand falls from 77 to 16 N without the coins. On hard ground with friction 0.4 only 2 % got onto the nose while pulled without it, 60 % with it (first hoop, 40 drops each).
- **Strength at the 8 kg stop:** arm 9 MPa across the layers, blade 15 MPa along them. Printed PLA breaks across the layers at roughly 25 to 30 MPa (GUESSED).
- **Real slicer** (Bambu Studio 2.9.2, X2D): 3.6 hours, no warnings, no supports, 8 mm brim complete, 46 mm free to the edge. The piece is 23 cm high on a small foot. That it does not get knocked over is not proven.

## 4. What to expect, both sums

Highest pull between 60 and 120 cm in N (150 = or more), and how often it digs in. Sum C uses the **measured garden hardness** of the page soil_hardness, not the old guess.

| | Dry sand | Damp sand | Dug bed | Settled loam | Lawn |
|---|---|---|---|---|---|
| Sum C, edge as printed | 64, 75 % | 3, 22 % | 4, 24 % | 0 % | 0 % |
| Sum C, edge filed to 0.2 mm | 60, 98 % | 150, 91 % | 150, 100 % | do not use | do not use |
| Sum A, knows no hardness | 77, 100 % | 113, 100 % | 81, 100 % | do not use | do not use |

In the first 5 cm it holds 1 to 5 N in dry sand, up to 20 N in the others. It slips 15 to 45 cm before it holds 20 N in dry sand.

**The older two-part scoop (anchor C, middle size) with the measured hardness** digs in 89, 46 and 62 % in sum C, better than this one as printed. But in sum A it hardly holds in dry sand. Only a pull can say who is right. If this one fails, try that one next: its plate is ready.

## 5. The test

**One page: TEST_SHEET.pdf.** Ten drops from 1 m with a taped, unfiled nose, then five pulls with a filed one. **Dead if** the nose is down in 5 or fewer of 10 drops, or if it averages under 2.8 kg in dry sand. If 72 % is right, there is still about 1 chance in 8 that it gets only 5 or fewer by bad luck. We keep the rule anyway. With 6 of 10, do ten more.

**Before anybody throws it** (rules from `docs/safety/THROWN_POINTS.md`, branch helper/moon-mars). At 7 m/s it has 2.3 J on a nose of about 0.02 cm2, that is over 100 J/cm2, and more once the edge is filed (CALCULATED). Rubber rounds went through skin from about 33.
1. No bare point in front in flight. If it must lead, a soft cap of at least 40 mm for every throw that does not test digging. The cap does not make it safe for people. Only an empty zone does.
2. The least energy that does the job. Start with one spring.
3. Nose first or not at all: 10 of 10 throws with a capped or blunt dummy of the same weight before the first bare edge.

An adult asks the authority in writing before any throw. The US ban on lawn darts describes something close to this in weight and purpose.

## 6. Why it will probably fail, if it fails

1. **The edge.** PLA filed to 0.2 mm is soft and wears within a few pulls.
2. **It stays on its side or back.** The drops were simulated on hard flat ground. Sand is softer, and the hoop may dig in and hold it there.
3. **Flat blade, no bite.** Two honest sums differ by 3 to 13 times for flat blades. That is how little we know about the first centimetres.

**Files:** `middle_scoop_PLA.3mf` (print this), `middle_scoop.stl`, `scoop_cad.py`, `swap.py`, `shape.py`, `final.py`, `land.py`, `old_c.py`, `predict.py`, `slice.py`, `pictures.py`. Python packages: `../anchor_c/requirements.txt` and mujoco.
