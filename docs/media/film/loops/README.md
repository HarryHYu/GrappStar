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

## Loops for talks (`loops_talk.py`, 8 seconds)

| Loop | What it shows | Where it comes from |
|---|---|---|
| `toolate` | from "half of the way lost" to standstill: 1.1 s in the middle | `docs/report/paper/alarm_study/paper.pdf`: 12 events in recordings of others; most events, not all |
| `double` | an anchor that holds twice as much: rope high still tips, rope low comes out | by our sums, `docs/report/paper/where_it_helps/note/`; a picture of the rule, not a sure result for every rover |
| `kitchen` | toy car, wheels taped, against a pencil: thread high tips at about 155 g, thread low not before about 735 g | by our sums, `where_it_helps/rope_rule/ROPE_RULE.md` |
| `contest` | three small anchors in salt, water runs into a cup: peg 25 g, screw 40 g, plate 85 g | by our sums, `testkit/classroom/anchor_sim.txt`; nothing printed or tried yet |
| `y1986` | a vehicle throws a screw anchor up a river bank and winches itself up | our own drawing after the words about [DE 36 17 566](https://patents.google.com/patent/DE3617566A1/en) in `docs/README_long.md`, not after its figures |
| `mars` | a stuck rover; the news needs about 3 to 22 minutes by radio | the light time between Mars and Earth |

The number in `blade` ("about 75 N with a 250 g plough") was measured by others: a university team working with NASA,
[Resettable Land Anchor Launcher, ICRA 2025](https://doi.org/10.1109/ICRA55743.2025.11128100). Average of five level pulls (58 to 90 N),
each the highest force during up to 60 cm of pulling after a first 60 cm of dragging to bury it, in dry unprepared beach sand. See `docs/README_long.md`.

Make them again: `python loops.py all`, `python loops_more.py all` and `python loops_talk.py all` (add `sheet` for a small test picture), with the Python that has Blender in it, and ffmpeg.
