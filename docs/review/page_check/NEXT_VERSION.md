# Page check of the PDFs in docs/next_version

All 47 pages of 28 PDFs looked at as pictures (90 dpi). Nothing was repaired. "Sure" is how sure I am that it is a fault.
Paths are below docs/next_version. Cell sizes are read off the picture, so take them as about.
Checked and not found: long dashes, text cut off or running off a page, named print files that are missing.
(my_pulls.csv, my_readings.csv, sand_day.csv and sand_short.csv are files the reader makes.)

## Broken links, contradictions, wrong numbers
- tests/WEEKEND_TEST.pdf p1 | both links are dead: they point to file:///student and file:///tmp/NEXT_VERSION.md | sure | Write "docs/student" and "docs/next_version/NEXT_VERSION.md, section 7" as plain text.
- tests/WEEKEND_TEST.pdf p2 | "Our guess: 1.1 to 2.7 kg on the scale at 25 cm", but the screw is marked and recorded only to 20 cm | sure | "at 20 cm", with the numbers for 20 cm.
- wheel_test/WHEEL_TEST_SHEET.pdf p2 | column "older guess in SAND_DAY" says blocked 5.7 (4 to 11.5); SAND_DAY p1 says 5 (4 to 11.5) for the printed cart, 5.7 only for a house cart with 3 cm wheels | sure | "5 (4 to 11.5)".
- one_scoop/TEST_SHEET.pdf p1 against which_ground/SAND_DAY.pdf p1, p2 | scoop guess in dry sand is 5.5 (3 to 9) on one and 5.5 (3 to 7) on the others | sure | One range everywhere.
- who_gets_stuck/what_would_help/START_AGAIN.pdf p2 against SAND_DAY p1 and WHEEL_TEST p2 | 5 kg, dug to the axles, wheels dead: 64 N (about 6.5 kg); the sand sheets say 5 kg for the same case. WHO_GETS_STUCK's "about 4 kg" rests on the 64 N | fairly sure | Use one best guess, or say why they differ.
- which_ground/SAND_DAY.pdf p2 against test_cart/BUILD_SHEET.pdf p1 | stop a cart pull at 15 kg, the 2 kg cart too; the build sheet stops a 2 kg cart in sand at 6 kg (the carts are built differently) | unsure | Give a stop number for each of 2, 5 and 10 kg.
- drop_test/LANDING.pdf p1 | "gives the blade 18 N instead of 11 N": the table below says 12 N at 45 degrees | fairly sure | "instead of 12 N".
- drill_bite/BITE_TEST.pdf p1, p3 against drill_bite/tricks/THREE_TRICKS.pdf p1 | the drills of a lying dart are at "about 20 degrees" on one and "only 24 degrees" on the other | fairly sure | One number.
- moon_mars/MOON_MARS.pdf p1 | plough stopping half way holds "8 to 24 N"; its p2 table says 19 / 24 N (8 is the soft spot) and JUDGE_SUMMARY says "about 20 N" | fairly sure | "19 to 24 N, on a soft spot 8 to 12 N".
- moon_mars/JUDGE_SUMMARY.pdf p1, MOON_MARS.pdf p3 against table_test/TABLE_TEST.pdf p2 | the small plough "weighs 2.3 g", but the printed one weighs 0.7 g | sure (only the table test says so) | "should weigh 2.3 g, the printed one weighs 0.7 g".
- drill_bite/plate/DRILL_ENDS_TEST.pdf p1 against faster_print/PRINT_THESE_NEXT.pdf p1 | same plate: 1.9 h and 58 g, or 112 min and 56 g | sure, small | "1.9 hours, 56 g" or re-slice.
- test_days/GARDEN_DAY.pdf p1 against anchor_tests/GARDEN_PULL_TEST.pdf p1 | same plate: 4.9 h, or "about 5 hours" (PRINT_THESE_NEXT: 5 h 07) | sure, small | "about 5 hours".
- faster_print/BLACK_PLASTIC.pdf p2 | "3.5 hours less for files 5 and 6": the table gives 2.7 + 0.7 = 3.4 | fairly sure | "about 3.4 hours".

