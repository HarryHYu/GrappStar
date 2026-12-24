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
| Slope of more than 20 degrees (`gu2n`) | with program 4.8 up to 15 degrees works in the simulation, steeper the dart slides or rolls away | nothing for this version |
| Soft nose never clicks (`mn1`) | letter F of the fit test | a repair |

## Small tests: the twelve gaps of 24 December

**Answered by the new garden sheet:** two people read two numbers (`sp_two`: the reader without the form decides), rain in the middle of a round (`sp_rain`: whole round again another day, new number, new sheet).

**Answered by us, calculated or judged, never tried.** The page says so in each case.

| Fault | Our answer | Where it comes from |
|---|---|---|
| Cord slips off (`sp_cord`) | write "slipped", whole round again, both rounds to the reader | the rule of the garden sheet for "broke, stopped or a stone", carried over. The sheet does not name this case |
| Drill skates (`sd4y`) | 0 mm, and "skated" beside it | the phone page: "Not in at all is 0" |
| Thread full of soil (`sd_cl`) | clean before every try; full while turning counts | a full thread is a smooth rod; the real dart is not cleaned either |
| Salt cakes (`st_salt`) | new packet, or dry it in the oven at 100 degrees | salt takes water from air of more than about 75 % humidity (general knowledge) |
| Small cart tips (`st_carty`) | coins off the middle, or crooked wheels | thread x (5 + r) = 185 g x 50 mm, eye 5 mm over the axles, soil pushes back r = 10 mm under them (a guess), on the table r = 20. Thread 617 g and 370 g, times 1.3 for the guide = 800 and 480 g in the cup |
| Locking pin (`ss_l2n`) | 2 to 3 mm at the rim is normal; scrape, swap, or tie the wheel | `test_cart/README.md`: 6 times enough at 70 N on one wheel |
| Rim sticks hard (`sr_brim`) | score it with a knife, bend it off | our print file: gap 0.1 mm, layer 0.2 mm |
| First layer of plain PLA (`sr_lay2`) | plate 55, nozzle 220, first layer 0.2 mm | settings inside `GARDEN_PULL_TEST_plate_PLA.3mf` |

**Nobody knows.** The page says: stop, write to the chat, and names three things to note and photograph.

| Fault | What is missing |
|---|---|
| Screw turns on the spot in soft ground (`sp_t4`, `fs_sp`) | why. Our guess: the soil in the thread turns along. Decided: it is a result and counts |
| One red lamp on the small board (`ee_red`) | what the lamp means. No paper of ours names it, the page says so |
| How far the luggage scale goes (`ss_max`) | nobody has read its label |
| Launcher loaded and a loop of rope hangs over the drum's rim (`L9_f`) | if it may be shot like that. The sheets only say: lay the loop back by hand before winding in, plug out. Decided: no shot, no hand, ask for help |

## Places where our papers contradict each other or the program

1. **Repaired:** the short commands (`cal seated`, `set springs 0`) were refused by the console of the rover computer. It takes them now, a wrong command gets the right spelling, and a test runs every printed command through the console and through the real launcher program (`jetson/tests/test_paper_commands.py`).
2. **Repaired:** the old distances in `firmware/base/BENCH_TEST.md`, part 2 C.
3. **Repaired:** the red bar comes out before a tight rope is cut, and stays in when the cross piece leans on it (then nobody cuts). Page, emergency card (box 4 B) and motor sheet (step 2) now say the same.
4. The dart's wiring cheat sheet (PDF) says that the pad SLP may stay empty. The wiring sheet says that both SLP wires are fitted.

## What could not be checked

The words on the page were compared with the sheets of 24 December 2026. Nothing here was tried on a real dart or launcher: none is finished. The page was tested in Chromium at 360 and 320 px, not on a real iPhone or Android phone. The file preview of a phone may not run the page: open it in a browser.
