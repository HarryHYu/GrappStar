# The numbers you write down

Made by `docs/next_version/anchor_tests/number_limits.py` out of `limits.json`. **Change nothing here by hand.** Paper, both phone pages and the programs on the laptop take and refuse the same numbers; `tests/test_limits.py` throws the same values at all of them. Nothing has been measured yet.

## Until 4 January

**Write what the scale shows, also when it looks strange.** On paper: write the unit if it is not the printed one. A number that cannot be is asked back, nobody repairs it.

| What | Where | Unit | How it is read | Possible | The phone asks again | Cannot be |
|---|---|---|---|---|---|---|
| Garden, one pull: highest kg in the first 5 cm | thin page 8, garden form | kg | from the film, one or two places | 0 to 20 | over the stop (15, thin stick and drill 5), or 2.5 times away from the other pulls | 0 (a stick always holds a little), over 20: newtons or grams |
| Number of the round | garden and sand forms |  | printed on the form | 1 to 99 |  | 0, a minus, a half |
| Sand, one pull: highest kg | thin page 12, second sand morning | kg | from the film | 0 to 20 | over the stop (cart 15, turned 6, scoop 7) | 0 for a cart that is locked or free. 0 is right for a scoop that slides and wheels that roll out by themselves |
| Sand: the helper's own push | thin pages 11 and 12 | kg | from the table on page 11 | 0 to 3 |  | over 3 |
| Drill by hand: the push | thin pages 4 and 6 | g | learned on the kitchen scale, printed on the line | 20 to 1500 | over 1000: never push harder | 0.15 or 1: that is kg |
| Drill by hand: how it leans, 0 = flat | thin pages 4 and 6 | degrees | printed on the line: 45, flat = 20 | 0 to 90 |  | over 90 |
| Drill by hand: how deep, along the drill | thin pages 4 and 6 | mm | ruler beside the drill, whole mm | 0 to 103 | less deep than before; under 10 and still going: is it cm? | over 103: the whole drill is that long |
| Drill by hand: pulled out with | thin page 4, boxes with kg | kg | luggage scale, the highest | 0 to 3.5 |  | over 3.5: you stop at 3 |
| Small red screw: the push | sheet Small_screw | kg | learned on the kitchen scale, printed on the line | 0.1 to 5 | not 0.6 to 1.5 | 600 or 900: that is g |
| Small red screw: how deep | sheet Small_screw | cm | ruler, half centimetres | 0 to 11 |  | over 11: the screw is 10 cm long. 24 is mm |
| Small red screw: how hard it turns | sheet Small_screw | g | luggage scale at the end of the key | 0 to 5000 | over 300 | 0.2: that is kg |
| Small red screw: pulled out with | sheet Small_screw | kg | luggage scale, the highest | 0 to 20 | over 3, the stop | over 20 |
| Scoop in sand, highest from 60 to 120 cm | second sand morning | kg | from the film | 0 to 20 | over 7, the stop | over 20 |
| Wheel test in salt: the full cup | sheet Wheel test 1 | g | kitchen scale, cup included | 5 to 1000 | over 650, the stop | 0.35: that is kg |

## Numbers that no program reads

| What | Where | Usual | |
|---|---|---|---|
| Your guess before the test: tries of 3, or kg | thin pages 4 and 8 | 0 to 3, or 0 to 20 kg | no program judges it |
| Scale check: 2 litres of water | thin pages 8 and 12 | about 2.0 kg, or 4.4 lb | 4.4 is pounds, whatever stands beside it |
| Nail or rod: kg at the rings 30, 60 and 100 mm, ten spots. Not in the plan any more | sheet How_hard_is_the_ground | 0 to 4.5 kg, then 4.5+ | goes by photo into the chat |
| Scale and board together | thin page 6 | some hundred g | 2.5 is kg |
| Dry run D and S | thin page 11 | D 1.0 to 2.4 kg, S 0 to 1.0 more than D | S smaller than D: measure again |
| Cart and load, wheels, dry down to | thin page 12 | about 5 kg, about 10 cm, 12 cm or more (one trench of dry sand) | written above the table |
| Ten drops: Y or N | thin page 9 | no number | 8 Y in one line and it is over |

**Rounds.** Twelve lines are not twelve rounds. A round counts when nothing in it broke or hit a stone. 12 rounds of which two are void are 10: "10 of 12 rounds, go on". Do the void ones again, with new numbers.

## After 4 January

