# Kitchen table test: a first real number in an hour

**Nothing here has been pulled yet.** All forces are CALCULATED or GUESSED, written down before any test (`prediction_table.json`).

- Print: `table_test_plate_PLA.3mf`, seven pieces, 1.6 h, 32 g, 100 % infill, no supports (slicer). The thin post beside the plough's long arm only helps to print it: snap it off, file the three stubs flat.
- Do: `TABLE_TEST_SHEET.pdf`, one page. Type the numbers into `testkit/enter.html`: it draws the order and judges at once.
- Guess first, then look at the sheet: our predictions stand on it.
- The scoop is 0.25 of full drawing size, which is 0.31 of the big middle scoop. Half size is not possible at home: it needs about 60 cm of way and 30 litres or more of sand.

## 1. Scaling law and its limits

In dry grains the pressure grows with depth times weight. At the same relative depth, force goes with **density x length cubed**. Big middle scoop against small scoop here: (0.8125 / 0.25)³ = 34. Sand is about 1.22 times as heavy as salt, the thread over the guide eats a factor 1.3 (guess): 34 x 1.22 / 1.3 = 32. So **grams in the cup / 30 = kg for the big one**, by calculation.

What does not shrink:

| Thing | Here | Effect |
|---|---|---|
| Edge, 0.5 mm | about 3 times too blunt for its size | small piece digs a little differently |
| Salt grain, about 0.4 mm | about as thick as the edge | the edge meets single grains |
| Rice grain, about 4 mm | far too big | only if there is nothing else |
| Clumping (damp air) | counts 3.25 times more than on the big one | small piece can look too strong |
| Coins | none on the small piece, 10 g at each of two places on the big one | small piece bites worse. Scaled, both together are 0.6 g |

## 2. How big must the tin be?

CALCULATED: the pushed wedge reaches about 1.9 x depth in front and 1.2 x depth to each side. Below, 1.5 x depth is a rule we chose. The nose goes 18 to 29 mm deep. That gives a tin of at least **30 x 14 x 5 cm inside**, salt 45 mm deep, about 2.3 kg (buy 2.5 kg). At the deepest end, 29 mm, only 16 mm are left below: there the floor may help the scoop a little. The 20 cm of way are like 65 cm for the big one.

## 3. Prediction, table salt, grams of the full cup

| Piece | Best | Range | If it only slides |
|---|---|---|---|
| Scoop | 160 | 90 to 220 | under 25 |
| Plough (the rival's proportions, at 0.28) | 155 | 80 to 210 | under 25 |
| Plate 40 x 25 mm, buried by hand | 240 | 120 to 480 | |
| Block with 50 g of coins (control) | 30 | 20 to 45 | |
| Small scoop (0.18) | 65 | 35 to 120 | |
| Flat scoop, 25 degrees | 110 | 70 to 150 | under 25 |

Scoop divided by small scoop: 2.5 (2.0 to 3.2), pure length cubed gives 2.7. Dry sand x 1.2, sugar x 0.77, rice x 0.8.

## 4. Our two sums disagree, and that is the use of this test

Force on the thread at 20 cm in salt, without the guide's friction:

| Piece | Sum C | Sum A, middle (lowest to highest of 11 kinds of salt) |
|---|---|---|
| Scoop | 123 g | 4 g (3 to 110) |
| Plough | 120 g | 2 g (2 to 38) |
| Small scoop | 50 g | 58 g (25 to 106) |
| Flat scoop | 78 g | 94 g (66 to 112) |

Sum C says the scoop digs in. Sum A says that in most kinds of loose salt it slides on top. The table above follows sum C. If sum A is right, our best guess for scoop and plough is wrong by a lot.

With weight at the line end, sum A gives:

| Added weight | Sum A, middle (lowest to highest) | Sum C |
|---|---|---|
| 0.6 g (the big one's coins, scaled) | 14 g (3 to 114) | 128 g |
| 1.2 g (twice that) | 131 g (68 to 232) | 130 g |

So a screw of 0.6 g is the fair second try. If only a heavier one makes it dig, the big scoop needs more weight at the line end than it has now. In sum A a thinner edge, right for the size, did not cure the sliding.

## 5. What it can not show

- Hard or packed sand, garden soil, damp ground.
- Landing after a throw. Here the nose is set in by hand.
- Whether the big piece breaks.
- The real kg better than about half to double.
- A small difference: five pulls do not separate scoop and plough if they are closer than about 1.3 times (GUESSED).

## 6. Files

`table_sums.py` sums, `pieces.py` shapes and plate, `pictures.py`, `make_sheet.py`. Small change outside this folder: in `one_scoop/scoop_cad.py` the line hole gets smaller on tiny arms. The plates there were not printed or sliced again.
