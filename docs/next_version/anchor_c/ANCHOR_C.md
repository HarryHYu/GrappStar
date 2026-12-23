# Anchor C: a light scoop that the winch pulls into the ground

24 December 2026. **Simulated and calculated. Nothing here was printed, thrown or pulled.** Words used: MEASURED (by others), CALCULATED, GUESSED.

## 1. The answer first

![The two parts and how it lands](img/parts.png)

- **What it is:** a flat pointed blade, 16 x 16 cm, with a thin arm. The line pulls at the end of the arm, the nose goes down, the blade digs in. No motor, no battery, no screws. A horn on the back stops it from lying upside down.
- **Weight of the large size: 119 g** (65 g blade, 34 g arm, 20 g of coins taped on the nose). The rival plough weighs 250 g.
- **Hold in dry sand after 60 cm of pulling: best guess 80 N, range 45 to 130 N.** The rival: about 75 N, MEASURED. So on paper we get **about the same force with half the weight. It is lighter, not clearly stronger.**
- **150 N in dry sand at 120 g: no.** That needs a blade of 20 cm and about 200 g (CALCULATED: 169 N simulated, 113 to 189 N by the scaling rule).
- **Firmer soil looks far better on paper (170 N dug bed, 330 N loam), but do not believe it yet.** The sum is only good if the nose gets in. On hard ground and grass nobody knows.

## 2. What the papers teach

1. **Area holds, weight does not.** In a sand test in Florida a 19 lb aluminium anchor with big thin flukes held 7580 lb, 400 times its weight. A 47 lb plough held 71 times, a 46 lb claw 41 times its weight (MEASURED, by the maker of the winner, with witnesses [1]). The rival plough holds about 31 times its weight. Ours: about 70 times, on paper.
2. **Size counts three times.** In dry sand force goes with length x length x length. 10 % larger means 33 % more hold. Two model anchors with a 26 and a 30 cm blade held 1200 and 1400 N in dry sand (MEASURED [2]).
3. **The arm must be thin.** The same 34 cm blade held 1500 N with two arms and 3000 N with one thin plate, because the thin one let it go more than twice as deep (MEASURED [3]). So our arm is a plate 4.5 mm thick.
4. **It needs way.** Big models still gained force after 4 to 8 blade lengths [2, 3, 4]. For a 16 cm blade that is 0.6 to 1.3 m.
5. **The angle between blade and arm:** about 30 degrees for sand, 45 for soft mud [5]. Too steep on a hard bottom: it stands on its nose and skates.
6. **Pulling upward costs little at first:** once dug in, the big models kept 0.86 to 1.19 of their force up to 20 degrees of upward pull [2].
7. **Plates that turn after going in** hold well when pulled upward, but they are first pushed in by a big tube [6]. A thrown thing cannot do that, so we left them out.

## 3. The simulation, and how good it is

`dragsim.py` pulls a stiff anchor through soil in side view. Each small piece of surface gets a soil pressure from depth, soil weight, stickiness and the way it moves. The line cuts into the soil too. I did not use the ready-made force tables for sand animals [7]: their coarse form gives a blade that slices along its own plane far too much lift. Five general numbers were fitted once to nine published tests. They are the same for all anchors.

<img src="img/check.png" width="430" align="right" alt="Simulated against measured">

- **Force at the end of the pull:** typical error 1.35 times (eight of nine within 1.6, one is 2 times too low).
- **Force on the way there** (19 points read off the curves): typical error 1.6 times. It is too high early on.
- **Depth:** poor. Off by 1.2 to 3 times. It misses that loose sand lets anchors go deeper than firm sand.
- **Rival plough, not used for fitting:** 62 to 74 N against 75 N. That is less proof than it looks: I read its size off a photo.
- Widths and weights of the big models were partly read from drawings or guessed.

**Second way, without simulation:** the measured models [3] held 2.2 to 3.7 x soil weight x area^1.5 after 3.6 blade lengths. For our large blade that gives **58 to 97 N**. The simulation gives **74 to 110 N**. My best guess of 80 N lies where both agree.

## 4. The search

![How it digs in](img/dig.png)

About 3000 fixed and 300 folding shapes were tried in six soils.

- **Blade to arm: 29 degrees.** At 20 degrees it holds half. **At 33 degrees it already skates in firm sand (11 N instead of 74 to 80), at 40 degrees in all dry sand.** This cliff is the most important result: stay 3 degrees away.
- **Arm 22 cm.** With 15 cm it skated. The end must reach the ground well in front of the nose.
- **Line at the end of the arm.** Arm fixed at a quarter of the blade length. Further back gives more force, but it skates in firm sand.
- **A Danforth type with a hinge** works on both sides and folds flat. Best one: 96 g, 84 to 100 N in dry sand at a larger area. But small changes made it skate (14 N), and sand can jam the hinge. It is the reserve.

| Simulated force, N | Weight | Loose dry sand | Middle dry sand | Firm dry sand | Damp sand | Dug bed | Settled loam |
|---|---|---|---|---|---|---|---|
| Rival (rough model) | 250 g | 74 | 67 | 62 | 139 | 109 | 227 |
| Small, 10 cm | 36 g | 24 | 18 | 16 | 74 | 65 | 135 |
| Middle, 13 cm | 69 g | 61 | 46 | 38 | 140 | 111 | 224 |
| **Large, 16 cm** | **119 g** | **110** | **90** | **74** | **219** | **168** | **334** |

After 60 cm. With the five general numbers shaken by 40 % the large one gets 45 to 139 N in middle and loose sand. The wetter soils were never checked against a test.

## 5. The problems

