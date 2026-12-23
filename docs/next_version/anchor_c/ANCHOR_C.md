# Anchor C: a light scoop that the winch pulls into the ground

**Replaced by [`one_scoop`](../one_scoop/ONE_SCOOP.md) on 24 December 2026.** This page stays as history: do not print from here.

24 December 2026, third version. **Simulated and calculated. Nothing here was printed, thrown or pulled.** Every number is MEASURED (by others), CALCULATED or GUESSED. The first version had a mistake: its simulation began with the nose already 6 cm in the ground, and it left out how hard the soil is. In this third version the blade is flatter (25 degrees instead of 30), see section 5.

**Read this first: a newer scoop made together with team A is in `../one_scoop`. Print that one first.** What changed after this page was written:
1. **An error in my simulation, found by team A.** Soil that sticks pressed the blade down with full strength from only 4 mm of cover on. Now it takes 5 cm (GUESSED, from a simple lid sum). Dry sand is not touched. The tables in sections 2, 4 and 5 and the landing in section 6 are corrected.
2. **Real garden soil is 2 to 5 times harder** than the guess used on this page (published hardness of garden soils, `../soil_hardness/HARDNESS.md`; nobody measured this garden). With those values the large scoop digs in 91 % in dry sand, 25 % in damp sand, 14 % in a dug bed, never in settled soil or lawn. The middle one: 84, 11 and 0 %. **So it is an anchor for dry sand.**
3. In team A's simulation a 25 degree blade hardly holds in dry sand, and on hard ground it often slides along lying flat. 16 g at the line end helps a lot there. Only a pull can decide.
4. **Stop at 5 kg, not 10, and keep the cord straight.** With the cord 15 degrees to the side the thin arm of the middle size sees 37 MPa at 5 kg and 73 at 10 kg. PLA breaks near 50.

## 1. The answer first

![The two parts and how it lands](img/parts.png)

- **What it is:** a flat pointed blade, 17 x 17 cm, with a thin arm. The line pulls at the end of the arm, the nose goes down, the blade digs in. No motor, no battery, no screws. A horn stops it from lying on its back.
- **Weight of the large size: 121 g** (65 g blade, 36 g arm, 20 g of coins on the nose). The rival plough weighs 250 g.
- **Dry sand, highest pull between 60 and 120 cm: best guess 70 N, range 40 to 125 N.** The rival, measured the same way: 75 N (58 to 90). So on paper **about the same force with half the weight. It is lighter, not stronger.**
- **It needs way. In the first 5 cm it holds almost nothing (about 2 N).** It slips about 30 cm before it holds 38 N.
- **Garden soil: no,** unless it is freshly dug, very loose and the edge is very thin. On settled soil and lawn it skates.
- **150 N in dry sand at 120 g: no.** That needs about 220 g (100 to 190 N, simulated).

## 2. Side by side with the other anchors

Same five soils, same soil ranges and **the same guessed hardness as team B**. Middle of 100 random soils, in brackets 10 to 90 %, model error included. The simulated winch stops at 160 N.

| Large, 121 g, simulated | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| First 5 cm, N | 2 (1 to 3) | 6 (4 to 12) | 8 (6 to 14) | 6 (4 to 8) | 6 (4 to 9) |
| **After 60 cm, N** | **70 (45 to 104)** | **86 (4 to over 150)** | **114 (9 to over 150)** | **4 (3 to 5)** | **4 (3 to 6)** |
| Highest, 60 to 120 cm, N | 99 (62 to 145) | 115 (4 to over 150) | 142 (9 to over 150) | 4 (3 to 5) | 4 (3 to 6) |
| Slips before it holds 38 N | 30 cm (22 to 46) | 20 cm or never | 13 cm or never | never | never |
| Line at 30 degrees after 60 cm, N | 51 (29 to 77) | 67 (3 to 123) | 110 (4 to 153) | 3 | 3 |
| **Bites in** | **100 %** | **54 %** | **89 %** | **0 %** | **0 %** |
| Bites, soil twice as hard | 99 % | 0 % | 0 % | 0 % | 0 % |
| Team B, 133 g screw fork (dry sand 6 since 23 December, `../soil_hardness/HARDNESS.md`) | 17 (13 to 25) | 27 (4 to 45) | 28 (18 to 51) | 56 (34 to 106) | 48 (26 to 80) |
| Rival, 250 g, measured | 75 (58 to 90); 25 at 30 degrees | nobody knows | nobody knows | nobody knows | nobody knows |

- **It either bites or it does not.** There is little in between. The high numbers in moist soil were never checked against a test.
- **For dry sand I trust 55 N after 60 cm and 70 N at the highest, not 70 and 99.** The same simulation puts the rival at about 96 N in these soils, and it had 75.
- **Team B and this one fit together:** the fork is for firm soil, the scoop is for dry sand.

## 3. What the papers teach, and how good the simulation is

