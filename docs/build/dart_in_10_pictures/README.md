# The plastic dart in 10 pictures

**For the phone: [DART_IN_10_PICTURES.pdf](DART_IN_10_PICTURES.pdf)**, ten pages, for the v37 plate that is printed. It shows the order of
`../dart_one_evening`; page 1 there still gives the details (photos, stop signs). **Drawn from the part files. Nobody has built it.**

Colours: grey is already there, orange and yellow go on now, red is taken away, a red arrow is the way it moves.

| Checked in the drawing (CALCULATED) | Result |
|---|---|
| The 5 screws M3 x 8, straight driver 100 mm, shaft 4 and 6.5 mm wide, handle 32 mm | all 5 free, also with a short bit |
| Brass under the screw head | caps 4.2 mm of thread, tail cover and holder 5.0 mm |
| Longest screw before it hits the bottom | caps 9.8 and 11.8, tail cover and holder about 8 mm: **no 10 mm screw on tail or holder** |
| Head above the surface | caps 1.75 mm, holder 0.3, tail flush |

Taking apart, not in the one-evening page: lid slides 4 mm back and only then lifts. Both six-sided pieces out before the leg. A stuck
six-sided piece: a screw 3 or 4 turns in, pull on the screw. Trays: push at their front edge, never pull the thin tongues.

Made by `make.py` (needs numpy, trimesh, manifold3d, numba, matplotlib, shapely, pillow).

Found by collision on the shapes, not tried on plastic. A lid left upside down still goes in (the leg then sits 2 mm high). A lid not slid fully
forward makes the top cover stop near its end: do not push. The tail cover also goes on inside out (screw heads proud, the leg rests on it).
Trays and covers slide out of the tail if the dart stands nose up before the tail cover is on.
