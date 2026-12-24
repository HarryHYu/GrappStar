# Class pack: will this ground hold?

A first draft of a lesson for schools: small plastic anchors that pupils push into a garden bed or a tray of soil by hand and pull out sideways with a scale.

> **This idea came from an AI helper, and so did everything in this folder: the parts, the sums and the texts.** Decide as a team whether you want it. If you do, try it with friends, throw out what does not work, and make it yours: your anchors, your questions, your words. Do not hand in anything from here as it is. The rules of the competition ask for the team's own concept, and only the organiser decides what that means.

**Nothing here was tested.** No part has been printed, no anchor has been in soil, no class has seen the sheets.

**The lesson in three sentences:** Each group pulls the plain stick and one other anchor, five times each. Then the class puts all results together. It takes one double lesson, or 50 minutes when the kits are laid out before.

## Do this first

1. Print one kit (below). It can wait until the dart's plate is done.
2. Print `TRIAL_WITH_FRIENDS.pdf` and hold the trial. 45 minutes, one garden, three to five people.
3. Sit down together: yes, no, or something better?

**One box at the front of a class, 25 minutes?** See [one_box](one_box/README.md).

**A whole class of 28, indoors, 50 minutes?** Then not these pages but the ones in [classroom](classroom/README.md): one question, 16 pieces, boxes of damp sand, a risk sheet.

## What is what

| File | What it is |
|---|---|
| [`TRIAL_WITH_FRIENDS`](TRIAL_WITH_FRIENDS.pdf) | what to do in the garden, what to watch, tables, five questions. **Start here** |
| [`PUPIL`](PUPIL.pdf) | the sheet for a group: guess, fair test, table, graph paper, three questions |
| [`TEACHER`](TEACHER.pdf) | goal, preparation, minutes, safety, expected results, likely mistakes, syllabus |
| [`BACKGROUND`](BACKGROUND.pdf) | why the ground holds, in plain words |
| [`BOTTLE_METHOD`](BOTTLE_METHOD.pdf) | a bottle of water instead of a scale, for small pulls or a tray on a table |
| `print/` | the parts: STL files, plates as 3MF, the drawing program `anchors.py`, the checks |
| `sums/` | `predict.py` how hard each anchor should hold, `strength.py` whether it breaks, `scale.py` which scale is fine enough |
| `make_pdfs.py` | makes the PDFs from the text files |

The `.md` files are the text. The PDFs are prints of them. After a change run `make_pdfs.py`.

![The five parts, computer picture](img/parts.png)

## The parts

| Part | What it is for |
|---|---|
| Stick, 1 cm thick, 5 cm deep | the yardstick. Every group pulls it, always the same way, so beds can be compared |
| Screw, same stick with a thread 2 cm wide | goes in with turns to the right. Two eyes, so that one always looks at the puller after half a turn at most |
| Plough, a blade 3 cm wide that goes in slanting | its foot lies on the ground in front, so it cannot tip like the stick |
| Short stick, 3 cm deep | only the depth changes |
| Angle guide | holds the stick at 30 degrees, or upright. Then it is taken away |

All have an eye 7.5 mm above the ground for a loop of cord, a line for each centimetre, a wide line where the ground must be, and a wide, blunt handle. The tips are blunt on purpose: nobody gets hurt, and a blunt stick does not go into ground that is too hard for the lesson.

![Stick, screw and plough in the ground, computer picture](img/in_the_ground.png)

![Leaning stick with its guide, and the short stick, computer picture](img/extras.png)

## Printing

PLA, 0.2 mm layers, 6 walls, 20 percent inside, no supports, no brim, nothing to screw or glue. Leave the parts lying as they are in the 3MF: standing up they would break between the layers. Round the holes of the cord with a finger nail or a knife if there is a burr.

| Plate (256 mm bed) | Parts | Time | Plastic | Cost of the plastic |
|---|---|---|---|---|
| `plate_one_kit.3mf` | one of each | 2 h 35 min | 70 g | A$1.70 |
| `plate_class_1.3mf` | 14 parts | 7 h 50 min | 217 g | A$5.20 |
| `plate_class_2.3mf` | the other 11 parts of five kits | 4 h 45 min | 133 g | A$3.20 |

