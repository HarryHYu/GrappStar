# Replacement sentences

**Status 23 Dec, 22:15 UTC: done, do not apply again.** The guides got most of these from another agent (dart-v1 5635e8e), the missing ones from this branch. Not in: the line for the test day card (`docs/safety/TEST_DAY_CARD.md`), the card would run onto a second page.

For the owner of each file. Line numbers are those of commit 4f822de. Every OLD text was found exactly once by `replace_texts.py`;
`python docs/review/attack_wiring/replace_texts.py --apply` puts all of them in. Afterwards rebuild the papers (`make_electronics.py`, `make_guide.py`, the run sheet
and the picture sheet), because their PDF files are made from these texts. I changed none of these files.

## Finding 1: the ON plug and the charge socket

**`docs/build/ELECTRONICS_BUILD.md`, line 221**

OLD
```text
| JST-XH 2-pin socket + shorting plug; JST-XH 3-pin socket | 1 each | the shorting plug is the ON switch |
```
NEW
```text
| JST-XH 2-pin socket + shorting plug in its printed key; JST-XH 3-pin socket | 1 each | the shorting plug is the ON switch. Never use it without its key (`docs/review/attack_wiring/plug_key/FIX_SHEET.pdf`): alone it can go into the 3-pin charge socket and short a bare cell |
```

**`docs/build/ELECTRONICS_BUILD.md`, line 470**

OLD
```text
  no beep between any two. Loop pin 1 to pin 2: no beep with the shorting plug out, beep with it in. **Then the shorting
  plug stays OUT.**
```
NEW
```text
  no beep between any two. Loop pin 1 to pin 2: no beep with the shorting plug out, beep with it in.
- Check (only now, while NO cell is in): try to push the ON plug in its key into the 3-pin socket, upright, turned over, and one pin higher or lower. **It must stop
  before the plug enters.** If it enters, no cell goes in until that is solved. **Then the shorting plug stays OUT and tape goes over the 3-pin socket.**
```

**`docs/build/ELECTRONICS_BUILD.md`, line 723**

OLD
```text
then the clips. Cover the charge socket (a piece of
   tape): its pins are the bare cells with no fuse.
```
NEW
```text
then the clips. At once put tape over the charge socket,
   or the ON plug's key in: its pins are the bare cells with no fuse.
```

**`firmware/dart/WIRING.md`, line 91**

OLD
```text
- 3-pin charge socket at the tail face, right: bench only, its pins are the bare cells.
```
NEW
```text
- 3-pin charge socket at the tail face, right: bench only, its pins are the bare cells. **The ON plug must never go in there: it would short a cell, and neither
  the BMS nor a fuse is in that path.** Use the ON plug only in its printed key. Whenever the key is out, tape or the charge lead is on this socket.
```

**`kedge/runsheet37.py`, line 83**

OLD
```text
["power loop plug", "the plug for the 2-pin socket: the ON switch",
```
NEW
```text
["power loop plug", "the plug for the 2-pin socket, in its printed key: the ON switch. Never into the 3-pin socket",
```

**`kedge/runsheet37.py`, line 209**

OLD
```text
until then hold a socket with two fingers when you pull its plug.",
```
NEW
```text
until then hold a socket with two fingers when you pull its plug. NOW, with no cell in the dart, try to push the ON plug in its key into the 3-pin socket, also turned over: it must stop before it enters. If it goes in, stop and ask: with cells in, that would short a cell and can start a fire.",
```

**`kedge/buildsheet37.py`, line 217**

OLD
```text
until 1 mm still stands out."),
```
NEW
```text
until 1 mm still stands out. **Now, with no battery cell in, try the ON plug's key the wrong way round: it must not go into the wide socket.**"),
```

**`docs/safety/BATTERY_CARD.md`, line 9**

OLD
```text
the same. The dart's power plug is OUT |
```
NEW
```text
the same. The dart's power plug is OUT. **The power plug never goes into the wide charge socket** |
```

**`docs/safety/BATTERY_CARD.md`, line 13**

OLD
```text
| about half full, power plug out |
```
NEW
```text
| about half full, power plug out, tape over the wide charge socket |
```

**`docs/build/src/02_safety.md`, line 23**

OLD
```text
Look the cells over after a hard landing; a dented cell is scrapped.
```
NEW
```text
Look the cells over after a hard landing; a dented cell is scrapped.
- The dart's ON plug (2 pins) never goes into the charge socket (3 pins): that shorts a bare cell, without any fuse. Use it only in its printed key, and keep the
  charge socket covered.
```

