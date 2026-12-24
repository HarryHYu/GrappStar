# The 25 facts: right value, and where an old one stands

Made by [facts_25.py](facts_25.py). It reads the words of every text, program, web page and PDF, the sheets inside the zips and the settings inside the print projects. It cannot read words inside pictures. It finds the old values it was told to look for, not every possible one. The values themselves come from the papers named, most of them are calculated or from a maker's sheet. Being in this table does not mean tested.

| | Fact | Right value | Stands in | An old one, in use | Old folders |
|---|---|---|---|---|---|
| 1 | Black plastic: drying | 110 to 120 °C, 12 hours, on the printer's bed. Never the kitchen oven | BLACK_PLASTIC.md, HOW_TO_OPEN_AND_PRINT.pdf | none found | 3 |
| 2 | Black plastic: nozzle and bed | 290 and 100 °C (the maker allows 280 to 310 and 100 to 120) | BLACK_PLASTIC.md | `base/tools/pack.py` (launcher prints) | 7 |
| 3 | Black plastic: which nozzle | hardened steel, 0.4 mm, never brass | BLACK_PLASTIC.md, HOW_TO_OPEN_AND_PRINT.pdf | no old one known |  |
| 4 | Black plastic: first layer | thin coat of glue stick, door closed | BLACK_PLASTIC.md, HOW_TO_OPEN_AND_PRINT.pdf | no old one known |  |
| 5 | Black dart: supports | tree supports from the build plate only, 8 mm brim on frame and leg | BLACK_PLASTIC.md | no old one known |  |
| 6 | Print projects: heat inside the file | PLA 220 and 55, soft 240 and 35, clear 255 and 70, black 290 and 100 °C | the 3mf files | none, 165 projects read |  |
| 7 | Hot iron for the brass inserts | about 220 °C in PLA, about 280 °C in black plastic | BOOK_1_launcher_by_hand.pdf, BOOK_3_springs_and_shots.pdf | none found | 11 |
| 8 | Printed parts and batteries in the heat | never in a closed car | SMALL_TESTS_CARD.md | no old one known |  |
| 9 | Too hot to test | 35 °C or more: not today | SAFE_THIS_WEEK.pdf | none found |  |
| 10 | Battery swells, hisses, smells, smokes | do not touch it, everybody out, close the door, 000 | BATTERY_CARD.md | no old one known |  |
| 11 | Flat battery of the rover, empty | under 9.0 V at rest: never charge it again | ELECTRONICS_BUILD.md | none found |  |
| 12 | Dart battery before it is used | 7.4 to 8.4 V. Under 7.4 V: charge first | ELECTRONICS_BUILD.md | none found |  |
| 13 | Push on a drill in the hand | never more than 1 kg | BITE_TEST.pdf, THIN_FOLDER.pdf | none found |  |
| 14 | Dart, drills in the ground | stop at 4 kg, also the strong black one | T2_pull_out.md | `testkit/README.md` (test kit) |  |
| 15 | Winch | its program stops at 40 N, never over 50 N | DART_PULLTEST.md | none found |  |
| 16 | Scoop in the sand | the one scoop: stop at 7 kg. The smaller one (104 g with its coins): never over 4 kg | TEST_SHEET.pdf, USE_THE_SCOOP.pdf, THIN_FOLDER.pdf | none found |  |
| 17 | Big garden pieces | stop at 15 kg | PULL_FORM.pdf, THIN_FOLDER.pdf | none found |  |
| 18 | Small red screw | stop at 3 kg | SMALL_TESTS_CARD.md, THIN_FOLDER.pdf | none found | 1 |
| 19 | Behind and beside a tight rope | 3 m to the side, never in line | TEST_DAY_CARD_MOTOR.md, DART_PULLTEST.md, SMALL_TESTS_CARD.pdf | `docs/build/GrappStar_Build_Guide.md` (follows the rover program); `docs/build/GrappStar_Build_Guide.pdf` (follows the rover program); `jetson/README.md` (rover program); `jetson/grappstar/cli.py` (rover program); `jetson/grappstar/desk.py` (rover program); `jetson/grappstar/mission.py` (rover program); `jetson/grappstar/ui/static/index.html` (rover program) | 1 |
| 20 | Free space in front of the launcher | 20 m long, 10 m wide. Everybody 3 m behind | BOOK_3_springs_and_shots.pdf, TEST_DAY_CARD_MOTOR.md, TEST_DAY_CARD_HAND.pdf | `docs/report/FILMING_PLAN.md` (reports); `docs/report/FILMING_PLAN.pdf` (reports); `jetson_smart/SMART_ROVER.md` (smart rover); `jetson_smart/smart_rover/anchor_spot.py` (smart rover) | 2 |
| 21 | Glasses | on everybody before the first spring, and when you pull, hammer, cut, solder | BOOK_3_springs_and_shots.pdf, SAFE_THIS_WEEK.pdf | no old one known |  |
| 22 | Each spring before it is used | hung with 3 kg it is 36 to 42 cm long. Shorter: nobody draws | BOOK_3_springs_and_shots.pdf, TEST_DAY_CARD_HAND.pdf | none found |  |
| 23 | Motor after shots with springs | rests 30 minutes after 5 shots | HOW_TO_BUILD_2_motor_side.pdf | none found |  |
| 24 | Screws and water | the small screws are M3 x 8. Dry ground: 30 litres a square metre in three goes | BOOK_1_launcher_by_hand.pdf, HOW_TO_BUILD_2_motor_side.pdf, DRY_GROUND.md | none found |  |
| 25 | Before any spring | the police have answered in writing | BOOK_3_springs_and_shots.pdf, TEST_DAY_CARD_HAND.pdf, FOR_A_PARENT.pdf | none found |  |