![One kit on the printer's plate, seen from above, computer picture](img/plate_one_kit.png)

These are the times and grams of a real slicing run with PrusaSlicer. Bambu Studio will show slightly different ones. Plastic price: A$24 for 1 kg, as in the cost sums of the competition papers. Cord and scale are extra.

## Expected pull, in kg on the scale

Best guess (low to high). Calculated.

<!-- expected start -->
<!-- widths 24 25 25 26 -->
| Anchor | Dug bed | Damp sand | Dry sand |
|---|---|---|---|
| stick | **0.6** (0.2 to 1.2) | **0.6** (0.1 to 1.3) | **0.07** (0.03 to 0.3) |
| screw | **0.7** (0.2 to 1.4) | **0.7** (0.2 to 1.5) | **0.1** (0.05 to 0.3) |
| plough | **1.2** (0.8 to 4.3) | **1.1** (0.7 to 4.9) | **0.3** (0.09 to 1.0) |
| leaning stick | **0.3** (0.2 to 1.2) | **0.3** (0.1 to 1.3) | **0.06** (0.03 to 0.2) |
| short stick, 3 cm | **0.3** (0.07 to 0.5) | **0.3** (0.06 to 0.6) | **0.02** (0.01 to 0.09) |
<!-- expected end -->

- The method is the project's one method for the stick test (`kedge/soil/stick.py`, final version of 24 December): Brinch Hansen as the best guess, Broms as the low end, 1.3 times Hansen in strong soil as the high end. For one and the same soil our program and `stick.py` agree within 1 percent. The soil check has 7.5 N (1.9 to 14) for a 1 cm stick in a dug bed. Here it is 6 N (1.6 to 12), because our eye sits 7.5 mm above the ground. That costs 15 to 20 percent, in every kind of ground.
- **Leaning stick and plough are the least certain.** Two formulas differ by a factor of two there. For the upright pieces the question is smaller now: checked against 66 pulls measured by others, the best guess (Brinch Hansen) fits within about 1.5 times, and the low end (Broms) is about four times too low in garden soil (`docs/next_version/set_before/hold_checked/README.md`). One test found later fits the low end (`docs/next_version/anchor_tests/LOW_END.md`). So expect more than the low numbers in the table, but do not be surprised by them.
- **One 5 kg (50 N) spring scale for each kit reads all three anchors.** Such a tube scale has a mark every 100 g (one maker's list). Read to half a mark, that is 8 percent of what the stick should hold. By our sum (`sums/scale.py`, with a guessed spread of the soil) the screw then beats the stick on paper in 73 of 100 lessons, with a perfect scale in 80. So the soil blurs the result more than the scale does. A 2 kg scale is finer, but a good plough goes over its end. The 5 kg one also ends where the safety rule says stop.
- **Or use the school's own newton meters:** 50 N for all, or 20 N for the stick and the screw.
- **Price:** the supplier lists the 5 kg and the 10 kg scale at the same A$11 without GST (seen only in a search result). So the price of the pack stays.
- **Dry sand is out** for scales. Only the water bottle can measure it.

## Does it break?

The worst case we could find is firm soil: there the sums let the stick hold up to 9 kg and the plough far more. The rule for pupils is **stop at 5 kg**. At that pull the bending stress in the stick is 11 MPa. The project allows 40 MPa for PLA along the layers, so the safety factor is 3.7. At 10 kg, twice the end of the scale, it is still 1.8. The plough can hold more than it can carry in firm soil: from about 24 kg its plastic would be loaded over the allowed value. So the rule matters. The weakest use is not the pull: somebody who levers sideways at the handle with 8 or 9 kg reaches the allowed value of the stick. So: no levering.

## Only calculated, not known

- every number in the table above, and the whole question which anchor wins
- whether the plough digs in or pops out
- whether the screw goes in by hand without tearing the soil loose
- whether 2 minutes for a pull are enough, and 50 minutes for the lesson when the kits are laid out before
- whether pupils find it interesting

## Open decisions for the team

- Do you want this idea at all?
- Keep the line on both sheets that the results do not tell you if a tent or a jumping castle is safe. This is a lesson, not a safety check (`docs/competitions/business/WHO_ELSE_PAYS.md`).
- Is the stick and one other anchor enough for a group, or do you want all three? Try it with friends.
- Buy one 5 kg scale first and pull with it, before you buy five.
- The word "plough": does your little plough look like this?
- Selling needs more than this: a product safety check, and permission from NESA before official syllabus wording goes into anything that is sold.
