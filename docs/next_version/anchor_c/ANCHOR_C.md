# Anchor C: a light scoop that the winch pulls into the ground

24 December 2026, second version. **Simulated and calculated. Nothing here was printed, thrown or pulled.** Every number is MEASURED (by others), CALCULATED or GUESSED. The first version had a mistake: its simulation began with the nose already 6 cm in the ground, and it left out how hard the soil is. That made garden soil look far too good.

## 1. The answer first

![The two parts and how it lands](img/parts.png)

- **What it is:** a flat pointed blade, 17 x 17 cm, with a thin arm. The line pulls at the end of the arm, the nose goes down, the blade digs in. No motor, no battery, no screws. A horn stops it from lying on its back.
- **Weight of the large size: 120 g** (65 g blade, 34 g arm, 20 g of coins on the nose). The rival plough weighs 250 g.
- **Dry sand, highest pull between 60 and 120 cm: best guess 95 N, range 60 to 150 N.** The rival, measured the same way: 75 N (58 to 90). So on paper **about the same force or a little more with half the weight.** After 60 cm: 75 N (45 to 130).
- **It needs way. In the first 5 cm it holds almost nothing (about 2 N).** It slips about 22 cm before it holds 38 N.
- **Garden soil: probably not.** With the soil hardness that team B guessed, it skates on settled loam and lawn every time. It is too light to push its nose in. In a loose dug bed it should work.
- **150 N in dry sand at 120 g: no.** That needs about 180 g (peak 117 to 236 N, simulated).

## 2. Side by side with the other anchors

Same five soils, same soil ranges and **the same guessed hardness as team B**. Middle of 100 random soils, in brackets 10 to 90 %, model error included. The simulated winch stops at 160 N.

| Large, 120 g, simulated | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| First 5 cm, N | 2 (1 to 4) | 6 (4 to 17) | 19 (11 to 28) | 6 (4 to 9) | 7 (5 to 10) |
| **After 60 cm, N** | **97 (61 to 140)** | **6 (3 to over 150)** | **over 150 (96 up)** | **4 (3 to 6)** | **5 (3 to 7)** |
| Highest, 60 to 120 cm, N | 140 (82 up) | 6 (3 to over 150) | over 150 | 4 (3 to 6) | 5 (4 to 8) |
| Slips before it holds 38 N | 22 cm (14 to 32) | 8 cm or never | 8 cm (6 to 11) | never | never |
| Line at 30 degrees after 60 cm, N | 67 (37 to 101) | 6 (3 to 122) | 138 (91 up) | 4 | 4 |
| **Bites in** | **100 %** | **35 %** | **98 %** | **0 %** | **0 %** |
| Bites, soil twice as hard | 98 % | 0 % | 0 % | 0 % | 0 % |
| Team B, 133 g screw fork | 17 (13 to 25) | 27 (4 to 45) | 28 (18 to 51) | 56 (34 to 106) | 48 (26 to 80) |
| Rival, 250 g, measured | 75 (58 to 90); 25 at 30 degrees | nobody knows | nobody knows | nobody knows | nobody knows |

- **It either bites or it does not.** There is little in between. If the nose gets in, sticky soil holds far over 100 N, but those high numbers were never checked against a test.
- **For dry sand I trust 75 N after 60 cm and 95 N at the highest, not 97 and 140.** The same simulation puts the rival at about 96 N, and it had 75. The area rule in section 3 gives 60 to 100 N.
- **Team B and this one fit together:** the fork is for soil that sticks, the scoop is for sand.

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

**Second way, without simulation:** the models of [3] held 2.2 to 3.7 x soil weight x area^1.5. For our blade that is **60 to 100 N** after 60 cm.

## 4. What the search showed

![How it digs in](img/dig.png)

About 3000 stiff and 300 hinged shapes were tried.

- **A sharp nose decides, not the weight.** Share of 24 random soils in which it bites:

| Front edge | Dry sand | Damp sand | Dug bed | Settled loam | Firm lawn |
|---|---|---|---|---|---|
| 1.5 mm, blunt nose 19 mm wide | 67 % | 0 | 0 | 0 | 0 |
| Worn to 1 mm | 96 % | 0 | 0 | 0 | 0 |
| **As drawn: 0.5 mm, nose 4 mm** | **100 %** | **38 %** | **100 %** | **0** | **0** |
| 60 g of coins instead of 20 | 100 % | 75 % | 100 % | 4 % | 0 |
| 0.2 mm, like a knife | 100 % | 100 % | 100 % | 100 % | 29 % |

- So a thin **steel edge** (a strip cut from a tin) is the next idea. It is sharp, so it is a safety question for a thrown thing.
- **Blade to arm 30 degrees.** 36 degrees holds a quarter more in dry sand but hardly bites in a dug bed.
- **Arm 22 cm.** With 15 cm the first shapes skated.
- **A hinged type like a Danforth** works on both sides and folds flat, but small changes made it skate, and sand can jam the hinge. I tried it only with the old start, so it is not judged yet.

