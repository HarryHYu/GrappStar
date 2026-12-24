# docs/student as one pile, 24 December to 23 January, for Conrad and for only Diamond

Read: the thin folder, the one more page, the covers, the schedule sheets and the test sheets of envelopes 1 to 3
(envelopes 4 to 6 open after 15 January or later: searched for the topics below, not read page by page).
The calendar page on claude.ai that the sheets point to was not opened.

## Repaired on this branch

Commit eeef8f20 (all 305 sheet checks pass):

| Was | Is | Right because |
|---|---|---|
| card: "Drill by hand: push 1 kg, **no pulling**" against sheet 6 and thin p4 "Stop at **3 kg**" | "push 1 kg, pull out 3 kg" | PULL_IT_THERE is newer |
| Three doors, plans: "Spares for the garden, **2.2 h**" against garden sheets "01a again, **2.9 h**" | 2.9 h | the garden sheets name the file |
| plans: "DRILL_ENDS_1_with_knob_PLA.3mf" against thin "12, four drill ends" | both names | the student has the zip |
| envelope 2: "The small scoop digs in: print" against thin p9 "drops come **before** the big scoop" | "digs in and passes its drops" | drop rule is newer |

Commit dac90c98, **take it together with the thin folder's change** (test_thin fails until then):

| Was | Is | Right because |
|---|---|---|
| sand sheets, plans, envelope 2: "middle_scoop_PLA ... **file both front edges**" | middle_scoop_sharp_PLA (folder scoop_edge), 4.4 h, 118 g, no filing | scoop_edge/EDGE.md is newer |

## Still disagreeing, worst first

For the **thin folder** (docs/build/thin, helper/attack-beginner and helper/attack-dart):

1. Only Diamond p1 and SAND_DAY: thin says "At home: **file both front edges** and the tip thin from below" and "**middle_scoop_PLA** (folder one_scoop)"; the sand sheets now say "middle_scoop_sharp_PLA... **No filing**". Right: the sharp file. In pages.py also read `(middle_scoop_sharp_PLA.3mf, folder scoop_edge) 4.4 h` for jscoop.
2. Only Diamond, second sand morning: "After five rounds stop" and no ribs; SAND_DAY_PLAN: "**ribs in place of the winch on morning 2**", cart ring 4.0 h, 8 screws to print before. Right: with ribs. The page names neither the print nor the screws.
3. Thin p8: "**The answer comes after round 12**, not earlier" and nothing after; garden sheet 8: "Under half way... **8 more rounds on another day, rounds 41 to 48**". Right: sheet 8.
4. Thin p7: "Cord off first, then **dig the stick out** or turn the screw back"; sheet 8: "Stick: **push the head round in a circle**... then lift straight up... never twist". Right: sheet 8.
5. Thin p9, small scoop drops: "**File the front edge** as thin as you can"; EDGE.md: print small_scoop_sharp_PLA (42 min) "for the drop test in the tray". EDGE also says the table test keeps the old scoop, so ask its team which the drops mean.
6. Thin p1 and p10: "Clean the dart", never the sheet Take the supports off (envelope 3, sheet 10), which is meant to come first. Add "read sheet 10 of envelope 3 first".
7. Thin p6, rod test: "a long nail about 4 mm... rings 30 and 60 mm"; envelope 2 sheet 5: "a steel rod **8 mm**... 30, 60 and **100 mm**", the nail only if there is none. Right: sheet 5, or say that the thin folder is the short way.

For the **today page** (helper/fix-it) and the thin folder:

8. TODAY: "Next: the same file once more, spares. **Then 02_small_screw_and_key**"; plans: "key test, 50 min" after the door; thin p1 print column: **02 is never printed**, spares only on 27 December. Which is meant is not clear to me.

## Screws

Cart 4 (BUILD_SHEET) plus rib rings 8 = 12. SAND_DAY_PLAN and RIB_RING handle it: "From the bags of dart (only 5) and launcher... Fewer than 8: no ribs". Nobody knows whether the student has them: "Have it?" says "M3 x 8. You need 62, but only 7 for the winch" and names neither the cart nor the rings. The thin folder and the one more page name none of the 12.
