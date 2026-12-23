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

## How far the top moves when the nozzle pushes with 3 N

Long screws 9.9 mm, thin drill end 1.0 to 1.1, other drill ends 0.3 to 0.7, small scoop 0.6, dart drill on the garden plate 0.6, middle scoop 0.4. Launcher parts at most 0.11.

## Direction of the layers

Sticks, screws and scoops that stand upright are pulled across their layers, the weak way. Their sheets already count with that (stop at the number on the piece, nail in the dart's drill, scoops never thrown). The set before screws lie flat: layers run along the pull. Launcher: not calculated again, see the weight study.

**Thin places under 0.8 mm:** thread edges of the set before screws, edges of the scoops, the drill hubs, small places on the front rail and the sled. I looked at their size, not at the load on each. Small keys stand on 23 mm2 each, with 8 mm of brim.

**Not checked:** a real print, the window of the program (what it shows when a file without settings is opened), glue and dirt on the plate.