## Instructions that can be misread or are missing
- faster_print/BLACK_PLASTIC.pdf p1 | table says "oven 100 to 140 °C", text below says "Never the kitchen oven". A beginner may miss that two ovens are meant | sure | "a drying oven (not the kitchen oven)".
- drill_bite/BITE_TEST.pdf p3 | "Stop when the scale reads 70": "scale" is also the kitchen scale and a table column | sure | "Stop when the number on the blue rod is 70".
- test_days/GARDEN_DAY.pdf p1 | "Throw the die six times, copy who goes first": the numbers alone do not say who; ONE_MORNING needs "python3 one_morning.py draw" | sure | Add that command.
- test_days/GARDEN_DAY.pdf p1 | "shots F and G", "shot L", "shot J" are explained nowhere on the page | sure | Say what to film, or name the list of shots.
- which_ground/SAND_DAY.pdf p2 | "Board or flat box on the two printed sides": no print file is named | sure | Name the file, its time and grams.
- moon_mars/MOON_MARS.pdf p3 | broken sentence: "here stood crushed basalt, which has to be bought"; point 3 still asks for basalt dust | sure | "the table first named crushed basalt, which has to be bought"; say if test 3 still needs it.
- tests/WEEKEND_TEST.pdf p2 | under "Skates": "It holds 20 kg: stop and write limit" reads as a fact | fairly sure | "If it still holds at 20 kg, stop and write limit".
- anchor_tests/GARDEN_PULL_TEST.pdf p2 | "Lay sticks beside it at 5, 60 and 120 cm": "stick" is also a test piece | fairly sure | "Lay three twigs beside the lane".
- who_gets_stuck/what_would_help/START_AGAIN.pdf p1 | "none of our nine ideas", the page shows five | sure | "none of nine ideas (five are shown)".
- who_gets_stuck/what_would_help/START_AGAIN.pdf p3 | "Do the desk demo with the webcam and a blanket": which demo is not said | sure | Name jetson_smart/DESK_PLAN.md.
- who_gets_stuck/what_would_help/START_AGAIN.pdf p4 | "A pull at the far end grows by" is hard to follow | fairly sure | "You must pull this many times harder".

## Too small to write in (a cell needs about 7 mm)
- which_ground/SAND_DAY.pdf p2 | rows about 4 mm, both tables | sure | Put the form on its own page, rows 7 mm.
- anchor_tests/PULL_FORM.pdf p1 | each written line about 4.5 mm | sure | Two sheets, lines 7 mm.
- drill_bite/plate/DRILL_ENDS_TEST.pdf p2 | each "o / 10 / 20 / 40" line about 5 mm | sure | Two sheets.
- drop_test/FORM.pdf p1 | 35 rows of about 5 mm | sure | Two pages.
- tests/WEEKEND_TEST.pdf p2 | rows about 5 mm (page is marked replaced) | sure | 7 mm rows.
- set_before/TEST_SHEET.pdf p1 | rows about 5.5 mm, ten columns of 8 mm for "in / motor stood / dug a hole" | sure | Turn the table: one row for each screw.
- soil_hardness/NAIL_TEST.pdf p1 | rows about 5.5 mm; the page has room below | sure | 7 mm rows.
- table_test/TABLE_TEST_SHEET.pdf p1 | round rows about 5.5 mm | sure | 7 mm rows.
- wheel_test/WHEEL_TEST_SHEET.pdf p1, p2 | round rows about 5.5 mm | sure | 7 mm rows.
- winch_rescue/WINCH_RESCUE.pdf p1 | rows about 6 mm | unsure | 7 mm rows.
- one_scoop/TEST_SHEET.pdf p1 | "note" column about 1 cm wide, but the edge thickness before and after goes there | sure | Two "edge, mm" columns or a wider note.

## Pictures that cannot be read on paper
- moon_mars/MOON_MARS.pdf p2 | chart and five-step strip are thumbnails, no word can be read | sure | Full page width.
- moon_mars/MOON_MARS.pdf p1, p3 | labels inside the two computer pictures are unreadable | sure | Larger labels or a written caption.
- set_before/TEST_SHEET.pdf p1 | picture headings and colour key are unreadable | sure | Crop the empty space, enlarge the labels.
- winch_rescue/WINCH_RESCUE.pdf p1 | part labels in both pictures are unreadable | sure | Pictures full width.
- moon_mars/JUDGE_SUMMARY.pdf p1 | grey notes under chart and drawing are barely readable | fairly sure | Move them into the text.
- anchor_tests/GARDEN_PULL_TEST.pdf p3 | example chart is too small to read | fairly sure | Full width.

## Words a beginner may not know
- soil_hardness/NAIL_TEST.pdf p1, drop_test/DROP_TEST.pdf p1, p2 | "T7" and "T9" are code names | sure | "the dropped-rod test".
- drop_test/LANDING.pdf p1 | "team B", "team C" | fairly sure | Name the idea: "the fork", "the scoop".
- drop_test/LANDING.pdf p2 | "the question to the registry": which registry is not said | sure | Say which office and what question.
- tests/WEEKEND_TEST.pdf p1 | "envelope 1" is not explained | fairly sure | "the first paper in docs/student".
- moon_mars/JUDGE_SUMMARY.pdf p1 | "inching" and "tether" without explanation | fairly sure | "pushing and pulling the wheels in turn", "a rope from the top".
- drill_bite/tricks/THREE_TRICKS.pdf p1 | "worm gear" | unsure | "the screw gear in the motor".

## Claims about things nobody has tried
- test_cart/BUILD_SHEET.pdf p1 | "A locked wheel still wiggles a little, that is normal": nobody has built the cart | fairly sure | "will probably wiggle a little".
- anchor_tests/GARDEN_PULL_TEST.pdf p2 | "the scale's hold function often locks too early": no source, nothing was pulled | unsure | "can lock too early".

## Old sheets
- anchor_c/TEST_SHEET.pdf and tests/WEEKEND_TEST.pdf say at the top that they are replaced. Their different numbers are not listed.
