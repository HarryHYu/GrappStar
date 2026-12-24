# Which print fails first?

24 December 2026. Of the 19 files in the zip, the 14 spare dart files and the 20 launcher plates in plain and soft plastic, plus the four black ones. **CALCULATED** from the files and the G-code of the real Bambu Studio (`ten.py`, all pieces in [ten.json](ten.json)). Nothing was printed for this.

**Hold** = the push from the side, at the top, that loads the edge of the foot with 0.1 MPa. That limit is GUESSED, good only for comparing. **Risk** = 10 / hold (for flat pieces under 12 mm 4 / hold) + length of a flat piece in dm (half of it with a rim) + bridges over 10 mm. The weights are GUESSED too.

| | File | Risk | What fails | Changed |
|---|---|---|---|---|
| 1 | spare: six-sided pieces | 40 | 5.5 mm high on 17 mm², 0.1 N | no: a rim leaves a burr, and this piece is the tightest of the dart. 10 minutes lost |
| 2 | spare: belly cover | 7.7, **now 3.2** | 136 mm high on 35 mm², 1.3 N | **rim 12 mm instead of 8: 3.1 N** |
| 3 | spare: holder of the leg motor | 7.7 | 26 mm high, no rim, 1.3 N | no: it slides into a tight hole. 25 minutes |
| 4 | spare: a drill with its arm | 7.1 | the arm: no rim, 1.4 N, its support pad helps it (not counted) | no |
| 5 | spare: round shafts | 6.7 | no rim, 0.6 N, only 8 mm high | no: tight fit. 14 minutes |
| 6 | spare: hinge caps | 6.2 | no rim, 1.6 N | no: 19 minutes |
| 7 | 13b cart wheels | about 5.5, **now under 2** | four axles, no rim, 2.2 N | **rim 5 mm on axles and pins: 15 N** |
| 8 | spare: top cover | 5.3, **now 2.1** | 94 mm high on 35 mm², 1.9 N | **rim 12 mm: 4.7 N** |
| 9 | launcher by hand 3: left side plate | 4.9 | flat, 305 mm long, no rim: corners curl. 5 h 48 lost | proposal, see below |
| 10 | launcher by hand 2: big deck tile | 4.0 | flat, 325 mm, no rim, bridge 26 mm. 11 h 33 lost | proposal, see below |

Close behind: 01b (thin stick, 3.1 N), 12 (winding tool 3.1 N, **rim now 8 mm: 6.4 N**), 13a (flat deck, 291 mm, **now with a rim of 5 mm**), the right side plate.

**The first eight are guessed too dark in one point:** the same small dart pieces already stood once, with the old rims or none, on the big plate that is printed.

## Proposal for the launcher team

Plates **by hand 2, 3 and 4** have no rim. **With 5 mm it still fits:** the lines end 2.8 mm from the edge of the bed, no warning, 4 to 6 minutes and 1 to 2 g more. Not changed here, because BOOK_1 says "no rim" and the names of the files say which have one.

## What else could be set?

- **First layer speed, fan:** left as in the maker's profile (first layer 0.2 mm, 50 mm/s for the edges, 105 inside, fan off in it). Search results quote the maker's help pages with "fan off for the first three layers" against curling. **Not opened: those pages refuse programs.** So nothing was changed because of it.
- **Rim:** the program itself, Bambu Studio 2.9.2.65, says: "A larger width improves bed adhesion and resists warping but uses more material and is harder to clean up."
- **Turning:** tried for the dart in [turned.json](../supports/turned.json): as it stands is best.
- **A picture sheet of good and bad first layers** was not made: no page of the maker that we could open confirms the words on the X2D's screen.

## Is one roll enough until 15 January?

Grams from the slicer, one 1 kg roll each. The printed dart plate is counted with 145 g. **Not known: what else was printed from that roll. Weigh it.**

| Plastic | Until 15 January | Enough? |
|---|---|---|
| PLA, the everyday roll: first two weeks | dart 145 + 01a twice 220 + 02 21 = **386 g** | yes |
| plus door HALF, all prints that a result can open | 12, 10, 05, 13a to 13e, 01b: together **1137 g** | **no, short by about 140 g** |
| white PLA | 03: 23 g | yes |
| soft TPU, black PPA-CF, PETG | nothing before 15 January (later in the zip: 62 g TPU, 10 g PPA-CF) | yes |

- **When it runs out:** in the week of 11 January, and only if every result opens its print. After the cart (7 and 8 January) and the big scoop 888 g are gone. 05 makes it 927.
- **What falls away first: the ribs, 13e (115 g).** Then the six more garden pieces, 01b (95 g). Without both: 927 g. They decide nothing before the hand-in.
- **Below 300 g on 6 January?** Then no cart: it needs 304 g. Take a pram or a toy with four wheels.
- **After 15 January** the launcher needs about 4.3 kg of PLA. That is another question, nothing is bought for it now.
