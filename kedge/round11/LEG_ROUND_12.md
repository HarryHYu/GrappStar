# The leg's weak place: for print round 12

Everything here is CALCULATED (`leg_layers.py`, output in `checks/leg_layers.txt`). Nothing has been printed or tested.
**Nothing was changed in `shapes.py` for round 11**, because no change passes all the rules (no new screw, outer shape and launcher fit untouched, plastic parts still fit).

## The question

The small six-sided piece (0.1 g) should break first, not the leg (5 g). The piece gives at about 0.38 N m a side.
With bad layers (12 MPa, a GUESS for badly dried black plastic) the leg's ring sees about 17 MPa between its layers at that moment. So the ring would go first.
It stays under the limit only if the layers hold about 17 MPa or more. The peel test on the black plastic card decides that.

![How the layers lie](pics/leg_layers.png)

## What was tried (limit: 12 MPa)

| Change | Ring at the piece's limit | Verdict |
|---|---|---|
| As it is, lying on its back | 16.6 (finer grid 17.3) | over |
| Side plate or ring 0.3 thicker | 15.2 | over |
| All thickenings and a smaller slot together | 13.2 | over, and there is no room: the frame and the cap are only about 0.3 away |
| No shaft slot at all | 14.6 | over, and the leg could not be put on |
| Smaller six-sided piece | 17.7 to 19.2 | worse |
| **Printed on its side, same shape** | **6.9** (finer grid 7.8) | ring good (1.5 to 1.7 times), **but the foot gets 21 to 23** |
| Tilted, any angle | best 15.1 (ring 15.1, foot 13.1, at 30 degrees) | never both under 12 |
| Weaker piece on purpose | it would have to give at about 0.275 N m | no: the leg needs up to 0.43 N m on one side in the hardest righting |

Hand sums: the ring's full side carries about 93 N on 2.55 x 3.4 mm, 10.7 MPa before any bending, so 0.3 mm more cannot save it.
The foot, with the whole load (6.2 N) on one end, 13 mm out, on a section 4.35 x 2.2 mm: 23 MPa. On both ends evenly: 11.

## Recommendation for round 12

Print the leg **on its side** and make the curved foot **about twice as long along the dart** (4.35 to 8.7 mm). Then ring 6.9 to 7.8 and foot about 11 MPa.
**This was looked at further: `leg_long/LEG_LONG_FOOT.md`.** It folds, fits the launcher and the dart still gets up.
This changes the shape at the tail. Still to do:

1. draw the foot, and the hollow for it in the frame and the top cover, 4.35 mm further towards the nose; then the full check of all parts;
2. print the plastic dart's leg, frame and top cover again together;
3. a fresh slice. The present shape on its side: 56 min and 7.7 g with 3.1 g supports, against 38 min and 5.1 g.

Second choice: the two side plates printed flat as own parts and joined to the leg by a trapped shape. More parts, more fits.

## What holds for round 11

- Dry the roll and do the peel test first. Good layers (about 30 MPa) leave the ring about 1.8 times safe.
- Print a spare leg together with the leg (about 5 g).

## What these sums cannot say

The grid is 0.3 mm and the values leave out the worst 0.5 % of the points. A finer grid (0.2 mm) gives 5 % more in the ring as it is and 13 % more on its side.
The strength between the layers and the rubbing at the piece are guesses until something is broken on the bench.
