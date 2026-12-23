# Class pack: will this ground hold?

A first draft of a lesson for schools: small plastic anchors that pupils push into a garden bed or a tray of soil by hand and pull out sideways with a scale.

> **This idea came from an AI helper, and so did everything in this folder: the parts, the sums and the texts.** Decide as a team whether you want it. If you do, try it with friends, throw out what does not work, and make it yours: your anchors, your questions, your words. Do not hand in anything from here as it is. The rules of the competition ask for the team's own concept, and only the organiser decides what that means.

**Nothing here was tested.** No part has been printed, no anchor has been in soil, no class has seen the sheets.

## Do this first

1. Print one kit (below). It can wait until the dart's plate is done.
2. Print `TRIAL_WITH_FRIENDS.pdf` and hold the trial. 45 minutes, one garden, three to five people.
3. Sit down together: yes, no, or something better?

## What is what

| File | What it is |
|---|---|
| `TRIAL_WITH_FRIENDS` | what to do in the garden, what to watch, tables, five questions. **Start here** |
| `PUPIL` | the sheet for a group: guess, fair test, table, graph paper, three questions |
| `TEACHER` | goal, preparation, minutes, safety, expected results, likely mistakes, syllabus |
| `BACKGROUND` | why the ground holds, in plain words |
| `BOTTLE_METHOD` | a bottle of water instead of a scale, for small pulls or a tray on a table |
| `print/` | the parts: STL files, plates as 3MF, the drawing program `anchors.py`, the checks |
| `sums/` | `predict.py` how hard each anchor should hold, `strength.py` whether it breaks |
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
- **Leaning stick and plough are the least certain.** Two formulas differ by a factor of two there.
- **A 10 kg scale, as planned in the business case, is too coarse** for the sticks and the screw. A 2 kg (20 N) scale fits them, a 5 kg (50 N) scale the plough. The same supplier lists a 2 kg one at the same price (seen only in a search result).
- **Dry sand is out** for scales. Only the water bottle can measure it.

## Does it break?

The worst case we could find is firm soil: there the sums let the stick hold up to 9 kg and the plough far more. The rule for pupils is **stop at 5 kg**. At that pull the bending stress in the stick is 11 MPa. The project allows 40 MPa for PLA along the layers, so the safety factor is 3.7. At 10 kg, the end of the scale, it is still 1.8. The plough can hold more than it can carry in firm soil: from about 24 kg its plastic would be loaded over the allowed value. So the rule matters. The weakest use is not the pull: somebody who levers sideways at the handle with 8 or 9 kg reaches the allowed value of the stick. So: no levering.

## Only calculated, not known

- every number in the table above, and the whole question which anchor wins
- whether the plough digs in or pops out
- whether the screw goes in by hand without tearing the soil loose
- whether 2 minutes for a pull and 50 minutes for the lesson are enough
- whether pupils find it interesting

## Open decisions for the team

- Do you want this idea at all?
- Three anchors for each group, or one yardstick and one other, as in this draft?
- Which scale? That changes the price of the pack.
- The word "plough": does your little plough look like this?
- Selling needs more than this: a product safety check, and permission from NESA before official syllabus wording goes into anything that is sold.