## Finding 2: the strip between the cells

**`docs/build/ELECTRONICS_BUILD.md`, line 220**

OLD
```text
| wraps intact (one was re-taped), each 3.0 to 4.2 V
```
NEW
```text
| wraps intact (one was re-taped); **two layers of Kapton as a ring round the button of each cell before it goes in** (template: `docs/review/attack_wiring/plug_key/FIX_SHEET.pdf`), each 3.0 to 4.2 V
```

**`docs/build/ELECTRONICS_BUILD.md`, line 536**

OLD
```text
3. Cell 1 from above, flat base forward against the spring, then the thin strip
```
NEW
```text
3. Both cells have their Kapton ring round the button, and the strip's tab has its Kapton sleeve: the can's rim round the button is MINUS, 0.7 mm from the strip and from the
   rear plate, and a touch shorts the cell. No ring: stop here.
   Cell 1 from above, flat base forward against the spring, then the thin strip
```

**`docs/build/ELECTRONICS_BUILD.md`, line 542**

OLD
```text
A cell the wrong way round shows here, while you can still reach it.
```
NEW
```text
A cell the wrong way round shows here, while you can still reach it.
- Check (hand): wait 5 minutes. Both cells are still cold. Warm: take them out at once, lay them outside on concrete.
```

**`kedge/runsheet37.py`, line 213**

OLD
```text
Lay wires 3 and 4 aside. Cell 1 from above, base to the front spring;
```
NEW
```text
Lay wires 3 and 4 aside. FIRST the brown heat proof tape: two rings round the button of each cell, a sleeve round the strip's tab (fix sheet, 1:1 template). The rim round the button is MINUS; if the strip or the rear plate touches it, the cell is shorted. Cell 1 from above, base to the front spring;
```

**`kedge/buildsheet37.py`, line 222**

OLD
```text
**7:** cell 1 (front), flat end to the spring.
```
NEW
```text
**First:** the tape rings round the buttons and the tape round the strip's tab (fix sheet). Without them a cell can short and burn. **7:** cell 1 (front), flat end to the spring.
```

**`kedge/wireguide37.py`, line 796**

OLD
```text
"Cell 1 from above: <b>flat end against the spring</b> at the front.",
```
NEW
```text
"<b>First the brown tape:</b> two rings round the button of each cell, a sleeve round the strip's tab (fix sheet). The rim round the button is minus: if the strip touches it, the cell is shorted.", "Cell 1 from above: <b>flat end against the spring</b> at the front.",
```

**`firmware/dart/BENCH_TEST.md`, line 92**

OLD
```text
5. **A bump must not switch it off** (on the dart's own cells, open dart, motors idle).
```
NEW
```text
5. **A bump must not switch it off** (on the dart's own cells, open dart, motors idle; only with the tape rings on both cells and the tape on the strip's tab, look first).
```

## Finding 3: the minus screw of the big motor driver

**`docs/build/ELECTRONICS_BUILD.md`, line 908**

OLD
```text
- Check (beep): ESP32 GND to BTS7960 GND, hole board GND and B- all beep (common ground).
```
NEW
```text
- Check (beep): ESP32 GND to BTS7960 GND, hole board GND and B- all beep (common ground).
- Check (beep), **USB cable OUT**: B- to the minus contact in lead #2's open yellow plug. With USB in the rover's computer this beeps even when the thick black wire is off.
```

**`docs/build/ELECTRONICS_BUILD.md`, line 921**

OLD
```text
- No wire may cross a gear, the drum or the way of the carriage.
```
NEW
```text
- Check (volts, in the first short motor run, a hand on the yellow plug's string): screw B- to the battery's minus: under 0.1 V. More: a bad screw or plug. Stop, or the motor's
  current goes through the USB cable and both computers.
- No wire may cross a gear, the drum or the way of the carriage.
```

**`docs/build/SYSTEM_ELECTRICAL.md`, line 43**

OLD
```text
Keep the B- screw tight (tug test) and never
  run the wiper with B- disconnected.
```
NEW
```text
Keep the B- screw tight (tug test) and never
  run the wiper with B- disconnected. The 10 A fuse does not help: it is in the plus wire. Test B- with the USB cable OUT, else the meter beeps through the Jetson.
```