| What | Where | Which program reads it | Unit | How it is read | Possible | The phone asks again | Cannot be |
|---|---|---|---|---|---|---|---|
| Drill with its motor: how it leans, 0 = flat | sheet One_drill_in_the_soil (T1) | phone page of the test kit, analyse.py | degrees | phone or set square | 0 to 90 | not 20 to 60 | over 90 |
| Drill with its motor: push of your hand | T1 | phone page of the test kit, analyse.py | g | learned on the kitchen scale | 5 to 3000 | not 10 to 500 | 0.15: that is kg |
| Whole dart: pull on the rope, 0 = slack | T1 | phone page of the test kit, analyse.py | g | luggage scale | 0 to 4000 | over 1000 | 0.2: that is kg. Over 4000: over the limit of the dart |
| Drill: seconds until it went in | T1 | phone page of the test kit, analyse.py | s | film | 0 to 300 | over 60 | over 300: you stop at 40 |
| Drill: how deep, along the drill | T1 | phone page of the test kit, analyse.py | mm | ruler, whole mm | 0 to 110 | over 94 | 0.4, or over 110: the drill is 103 mm long, the black one 107 |
| Dart: how far it crept back | T1 | phone page of the test kit, analyse.py | mm | tape measure | 0 to 1000 | over 200 | 0.4: that is cm or m |
| Winch by hand: highest pull | sheet Hand winch (S4) | phone page of the test kit, analyse.py | kg | luggage scale in the line | 0 to 20 | over the stop of that line | over 20: newtons or grams |
| Winch by hand: way of the cart | S4 | phone page of the test kit, analyse.py | cm | tape measure | 0 to 300 | over 150 | over 300: that is mm |
| Winch by hand: way of the anchor | S4 | phone page of the test kit, analyse.py | cm | tape measure | 0 to 300 | over 150 | over 300: that is mm |
| Ribs: how far the axle came | sheet Ribs_for_the_wheels (S8) | phone page of the test kit, analyse.py | cm | ruler | 0 to 100 | over 12 | over 100: that is mm |
| Spring: the load on it | sheet T8 | phone page of the test kit, analyse.py | kg | water bottles on the kitchen scale | 0.1 to 4 | not 0.7 to 3.6 | 0, or over 4: 1000 is g |
| Spring: length with nothing on it, hook to hook | T8 | phone page of the test kit, analyse.py | mm | tape measure | 50 to 400 | not 155 to 175 | 16.5: that is cm, write 165 |
| Spring: length with the load | T8 | phone page of the test kit, analyse.py | mm | tape measure | 50 to 900 | not 165 to 400 | 24: that is cm, write 240 |
| One motor: current when the arm is level | sheet One_motor (step 0) | after_a_test.py | mA | from the film of the meter | 10 to 400 |  | 0.083: that is A, write 83 |
| Webcam ruler: what the program says | sheet EYE_TEST | smart_rover ruler --read (eye_read.py), after_a_test.py | cm | off the screen, a minus is allowed | -100 to 200 |  | 300: that is mm. The page says 30 |
| Webcam ruler: how long the push took | EYE_TEST | eye_read.py | s | phone as a clock, or by the program | 0.5 to 120 |  | 0, a minus, minutes |
| Webcam ruler: saw the ground | EYE_TEST | eye_read.py | % | off the screen | 0 to 100 |  | over 100 |
| Webcam ruler: light, round 4 | EYE_TEST | eye_read.py | of 255 | off the screen | 0 to 255 |  | over 255 |
| Webcam game with the stick: cart came | sheet SLIP_EVENING | smart_rover slip --read (slip_read.py), after_a_test.py | cm | off the screen, a minus is allowed | -100 to 200 |  | over 200: that is mm |
| Webcam game with the stick: cart came, by the ruler | SLIP_EVENING | slip_read.py | cm | ruler, before you look at the screen | 0 to 200 |  | over 200: that is mm |
| Stick: string for ONE turn | SLIP_EVENING, typed behind --turn | smart_rover slip | cm | ten turns, divided by ten | 3 to 30 |  | 75: that is ten turns, or mm |
| Webcam: lens above the ground | EYE_TEST, typed behind --height | smart_rover ruler, slip, demo | m | ruler | 0.02 to 3 |  | 20: that is cm, type 0.20 |
| Kitchen table check: both drill points on the scale | sheet TABLE_CHECK | predictions/score.py (measured.csv) | g | kitchen scale, middle of three | 20 to 400 |  | 0, 0.18 (kg), over 400 |
| Weight of the rover with its battery | MOUNTING_SHEET, MEASURE_IT, wheel page | measure_it/club.py, wheel page. The page WILL_AN_ANCHOR_HELP takes only 0.5 to 30, its sums end there | kg | bathroom scale, with you and without you | 0.2 to 50 |  | 0, over 50: 4000 is g |
| Wheel: height | wheel page | wheel page | cm | ruler | 4 to 40 |  | 100: that is mm |
| Wheel: width | wheel page | wheel page | cm | ruler | 0.5 to 30 |  | 40: that is mm |

**What the programs do with a slip of the pen,** in both tables:

| Written | What happens |
|---|---|
| 0 | taken where 0 can be true (kg, way, depth), refused for a spring, a rover, a push, a table check |
| minus | refused, except the centimetres of the webcam |
| comma | read as a point: 0,35 is 0.35 |
| point forgotten | caught only when the number leaves the possible: 62 kg is refused. 18 for 1.8 kg is possible: the phone asks, the laptop can not know. Look at the film |
| grams for kilos | refused: over the highest kg |
| kilos for grams | 0.35 is refused with the words "0.35 kg are 350 g". 1 to 4 for a push is refused too: nobody pushes so gently |
| cm for mm | 0.5 is refused. 5 is possible: only the drill page asks |
| mm for cm | refused when it leaves the possible: 300 |
| an empty line | is no try: not counted, not 0. The program says how many are missing |
| letters, nan, 1e1 | refused |

### Written down, but no program reads it

| What | Where | Usual | |
|---|---|---|---|
| Wheel base, track, free place, plate | MOUNTING_SHEET | 25 cm or more, 24 x 28 cm | goes by photo into the chat |
| Five sizes of the dart | SECOND_EVENING | 5.50, 9.00, 26.20, 22.00, 22.30 mm | leave them empty, we ask in the chat for one at a time. More than 1 mm away: measured in the wrong place |
| Points under the table, left and right | SECOND_EVENING, number 8 | 43 to 49 mm | 4.6 is cm |
| Weight of the plastic dart | SECOND_EVENING, number 9; TABLE_CHECK | 115 to 135 g | 0.125 is kg |
| Brass insert, wide and long | SECOND_EVENING, number 7 | 4 and 5 mm | 0.4 is cm |
| Minutes, date, weather | all |  | for the logbook |

The launcher's own program is not in this table: it has its own limits.
