# A small thrown anchor that digs itself in

> **The test in section 6 is replaced since 24 December 2026.** Teams A and C drew one scoop together: print and test that one first, [`one_scoop/TEST_SHEET.pdf`](../one_scoop/TEST_SHEET.pdf). The wide head here is only for a comparison afterwards. Which paper counts for what: [README](../README.md).

23 December 2026, corrected the same evening. **Nothing here was printed, thrown or pulled.** "Measured" means: by other people, with a link. Everything else is calculated or guessed. Sums: [APPENDIX.md](APPENDIX.md).

## 1. The answer first

- **It is an anchor for dry sand, not for the garden.** The first version of this text promised 200 N in loam. **That was wrong and is withdrawn:** I had an error in my sums, and real garden soil is 2 to 5 times harder than we had guessed.
- **Lighter: yes.** The whole set comes to about 490 g (launcher, winch, trigger and anchor), 590 g with a reserve of 20 %. The best known rival weighs 793 g (measured, [1]).
- **Stronger than 75 N in dry sand: yes on paper, but only if the anchor starts in the right pose.** Then it holds about 130 N, likely 50 to 200 N. If it lies flat on its blade, it does **not** dig in: about 20 N.
- **75 N in garden soil: I did not find a way** with a light scoop. In my sums the nose does not get in.
- So everything hangs on the **first bite**. A test with a luggage scale and one print answers it in an hour (section 6).
- The anchor has no motor, no battery and no moving part. It is a small scoop with a steel nose. The winch pulls it, and it digs itself in, like a boat anchor.

<img src="img/anchors.png" width="680" alt="The two anchor heads in the biting pose">

## 2. What the survey says

Three facts sort all ideas:

1. **Depth and area hold, weight does not.** In sand the hold grows with area times depth.
2. **A thrown thing cannot press.** It weighs 1 to 2 N. A peg needs about 4 N in dry sand and 40 N in a lawn to go 10 cm deep (guessed soil hardness). So the pull of the winch must do the digging.
3. **The first centimetre decides.** After that the soil pulls the blade down by itself.

| Idea | What is good | Why it wins or loses here |
|---|---|---|
| **Boat anchor, plough** | the pull digs it in. A 250 g plough held 58 to 90 N in dry sand after 60 cm (measured [1]) | **wins** |
| Folding twin blade anchor | very strong for its weight: 8.6 kg held 34 kN in wet sand, 400 times its weight (measured by its maker [2]) | in my sums it lies flat in dry sand and mostly never opens. In the other soils it looks better than my scoop, but some of those numbers are absurdly high, so I do not trust them. **Worth one print** |
| Roots that grow from the tip | 300 g held 119 N upward (measured [3]) | needs a pump that is not in the 300 g, and 45 cm of depth |
| Tilting plate (duckbill) | smallest size: 1.3 kN in normal soil (maker [4]) | must be hammered in with a rod, not made for loose ground |
| Spikes on a lever | a 12 mm spike held 1 kN, 37 cm deep in dry sand (measured [5]) | the vehicle must press on it: 50 kg there |
| Pegs in a group | strong in loam | nothing pushes them in |
| Screws | known from the present dart | motor and battery fly along. 30 mm screw, 10 cm deep, dry sand: 2 to 5 N |
| Razor clam | very little energy [6] | needs water in the soil |
| Shaking | up to 10 times less push (measured in glass beads [7]) | only helps going in. An extra motor. Keep in mind |
| Hill of sand in front of a dragged body | simple, works without digging [8] | gives no way to hold more than the hill weighs and rubs. Not worked out |
| Suction, jamming grains | | need sealed or enclosed soil. Not worked out |
| Buried plate or bag (deadman) | strong | somebody must dig |
| The line itself, buried | free | about 1 N per metre in dry sand, 10 cm deep |
| Several small anchors on one line | | in sand one big blade beats two small ones of the same weight |

## 3. The design

