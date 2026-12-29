# Is there enough power, everywhere, at every moment?

Sums for the black dart (firmware v4.8, wires of `kedge/pack_v39`), made before any battery goes in. **Nothing here was tried on real parts. No battery in the black dart before 8 January, and never one in the plastic dart.**

MEASURED = on the bench. DATA SHEET = from the maker. CALCULATED = by `power.py`. GUESSED = nobody knows yet; the list is at the end.

## The answers

1. **Motors do not restart the computer.** Not even all four standing still on nearly empty cells with a worn clip of 0.5 ohm. The 5 V rail then sags to about 4.5 V, the computer still gets its 3.3 V. (CALCULATED)
2. **The motors stop before the computer does.** On nearly empty cells a worn clip of about 0.6 ohm ends an anchor with `LOW_RAIL`. The computer would need 2.3 ohm.
3. **The dangerous contact is one that opens, not one that is worn.** The capacitor carries the computer for 1 to 11 thousandths of a second. A longer gap at any of the contacts in the battery line restarts it: the arming is forgotten, and the dart does not start the anchor by itself. **Part 6 says what to do about it: nothing needs to be bought and no wire changes.** The front spring, the strip between the cells, the rear plate and the ON plug are all in that one line. The spring and the plate are the ones that the impact moves; the new body's contacts stayed closed in all its calculated landings, but nobody has tried it. BENCH_TEST step 1.5 (the bump test) is the test for it.
4. **One charge gives about 6 to 9 landings** with 10 minutes of video each. The video uses more than the motors.
5. **The dart may start an anchor that it can not take back.** Before program 5.0 `/auto` was refused only under 6.4 V: about 4 % is left then, a hard landing needs about 16 %. Now it is refused under 6.6 V (just enough without video), and arming under 7.0 V. See part 4.
6. **A hanging sensor bus is handled well.** Nothing runs away, STOP answers, nothing restarts. A hang under about 0.25 s is not even noticed.

## 1. What the page should show when the plug goes in

The page reads the voltage with the dart running, the meter read it before. So the page is a little lower. That difference is a free test of all battery contacts. With the video on, a healthy dart is already 0.12 V lower, so BENCH_TEST step 1 and D15 allow 0.2 V when the meter was read before the plug went in:

<!-- plug -->
| Whole battery line | Page lower than the meter said before the plug went in | The same, camera and video not wired |
|---|---|---|
| good (0.37 ohm) | 0.12 V | 0.03 V |
| worn clip 0.5 ohm more | 0.27 V | 0.08 V |
| worn clip 1.0 ohm more | 0.44 V | 0.12 V |
<!-- end -->

**The current on the page counts the motors only.** The computer and the video take about 340 mA (94 mA without video) from the battery, and the page never shows it. "0 mA" does not mean that nothing is used.

## 2. Motors standing still

"Worn clip" is one bad contact in the battery line, on top of about 0.37 ohm for good cells, contacts and wires. A WiFi burst is running in all of these. "High end": the bench said 1.1 to 1.7 A for all together. The rail is what the page shows.