## 5. The problems

- **Landing** (CALCULATED, flat hard ground): flat 34 %, on the left or right side 28 % each, on its tail 11 %. Only on its tail is the nose in the air; a level pull should tip it over. **On its side the nose must dig in and turn it upright. My side view cannot show that.**
- **Slim for the throw: not solved.** 24 x 17 x 18 cm is bulky.
- **Letting go.** In dry sand 20 N straight up. In soil that sticks it can get stuck: 130 N in a dug bed after 60 cm. **So stop the winch as soon as the force is enough.** Stopped at 50 N it comes up with 14 N. Reserve: a second line at the horn root, pulled back and up.
- **Shear pin that can be set again:** tie the main line to the horn root and hold it at the arm end with a thin string. A hard pull from above breaks the string, and it comes out backwards.
- **Near the rover** the line gets steep. From 70 N in sand, 65 are left at 15 degrees, 44 at 30, 27 at 45. With the line 12 cm above the ground that is 0.8 m, 0.4 m and 0.2 m away. **Stop winding 1 m before the anchor and throw at least 2.5 m.** A launcher that lets the line out 55 cm high is wrong for it. If the force falls while winding, stop: it can jump at the rover.
- **Strength at 150 N, large** (beam sums): arm 23 MPa, hook 22, blade 16 to 20, middle size 31. A stone can double that. Printed PLA breaks at roughly 50 MPa (GUESSED).

## 6. Test today: one hour

**Print** `stl/middle_one_plate.stl`: PLA, 0.2 mm layers, 4 walls, 100 % infill, no supports, 58 g. The small and large ones are there too.

**Put together:** hold the arm steeper than it will sit, line end up. Push its hook down through the slot and backwards under the blade, swing the arm down until its toe lies on the blade. Tie the toe through the small holes. Tape 11 g of coins near the nose (small 5, large 20). **File the front edges thin.**

**Safety:** glasses on. Nobody in line with the rope. Rope low, 2 m or longer, face away from it. Stop at 10 kg, in garden soil at 5 kg. Ask about cables and pipes.

1. Dry sand, nose towards you. Pull slowly and level for 1.2 m. Film the scale and a ruler. Read the force at 5, 20, 60 cm and the highest between 60 and 120 cm. 5 pulls lying flat, 5 on its side, fresh ground each time. Does it turn upright?
2. Pull it straight up. Note the kg.
3. Dug bed, 5 pulls. Lawn, 5 pulls. I predict: bites in most pulls in the bed, skates on the lawn.
4. If there is time: small and large, 3 pulls each.

| Dry sand, highest between 60 and 120 cm | Small | Middle | Large |
|---|---|---|---|
| Our guess | 1.6 kg (1 to 3) | **5 kg (2.5 to 8)** | 9.5 kg (6 to 15) |
| As good as the rival per gram | 1.1 kg | **2.1 kg** | 3.7 kg |

**The idea is dead if** the middle one averages under 2.1 kg in dry sand, **or** if from its side it fails to turn upright in 3 of 5 pulls and heavier coins do not help. **It is only for sand if** it skates in the dug bed in 3 of 5.

## 7. Why it will probably fail, if it fails

1. **It does not bite.** Too light for hard ground, crust or grass. A PLA edge wears, and at 1 mm it is already useless in a garden. My sums know no roots and no stones.
2. **It does not turn upright from its side.** That is more than half of all landings.
3. **It needs too much way.** It slips 20 to 30 cm before it holds, and up to 1.2 m for the full force. On a slope the rover may slide back in that time.

**Not known:** landing at 7 m/s, slopes, repeated use, moisture in PPA-CF.

## Files and sources

`compare.py` (section 2), `bite.py` (edges), `validate.py`, `check_on_the_way.py`, `design.py`, `cad.py`, `plates.py`, `hook_check.py`, `shake.py`, `pictures.py`, `stl/`. Install `requirements.txt`. Each runs in about a minute or less, `compare.py` in about two.

Opened: [1] [sand test 1990](https://www.ussailing.org/wp-content/uploads/2018/03/Sand_Anchor_Test_1990.pdf). [2] [two 4.5 kg models](https://www.issmge.org/uploads/publications/132/133/ISFOG2025-118.pdf). [3] [one plate or two](https://www.issmge.org/uploads/publications/132/133/ISFOG2025-394.pdf). [4] [ship anchor model](https://ora.ox.ac.uk/objects/uuid:13903c6f-a7af-4752-ad0c-89a6278d114f/files/snp193c81n). [5] [anchor angles](https://www.practical-sailor.com/sails-rigging-deckgear/an-inquiry-into-anchor-angles). [6] [SEPLA](https://www.issmge.org/uploads/publications/89/78/10ANZ_078.pdf). [Rival plough](https://aschepelmann.github.io/papers/ICRA2025.pdf).
Not opened: the original papers of Neubecker and Randolph (only abstracts seen), the Vryhof manual, papers on VLA anchors.