| | Wide head (the winner) | Narrow head (only for a trial) |
|---|---|---|
| For | dry sand | loose garden soil, not proven |
| Weight | 148 g | 112 g |
| Blade | 194 cm2, 37 degrees to the arm | 98 cm2, 35 degrees |
| Arm | 235 mm | 315 mm (prints diagonally) |
| Steel nose, filed sharp | 32 g | 26 g |
| Steel at the line end | 16 g | 12 g |

- **The hoop** makes it roll over if it lands on its back.
- **The weight at the line end** is the trick. It helps to tip the anchor forward onto its nose. In a landing simulation the first wide head reached the biting pose in 4 % of the throws without it and in 93 % with it.
- Parts per head: blade, arm, hoop (carbon nylon), two small pieces of steel, 6 screws M3 x 8, 6 brass inserts, 2 short screws for the nose.

<img src="img/launcher.png" width="620" alt="The loaded launcher">

**Launcher (first layout, not a finished drawing).** Two carbon tubes, a sled, two of the present springs. The winch pulls the anchor home and draws the springs. A small servo first frees the line, then the sled. About 4.4 J in the springs, throw 3 to 4 m with the wide head and 3.5 to 5 m with the narrow one. The launcher hinges at the back: the pulling line folds it flat, so the line leaves low and the rover does not tip.

**To buy (next version only):** gear motor 20 mm, 47 g, about US$32 [9]; two carbon tubes 8 x 6 mm; 0.6 mm line; a small servo.

**Winch limit.** The gearbox may only see 0.49 N m. That is 100 N on the empty drum and 77 N with 4 m of line on it. The motor could give five times more and break its gears, so **the program must limit the current**. It is slow: about 1 cm a second.

**Coming out again.** The rover drives up to it and the line gets steep. In dry sand the wide head then falls from about 200 N to 3 N (line at 45 degrees, simulation).

## 4. How hard it holds

**The table to compare with the other teams.** N, best (range). The range counts the cases in which it does not get in.

| | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| **Wide head, 148 g** | **130** (20 to 200) | 30 (3 to 220) | 15 (3 to 170) | 20 (4 to 170) | 30 (10 to 230) |
| Narrow head, 112 g | 5 (1 to 50) | 10 (1 to 130) | 15 (2 to 120) | 10 (3 to 170) | 15 (5 to 60) |
| Starts to dig: wide | 91 % on its nose, 0 % lying flat | 0 to 67 % | 0 to 67 % | 0 to 53 % | 0 to 78 % |

<img src="img/pull.png" width="680" alt="Pull against dragged distance">

*The picture shows **soft** ground, started in the biting pose. In real, harder garden soil the garden curves are mostly much lower.*

- "Starts to dig" = share of the soil variants that reach 75 N (dug bed 50 N) within 60 cm. The low end is mostly with the measured hardness, the high end with my soft soils or with very sticky ones.
- **Dry sand** is the row I trust most. The simulation was fitted to two measured drag tests [1, 10]. Scaling those tests up to our size gives 157 and 173 N, the simulation 205 N, static wedge sums 47 to 131 N.
- **Why not use the measured hardness in dry sand too?** I tried. Then the two measured anchors would hold only 6 N, but they really held 26 and about 75 N. So a hardness from a pushed cone is too strict for something that is dragged through dry sand. Maybe it is also too strict in the garden. Nobody has measured that, so the garden rows stay open.
- The winch cannot pull more than 77 to 100 N. Everything above that is reserve.

## 5. Attack on my own winner: why it will most likely fail