## Finding 4: wire lengths of round 10

**`docs/build/make_electronics.py`, line 20**

OLD
```text
CUTS = os.path.join(ROOT, "kedge", "pack_v37", "wire_cut_list.csv")
```
NEW
```text
CUTS = os.path.join(ROOT, "kedge", "pack_v38", "wire_cut_list.csv")
```

**`docs/build/ELECTRONICS_BUILD.md`, line 24**

OLD
```text
| Dart wire list (numbers, colours, lengths, routes) | `kedge/pack_v37/wire_cut_list.csv` |
```
NEW
```text
| Dart wire list (numbers, colours, lengths, routes) | `kedge/pack_v38/wire_cut_list.csv` (round 10) |
```

**`docs/build/ELECTRONICS_BUILD.md`, line 278**

OLD
```text
Pad to pad, from `kedge/pack_v37/wire_cut_list.csv`: 48 wires.
```
NEW
```text
Pad to pad, from `kedge/pack_v38/wire_cut_list.csv` (round 10; wires 9, 10, 13 and 14 are 5 to 15 mm longer than in the v37 list): 48 wires.
```

**`firmware/dart/WIRING.md`, line 4**

OLD
```text
The wire list is `kedge/pack_v37/wire_cut_list.csv`: 48 wires,
```
NEW
```text
The wire list is `kedge/pack_v38/wire_cut_list.csv` (round 10): 48 wires,
```

**`docs/build/make_guide.py`, line 723**

OLD
```text
`kedge/pack_v37/wire_cut_list.csv`. LEFT = your left
```
NEW
```text
`kedge/pack_v38/wire_cut_list.csv`. LEFT = your left
```

## Findings 5 to 12

**`docs/build/ELECTRONICS_BUILD.md`, line 537**

OLD
```text
Lay 3, 4, 6 and 8 back on top of the cells, along the walls, flat: the lower deck slides in right over them.
```
NEW
```text
Lay 3, 4, 6 and 8 back on top of the cells, along the walls, flat, not crossing each other, and put one layer of Kapton over them: the lower deck slides in right over them, and 3, 4 and 6 have no fuse. Feel the deck's underside first: no solder spike. Slide it, never force it.
```

**`docs/build/ELECTRONICS_BUILD.md`, line 172**

OLD
```text
in series with the load; move the red lead back to V afterwards |
```
NEW
```text
in series with the load; move the red lead back to V afterwards. **Forgotten, the next volts test on a battery is a dead short: before every live test look at the red lead and try the meter on one loose cell** |
```

**`docs/build/ELECTRONICS_BUILD.md`, line 539**

OLD
```text
4. Take the tape off the 3-pin socket for the check below, one probe after the other, then put it back.
```
NEW
```text
4. Heat shrink on both probe tips, 2 mm of metal left (the pins are 2.5 mm apart). Take the tape off the 3-pin socket for the check below, one probe after the other, then put it back.
```

**`docs/build/ELECTRONICS_BUILD.md`, line 1113**

OLD
```text
| J5 Range walk | carry the dart away slowly while watching `dart status` and the picture |
```
NEW
```text
| J5 Range walk | carry the dart away slowly while watching `dart status` and the picture. Then lay it on the ground at 10 m: on its belly, on its back, on each side |
```

**`docs/build/ELECTRONICS_BUILD.md`, line 658**

OLD
```text
7. Unplug the LiPo. **Take the clips off**:
```
NEW
```text
7. The video sender, antenna on: with its button set the lowest power (25 mW) and the channel, write both down. After 5 minutes it is warm, not hot. Once the dart is closed you cannot reach the button.
8. Unplug the LiPo. **Take the clips off**:
```

**`docs/safety/TEST_DAY_CARD.md`, line 25**

OLD
```text
3. Rope loose? Then stop the dart in the app, pull its power plug, hold it by the body. The drills are sharp.
```
NEW
```text
3. Rope loose? Then stop the dart in the app, pull its power plug, hold it by the body. The drills are sharp. **No connection to the dart: it goes on drilling by itself. Hands off until it has been still for one minute.**
```

**`docs/safety/TEST_DAY_CARD.md`, line 28**

OLD
```text
6. End of the day: sled at the front, springs OFF, battery out.
```
NEW
```text
6. End of the day: sled at the front, springs OFF, battery out (also out of the rover: its computer empties the battery overnight).
```
