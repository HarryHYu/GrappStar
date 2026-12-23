# Attack on the wiring: dart and launcher box

24 Dec 2026, branch base 4f822de. Dart program 4.7, launcher program base-3.0.8. Read, calculated and looked up. **Nothing here was tested on real parts.**
Each number is marked M (measured by the project), D (from a data sheet), C (calculated) or G (guessed).
EB = `docs/build/ELECTRONICS_BUILD.md`, SY = `docs/build/SYSTEM_ELECTRICAL.md`. The student's tests are in `CHECK_BEFORE_POWER.md`, the exact new sentences for our texts in `REPLACE_TEXTS.md`.

**Verdict.** The pin tables, voltage levels, fuse sizes and motor supply are right. The danger is at the two bare lithium cells in the dart: three findings there can burn, and the protection board cannot help with any of them. No cell should go in before findings 1 and 2 are done.

## MUST

### 1. The ON plug may go into the charge socket: a bare cell is shorted
- **Evidence.** The 2-pin ON plug joins its two contacts. Its socket and the 3-pin charge socket sit side by side in ONE opening (`kedge/V37_LAUNCH_INTERFACE.md:38`, "no web"). In JST's drawing [1] the 2-pin plug's body is 5.7 mm wide and the 3-pin plug's is 8.2 mm (D). So the ON plug has 2.5 mm of play in the charge socket, exactly one pin. **Open:** the plug's two ribs are 2.5 mm apart, the slots of the charge socket 5 mm (read off the drawing), so a genuine plug should stop after about 2 mm. Copies are softer, and the pins start right under the rim. Not tried.
- **What happens.** It joins pins 1 and 2, or 2 and 3: one cell, on the cells' side of the protection board. Copper in the path 38 mohm (C: wires 1, 2, 4, 5); contacts 10 to 40 mohm and cell 30 to 100 mohm (G). That gives 23 to 53 A (C). A 26 AWG wire melts at about 21 A in free air (C, Preece's rule).
- The dart wiring sheet, EB and the run sheet have no warning about this. EB:470 even has the ON plug in the student's hand for a test beside the open charge socket.
- **Repair.** A printed key for the ON plug, `plug_key/FIX_SHEET.pdf` page 2: it fills and covers the charge socket while ON, and turned or tilted any way it stops 4.7 mm before the plug is in (of 4.95; C, on the 3D models). Not printed yet: try it with no cells in. Until then tape over the charge socket, always.

### 2. The thin strip between the cells can touch the rim of cell 1
- **Evidence.** On these cells the button is plus and the whole can, up to the rim round the button, is minus. The button stands only 0.72 mm proud (M, 36.87 less 36.15). The strip's 3 mm wide tab runs from the button outward across that rim (`kedge/kedge_v37.py:2098, 2131`). Only the plastic wrap is between them, and one wrap is already re-taped (EB:220). The 9 mm rear plate sits the same way in front of cell 2's rim (`:2132`).
- **What happens.** A nick in the wrap, or a bent tab, shorts the cell through a few millimetres of metal: no fuse, no thin wire that melts first, tens of amps (G). A hard landing, or the bump test that lifts the rear cell (`firmware/dart/BENCH_TEST.md`, step 1.5), can cause it later.
- **Repair.** Tape rings, bands and a sleeve, 1:1 template in `plug_key/FIX_SHEET.pdf` page 1, with what is not good enough. Bending the strip away does not work: the cells are only 1.0 mm apart there. Any bare metal beside a button: do not use the cell.

### 3. A loose minus screw on the big motor driver sends motor current through the computers
- **Evidence.** Known to the project (SY:41 to 44) but the tests do not catch it. If the thick black wire at B- is loose, the motor current returns through the thin ground jumper, the small computer, the USB cable and the rover's computer to lead #1. The 10 A fuse there is in the plus wire. The motor takes 4.5 A in a tow (project number, C) and 12 A or more when blocked (G). A 28 AWG jumper melts at about 15 A (C); its plastic and the USB sockets suffer much earlier.
- **Why the test misses it.** With USB plugged into the rover's computer, and that on the same battery, the meter beeps from B- to battery minus **even with the black wire off**. EB B10 does not say this. B13 only says "repeat the checks".
- **Repair.** In the rover, do the B- test with the **USB cable out**. Then tug the wire. Then, in the first short motor run: volts between screw B- and the minus contact of the battery lead, under 0.1 V. More means a bad screw or plug. (Good wire alone: about 10 mV at 4.5 A, C.)