<!-- stall -->
| Cells | Motors standing | Worn clip | Voltage at the converter | 5 V rail | XIAO 5V pin | Computer | Page shows: rail, current | Program |
|---|---|---|---|---|---|---|---|---|
| full 8.4 V | one (pods) | 0.0 ohm | 8.17 V | 5.04 V | 4.68 V | runs | 8.15 V, 183 mA | goes on |
| full 8.4 V | one (pods) | 0.5 ohm | 7.87 V | 5.04 V | 4.68 V | runs | 7.85 V, 176 mA | goes on |
| full 8.4 V | pods + drills | 0.0 ohm | 7.92 V | 5.04 V | 4.68 V | runs | 7.82 V, 858 mA | goes on |
| full 8.4 V | pods + drills | 0.5 ohm | 7.30 V | 5.04 V | 4.68 V | runs | 7.21 V, 791 mA | goes on |
| full 8.4 V | all four | 0.0 ohm | 7.86 V | 5.04 V | 4.68 V | runs | 7.74 V, 1023 mA | goes on |
| full 8.4 V | all four | 0.5 ohm | 7.17 V | 5.04 V | 4.68 V | runs | 7.06 V, 933 mA | goes on |
| full 8.4 V | all four, high end | 0.0 ohm | 7.67 V | 5.04 V | 4.68 V | runs | 7.49 V, 1511 mA | goes on |
| full 8.4 V | all four, high end | 0.5 ohm | 6.79 V | 5.04 V | 4.68 V | runs | 6.64 V, 1338 mA | goes on |
| half 7.5 V | one (pods) | 0.0 ohm | 7.26 V | 5.04 V | 4.68 V | runs | 7.24 V, 163 mA | goes on |
| half 7.5 V | one (pods) | 0.5 ohm | 6.93 V | 5.04 V | 4.68 V | runs | 6.91 V, 155 mA | goes on |
| half 7.5 V | pods + drills | 0.0 ohm | 7.03 V | 5.04 V | 4.68 V | runs | 6.95 V, 762 mA | goes on |
| half 7.5 V | pods + drills | 0.5 ohm | 6.43 V | 5.04 V | 4.68 V | runs | 6.35 V, 697 mA | goes on |
| half 7.5 V | all four | 0.0 ohm | 6.98 V | 5.04 V | 4.68 V | runs | 6.87 V, 908 mA | goes on |
| half 7.5 V | all four | 0.5 ohm | 6.31 V | 5.04 V | 4.68 V | runs | 6.21 V, 821 mA | goes on |
| half 7.5 V | all four, high end | 0.0 ohm | 6.81 V | 5.04 V | 4.68 V | runs | 6.66 V, 1342 mA | goes on |
| half 7.5 V | all four, high end | 0.5 ohm | 5.97 V | 5.04 V | 4.68 V | runs | 5.84 V, 1177 mA | goes on |
| nearly empty 6.6 V | one (pods) | 0.0 ohm | 6.34 V | 5.04 V | 4.68 V | runs | 6.33 V, 142 mA | goes on |
| nearly empty 6.6 V | one (pods) | 0.5 ohm | 5.98 V | 5.04 V | 4.68 V | runs | 5.97 V, 134 mA | goes on |
| nearly empty 6.6 V | pods + drills | 0.0 ohm | 6.14 V | 5.04 V | 4.68 V | runs | 6.07 V, 666 mA | goes on |
| nearly empty 6.6 V | pods + drills | 0.5 ohm | 5.55 V | 4.83 V (drops out) | 4.48 V | runs | 5.48 V, 601 mA | LOW_RAIL after 0.5 s |
| nearly empty 6.6 V | all four | 0.0 ohm | 6.09 V | 5.04 V | 4.68 V | runs | 6.00 V, 793 mA | goes on |
| nearly empty 6.6 V | all four | 0.5 ohm | 5.45 V | 4.74 V (drops out) | 4.39 V | runs | 5.37 V, 709 mA | LOW_RAIL after 0.5 s |
| nearly empty 6.6 V | all four, high end | 0.0 ohm | 5.95 V | 5.04 V | 4.68 V | runs | 5.81 V, 1172 mA | goes on |
| nearly empty 6.6 V | all four, high end | 0.5 ohm | 5.16 V | 4.48 V (drops out) | 4.13 V | runs | 5.05 V, 1017 mA | LOW_RAIL after 0.5 s |
<!-- end -->

"Drops out" means: the 5 V board can no longer make 5 V, because it needs about 5.8 V at its input. The XIAO does not mind, down to about 4.1 V on that rail. The video sender may lose its picture; its lowest voltage is not known. Thin wires are not the problem: all the thick wires together are 0.02 ohm, the 26 AWG motor line is 0.14 ohm, and 0.10 of that is the current sensor itself.

**How bad may one contact be?** Pods standing and drills digging, 0.6 A:

<!-- contact -->
| One weak contact | Cells | Anchor stops with LOW_RAIL from | Computer restarts from |
|---|---|---|---|
| in the battery line: spring, strip, plate, ON plug, wires 1, 3, 7, 8, 12 | full 8.4 V | 2.3 ohm | 4.1 ohm |
| in the battery line: spring, strip, plate, ON plug, wires 1, 3, 7, 8, 12 | half 7.5 V | 1.5 ohm | 3.2 ohm |
| in the battery line: spring, strip, plate, ON plug, wires 1, 3, 7, 8, 12 | nearly empty 6.6 V | 0.6 ohm | 2.3 ohm |
| in the motor line: wires 9, 10 | full 8.4 V | 5.8 ohm | never |
| in the motor line: wires 9, 10 | half 7.5 V | 3.6 ohm | never |
| in the motor line: wires 9, 10 | nearly empty 6.6 V | 1.4 ohm | never |
| in the computer line: wires 15, 16, 17 | full 8.4 V | never | 6.7 ohm |
| in the computer line: wires 15, 16, 17 | half 7.5 V | never | 6.7 ohm |
| in the computer line: wires 15, 16, 17 | nearly empty 6.6 V | never | 6.7 ohm |
<!-- end -->

**How long may one contact open?** From normal voltage down to the restart. The 5 V board needs 1.5 ms to start again, that is taken off. The last column is for the ON plug:

<!-- gap -->
| Capacitor | Gap it bridges, quiet | Gap it bridges, the WiFi sending all the time | Highest current when the 5 V board starts from empty |
|---|---|---|---|
| 470 uF | 4 ms | 1 ms | 2.0 A |
| 1000 uF | 11 ms | 4 ms | 3.8 A |
| two of 1000 uF (no room) | 22 ms | 9 ms | 4.0 A |
| none | 0 ms | 0 ms | small |
<!-- end -->

After a restart the battery board may also be asleep. Then everything stays dark: ELECTRONICS_BUILD 4.11.

## 3. How many landings

<!-- landings -->
| Landing | Motors: anchor | Motors: letting go | Video and WiFi, 10 minutes | One landing | Landings from one charge | Without video |
|---|---|---|---|---|---|---|
| easy: loose soil, lands right way up | 3 mAh | 4 mAh | 57 mAh | 63 mAh | 9 | 28 |
| usual: one turn over, 45 s | 10 mAh | 12 mAh | 57 mAh | 79 mAh | 7 | 16 |
| hard: firm loam, 90 s, two turns | 20 mAh | 23 mAh | 57 mAh | 100 mAh | 6 | 10 |
<!-- end -->

The first anchor should give the real numbers. Write down `battery` from the page before the landing and 1 minute after letting go. After the next charge also write down the mAh that the charger shows.

## 4. When should the program refuse?

At rest the page reads a little low, because computer and video are still drawing.

<!-- refuse -->
| Page shows, at rest | Real rest voltage | Charge left | Hard landing: anchor and let go, 10 min video | Program now |
|---|---|---|---|---|
| 6.4 V | 6.53 V | 27 mAh (4 %) | needs 100 mAh: NOT enough | /auto refused |
| 6.6 V | 6.73 V | 45 mAh (7 %) | needs 100 mAh: NOT enough | /auto refused under this |
| 6.8 V | 6.93 V | 71 mAh (11 %) | needs 100 mAh: NOT enough | says battery low, video off under this |
| 7.0 V | 7.13 V | 139 mAh (22 %) | needs 100 mAh: enough | /arm with anchor on landing refused under this |
| 7.2 V | 7.33 V | 233 mAh (37 %) | needs 100 mAh: enough | goes on; paper says charge |
| 7.4 V | 7.53 V | 326 mAh (52 %) | needs 100 mAh: enough | goes on |
<!-- end -->

**These three lines are in the program since 5.0:**

| | Before 5.0 | Now | Why |
|---|---|---|---|
| `/arm` with anchor on landing | 6.6 V | **7.0 V** | on the ground it costs nothing to say no. This is the real decision: after the shot it is too late |
| `/auto` | 6.4 V | **6.6 V** | a hard anchor and letting go takes 43 mAh without video. At 6.4 V about 27 are left, at 6.6 V about 45, so just enough |
| video off by itself | 6.4 V | **6.8 V** | the video is the biggest eater. It can only be switched if its little transistor is fitted |

