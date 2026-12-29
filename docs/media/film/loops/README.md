# Short explainer loops

Computer pictures only, nothing here is tested or filmed. Each loop has no sound, loops without a jump, and comes as 1280×720 (`name.mp4`) and 720×720 (`name_square.mp4`).

| Loop | What it shows | How sure |
|---|---|---|
| `wheel` | a wheel that spins on the spot digs itself in; the sand is thrown back, the step in front grows | a drawing of the idea, the shape of the rut is not calculated |
| `rope` | the same pull with the rope tied 55 cm or 12 cm above the ground | the 55 cm mast is added for the picture; it assumes a pull of about half the weight of the rover |
| `throw` | the same throw on Earth, Mars and the Moon: about 5 m, up to 14 m, up to 32 m | by our sums: flat ground, no air. The ways are to scale, launcher and dart are drawn bigger |
| `anchor` | three anchors at 6.5, 13 and 19.5 cm depth: ×1, ×4, ×10 | by our sums: only the weight of the soil cone that has to come up (30°) |
| `reverse` | stuck half way: stop, straight back out in your own track | common advice, not tested by us |
| `blade` | a small V shaped plough laid on dry sand and pulled level | the drawing is our own, not the plough of the team; how deep and how fast is not calculated |

The number in `blade` ("about 75 N with a 250 g plough") was measured by others: a university team working with NASA,
[Resettable Land Anchor Launcher, ICRA 2025](https://doi.org/10.1109/ICRA55743.2025.11128100). Average of five level pulls (58 to 90 N),
each the highest force during up to 60 cm of pulling after a first 60 cm of dragging to bury it, in dry unprepared beach sand. See `docs/README_long.md`.

Make them again: `python loops.py all` and `python loops_more.py all` (add `sheet` for a small test picture), with the Python that has Blender in it, and ffmpeg.
