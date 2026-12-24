# How much does it hold at the depth it really reaches?

24 December 2026. **CALCULATED unless a line says "measured by others". We have never pulled anything.**

**Is there a ground in which today's drill is the best of the four for its weight? No.** In damp sand even the small screw with its machine is probably ahead. A plain peg is better in soil, in a bed and in damp sand, if a person pushes it in. The scoop is better in dry sand.

![Hold against depth](hold_there.png)

## The dart at each depth, in N (first / second sum, middle)

| Ground | 1 cm | 2 cm | 3 cm | 5 cm | **Stops at** | **Holds there** (8 of 10 soils) |
|---|---|---|---|---|---|---|
| Settled soil | 2 / 2 | 5 / 17 | 14 / 29 | 29 / 58 | 5 / 13 mm | **2 (2 to 26) / 10 (1 to 36)** |
| Dug bed | 2 / 2 | 3 / 9 | 7 / 16 | 11 / 24 | 12 / 51 mm | **2 (2 to 29) / 18 (3 to 44)** |
| Damp sand | 2 / 2 | 2 / 9 | 6 / 12 | 10 / 14 | 61 / 54 mm | **14 (9 to 36) / 14 (9 to 38)** |
| Dry sand | 2 / 1 | 2 / 2 | 2 / 5 | 4 / 8 | 54 / 54 mm | **5 (3 to 7) / 8 (7 to 9)** |

- **Correction, later on 24 December: read the 10 N in settled soil as about 5.** The table was made with 80 drawn soils for each sum. With 800 the second sum gives 5.4 N (1 to 48) in settled soil. Its middle lies where the numbers are thin, so a few soils move it. All other middles of the last column stay within 2 N.
- **The 2 N are only the weight.** While the drills are not deep, the tail stands up. A pull of 2 to 3 N tips the dart back onto its tail, whatever the soil.
- **The loose top decides.** We count the top 0 to 2 cm as holding nothing (GUESSED, the same as for the small screw). If it is firm, settled soil gives 3 and 34 N instead of 2 and 10.
- **38 N in settled soil:** 8 and 6 of 100 soils at the depth really reached. With a firm top 14 and 42. Yesterday we wrote 1 and 8, by counting only depths of 5 cm. Sticky soil can hold that much a bit earlier.

## Wet and dry

Settled garden soil, 800 drawn soils, first / second sum. `wet_dry.py`, output `wet_dry.txt`.

| | Stickiness against moist soil | All the way in | Past 2 cm, of 100 | Stops at | Holds there |
|---|---|---|---|---|---|
| After long rain | 0.4 to 0.9 times, measured by others | 25 N (16 to 35) | 17 / 40 | 5 / 13 mm | 2 / 9 N |
| Moist, all our other sums | 1 | 38 N (26 to 51) | 14 / 24 | 4 / 12 mm | 2 / 5 N |
| Some dry days | 0.6 to 1.7 times, measured by others | 47 N (25 to 73) | 10 / 20 | 3 / 12 mm | 2 / 4 N |
| Dry summer | 2 to 5 times, GUESSED | 107 N (62 to 169) | 2 / 10 | 3 / 9 mm | 2 / 2 N |