These three voltages hang on a GUESSED discharge curve. One measured discharge of one cell in the small charger would settle them. Until then the paper rule is the safe one: **under 7.4 V before use, charge.** `/release` must never be refused; it is not today.

## 5. When the sensor bus hangs

Motor wires lie beside the I2C wires, and a spike can stop the bus. `bus_hang.py` runs the real program on the PC and lets every transfer fail for a while. PRETENDED: the real chip may need another time per failed transfer. 5 runs each, all 5 the same:

| Dart is | Bus hangs | Fault | Then | Sensors | Same order again | Motors off after | Slowest answer | Restarts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| idle | 50 ms | none | IDLE idle | never missed | - | - | 0.06 s | 0 |
| idle | 1000 ms | none | IDLE idle | both back | - | - | 0.05 s | 0 |
| idle | for ever | none | IDLE idle | not back | - | - | 0.13 s | 0 |
| key held | 50 ms | none | IDLE idle | never missed | - | - | 0.06 s | 0 |
| key held | 1000 ms | none | IDLE idle | both back | - | - | 0.16 s | 0 |
| key held | for ever | none | IDLE idle | not back | - | 1.56 to 1.66 s | 0.30 s | 0 |
| anchor | 50 ms | none | ANCHORING deploy + drills | never missed | - | - | 0.06 s | 0 |
| anchor | 1000 ms | CURRENT_SENSOR | FAULT | both back | starts | 0.29 to 0.29 s | 0.08 s | 0 |
| anchor | for ever | CURRENT_SENSOR | FAULT | not back | refused (no current sensor) | 0.29 to 0.29 s | 0.19 s | 0 |
| righting | 50 ms | none | ANCHORING righting: leg folding | never missed | - | - | 0.02 s | 0 |
| righting | 1000 ms | CURRENT_SENSOR | FAULT | both back | starts | 0.29 to 0.29 s | 0.08 s | 0 |
| righting | for ever | CURRENT_SENSOR | FAULT | not back | refused (no current sensor) | 0.21 to 0.29 s | 0.19 s | 0 |
| release | 50 ms | none | RELEASING release: drills out | never missed | - | - | 0.02 s | 0 |
| release | 1000 ms | CURRENT_SENSOR | FAULT | both back | starts | 0.29 to 0.29 s | 0.05 s | 0 |
| release | for ever | CURRENT_SENSOR | FAULT | not back | refused (no current sensor) | 0.29 to 0.29 s | 0.19 s | 0 |
| armed | 50 ms | none | ANCHORING, landing seen | never missed | - | - | 0.01 s | 0 |
| armed | 1000 ms | none | ANCHORING, landing seen | both back | - | - | 0.05 s | 0 |
| armed | for ever | none | ARMED, landing NOT seen | not back | refused (no current sensor) | - | 0.19 s | 0 |
| in flight | 50 ms | none | ANCHORING deploy + drills, landing seen | never missed | - | - | 0.01 s | 0 |
| in flight | 1000 ms | none | LANDED idle, landing seen | both back | - | - | 0.08 s | 0 |
| in flight | for ever | none | FLIGHT idle, landing NOT seen | not back | refused (in flight) | - | 0.19 s | 0 |

What it means:

- **50 ms:** nothing happens. The shortest hang that stops an anchor lies between 0.25 and 0.3 s. FAILURE_MODES says "3 failed reads (15 ms)": that is right for a sensor that says no at once, not for a hanging bus.
- **1 s while anchoring, turning over or letting go:** all motors stop after about 0.3 s, `CURRENT_SENSOR`. The bus comes back by itself. **Nobody starts the anchor again: the rover or a person must send `/auto` once more.** It starts.
- **For ever:** the anchor is refused, STOP still answers. A held key stops by itself after about 1.6 s.
- **In flight:** the dart does not see its impact. After 1 s of hanging it says `LANDED`, `no impact seen: auto not started, send /auto`, and `/auto` then works. When the bus hangs for ever, `FLIGHT` stays for about 15 s, then it is the same sentence, and `/auto` is refused.