1. **Area holds, weight does not.** In sand a 19 lb aluminium anchor with big thin flukes held 400 times its weight, a 47 lb plough 71 times, a 46 lb claw 41 times (MEASURED by the maker of the winner, with witnesses [1]).
2. **Size counts three times:** 10 % longer in every direction gives 33 % more hold in sand. Models with a 26 and a 30 cm blade held 1200 and 1400 N [2].
3. **The arm must be thin.** The same 34 cm blade held 1500 N with two arms and 3000 N with one plate, because it went twice as deep [3].
4. **It needs way:** big models still gained force after 4 to 8 blade lengths [2, 3, 4].
5. **Angle:** about 30 degrees for sand, 45 for mud. A sharp nose helps on hard ground; too steep, and it trips [5].
6. Plates that turn after going in (SEPLA) are first pushed in by a big tube [6]. A thrown thing cannot do that.

<img src="img/check.png" width="390" align="right" alt="Simulated against measured">

`dragsim.py` pulls a stiff anchor through soil, seen from the side. Every small surface gets a pressure from depth, soil weight, stickiness and movement. The line cuts into the soil too. Five general numbers were fitted once to nine published tests.

- **Force at the end:** typical error 1.35 times. Eight of nine within 1.6, one is 2 times too low.
- **Force on the way** (19 points read off the curves): 1.5 times.
- **Depth: poor,** wrong by 1.1 to 3 times.
- **Rival, not used for fitting:** 66 to 94 N against 75 N. But I read its size off a photo.
- Some widths and weights of the big models are guessed.
- **Hardness was not checked at all.** All nine tests were in dry sand.

**Second way, without simulation:** the models of [3] held 2.2 to 3.7 x soil weight x area^1.5. For our blade that is **60 to 100 N** after 60 cm; the simulation says 38 to 54, so it is on the careful side here.

## 4. What the search showed

![How it digs in](img/dig.png)

About 3000 stiff and 300 hinged shapes were tried.

- **A sharp nose decides, not the weight.** Share of 24 random soils in which it bites:

| Front edge | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| 1.5 mm, blunt nose 19 mm wide | 96 % | 0 | 0 | 0 | 0 |
| Worn to 1 mm | 100 % | 0 | 0 | 0 | 0 |
| **As drawn: 0.5 mm, nose 4 mm** | **100 %** | **54 %** | **88 %** | **0** | **0** |
| 60 g of coins instead of 20 | 100 % | 79 % | 100 % | 0 | 0 |
| 0.2 mm, like a knife | 100 % | 100 % | 100 % | 88 % | 17 % |

- So a thin **steel edge** is the next idea. It is sharp, so it is a safety question for a thrown thing.
- **Arm 22 cm.** With 15 cm the first shapes skated.
- **A hinged type like a Danforth** works on both sides and folds flat, but small changes made it skate. I tried it only with the old, wrong start, so it is not judged yet.

## 5. The angle: best in the worst case

How far can the real angle be from the drawn one? Middle size, CALCULATED:

| Cause | Moves the angle by |
|---|---|
| Play in the hook, 0.35 mm | up to 0.5 degrees steeper |
| Print error 0.2 mm at both contacts | 0.6 either way |
| Arm bends (PLA) | 1.7 steeper at 50 N, 3.5 at 100 N |
| Blade bends | 0.8 steeper at 50 N, 1.5 at 100 N |

- **The load always makes it steeper, toward the cliff.** But while the nose bites, the pull is only a few N, so there the arm hardly bends: from the drawn angle the real one is then 0.6 flatter to 1.6 steeper. Later, when it is buried, a steeper blade only holds more.
- So what counts is the bite, at the drawn angle plus 1.6. Middle size, bites in 16 random soils of each kind:

| True angle | Weakest dry sand | Damp sand | Dug bed | Dug bed, edge worn to 0.8 mm |
|---|---|---|---|---|
| 24 | 22 N | 25 % | 62 % | 0 |
| 26 | 25 N | 19 % | 25 % | 0 |
| 28 | 28 N | 6 % | 12 % | 0 |
| 30 | 31 N | 0 | 0 | 0 |
| 32 | 34 N | 0 | 0 | 0 |

- **Drawn: 25 degrees.** It was chosen with the older, too kind sums, so that it still gets into a dug bed. With the corrected sums it mostly does not. For dry sand alone a steeper blade is better: the newer scoop has 28 degrees.
- In dry sand the cliff is gone with the sharp edge. It comes back at 32 degrees when the edge is worn.

## 6. The problems

