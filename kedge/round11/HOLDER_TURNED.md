# The leg motor holder, printed turned round: a proposal, not a change

24 December 2026. For the next version. No drawing and no print file was changed. Nothing was printed.

**The idea:** lay the holder on its open back side, the screw foot on top. The real Bambu Studio then needs no support, 18 minutes instead of 25 (support now: 0.02 g, one pad under the foot).

**Answer: it is strong enough, but the motor's pocket gets worse. Leave it upright for now.** Print one turned holder as a trial if a printer hour is free.

| CALCULATED, usual load limits of `calc37.py` | Upright (now) | Turned |
|---|---|---|
| Foot, bent by the 19 N of a 150 g landing: about 5 MPa | 16 times stronger in PPA-CF, 8 in PLA | 6 times, 3 in PLA |
| Tall side wall (2.2 mm), squeezed at the top until it breaks, PLA | about 7 N | about 19 N |
| Pocket walls that hang over by more than 45 degrees while printing | none | **about 60 mm², in the round part of the motor's pocket** |

- **Strength:** the foot loses, because its layers are then pulled apart. It still holds. The tall walls gain: today two fingers can snap them. The leg's torque goes into the body, not into the holder (`kedge_v37.py`, line 1337).
- **Fit is the doubt.** The motor has 0.3 mm of play on each side. Overhanging arcs often sag by a part of that (GUESSED: 0.1 to 0.3 mm). The motor holder of the first dart in December printed badly inside and the motor sat loose, so this is the wrong place to risk it. The first layer also spreads a little, and turned it lies along the whole sliding side instead of only at the bottom.
- **What would make it good:** give the four arcs of the pocket flat 45 degree faces instead of round ones, and a small chamfer along the back edges. Then slice it again, print one, push the motor in.

Load at the foot: 13 g x 150 = 19 N, lever 3.4 mm to the foot's root, bending resistance 13 mm³ there, 5.6 mm³ in the thinner part before it. Walls: 12.7 mm wide, 2.2 mm thick, 22 mm high.