So the rover needs one rule: **a landing without `ANCHORING` within 20 s, or a fault `CURRENT_SENSOR`: read `/status`, then send `/auto` once more.**

Good habits that cost nothing: keep wires 29 to 32 away from 39 to 46 where the room allows it, and twist each motor's two wires together.

## 6. The open contact: what to do

**Best answer: keep the contact closed, and let the rover go on after a restart. Both are already there.** In this order:

1. **The soft bridge behind the rear plate of the new body.** Calculated earlier (`kedge/round11/checks/cells_compare.py`, 162 landings): with the old way of holding the cells the contact opened in all 162, up to 70 ms long. With the bridge: in none. **No capacitor that fits can carry 70 ms.** So the bridge matters most, and the bump test (BENCH_TEST step 1.5) is its proof. It was not calculated for the ON plug, which has its own two contacts.
2. **The rover's program.** It sees that the dart's clock started again, counts that as landed, sends `/stop`, lets the arms fold if it has to, then `/auto`. The seven tests about restarts in `jetson/tests` pass, two of them with the dart's real program. A restart costs some seconds, not the landing. **By hand, without the rover:** join KEDGE again, look at the picture, press STOP, then RELEASE, wait for `released`, then AUTO. RELEASE first, because the dart no longer knows where its arms are.
3. **1000 uF in the cup,** if one is there. It more than doubles the gap against 470 uF, for the short flicker that is left.