1. **It lands flat and glides (wide head).** In 200 simulated throws on hard ground it got into the biting pose in 90 % at good grip (friction 0.6), but in only **15 %** at friction 0.4. Plastic on dry sand is about 0.4. The steel nose should catch in sand, which hard ground cannot show, but I could not prove it. The narrow head does this in 100 %, but it does not hold in dry sand.
2. **It skates in the garden.** Real beds have about 1 MPa and grass 1.7 MPa (measured by others, collected by team B in `soil_hardness/HARDNESS.md` on its branch). An anchor of 1 to 1.5 N presses its nose in by a few millimetres at best. My sums want 15 to 25 mm before the soil pulls the narrow head down. A boat anchor with a hoop and no heavy nose once did not set at all in soft ground (measured [11]).
3. **It rolls or yaws under pull.** My drag sums are a side view. They cannot see a stone under one wing. A pull from the side also bends the arm: at 100 N stay within 6 degrees, 12 degrees breaks the arm of the narrow head (107 MPa against about 80).

Also open: sand in the launcher, and whether the hoop slides home over the tubes. The drawing shows no collision along the shot; the way home was not checked.

## 6. The one hour test

**Print:** the three wide parts in PLA, and the three narrow ones (`firm_`) only if you want test C. **Add:** steel strip 3 mm for the nose, cut to `stl/wide_nose_template.stl` and filed sharp, and steel or coins of 16 g (narrow: 12 g) taped to the line end. **Need:** luggage scale, 3 m of line, tape measure, dry sand at least 30 cm deep (sandpit, volleyball court). A bucket is too small: the anchor needs 60 cm of way. Glasses on, nobody in line with the line, stop at 8 kg, and pull straight, within 6 degrees of the arm: at 15 degrees a PLA arm breaks.

| Test | Do | I predict | Go on | Dead |
|---|---|---|---|---|
| A, 10 min | Drop the wide head on dry sand from 50 cm, any way up. Pull slowly and low for 45 cm. 10 times. Does it stand on nose and line end, or dig in? | nobody knows: 2 to 9 of 10 | 8 or more | **5 or fewer** |
| B, 20 min | Wide head, set by hand on nose and line end in dry sand. Pull 60 cm. Best value, 5 times | 13 kg (5 to 20): most pulls end at the 8 kg stop | 8 kg or more in 4 of 5 | **middle value under 5 kg** |
| C, 20 min | Narrow head in settled garden soil: first set by hand on the ground, then with the nose pressed in 10 mm, then 20 mm. 3 pulls each | on the ground it skates; pressed in 20 mm it digs in | 8 kg after 10 mm | **under 5 kg even after 20 mm** |

If A fails and B works: the shape holds, but the landing needs a new idea. If B fails, my sums are wrong and the whole path is dead. **Test C says how deep a landing must drive the nose in.** The throw brings 2 to 3 J. With 50 to 100 N on the nose that is 2 to 5 cm, but only if it lands nose first, and this shape does not. A dart that lands nose first and then turns into a scoop is the next thing to study. Print nothing of the launcher before A and B.

## 7. Sources (all opened)

[1] [Launched plough, 2025](https://aschepelmann.github.io/papers/ICRA2025.pdf). [2] [Boat anchors in sand, 1990](https://www.ussailing.org/wp-content/uploads/2018/03/Sand_Anchor_Test_1990.pdf). [3] [Root type anchor](https://arxiv.org/pdf/2511.10901). [4] [Tilting plate catalogue](https://cdn11.bigcommerce.com/s-11cqjpjngs/content/files/DuckbillCatalog.pdf). [5] [Spikes in sand](https://arxiv.org/pdf/2205.00840). [6] [Razor clam robot](https://news.mit.edu/2014/robot-builds-on-insights-into-atlantic-razor-clam-dynamics.html). [7] [Shaking](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5395245/). [8] [Hill of sand, summary read](https://edg.berkeley.edu/publication/a-tugging-controller-that-maximizes-lateral-resistive-force-by-mounding-sandy-terrain/). [9] [Gear motor](https://www.pololu.com/product/3485). [10] [Small ship anchor in dry sand](https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n). [11] [Hoop anchors in soft ground](https://www.practical-sailor.com/blog/roll-bar-anchors-in-mud/).