- **Landing.** It can rest in four ways (CALCULATED from the shape on flat hard ground). In all but one the nose touches the ground: flat 35 %, on the left or right side 28 % each. In 10 % it stands on its tail, and a level pull should tip it forward. **On its side the nose has to dig in and turn it upright. My side view cannot show that. The hand test must.** The 20 g on the nose are for this; they add no force.
- **Slim for the throw: not solved.** 24 x 16 x 17 cm is bulky. The arm unhooks, but not in flight. An arm that folds down and snaps up is the next step, only after the drag test.
- **Letting go.** In dry sand pull straight up: 23 N is enough (CALCULATED). **In settled soil it can get stuck:** 294 N after 60 cm. So there the winch must stop as soon as the needed force is reached. Stopped at 50 N it comes up with 35 N. Reserve: a second line at the horn root, pulled backwards and up: 24 N in sand, 52 N in loam after the 50 N stop.
- **Shear pin that can be set again:** tie the main line to the horn root and hold it at the arm end with a thin weak string. A hard pull from above breaks the string, then it comes out backwards. New string, ready again.
- **Near the rover.** The nearer, the steeper the line. Simulated in sand from 90 N: 85 N left at 15 degrees, 56 at 30, 32 at 45. With the line leaving 12 cm above the ground, 15 degrees is reached at about 0.8 m. **Rule: stop winding 1 m before the anchor.** Throw it at least 2.5 m, because it uses up 0.6 to 1 m. If the force falls while winding, stop: the anchor is coming out and can jump at the rover.
- **Strength at 150 N, large size** (simple beam sums): arm 23 MPa, hook 22, blade wings 15 to 18, eye 4. Uneven soil pressure or a stone can double the blade value. Printed PLA breaks at very roughly 50 MPa (GUESSED), so about 2 times safe. The middle size sees 31 MPa in the arm. A computer strain picture was not made.

## 6. Test today: one hour

**Print** `stl/middle_one_plate.stl` first. PLA, 0.2 mm layers, 4 walls, 100 % infill, no supports, 58 g. Everything lies flat. Later the small and the large one, same way (large also in PPA-CF).

**Put together:** hold the arm steeper than it will sit, line end up, push its hook down through the slot and backwards under the blade, then swing the arm down until its toe lies on the blade. My sums say it goes in with 0.35 mm of play; if it is tight, file it. Tie the toe down through the small holes. Tape 11 g of coins on the nose (small 5 g, large 20 g). File the nose sharp.

**Safety:** glasses on. Nobody in line with the rope. Face away from it, rope at least 2 m long and low. Never more than 10 kg. In firm soil stop at 5 kg, or you will be digging. Ask about cables and pipes.

1. Lay it on dry sand, nose towards you. Scale on the rope, hand near the ground. Pull slowly for 1 m. A phone films the scale and a ruler from the side. Read the force at 20, 40, 60 and 100 cm.
2. 5 pulls lying flat, 5 lying on its side, each on fresh ground. Note: turned upright yes or no.
3. Pull it straight up. Note the kg.
4. The same on a dug bed and on lawn, 5 pulls each.
5. If there is time: small and large, 3 pulls each in sand.

| Dry sand, 60 cm | Small | Middle | Large |
|---|---|---|---|
| Our guess | 1.8 kg (1 to 3) | **4.2 kg (2.5 to 7)** | 8 kg (4.5 to 13) |
| As good as the rival per gram | 1.1 kg | **2.1 kg** | 3.6 kg |

**The idea is dead if** the middle one holds under 2.1 kg in dry sand on average, **or** if from its side it fails to turn upright in 3 of 5 pulls and heavier coins do not help. **It is only for sand if** it skates on the lawn in 3 of 5. If it skates in sand, first check the angle: 29 degrees.

## 7. Why it will probably fail, if it fails

1. **Too light to bite.** All anchors in the tests were steel, many times heavier for their size. In hard ground, dry crust or grass 119 g may just skate. The simulation knows no roots, no crust, no stones. This is the most likely reason.
2. **It does not turn upright from its side.** That is more than half of all landings. It could plough along on one corner with a small part of the force.
3. **It sits near the cliff.** A bent arm, play in the hook or firm sand add 3 or 4 degrees, and then it skates instead of digging. Soft prints make it worse.

**Not known at all:** landing at 7 m/s, stones, slopes, repeated use, the effect of moisture on PPA-CF.

## Files and sources

`validate.py` (check, `--fit` fits again), `design.py` (tables, `--search`), `cad.py` (shapes, weights, resting, strength), `plates.py`, `hook_check.py`, `check_on_the_way.py`, `shake.py`, `pictures.py`, `stl/`. Install `requirements.txt`; each runs in about a minute or less.

Opened and read: [1] [sand test 1990](https://www.ussailing.org/wp-content/uploads/2018/03/Sand_Anchor_Test_1990.pdf). [2] [two 4.5 kg models, 2025](https://www.issmge.org/uploads/publications/132/133/ISFOG2025-118.pdf). [3] [one plate or two, 2025](https://www.issmge.org/uploads/publications/132/133/ISFOG2025-394.pdf). [4] [ship anchor model, 2024](https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n). [5] [anchor angles](https://www.practical-sailor.com/sails-rigging-deckgear/an-inquiry-into-anchor-angles). [6] [SEPLA tests](https://www.issmge.org/uploads/publications/89/78/10ANZ_078.pdf). [7] [forces in sand](https://arxiv.org/pdf/1303.7065). [8] [Rival plough](https://aschepelmann.github.io/papers/ICRA2025.pdf). [9] [Neubecker and Randolph method, as used by others](https://members.cgs.ca/documents/conference2010/GEO2010/pdfs/GEO2010_146.pdf).
Not opened: the two original papers of Neubecker and Randolph (only abstracts seen), the Vryhof manual, papers on VLA anchors and on Rocna and Spade.