## Old folders that still hold an old value

Nobody should print or test from them. The number in the table is how many files.

- Behind and beside a tight rope: `docs/test_runs/HARD_GROUND.md` (1)
- Black plastic: drying: `base/out/base` (1)
- Black plastic: drying: `base/out/show` (1)
- Black plastic: drying: `base/pack/coupons` (1)
- Black plastic: nozzle and bed: `base/out/base` (2)
- Black plastic: nozzle and bed: `base/out/d51` (3)
- Black plastic: nozzle and bed: `base/out/show` (2)
- Free space in front of the launcher: `base/spec/DECISIONS.md` (1)
- Free space in front of the launcher: `docs/review/attack_beginner` (1)
- Hot iron for the brass inserts: `kedge/dist_v36/KEDGE_v36` (2)
- Hot iron for the brass inserts: `kedge/dist_v36/KEDGE_v36_build_pack.zip` (1)
- Hot iron for the brass inserts: `kedge/dist_v37/KEDGE_v37` (4)
- Hot iron for the brass inserts: `kedge/dist_v37/KEDGE_v37_build_pack.zip` (2)
- Hot iron for the brass inserts: `kedge/pack_v36/KEDGE_v36_run_sheet.pdf` (1)
- Hot iron for the brass inserts: `kedge/runsheet36.py` (1)
- Small red screw: `docs/review/attack_small_tests` (1)

## Print projects without any settings

120 print files hold only shapes. They print with whatever was set last. 103 lie in old folders. These do not. This list does not say that a file may be printed now:

- `base/print_sets/1_launcher_by_hand_PLA_1_of_7_with_brim.3mf`: same name, with settings: `base/print_sets/ready/long_plates_only_if_you_want/1_launcher_by_hand_PLA_1_of_7_with_brim.3mf`
- `base/print_sets/1_launcher_by_hand_PLA_6_of_7_with_brim.3mf`: same name, with settings: `base/print_sets/ready/long_plates_only_if_you_want/1_launcher_by_hand_PLA_6_of_7_with_brim.3mf`
- `base/print_sets/5_launcher_strong_parts_PPACF_with_brim.3mf`: same name, with settings: `base/print_sets/ready/long_plates_only_if_you_want/5_launcher_strong_parts_PPACF_with_brim.3mf`
- `base/print_sets/6_motor_strong_parts_PPACF.3mf`: same name, with settings: `base/print_sets/ready/6_motor_strong_parts_PPACF.3mf`
- `docs/report/paper/experiment/pins/ALL_FIVE_PINS_plate_PLA.3mf`: no file of the same name with settings
- `kedge/pack_v39/1_dart_fit_test_PLA.3mf`: no file of the same name with settings
- `kedge/pack_v39/1_dart_fit_test_socket_piece_only_PLA.3mf`: no file of the same name with settings
- `kedge/pack_v39/1_dart_fit_test_soft_pieces_TPU.3mf`: no file of the same name with settings
- `kedge/pack_v39/3_dart_test_build_PLA.3mf`: no file of the same name with settings
- `kedge/pack_v39/WAIT_for_the_five_sizes/round11_covers_PETG.3mf`: same name, with settings: `kedge/pack_v39/WAIT_for_the_five_sizes/ready/round11_covers_PETG.3mf`
- `kedge/pack_v39/WAIT_for_the_five_sizes/round11_drills_black_PPA-CF_or_PLA.3mf`: no file of the same name with settings
- `kedge/pack_v39/print_now/round11_dummy_cell_alone_PLA.3mf`: same name, with settings: `kedge/pack_v39/print_now/ready/round11_dummy_cell_alone_PLA.3mf`
- `kedge/pack_v39/print_now/round11_key_PLA.3mf`: same name, with settings: `kedge/pack_v39/print_now/ready/round11_key_PLA.3mf`
- `kedge/pack_v39/print_now/round11_soft_parts_TPU.3mf`: same name, with settings: `kedge/pack_v39/print_now/ready/round11_soft_parts_TPU.3mf`
- `kedge/pack_v39/print_now/round11_try_today_hard_pieces_PLA.3mf`: same name, with settings: `kedge/pack_v39/print_now/ready/round11_try_today_hard_pieces_PLA.3mf`
- `kedge/pack_v39/print_now/round11_try_today_soft_pieces_TPU.3mf`: same name, with settings: `kedge/pack_v39/print_now/ready/round11_try_today_soft_pieces_TPU.3mf`
- `kedge/pack_v39/source_shapes_do_not_print/round11_strong_black_parts_PPA-CF.3mf`: no file of the same name with settings

## Pictures

No program here reads words inside a picture. On 24 December a helper looked at 155 pictures by eye: test sheets, class pack, electronics, today page, safety, test kit. No old value was seen in them. Not looked at: the other pictures, about 620, most of them drawings of parts, the fix-it page and the reports.