**Does 1000 uF fit?** The cup takes 8 mm thick and 12 mm tall. 1000 uF for 6.3 V is sold as 8 x 11.5 mm, for example [this one](https://uk.rs-online.com/web/p/aluminium-capacitors/7497123). 6.3 V is enough: this pin never sees more than 5.25 V (USB). A 1000 uF part for 10 V is usually bigger. So read the can. **Buy nothing for this:** with 470 uF in hand, use 470 uF. Place and wires stay as they are: 47 on the long leg to XIAO 5V, 48 on the striped leg to GND.

**What does it do to the ON plug?** Nothing at the plug itself: the capacitor stands behind the 5 V board, and that board starts softly. It gives up to 3.8 A for about one thousandth of a second (2.0 A with 470 uF), just under its limit of 4 A. The battery board (8 A) sees less than 3 A. There is no fuse in the dart that could blow. On the USB cable it is different: there the capacitor sits straight on the cable, and the laptop may complain once. That is in step D15 already.

**Looked at and not taken:**

| Idea | Why not |
|---|---|
| capacitor behind a diode, for the computer alone | it is built that way already (wires 15, 16, 47, 48) |
| a second capacitor | about 22 ms, but there is no room, and 70 ms is still far away |
| lower brown-out limit | 2.44 V is the lowest step there is. Switching the guard off would give about one sixth more time, and the computer could then write rubbish into its memory |
| capacitor at the battery side | the video drinks it empty, and it makes a spark at the ON plug |
| **the dart remembers "armed" and starts the anchor by itself** | **dangerous.** Somebody picks up a dart that went dark, a contact closes in the hand, and the drills turn. The rover already does it better, because a person or a camera looks first |

**Proposal to the owner of the program, small and safe:** the dart keeps a note "launch seen" in the memory that survives a short restart, and only **tells** it in `/status` (for example `"restarted_in_flight":true`). It never moves a motor because of it. The rule stays: **after any restart no motor turns before somebody asks.** The page could then say "restarted in flight: look, then STOP, RELEASE, AUTO".

## 7. The first ten seconds

Page: [FIRST_TEN_SECONDS.pdf](FIRST_TEN_SECONDS.pdf). Why the eyes belong on the volts and not on the boards:

- **On the helper converter** the trays take about 0.1 A, with the video sender about 0.35 A (CALCULATED, part 1). A short takes all that the helper can give, about 4 A (its limit, DATA SHEET), and its 8.0 V falls at once. The 10 A fuse sits in front of the helper and sees less than that: **it does not blow.** So the falling number is the first sign, seconds before a smell.
- **A bench supply** says the same with its amperes. 0.5 A as the limit lets the trays start and holds a short to 4 W (CALCULATED: 8 V times 0.5 A).
- **On its own cells** there is no fuse and no meter in the line, only the battery board with 8 A. So this comes last, after the trays were good on the helper.
- **Red and black exchanged** is the one fault that nothing slows down: every board on the 8 V line gets it at once. Only the meter at the free clips finds it before.

**Played by four readers, 24 December 2026** (a pretended table, times from its clock). Old page: helper wired the wrong way round after the ticks: "ticked today" was true, the board burnt in second 0. Old page, sensor bridged, own cells: the reader stopped at 30 s, because only the second page said "not before 8 January", and "look at the number" had no number there. New page: the minus was seen at the free clips, before anything had power; the bridge was named at minute 6.

**The bridge at the current sensor.** Without power only the eye finds it: the sensor's own 0.1 ohm beeps like a bridge, and a cheap meter shows both as about 0. The first motor run shows it. The dart's real program 5.0 in the simulator (`harness_check/shunt_bridge.py`):

| Between VIN- and VIN+ | A free motor reads | What the program does, key held |
|---|---|---|
| nothing, all is well | 25 to 30 mA | runs until you let go. Blocked: stops after 0.5 s |
| wire 9 on VIN-, or a drop of solder (0.005 ohm) | 0 to 2 mA | **stops by itself after 0.8 s,** and says `draws no current: wire open or shorted`, although the shaft turned |
| a thin hair (0.06 ohm) | 10 to 12 mA | leg: stops the same way. Pods: just at the line, **runs on.** Blocked: not felt, only the 8 s limit of the key |
| 0.15 ohm | 15 to 18 mA | **runs on.** Blocked: not felt, only the 8 s limit of the key |

So the page asks for the number and not only for the message: under 15 mA is out. 0.15 ohm can still slip through, but no solder drop has so much, only a hair thinner than about 0.06 mm (calculated). The words of the message point at the motor wire; a better text would be "draws no current: motor wire, or a bridge at the current sensor". The program is not changed here.

## Where the numbers come from

| Number | Kind | From |
|---|---|---|
| standing motors: pods 0.18 A, leg 0.18 A, drills 0.70 A, at 8 V | MEASURED | `kedge/CLAUDE.md` part 2 |
| 5 V board: switch 0.15 ohm, shortest off time 100 ns, stops at about 2.6 V, starts softly in 1.5 ms, limit 4 A | DATA SHEET | [MP1584](https://docs.rs-online.com/b924/A700000013716646.pdf) |
| XIAO: a second diode, then a 3.3 V converter that can switch fully on | DATA SHEET | [XIAO drawing](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_SCH_v1.2.pdf), [SGM6029](https://www.sg-micro.com/rect/assets/3323f5dc-718f-4b81-b820-398ddb702989/SGM6029.pdf) |
| WiFi burst 0.34 A at 3.3 V | DATA SHEET | [ESP32-S3](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf) |
| restart under 2.44 V (level 7) | DATA SHEET | [ESP-IDF setting](https://raw.githubusercontent.com/espressif/esp-idf/master/components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power) |
| current sensor needs 3.0 V, 0.1 ohm in the motor line | DATA SHEET | [INA219](https://www.ti.com/lit/ds/symlink/ina219.pdf) |
| video and camera 0.30 A, 700 mAh with 90 % usable, letting go = 1.3 times the anchor | typical | `kedge/dart_anchor.py` |
| one cell with its ends 0.10 ohm, five good contacts 0.02 each, battery board 0.05 | **GUESSED** | cold or old cells are worse: 0.1 ohm more each is like a worn clip of 0.2 ohm |
| 5 V board: 1 MHz, coil 0.05 ohm | **GUESSED** | cheap boards differ |
| the capacitor's own resistance 0.08 ohm | **GUESSED** | |
| rest voltage against charge left | **GUESSED** | usual shape for this kind of cell |
| when the battery board switches off by itself | **not known** | it says nothing, everything goes dark |

`python3 power.py --check` tests the sums and that this page still holds the printed tables. `python3 bus_hang.py` repeats part 5 (about 3 minutes, needs g++ and make).