### 4. Old wire lengths in the student's guide: four wires too short for round 10
- **Evidence.** EB:294 and WIRING.md use the list in `pack_v37`. The present dart is round 10 (`pack_v38`). The new list is longer for wire **9 (105 to 120 mm), 10 (60 to 70), 13 (65 to 70), 14 (50 to 55)**; 18, 24, 41, 42 and 46 are 5 mm shorter. Wires 9 and 10 carry the battery's plus. EB D8 also forbids any extra length.
- **What happens.** 15 mm eats most of the 25 mm added for stripping and handling. The wire is then pulled tight across the edge between the decks, or the joint is under tension at every landing. A torn wire 9 is a live plus end inside the dart.
- **Repair.** Rebuild the table from `kedge/pack_v38/wire_cut_list.csv`. Until then, print that list and strike out the other.

## SHOULD

### 5. Bare, unfused plus and minus lie on top of each other under the lower deck
- Wires 3 and 6 (cells' plus) and 4 (cells' minus) lie on the cells, and the lower deck slides in over them (EB:535 to 538, D13). A nick from a sharp solder point shorts both cells, before the protection board.
- **Repair.** One layer of Kapton over the wires before the deck goes in. Run a finger over the deck's underside first. Slide, never force. Afterwards measure the pack again and feel for warmth.

### 6. Meter mistakes on the live charge socket
- EB D12 measures 2.5 mm apart pins with two hand held probes. A slip shorts a cell. Worse: the current calibration moves the red lead to the 10 A socket (EB:172). If it stays there, the next "volts" test is a dead short.
- **Repair.** Heat shrink on both probe tips, 2 mm of metal left. Before every live test: red lead in the V socket, volts chosen, then test the meter on one loose cell. No beep and no ohms on anything live.

### 7. When the radio link breaks, nobody can stop a drilling dart from afar
- An anchor or release run carries on to its end when WiFi is lost (`firmware/dart/FAILURE_MODES.md`, "carries on to the end by itself"). That is right in the field, but the only other stop is the ON plug, beside the turning drills.

| Link breaks while | Dart (program 4.7) | You |
|---|---|---|
| a key is held | motor stops within 0.35 s | connect again |
| armed, before the shot | stays armed up to 15 min; a knock counts as a launch | do not pick it up; connect, STOP |
| in flight | records by itself | connect, read the status |
| anchor or release | runs to its end or its limits | stand back until it has been still for a minute, connect |
| uploading a program | everything stops, disarmed | upload by USB, ON plug out |

- Range is unknown. The shot is under 6 m, but the antenna then lies near the ground, beside a carbon filled frame. The drawing places it under the plain cover, which is the right idea. J5 (EB 6.7) carries the dart; it should also **lie on the ground** at 10 m, belly up too.
- **Repair.** Write the table's rule on the test card: link gone means hands off and wait. Do J5 lying down before the first shot.

### 8. The launcher has no stop for a silent Mac on the bench
- On the rover the program stops the motor after 2.5 s without a word from the rover's computer (`jetson/grappstar/mission.py:280`). In bench tests from the Mac this guard is 0 = off (`firmware/base/PROTOCOL.md:314`), and closing the Serial Monitor does not cut the power. A wind in then ends only at its limits, at most 240 s (`config.h`, `reelMaxMs`).
- **Repair.** Bench rule: one hand on the yellow plug. Pulling the USB cable also stops it: the program is dead and the two 10 k resistors hold the driver off.

### 9. The big capacitor bridges only a few milliseconds
- From 4.6 V down to about 3.5 V (G) at 0.1 to 0.3 A (G): **470 uF gives 2 to 5 ms, 1000 uF gives 4 to 11 ms** (C). A cell bouncing off its contact on landing can take longer. Then the dart restarts and the anchor must be started by command.
- **Repair.** Of the capacitors in hand, take the largest that fits its cup. Keep the bump test (BENCH_TEST step 1.5) as a must before the first flight; do it only after finding 2.

