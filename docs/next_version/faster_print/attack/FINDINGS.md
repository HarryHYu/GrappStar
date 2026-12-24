# Attack on the print files, 24 December 2026

27 files, read from the 3MF itself (`attack.py`, `push.py`) and sliced by the real Bambu Studio 02.09.02.65. All CALCULATED, nothing printed.

**Good in every file:** closed meshes, one body per part, everything stands on z 0, no part starts in the air, inside the 256 x 256 x 260 mm, brims never touch another part, no supports needed. Longest bridge 26 mm (deck tiles); the maker of PLA Basic allows 30.

## Repaired

| What | Repair |
|---|---|
| **My own first black piece had the old rib, too wide for the real bearing.** It would have failed the fit and cost a dried roll and a day | made again from the new fit test, `black/make_first_piece.py` |
| Garden plate, long screw plate and both drill end plates held **no settings**. Opened like that, layers and infill are whatever the program has set | `settings_inside.py`, called at the end of their generators; every setting is now inside, solid |
| Garden sheet asked for 15 % grid, the page TODAY for 100 % | the file is solid, the sheet names 15 % only as the faster way |
| Long screw plate: sheet said 1.8 h, Bambu Studio says 2.2 h | corrected |

## Not repaired, for the owner of the folder

| Worst first | File | Finding |
|---|---|---|
| 1 | long screw plate | **do not print.** 19 cm high on a thin core: 3 N at the nozzle moves the top by 10 mm. The sheet now says so. Lying screws as in the set before kit are the better way |
| 2 | page TODAY_2 | says "10 h 40 and 364 g ... another number: do not print" and "seven parts". The file says 10 h 48, 366 g and holds nine parts (two small keys). He would stop for nothing |
| 3 | small dart plate, two files | no settings inside; the sheet names neither the layers nor the walls. The soft rings are 0.4 mm thick: two layers only at 0.2. The key on the main branch is older than the one on the round 11 branch |
| 4 | black file 5 | the brim ends 1.4 mm from the edge of the bed; the project's own rule is 3. Bambu Studio accepts it |
| 5 | drill ends with the real hub | four drills 88 to 98 mm high on 49 mm2 each, only the brim holds them, the thin one moves 1.1 mm at the top. Not needed now |
| 6 | soft dart parts | the same file name twice: the one in `kedge/pack_v37` has no settings and sits in the corner of the bed. Use the one in `ready` |
| 7 | white card | no settings inside. The program's normal ones are right, only the colour matters |

## Second round: nine more files, evening of 24 December 2026

**Good in all nine:** closed solids, on the bed, inside the printer, no supports needed, no part starts in the air except the barbs below. Minutes and grams by the real Bambu Studio.

| File | Time, plastic | Finding |
|---|---|---|
| wheels and scoops on one plate (`wheel_test`) | was 3.2 h, 79 g, now 3.4 h, 82 g | settings inside. **Repaired:** a thin post beside the plough's arm, held by three little bridges that snap off, brings the 4.7 mm below down to 0.5 (beam sum). The plough's own shape is unchanged. A wider foot would not help, the arm itself bends. **The narrow plough is the weak piece:** 80 mm high on a foot of 5 x 28 mm, its last 40 mm are a stick of 3 x 4.5 mm. 3 N at the nozzle move its top by **4.7 mm**. Small scoop 1.1, scoop 0.9, flat scoop 0.6 mm |
| the scoops alone (`table_test`) | now 1.6 h, 32 g | the same seven pieces, the same post |
| test cart, deck | 3.6 h, 136 g | good. Wide, flat and solid without a brim: look at the corners in the first hour |
| test cart, wheels | 4.4 h, 165 g | good. Weakest place is the thin wheel rim, factor 1.7 when two wheels take all, as its own sums say |
| guide for the drill (`drill_bite/guide`) | 1.4 h, 39 g | had no settings, now inside. Shape good: top moves 0.1 mm. The hollow in the rod is closed on purpose |
| winch rescue | 1.9 h, 55 g | good. Crank handle stands up, so it bends across its layers: 2.3 MPa of 15 allowed at 28 N |
| Moon and Mars table test | 4.3 h, 99 g | had no settings, now inside. The sheet says 5 h 11 and 103 g, from another program. Thin screw: top moves 1.9 mm |
| drop test | 3.1 h, 104 g | had no settings, now inside. **Spike with barbs:** the eight tips start as loose specks and join the spike only above 1.5 mm, Bambu Studio warns. Only the brim holds them |
| weekend test (replaced) | 12 h, 381 g | had no settings, now inside |
| line tray for the first hour (light launcher) | 0.7 h, 26 g | good shape. It is an STL, so **no settings can be inside**: it needs a 3MF |

**One plate or two?** The plate with wheels and scoops replaces the plate with the scoops alone: the seven pieces are the same and keep 100 % inside, only the cart is printed light. 

**Worth printing first:** wheels and scoops on one plate (one evening on the kitchen table, for the number that every sum of the stuck rover hangs on), then the guide for the drill (the same push for every try). Not yet: the test cart (8 h, only for a day on sand), winch rescue (needs the winch and the cart), drop test, weekend test.

**Rule for everybody:** `docs/build/test_settings_inside.py` opens every print file that a sheet names and fails when no settings are inside. `settings_inside_old.txt` lists the old ones; it may only get shorter.

## Older files that now have their settings

54 files, `old_files.py`, results in `old_files.json`: dart round 10, class pack, sled clamp, drill ends, plug key, the launcher's step files and the launcher's plates. The text of every shape is the same before and after (hash). Real Bambu Studio: every solid part comes out solid, everything inside the bed. 50 pass the project's strict check. The other four:

| File | Remark | Why it may stay |
|---|---|---|
| dart fit test | three ledges of the small hook get no support | 2.5 mm deep, 4 mm above the plate. Look at them, do not worry |
| dart test build, strong black parts | one place in a drill leg gets no support | the dart's own table names these small inner ledges, the printer spans them. Both still wait |
| launcher fit test, PLA | the strap's brim is 83 % there, the rule says 85 | the brim of its neighbour lies in the rest |

Two notes. Under the dart's frame only 30 % of the brim is there, because the supports stand in its place. And the papers of the dart name times and grams from another slicing program: 9 h 20 and 145 g, Bambu Studio says 6 h 47 and 128 g. That is within or just over the quarter that the student may be off: 27 % in time.

## How far the top moves when the nozzle pushes with 3 N

Long screws 9.9 mm, thin drill end 1.0 to 1.1, other drill ends 0.3 to 0.7, small scoop 0.6, dart drill on the garden plate 0.6, middle scoop 0.4. Launcher parts at most 0.11.

## Direction of the layers

Sticks, screws and scoops that stand upright are pulled across their layers, the weak way. Their sheets already count with that (stop at the number on the piece, nail in the dart's drill, scoops never thrown). The set before screws lie flat: layers run along the pull. Launcher: not calculated again, see the weight study.

**Thin places under 0.8 mm:** thread edges of the set before screws, edges of the scoops, the drill hubs, small places on the front rail and the sled. I looked at their size, not at the load on each. Small keys stand on 23 mm2 each, with 8 mm of brim.

**Not checked:** a real print, the window of the program (what it shows when a file without settings is opened), glue and dirt on the plate.
