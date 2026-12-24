# Taking the supports off

[TAKE_THE_SUPPORTS_OFF.pdf](TAKE_THE_SUPPORTS_OFF.pdf): five pages for the big dart plate that is printed (`kedge/pack_v37/3_dart_test_build_PLA.3mf`). Blue is the piece, red is support, the most dangerous piece first. Nobody has tried the sheet on the real pieces yet.

## Where supports are, and where not

Read from the G-code of the real Bambu Studio, tree supports from the plate only ([supports.json](supports.json)).

| File | Pieces with support |
|---|---|
| dart plate, version 37 (printed) | 12 of 30: body, 2 drills, 2 drill arms, leg, 2 covers, lid, holder, 2 caps |
| dart plate and black parts, version 39 (they wait) | the same places. The new drills have almost none: a few crumbs at the edge |
| fit test of the dart (skipped) | 6 of 31 pieces, no pictures made |
| small dart plate, drill ends, everything in `base/print_sets/ready` and in the zip | **none** |

## The three that break most easily

1. **Drills.** The thick end is a wall of 0.6 mm round a plug of support, with sticks up to 27 mm deep. Wrong tool: pliers, or a screwdriver as a lever.
2. **Leg.** Pushed at the far end, the thin part (3.2 mm) breaks at about 9 N, 0.9 kg.
3. **Body.** The red sheet under the belly holds on to eight tabs, 1.2 mm thick. Each breaks at about 11 N, 1.2 kg. That may be how the small tabs of the December print snapped: a guess, nobody saw it.

The forces are CALCULATED with a GUESSED strength of the plastic (50 MPa along the lines, 25 MPa between layers), good only for comparing. The place of the drills is a judgement from the 0.6 mm wall, not from a force. Thickness is MEASURED in the drawing of the pieces.

## Page 5: the two faults of the old dart

| December, version 36 ([notes](../../../../kedge/V36_TEST_NOTES.md), points 1 and 10) | Did pages 1 to 4 cover it? | Now |
|---|---|---|
| **The lid's tabs snapped** when the supports came off | half: "leave them alone", no thickness, no force | tongues marked, 1.6 mm, about 1.4 kg |
| **The small box (holder of the leg motor) was "cooked" inside** | no: only the pad under its foot | cut open: the new box has no ceiling and no support inside, so nothing there has to come out |
| the soft nose, asked for as well | no | cut open: no support, no ceiling |

`ceilings.py` looks in every piece for ceilings printed into the air, wider than 1.6 mm, without support ([ceilings.json](ceilings.json)). Box, nose, lid, leg, drills, trays, caps: none. The body has short ones up to 9 mm, each drill arm one of 7 mm. There loose lines are normal.

Forces on page 5: leg, tabs, trays, lid, box and caps from `measure.snap` (a cut at the weakest place). Drill wall and cover edge are rougher hand sums: a strip 5 mm wide, 3 and 2 mm high. A round wall is stronger than such a strip. Strength GUESSED, thickness MEASURED.

## Would another way on the plate be better?

Every kind of piece was sliced in six positions ([turned.json](turned.json), version 39). As it stands now is best, or within 0.05 g of the best, for all of them, with one exception:

| Piece | Now | Proposal |
|---|---|---|
| holder of the leg motor | 0.02 g of support, 25 min | lying on its right end: **no support, 18 min** |

It is not urgent: the pad is tiny. Checked since: the holder stays strong enough, but the motor's round pocket would hang over while printing. So it stays upright for now: [HOLDER_TURNED](../../../../kedge/round11/HOLDER_TURNED.md). No print file was changed.

The better answer for the body is in the drawing: short tabs that end in a slope need no sheet under them.

## Making it again

`make.py` slices, measures and draws, `turned.py` tries the six positions. `docs/build/test_supports.py` goes red when a print file is newer than the pictures, or when a file that must have no support gets some.