### 10. The video sender must be set to low power before the case closes
- It takes 180 mA at 25 mW and 400 mA at 350 mW (review with the maker's table [2]): 0.9 W against 2 W (C) in a closed case without wind. It is set with a button on the board [2]. EB:226 says "set 25 mW", but no build step does it.
- **Repair.** Add to step D11, on the open decks, antenna on: set 25 mW and the channel, write both down, feel it after 5 minutes.

### 11. No strain relief on the thick wires
- Wires 8 and 12 are stiff 22 AWG on small pads of the 5 V board; its other end is held by a loop of thin tape. The calculated push at the shot is 21 g, a landing may be more. The two white sockets hang on their solder joints until the tail cover is on.
- **Repair.** Kapton over wires 8 and 12 onto the deck, 10 mm from the pad. Same for the four motor wires at the front. In the launcher box: tape over all plug wires after the last test, and tie each pair of lever wires where it enters the box.

### 12. The 3S battery has no guard against being emptied
- The mission refuses to start under 10.8 V (`mission.py:252`). The rover's computer keeps drawing after that, and nothing I found cuts it off. An overnight run ruins the battery and makes the next charge risky.
- **Repair.** Battery unplugged at the end of every session, as a line on the day card. Under 9.0 V at rest: do not recharge it.

## NICE

13. **Wires 23 and 24 can stay out.** The driver board already pulls that pad high and works with it open (maker's page [3]; the dart cheat sheet says so too). These two are the only wires that can put battery voltage on the small computer. EB and WIRING.md call them "fitted". Only for the board with two square pads; a purple board needs its own check.
14. **Is the black printed frame an insulator?** The bare spring and the rear plate sit in carbon filled plastic. Meter on the highest ohms, probes 10 mm apart on a scratched spot: `OL`. A number: Kapton under both contacts.
15. **5 V screw.** A drop of nail varnish on the tiny brass screw after setting 5.04 V. A turned screw can send up to battery voltage to the small computer.
16. **Cells as a pair.** Both within 0.05 V of each other before they go in.

## What a beginner will mix up, and which test finds it

| Mistake | Result | Found by |
|---|---|---|
| ON plug in the charge socket | **burns** | finding 1, sheet step 2 |
| One cell reversed | pack reads about 0 V | cell voltages, step 5 |
| Both cells reversed | minus sign; kills the 5 V board if the plug goes in | same, before the plug |
| Launcher battery reversed | driver burns before the fuse blows | volts at the loose lead, step 10 |
| 5 V board not set, or in and out swapped | small computer dies | set it alone, step 3 |
| Diode reversed | dead on battery, fine on USB | diode test, step 3 |
| Capacitor reversed | can burst | black wire on the striped leg, step 2; beep to GND, step 6 |
| Driver board turned round | battery on logic pads | the two square pads point to the tail; beep test, step 4 |
| Mirror image on the launcher driver's underside | short piece of wire joins the wrong pins | GND joint beeps to B-, R_EN not to L_EN; step 7 |
| LEFT and RIGHT drill | one screws in, one out | eyes, first slow run |
| Current sensor's plus and minus | program says `MISSING` | first power |
| Motor colours | turns the wrong way | key test; the meter cannot find this |

## Checked and right

- **Every dart pin.** All 48 wires against `kedge_logic.h` and the pin asserts (`kedge_dart.ino:39 to 44`), and against the maker's pin map [4]: D0 to D5 = GPIO 1 to 6, D8 and D9 = 7 and 8. The two lists (v37, v38) differ only in lengths.
- **Every launcher pin.** WIRING.md, EB 5.3, the cheat sheet and `pins.h` agree. The launcher web guide's own text and tests match them.
- **Pins at start up.** GPIO 1 to 9 only dip LOW for 60 us at power up [5]. None used for a motor pulses high. D2 (GPIO3) is a start pin, only for debugging [5]. The dart drivers pull their inputs low, 150 kohm [6]; the launcher has its two 10 k.
- **Voltage levels.** Dart drivers: 10.8 V limit, 11.8 V damage [6], against 8.4 V. Current sensor 3 to 5.5 V [7]. Launcher driver chip needs 2.15 V for high at most [8]; it gets about 3.3 V. Battery at GPIO2: 12.6 V reads 2.27 V (C).
- **Dart currents.** Stalls: 180 mA a small motor, 700 mA both drills (M, bench, 8 V). All four at once: 1.06 A (C). Driver 1.2 A a channel continuous [3]; plug 3 A [1]; sensor range 3.2 A. 26 and 28 AWG are enough. Shorted motor wire: the driver cuts off by itself at about 3.3 A [6].
- **All dart motors starting.** About 1.5 A with the electronics; with 0.25 ohm in the path (G) the pack sags 0.4 V. From 6.8 V that leaves 6.4 V; the program's limit is 5.6 V. No brown out expected with charged cells.
- **Fuse and thick wire.** 20 A fuse with 14 AWG (melts at about 166 A, C), 10 A with 18 AWG, 1 A with 22 AWG: each fuse goes long before its wire. A blocked motor of 12 A does not blow the fuse; the program must stop it, and it does (8 A in a draw, 6.5 A average in a tow, 17 A never exceeded; `params_gen.h:89 to 91`, `config.h`).
- **USB back feeding, dart.** The board maker asks for exactly this diode [4]. It drops 0.45 V at 1 A at most [9], so 4.6 V or more reaches the board. Launcher: USB only, the divider can push 0.1 mA (C) into a sleeping board, harmless.
- **Launcher current reading.** The chip's factor spreads from 5000 to 12000 at 15 A [8], so an uncalibrated reading can be 40 % off. The operator page refuses a tow before calibration (`CALIBRATION.md:63`): keep it so. In a fault, 680 ohm can put 4.8 V on the pin, 470 ohm 3.3 V (C): the advice to prefer 470 is right.
- **Broken lever wire** reads as "launcher drawn": the safe side. Lever wires are twisted pairs, and the program waits 20 ms: enough on paper against motor noise.
- **Charging.** Program, 0.5 A, 4.1 V a cell and the order of plugging are right. Note that the protection board does NOT watch this charge: its socket is on the cells' side. Only the charger does.
- **Order of soldering.** Cells last but for eight joints is the best the shape allows. Setting both supplies alone first is right.

## Found on the way, not wiring
The dart's launcher fit check still moves the dart 8 mm forward (`kedge/round10/run_all38.sh:37`, `DART_DX=-8`). The base has held the 160 mm dart in its true place since D54 (`base/cad/parts/launch_d54.py:1010`). So round 10's "fits" was tested with 8 mm of air at the pusher. Run again with 0 on `out38` (`launcher_fit/out38_dx0.json`, 767 states): **it fits**. Only the wanted touch on the lever that feels the dart, 0.4 mm3 of the 6 allowed. The script should still be changed to 0. The key was checked at the true place.

## Could not check
The protection board (no data sheet: cut off current and wake up), the 5 V board's chip sheet (page did not open), the rover computer's and video receiver's input range, the big motor's real blocked current, WiFi range, heat in the closed dart. I did not read the 3D pictures of the launcher page, only its text and rules.

## Sources (all opened)
[1] JST XH: https://pcb.mit.edu/labs/lab_01_KiCAD/eXH.pdf, pages 1 to 3 ·
[2] Video sender review: https://oscarliang.com/hglrc-zeus-nano-vtx/ ·
[3] Driver carrier: https://www.pololu.com/product/2130 ·
[4] Dart computer: https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ ·
[5] ESP32-S3: https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf, table 2-2, section 3 ·
[6] DRV8833: https://www.ti.com/lit/ds/symlink/drv8833.pdf, 6.1, 6.3, 6.5 ·
[7] INA219: https://www.ti.com/lit/ds/symlink/ina219.pdf ·
[8] BTS7960: https://www.infineon.com/dgdl/Infineon-BTS7960-DS-v01_01-en.pdf, 4.4 ·
[9] 1N5817: https://www.vishay.com/docs/88525/1n5817.pdf