- **Landing** (CALCULATED, flat hard ground): flat 34 %, on the left or right side 27 % each, on its tail 13 %. Only on its tail is the nose in the air; a level pull should tip it over. **On its side the nose must dig in and turn it upright. My side view cannot show that.**
- **A landing nose first helps less than I wrote before** (`landing.py`, CALCULATED with the old guessed hardness). 121 g at 7 m/s carry 3 J. With half of that the nose starts 3.6 cm deep in settled loam and then bites in 30 % instead of 0 %; on a lawn still 0 %. In soil twice as hard, which is nearer to published values, loam also stays at 0 %.
- **Slim for the throw: not solved.** 25 x 17 x 21 cm is bulky.
- **Letting go.** In dry sand 16 N straight up. In soil that sticks it can get stuck: 106 N in a dug bed after 60 cm. **So stop the winch as soon as the force is enough.** Stopped at 50 N it comes up with 14 N. Reserve: a second line at the horn root, pulled back and up.
- **Before any throw:** three rules, see `../one_scoop/ONE_SCOOP.md`, section 5. At 7 m/s the nose carries about 150 J/cm2, far over what goes through skin.
- **Shear pin that can be set again:** tie the main line to the horn root and hold it at the arm end with a thin string. A hard pull from above breaks the string, and it comes out backwards.
- **Near the rover** the line gets steep. From 51 N in sand, 45 are left at 15 degrees, 32 at 30, 21 at 45. With the line 12 cm above the ground that is 0.8 m, 0.4 m and 0.2 m away. **Stop winding 1 m before the anchor and throw at least 2.5 m.** A launcher that lets the line out 55 cm high is wrong for it. If the force falls while winding, stop: it can jump at the rover.
- **Strength at 150 N, large** (beam sums): arm 23 MPa, hook 22, blade 16 to 20, middle size 31. A stone can double that. Printed PLA breaks at roughly 50 MPa (GUESSED).

## 7. Test today

**Replaced: use `../one_scoop/TEST_SHEET.pdf`.** What stood here: everything is on one page, TEST_SHEET.pdf, print `middle_plate_PLA.3mf`: 1.7 hours, 59 g, solid PLA, brim 5 mm, no supports. The real Bambu Studio 2.9.2 opened and sliced all three plates without a warning. The middle one keeps 26 mm free to the edge of the bed, the large one only 5 mm.

| Highest pull, 60 to 120 cm, dry sand | Small | Middle | Large |
|---|---|---|---|
| Our guess | 1.2 kg (0.6 to 2) | **3.4 kg (2 to 6.5)** | 7 kg (4 to 13) |
| As good as the rival per gram | 1.1 kg | **2.1 kg** | 3.7 kg |

**The idea is dead if** the middle one averages under 2.1 kg in dry sand, **or** if it stays on its side in 3 of 5 pulls and twice the coins do not help. **It is only for sand if** it skates in the dug bed in 3 of 5.

**Where to get the sand: not at home.** The nose goes 11 cm deep and needs 1.2 m of way. That takes a lane 1.6 m long, 35 cm wide and 18 cm deep: about 160 kg of dry sand. With 60 kg (90 x 30 x 15 cm) you can pull 60 cm. That shows only whether it digs in and turns upright. (Here stood "start in a dug bed". Withdrawn: with the real hardness of beds the middle one skates there.) Do the sand test where somebody already has a big dry sand pit and says yes.

## 8. Why it will probably fail, if it fails

1. **It does not bite.** Too light for hard ground, crust or grass. A PLA edge wears, and at 1 mm it often fails in a garden. My sums know no roots and no stones.
2. **It does not turn upright from its side.** That is more than half of all landings.
3. **It needs too much way.** It slips about 30 cm before it holds 38 N, and up to 1.2 m for the full force. On a slope the rover may slide back in that time.

**Not known:** landing at 7 m/s, slopes, repeated use, moisture in PPA-CF.

## Files and sources

`compare.py` (section 2), `bite.py` (edges), `validate.py`, `check_on_the_way.py`, `design.py`, `cad.py`, `plates.py`, `hook_check.py`, `shake.py`, `tolerance.py` (angle), `sandbox.py`, `landing.py`, `prediction_scoop.json`, `slicer.json`, `make_sheet.py`, `pictures.py`. Print files: `small_`, `middle_` and `large_plate_PLA.3mf`; the same shapes are in `stl/`. Install `requirements.txt`. Each runs in about a minute or less, `compare.py` in about two.

Opened: [1] [sand test 1990](https://www.ussailing.org/wp-content/uploads/2018/03/Sand_Anchor_Test_1990.pdf). [2] [two 4.5 kg models](https://www.issmge.org/uploads/publications/132/133/ISFOG2025-118.pdf). [3] [one plate or two](https://www.issmge.org/uploads/publications/132/133/ISFOG2025-394.pdf). [4] [ship anchor model](https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n). [5] [anchor angles](https://www.practical-sailor.com/sails-rigging-deckgear/an-inquiry-into-anchor-angles). [6] [SEPLA](https://www.issmge.org/uploads/publications/89/78/10ANZ_078.pdf). [Rival plough](https://aschepelmann.github.io/papers/ICRA2025.pdf).
Not opened: the original papers of Neubecker and Randolph (only abstracts seen), the Vryhof manual, papers on VLA anchors.
