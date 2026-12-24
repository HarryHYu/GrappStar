# What the columns mean

Made from `schema.json`. One line for each try. Point or comma both work. Leave a cell empty when you do not know it.
Words like `slid` have to be typed as they stand here.

## T0 Check your scale, your phone and the mass: `T0_check_tools.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `part` | Which part of the test | | `scale` A scale against known masses, `phone` the phone's clock with a falling ball, `mass` mass of the dart |
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `which_scale` * | Which scale (only for scale) |  | `luggage` luggage scale, `kitchen` kitchen scale |
| `fps` * | Pictures a second, as set on the phone (only for phone) | 1/s | 20 to 2000 |
| `item` * | What is weighed (only for mass) |  | `dart` dart, ready to fly, no rope, `dummy`, `plough` the plough to compare, `scoop` the one scoop, `plain` plain anchor to compare |
| `nr` * | Number of this try |  | 1 to 999 |
| `true_kg` * | True mass (only for scale) | kg | 0 to 30 |
| `shown_kg` * | The scale shows (only for scale) | kg | 0 to 50 |
| `start_cm` * | Lower edge of the ball at the start (only for phone) | cm | 20 to 400 |
| `mark_cm` * | Mark where the counting starts (only for phone) | cm | 5 to 390 |
| `frames` * | Pictures from the mark to the floor (only for phone) |  | 3 to 3000 |
| `mass_g` * | Mass (only for mass) | g | 5 to 5000 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T1 Do the drills bite?: `T1_drill_bite.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `part` | Which part of the test | | `hand` one drill in your hand, `dart` the whole dart |
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `lean_deg` * | Drill against the ground, 0 is flat (only for hand) | deg | 0 to 90 |
| `push_g` * | Push of your hand (only for hand) | g | 5 to 3000 |
| `pull_g` * | Pull on the rope, 0 is slack (only for dart) | g | 0 to 4000 |
| `nr` * | Number of this try |  | 1 to 999 |
| `went_in` * | Did it go in? |  | `yes`, `no` |
| `seconds` | Seconds until it went in, or until you gave up | s | 0 to 300 |
| `depth_mm` | How deep, along the drill | mm | 0 to 110 |
| `tip` | What the tip did |  | `bites`, `wanders`, `digs` only digs a hole |
| `creep_mm` | The dart crept back (only for dart) | mm | 0 to 1000 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T2 How hard can you pull before the dart moves?: `T2_pull_out.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `anchor` * | Which anchor |  | `dart` the dart, drilled in, `plough` the printed plough, same mass, `scoop` the one scoop, only in dry sand, weighed as it is, `plain` plain anchor of the same mass |
| `leg` * | The dart's leg |  | `on` on, folded on its back, `off` taken off, `none` plough, scoop or plain anchor, has no leg |
| `rope_height_cm` * | Height of the scale's hook above the ground | cm | 0 to 250 |
| `rope_dist_cm` * | From the hook to the dart or plough, along the ground | cm | 50 to 1500 |
| `limit_kg` * | Your limit: 4 for both darts, plough and scoop the same | kg | 1 to 4 |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` | Your own guess | kg | 0 to 100 |
| `depth_mm` | Drills in the ground before the pull | mm | 0 to 150 |
| `tip_side_mm` | Only the dart: how far the stick's tip went sideways at 1.5 kg, in dry sand at 0.5 kg | mm | 0 to 400 |
| `peak5_kg` | Number 1: highest number before it had moved 5 cm | kg | 0 to 12 |
| `peak_kg` | Number 2: highest number in the whole film, up to 120 cm | kg | 0 to 12 |
| `stopped_by` * | What ended the pull |  | `nose_up` the nose came up first, then it let go, `slid` it slid back flat and came out, `moved_120` it had moved 120 cm, I stopped, `limit` it held, I stopped at the limit, `broke` something broke or slipped in the anchor, `arms_short` arms not fully down on their stops, no pull, `not_in` the drills never went in, no pull |
| `slide_mm` | How far it had moved at the end | mm | 0 to 3000 |
| `came_free` | Only the dart: did it unscrew itself afterwards? |  | `yes`, `no`, `not_tried` not tried |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T3 Does it turn itself upright?: `T3_righting.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `how` * | How it got there |  | `placed` laid down by hand, `launched` landed after a real shot |
| `nr` * | Number of this try |  | 1 to 999 |
| `start` * | Start position |  | `belly` 1 on its belly, `lean` 2 leaning on the left drill arm, `left` 3 on its left side, `right` 4 on its right side, `back` 5 on its back, `back_slope` 6 on its back, nose downhill |
| `upright` * | Upright at the end? |  | `yes`, `no` |
| `moves` | Righting moves (the web page counts them) |  | 0 to 20 |
| `upright_s` | Seconds until upright | s | 0 to 300 |
| `anchored` | Did it drill in after that? |  | `yes`, `no`, `not_tried` not tried |
| `anchored_s` | Seconds until ANCHORED | s | 0 to 600 |
| `battery_v` | Battery on the web page | V | 5 to 9 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T4 How far, and how much scatter?: `T4_distance.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `springs` * | Springs |  | `1`, `2`, `3` |
| `line` * | Rope tied on? |  | `yes`, `no` |
| `body` * | What flies |  | `dummy`, `dart` |
| `rail_deg` * | Angle of the rail, measured with the phone | deg | 10 to 80 |
| `start_height_cm` * | Middle of the dummy above the ground, sled at the front | cm | 5 to 200 |
| `wind` | Wind (none, leaves move, branches move) |  | words |
| `nr` * | Number of this try |  | 1 to 999 |
| `distance_cm` * | From the front edge of the deck to the first touch | cm | 10 to 1500 |
| `side_cm` * | Beside the middle line, right is plus, left is minus | cm | -400 to 400 |
| `nose_first` | Did it land nose first? |  | `yes`, `no`, `unsure` cannot tell |
| `damage` | Anything cracked or loose? |  | `yes`, `no` |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T5 How fast does it leave?: `T5_speed.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `springs` * | Springs |  | `1`, `2`, `3` |
| `line` * | Rope tied on? |  | `yes`, `no` |
| `body` * | What flies |  | `dummy`, `dart` |
| `rail_deg` * | Angle of the rail, measured with the phone | deg | 10 to 80 |
| `fps` * | Pictures a second, as set on the phone | 1/s | 20 to 2000 |
| `nr` * | Number of this try |  | 1 to 999 |
| `f0` * | Picture number when the nose passes 0 cm |  | 0 to 1e+06 |
| `f10` | Picture number when the nose passes 10 cm |  | 0 to 1e+06 |
| `f20` | Picture number when the nose passes 20 cm |  | 0 to 1e+06 |
| `f30` | Picture number when the nose passes 30 cm |  | 0 to 1e+06 |
| `f40` | Picture number when the nose passes 40 cm |  | 0 to 1e+06 |
| `f50` * | Picture number when the nose passes 50 cm |  | 0 to 1e+06 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T6 How strong and how fast is the winch?: `T6_winch.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `part` | Which part of the test | | `lift` by hand crank: what it lifts, `speed` with the motor: how fast, `pull` with the motor: scale against current |
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `rope_on_drum_m` * | Rope on the drum | m | 0 to 12 |
| `free_a` * | Current with a loose rope (only for pull) | A | 0 to 8 |
| `nr` * | Number of this try |  | 1 to 999 |
| `load_kg` * | Load on the rope (the bottle, or what the scale shows) (only for lift, speed) | kg | 0 to 4 |
| `lifted` * | Lifted 20 cm without a slip? (only for lift) |  | `yes`, `no` |
| `distance_cm` * | Rope wound in (only for speed) | cm | 10 to 1000 |
| `seconds` * | Seconds for it (only for speed) | s | 0.5 to 600 |
| `amps` * | Current at the limit (only for pull) | A | 0 to 10 |
| `shown_n` | Pull on the screen (only for pull) | N | 0 to 60 |
| `scale_kg` * | The luggage scale shows (only for pull) | kg | 0 to 6 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T7 What soil is it?: `T7_soil.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number: 1, 2, 3, a new one for each ground |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `nr` * | Number of this try |  | 1 to 999 |
| `weather` | Weather, and days since rain |  | words |
| `jar_total_mm` | Jar: all layers together, after 2 days | mm | 5 to 400 |
| `jar_sand_mm` | Jar: height after 1 minute (sand) | mm | 0 to 400 |
| `jar_silt_mm` | Jar: height after 2 hours (sand and silt) | mm | 0 to 400 |
| `tin_ml` | Tin: water that fills it to the brim | mL | 20 to 5000 |
| `tin_g` | Tin: empty | g | 1 to 3000 |
| `wet_g` | Tin with the wet soil | g | 10 to 10000 |
| `dry_g` | Tin with the dry soil | g | 10 to 10000 |
| `rod_mm` | Rod: thickness | mm | 2 to 50 |
| `rod_g` | Rod with bottle: mass | g | 50 to 5000 |
| `drop_cm` | Rod: tip above the ground | cm | 5 to 200 |
| `rod1_mm` | Rod: depth of drop 1 | mm | 0 to 800 |
| `rod2_mm` | Rod: depth of drop 2 | mm | 0 to 800 |
| `rod3_mm` | Rod: depth of drop 3 | mm | 0 to 800 |
| `rod4_mm` | Rod: depth of drop 4 | mm | 0 to 800 |
| `rod5_mm` | Rod: depth of drop 5 | mm | 0 to 800 |
| `thumb` | Thumb test |  | `fist` a fist goes in several cm, `thumb_easy` the thumb goes in several cm, easily, `thumb_push` the thumb goes in several cm with a push, `thumb_dent` the thumb only makes a dent, `nail` only the thumb nail marks it, `hard` not even the nail, `loose` it runs through the fingers |
| `ribbon_mm` | Ribbon between the fingers, longest | mm | 0 to 200 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T8 How stiff are the springs?: `T8_springs.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `kg1` * | Load 1 | kg | 0.1 to 4 |
| `kg2` * | Load 2 | kg | 0.1 to 4 |
| `kg3` * | Load 3 | kg | 0.1 to 4 |
| `kg4` | Load 4 | kg | 0.1 to 4 |
| `kg5` | Load 5 | kg | 0.1 to 4 |
| `kg6` | Load 6 | kg | 0.1 to 4 |
| `nr` * | Number of this try |  | 1 to 999 |
| `spring` * | Spring number (mark each with a dot of paint) |  | 1 to 9 |
| `way` * | This run |  | `up` from light to heavy, `down` from heavy to light |
| `free_mm` * | Length with nothing on it, hook to hook, outside | mm | 50 to 400 |
| `mm1` * | Length with load 1 | mm | 50 to 900 |
| `mm2` * | Length with load 2 | mm | 50 to 900 |
| `mm3` * | Length with load 3 | mm | 50 to 900 |
| `mm4` | Length with load 4 | mm | 50 to 900 |
| `mm5` | Length with load 5 | mm | 50 to 900 |
| `mm6` | Length with load 6 | mm | 50 to 900 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## T9 How strong is the soil? The stick test: `T9_stick.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `stick_mm` * | Stick: thickness | mm | 5 to 60 |
| `deep_mm` * | Stick: how deep in the ground | mm | 30 to 400 |
| `limit_kg` * | Your limit | kg | 1 to 40 |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` | Your own guess | kg | 0 to 100 |
| `peak_kg` * | Highest number on the scale | kg | 0 to 45 |
| `stopped_by` * | What ended the pull |  | `moved` the stick tipped over, `limit` it held, I stopped at the limit |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S1 Kitchen table test: which small anchor digs in?: `S1_table_test.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `material` * | What is in the tin? |  | `salt` table salt, `sand` dry sand, `sugar`, `rice` |
| `tin_l` * | Tin inside, length | cm | 5 to 300 |
| `tin_w` * | Tin inside, width | cm | 5 to 200 |
| `tin_d` * | Grains, how deep | cm | 1 to 50 |
| `friction_g` | Thread friction: the other cup when it sank, with 50 g in the first | g | 50 to 1000 |
| `shape` * | Which piece |  | `scoop`, `plough`, `plate`, `block` block with 50 g of coins, `small` small scoop, `flat` flat scoop |
| `extra` * | Weight on the line end |  | `none` nothing, `screw` small screw, 0.6 g |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess | g | 0 to 5000 |
| `cup_g` * | The full cup, cup included | g | 0 to 5000 |
| `how` | What did it do? |  | `dug` it dug in, `slid` it slid on top |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S2 Does one drill pull itself into the ground? By hand: `S2_drill_by_hand.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `part` | Which part of the test | | `first` the first three tries, `repeat` the drill again, what your door asks for |
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `wet` | The ground today |  | `dry`, `moist`, `soaked` soaking wet, `watered` watered by us, two evenings before |
| `dents` * | Dents on the thick end |  | `two` two: turn right, `one` one: turn left |
| `ground` * | Which ground |  | `bed` bed, just dug, `ordinary` ordinary ground: not dug, no thick grass |
| `turned` | Turned which way |  | `right` the way it bites, as the dents say, `wrong` the wrong way, on purpose |
| `push_g` * | Push of your hand | g | 20 to 1500 |
| `lean_deg` * | Drill against the ground, 0 is flat | deg | 0 to 90 |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess, how many go in | tries | 0 to 10 |
| `mm10` * | Depth after 10 turns | mm | 0 to 103 |
| `mm20` | Depth after 20 turns | mm | 0 to 103 |
| `mm40` | Depth after 40 turns | mm | 0 to 103 |
| `going` | Was it still going deeper? |  | `yes` yes, or it is all the way in, `no` no, it stopped or only digs a hole |
| `pull_kg` | Pulled there: the highest number | kg | 0 to 3.5 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S3 Three small screws by hand: do they hold what your rover needs?: `S3_small_screw.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `rover_kg` * | How heavy is your rover? |  | `2` 2 kg: press with 0.6 kg, `3` 3 kg: press with 0.9 kg, `5` 5 kg: press with 1.5 kg |
| `tip` * | Which point |  | `short` short point, `long` long point |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess | kg | 0 to 50 |
| `depth_cm` * | How deep it is: 10 cm minus the gap under the rim | cm | 0 to 15 |
| `stopped` * | Why it stopped |  | `in` all the way in, `stood` it did not go deeper, `hole` it only dug a hole |
| `peak_kg` * | Highest pull | kg | 0 to 20 |
| `ended` * | What ended the pull |  | `moved` it came out or moved, `limit` it held to the limit, I stopped, `snapped` the screw snapped |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S4 The winch, turned by hand, pulls the stuck cart: `S4_winch_rescue.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `kind` * | Which pull |  | `tied` 0. line tied to the cart itself, `floor` 1. on the floor, line to a table leg, `free` 2 to 6. wheels 2.5 cm in the sand, free, stick, `locked` older sheet: wheels locked, stick, `other` older sheet: wheels free, screw or scoop |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess | kg | 0 to 50 |
| `peak_kg` * | Highest pull | kg | 0 to 20 |
| `cart_cm` * | The cart moved | cm | 0 to 300 |
| `slip_cm` * | The anchor slipped | cm | 0 to 300 |
| `gave` * | What gave way? |  | `nothing`, `anchor` the anchor, `wheel` a wheel lifted, `line` the line, `part` a printed part, `hand` my hand |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S5 The first hour: how deep does the small screw go, and does it hold?: `S5_first_hour.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `soil_no` * | Soil number, the same number as in T7 |  | 1 to 99 |
| `soil_kind` * | Which soil |  | `bed_dug` dug bed: loose, dug not long ago, `loam_settled` settled soil: moist, not dug for months, `sand_dry` dry sand: runs through the fingers, `sand_damp` damp sand: a ball of it holds, `lawn_hard` hard lawn: firm, full of roots, `ground_dry` dry hard ground or gravel, `other` other, see note |
| `press_kg` * | Push of your hand | kg | 0.1 to 5 |
| `hole` * | Hole made first? |  | `no`, `yes` yes, with the rod |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess, how deep | cm | 0 to 15 |
| `depth_cm` * | How deep it went | cm | 0 to 11 |
| `line` * | The line |  | `loose` still loose, `wound` wound up |
| `turning_g` * | Turning force at the end of the key | g | 0 to 5000 |
| `key` * | The key |  | `off` slid off by itself, `stuck` |
| `peak_kg` * | Highest pull | kg | 0 to 20 |
| `ended` * | What ended the pull |  | `moved` it came out or moved, `limit` it held 3 kg, I stopped, `snapped` the screw snapped |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S6 Ten drops with the small scoop: does the nose come down first?: `S6_scoop_drops.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `ground` * | Which ground |  | `sand` dry sand, `loose` soil, loosened 5 cm deep |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess, how many of 10 | drops | 0 to 10 |
| `nose` * | Nose on the ground, its screws up or sideways? |  | `yes`, `no` |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S7 Wheel test at the table: blocked or turning?: `S7_wheel_test.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `material` * | What is in the tin? |  | `salt` table salt, `sand` dry sand, `sugar`, `rice` |
| `friction_g` | Thread friction: the other cup when it sank, with 50 g in the first | g | 50 to 1000 |
| `wheels` * | The wheels |  | `blocked` blocked, wires in, `turning` turning, wires out |
| `round` * | Round |  | 1 to 99 |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess | g | 0 to 5000 |
| `cup_g` * | The full cup, cup included | g | 5 to 1000 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S8 Ribs on the wheels: does the cart come farther?: `S8_ribs.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `wheels` * | The wheels |  | `smooth`, `ribs` with ribs |
| `round` * | Pair |  | 1 to 99 |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess | cm | 0 to 50 |
| `way_cm` * | How far the axle came | cm | 0 to 100 |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

## S9 Does the small scoop bite?: `S9_small_scoop_bites.csv`

| Column | What | Unit | Allowed |
|---|---|---|---|
| `date` * | Date |  | 2026-12-28 |
| `place` | Place |  | words |
| `material` * | What is in the tin? |  | `salt` table salt, `sand` dry sand, `sugar` |
| `start` * | How it starts |  | `air30` A. dropped from 30 cm, `hand` B. laid down by hand, `coins` C. by hand, 8 g of coins on top, `coins30` E. dropped from 30 cm with the coins, only if A failed, `air100` dropped from 1 m, not asked any more |
| `nr` * | Number of this try |  | 1 to 999 |
| `guess` * | Your own guess, how many of 10 | bites | 0 to 10 |
| `bite` * | Bitten? |  | `yes` yes: mark under 1 cm, stands still, not on its hoop, `upside` no: it lies on its hoop, `slid` no: it slid, still creeps, or in doubt |
| `film` | Name of the film or photo, only the name |  | words |
| `note` | Note |  | words |
| `left_out` | Leave this try out of the sums? |  | `no`, `yes` |
| `why_left_out` | Why left out |  | words |
| `spoiled_when` | Marked as spoiled before or after the number was seen, the page writes this by itself |  | leave empty |
| `odd_ok` | Strange number, looked at twice, the page writes this by itself |  | leave empty |
| `row_id` | the page writes this by itself |  | leave empty |
| `who` | Initials of who typed it in |  | words |
| `entered` | Day and time of typing in, the page writes this by itself |  | leave empty |
| `asked` | What the page had asked for (spot, load, line), the page writes this by itself |  | leave empty |
| `changed` | What was put right later, with the old value, the page writes this by itself |  | leave empty |

A star means: this cell has to be filled.
