# Faults for which our papers have no answer

Found while writing `fix_it.html`. On each of these the page says so and ends with: stop, photo, ask. The word in brackets is the page (`fix_it.html#word`).

## No answer, or only half of one

| Fault | What our papers say | What is missing |
|---|---|---|
| Launcher: the sled flies too early or by itself (`le6`) | "a worn part could let go early", make it safe | **the most important one:** no list of reasons, no test to find the reason |
| Dart battery warm although nothing runs (`sb5`) | since 24 December: out with it at once, onto concrete | how warm is allowed, how to take a warm cell out safely |
| Launcher: the sled hangs on the tight rope and its cross piece leans on the red bar (`ld_cut`) | bar out before the cut, but never pull a bar that something leans on | a way out. The page says: nobody pulls, nobody cuts, everybody back, ask |
| Launcher: a gear jumps a tooth (`gj1`) | "stop and send a photo" | why, and how to set the gears after it |
| Black strong plastic: threads (`pb3n`) | dry the roll, hardened nozzle, the maker's settings | nothing about threads, no temperatures, no speeds |
| A corner lifts while it prints (`pl_brim`) | rim of 8 mm, wash the plate | temperature of the plate, when to stop the print |
| A drill runs in a circle or is bent (`mw4`) | nothing | how much is allowed, how to straighten or change it |
| Arm or drill motor sits too loose (`f_arm_l`, `f_dm_l`, `mw3`) | "write it down" | a repair |
| Screw does not bite in plain plastic (`pk3`) | "stop, send a photo" | a repair |
| Small round cell charger shows red (`c1y`) | nothing about its lights | what its lights mean |
| Big charger shows another message than "connection break" (`c32y`) | only that one message | the list of its messages |
| Launcher's motor driver or small computer broken (`bf2y`, `bm6`, `bu3n`) | "change or check it" | no spare is named |
| Current sensor or motion sensor broken (`di7`, `db7`) | one of each | no spare is named |
| Rover computer does not start (`j1y`) | plug, fuse, plus in the middle | is 12 volts allowed? The label has never been read |
| Video sender: channel and power (`sh3`, `j6y`) | "see its manual" | which button, which light |
| Dart stuck in the ground (`g_dig`) | "dig it out" | how, without hurting drills and arms |
| Rope caught on a stone or root (`gr2`) | never cut a tight rope | the rest |
| Hard dry ground (`gb3n`) | no value, the drills do not bite | nothing for this version |
| Launcher: nothing flew a second time, motor works, rope soft (`ld_shoot`) | sheet: go on with step 5, the hand crank | whether the rope has to be felt again before that. The page stops there and asks |
| Slope of more than 20 degrees (`gu2n`) | with program 4.8 up to 15 degrees works in the simulation, steeper the dart slides or rolls away | nothing for this version |
| Soft nose never clicks (`mn1`) | letter F of the fit test | a repair |

## Small tests: no answer yet, and who could give it

| Fault | What our papers say | What is missing | Owner (paper) |
|---|---|---|---|
| Thread of the drill full of soil (`sd_cl`) | take out and clean, 0.7 minutes | does a try count when the thread was full, clean between tries? | `drill_bite/BITE_TEST.md` |
| Drill skates away (`sd4y`) | yes, no, or only the mm | is "skated" written as 0 or as its own word? | `drill_bite/BITE_TEST.md` |
| Screw turns on the spot in soft ground (`sp_t4`) | turn clockwise, never back | why, and what to do. The words "the piece turns with the driver" stand in no paper | `anchor_tests/GARDEN_PULL_TEST.md` |
| Cord slips off the piece (`sp_cord`) | the wheel sheet: something went wrong, whole round again | the same sentence on the garden sheet, and a fifth word beside out, limit, stone, broke | `anchor_tests/GARDEN_PULL_TEST.md`, `test_days/GARDEN_DAY.md` |
| Two people read two numbers (`sp_two`) | somebody who did not watch reads the film | which number counts, and from what difference on a third person reads | `docs/report/paper/ONE_MORNING.md` |
| Rain in the middle of a round (`sp_rain`) | stop the day, it is a new soil | may another day go on with the same form and round numbers? | `docs/report/paper/ONE_MORNING.md` |
| Salt cakes (`st_salt`) | stir down to the bottom; damp air | how to dry salt | `table_test/TABLE_TEST.md` |
| Small cart in the salt tips or stands crooked (`st_carty`) | nothing about tipping | what to change, and does the pull count | `wheel_test/WHEEL_TEST.md` |
| Locking pin does not hold (`ss_l2n`) | "a locked wheel wiggles a little" | what a broken or worn pin looks like, a spare | `test_cart/BUILD_SHEET.md` |
| Luggage scale ends before 15 kg (`ss_max`) | stop numbers only | how far our scale goes | `test_days/SAND_DAY_PLAN.md` |
| Rim (brim) sticks very hard (`sr_brim`) | "cut off the brim" | how, with which tool, without a cut in the hand | `faster_print/PRINT_THESE_NEXT.pdf` |
| First layer of plain PLA (`sr_lay2`) | bad signs only for the black plastic | the same list for PLA, plate temperature | `faster_print` |

## Places where our papers contradict each other or the program

1. **Repaired:** the short commands (`cal seated`, `set springs 0`) were refused by the console of the rover computer. It takes them now, a wrong command gets the right spelling, and a test runs every printed command through the console and through the real launcher program (`jetson/tests/test_paper_commands.py`).
2. **Repaired:** the old distances in `firmware/base/BENCH_TEST.md`, part 2 C.
3. **Repaired:** the red bar comes out before a tight rope is cut, and stays in when the cross piece leans on it (then nobody cuts). Page, emergency card (box 4 B) and motor sheet (step 2) now say the same.
4. The dart's wiring cheat sheet (PDF) says that the pad SLP may stay empty. The wiring sheet says that both SLP wires are fitted.

## What could not be checked

The words on the page were compared with the sheets of 24 December 2026. Nothing here was tried on a real dart or launcher: none is finished. The page was tested in Chromium at 360 and 320 px, not on a real iPhone or Android phone. The file preview of a phone may not run the page: open it in a browser.
