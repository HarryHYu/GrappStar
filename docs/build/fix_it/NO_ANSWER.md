# Faults for which our papers have no answer

Found while writing `fix_it.html`. On each of these the page says so and ends with: stop, photo, ask. The word in brackets is the page (`fix_it.html#word`).

## No answer, or only half of one

| Fault | What our papers say | What is missing |
|---|---|---|
| Launcher: the sled flies too early or by itself (`le6`) | "a worn part could let go early", make it safe | **the most important one:** no list of reasons, no test to find the reason |
| Dart battery warm although nothing runs (`sb5`) | since 24 December: out with it at once, onto concrete | how warm is allowed, how to take a warm cell out safely |
| Launcher: the sled hangs on the tight rope (`ld_cut`) | cut the rope between drum and rail from behind | whether the red bar is out at that moment: the report says only "front clear, plug out". The page takes it out last, as in the emergency card. **Please confirm** |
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
| Slope of more than 6 degrees (`gu2n`) | a rule in the program 4.7 is the reason | a new program is needed |
| Soft nose never clicks (`mn1`) | letter F of the fit test | a repair |

## Places where our papers contradict each other or the program

1. **Repaired:** the short commands (`cal seated`, `set springs 0`) were refused by the console of the rover computer. It takes them now, a wrong command gets the right spelling, and a test runs every printed command through the console and through the real launcher program (`jetson/tests/test_paper_commands.py`).
2. **Repaired:** the old distances in `firmware/base/BENCH_TEST.md`, part 2 C.
3. **Still wrong on the building sheet and the emergency card:** the last page of the motor sheet lets you bring the handle up again; then the drum is mostly still locked at the shot (`docs/review/attack_launcher/ATTACK_LAUNCHER_2.md`, section 2, on the branch `helper/attack-launcher`). And "never cut a tight rope" needs its one exception. This page already says it the new way, so **page and printed sheet differ until the sheet is new**.
4. `testkit/protocols/T3_righting.md` asks for a slope of a hand's width on half a metre, about 10 degrees. There the present program fails about every second time (simulated).
5. The dart's wiring cheat sheet (PDF) says that the pad SLP may stay empty. The wiring sheet says that both SLP wires are fitted.

## What could not be checked

Nothing here was tried on a real dart or launcher: none is finished. The page was tested in Chromium at 360 and 320 px, not on a real iPhone or Android phone. The file preview of a phone may not run the page: open it in a browser.
