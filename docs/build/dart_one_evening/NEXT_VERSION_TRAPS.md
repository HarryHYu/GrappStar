# Two wrong ways that a small change of a part would remove (for the next version, no part is changed yet)

Found by collision on the v37 shapes (`kedge/out37`), 29 December 2026. **Nobody has tried them on plastic, and neither change below is drawn or printed.**

| Trap | What happens now | Change | Where exactly | Still to check |
|---|---|---|---|---|
| Tail cover put on inside out | it goes on, the screw heads stand proud, the leg rests on it | a peg on the frame's tail face, a pocket in the cover's inner face: turned round, the cover's flat outer face meets the peg and stands 1 mm off, so it can be seen | peg Ø2.0, 1.0 long, on the frame face x = 156.0 at y = -12.3, z = -3.9 (mm, the frame's own numbers in `parts.json`); pocket Ø2.4, 1.2 deep, same y and z, in `tail_plate` | that the peg prints in the frame's print direction, and that it breaks nothing in the launcher's pusher face |
| Lid put in upside down | it goes in; pushed about 1 mm high it overlaps only 0.4 mm3 and the top cover still goes on, the leg then sits 2 mm high | cheap: sink "UP" and an arrow to the nose 0.4 mm deep into the lid's top face. By shape: the lid's lower features must be so tall that a turned lid stands at least 2 mm high | `hatch` (24.6 x 21.9 x 2.4 mm) | the shape change needs a new collision run; no size is proposed for it here |

The lid not pushed fully forward cannot be removed by a small change that was found here: the sheet now says to push it to its stop before the covers.