- **Wet lets the drills in and holds less. Dry would hold more and keeps them out.** A pull test on a wet day tells nothing about a dry one: write down the last rain.
- Measured by others: seven ploughed fields in Denmark, soil cut out undisturbed and drained to 30, 100 and 300 hPa of suction ([report of 1991](https://dcapub.au.dk/pub/S_beretning_2176_1991.pdf), appendix 12). We use only the ratios. In two of the seven the stickiness fell again when the soil dried.
- Guessed: that the hardness goes with the stickiness (power 0.5 to 1), and the whole last row.

## The four, for each 100 g

| | Weight | Who brings it in | Settled soil | Dug bed | Damp sand | Dry sand |
|---|---|---|---|---|---|---|
| **Today's dart** | 255 g | itself | 1 to 4 | 1 to 7 | 5 to 6 | 2 to 3 |
| **Steel peg** 10 x 100 mm | 62 g | **a person,** 10 cm deep | **88 to 165** | **29 to 53** | **34 to 36** | 9 |
| **Small screw** 11.5 mm and its machine | about 0.35 kg | a 3 kg rover, 26 to 36 mm deep in settled soil | under 1 | 1 to 4 | about 10 (older depth, too kind) | 1 to 2, all the way in |
| **Scoop** | 104 g | thrown, drags 60 cm or more | 3 | 5 (3 to 45) | 6 (3 to 45) | **29** (0 to 53) |

- **Peg:** same formula and soils as for the dart. The two numbers are the two teams' soils. A shallow peg is bad too: at 3 cm it holds 3 N in settled soil.
- **Small screw:** hold 1 to 3 N at the machine, 4 to 9 N by hand with the cord at the ground ([checked page](../../set_before/hold_checked/README.md)). The screw alone weighs 8 g, but it needs its machine or a hand.
- **Scoop:** dry sand about 30 N ([SYSTEM_SUM](../../SYSTEM_SUM.md)). The other grounds are the bigger scoop's prediction times 0.68, a rough step: it either digs in or skates.
- **Without a person,** the dart and the scoop are about level in damp sand and a bed. The ranges overlap completely.

## What others measured this shallow

| What | Ground | Depth | Pull | Our formula | Source |
|---|---|---|---|---|---|
| Steel plate 30 mm wide, upright | dry sand, laboratory | 10 / 20 / 30 / 40 mm | at first about 0.3 / 0.9 / 1.9 / 2.9 N, after 25 cm 0.6 / 1.8 / 3.7 / 6.5 N (read off a figure) | 0.2 / 1.0 / 2.3 / 4.3 | [thesis on wheel lugs](https://ritsumei.repo.nii.ac.jp/record/10657/files/k_%201021.pdf) |
| Flat steel tines, 25 and 51 mm wide | mixed sand and clay | 51 mm | 151 and 110 N, the first pulled fast | 83 and 122 | [1984](https://vtechworks.lib.vt.edu/bitstreams/c97db5f0-82c4-4791-9446-20cc8b586f31/download), read by another team here |
| One 16 mm steel spike on a hinged arm | dry field soil, 1 to 6 MPa hard | 4 to 5 cm | about 90 to 135 N (we worked it out from their force downwards) | no stickiness given | [2021](https://engrxiv.org/preprint/download/901/1974/1392) |

- **In sand the formula fits the start of the pull from 2 cm on,** and is up to 1.8 times too low after 25 cm. At 1 cm it is 1.5 to 3 times too low, but that is under 1 N. So shallow things in dry sand hold almost nothing. That is measured.
- **In dry, hard soil a spike 5 cm deep can hold about 100 N.** So depth is not everything, if something presses it in. There, a rover frame with ballast of about 17 kg pressed, and the pull itself drove the spike deeper. A light dart cannot copy the weight, only the idea.
- **Not found:** a pull on a small screw or peg only 1 to 3 cm deep in garden soil. One page on tent pegs refused programs and stayed closed.

## How sure

- **The second sum and the peg use our high sum for the push of the soil.** With the low one the dart holds 3 N instead of 10 in settled soil and 15 instead of 18 in a dug bed, and the peg about 17 N instead of 102. The answer on top stays the same ([both ends](../../anchor_tests/LOW_END.md)).
- First sum: balance of the whole dart. Second: each drill as a stick pushed along, limited by the thread being levered out. Depth and hold use the same drawn soil. `hold.py`, output `hold.txt`.
- **Weakest points:** the loose top, and the tipping back: the drills turn in their holes, and we count the hole as unhurt. That is kind to the dart.
- **What would settle it:** after the hand test, pull the drill level at the depth it reached, 3 times, with the luggage scale.
