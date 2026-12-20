# KEDGE dart wiring (firmware v4.4, dart v35)

## v35: read this first

The v35 dart uses the v34 electronics and pin map (the table under "v34" below) with four differences. Its harness is
`kedge/pack_v35/wire_cut_list.csv`, built with the v35 run sheet `kedge/pack_v35/KEDGE_v35_run_sheet.pdf`.

- **Deploy direction: set in the wiring, not in the firmware.** The v35 pods hinge at the front and fold back, so the
  deploy turns the other way from v34. The firmware is the same (`PINS[DEPLOY].sign` stays +1 in `kedge_logic.h`); the
  deploy N20's two leads are swapped at DRV#1 AOUT1 / AOUT2 compared with v34 (cut list wires 38 and 39). On a harness
  already wired as v34: battery unplugged, swap wires 38 and 39 at DRV#1. Check: seen from the dart's LEFT side (nose
  to your right), key `1` turns the deploy stub **anticlockwise**, the pods swing down and the drills rake back. If it
  turns clockwise: battery unplugged, swap 38 and 39 again. Never change the firmware sign as well (that undoes it).
- **Drills: the LEFT drill's leads are the swapped pair.** The v35 pods are the v34 pods turned round and swapped over:
  the left pod has the left-hand auger. Cut list 44 / 45: the left drill's black on AOUT1 and its red on AOUT2, the
  right drill red on AOUT1 and black on AOUT2. Directions: see "Drill direction check" at the end.
- **Sockets in the flank seats** (there is no tail cap on v34 / v35): the 2-pin power loop socket (the ON plug) in the
  LEFT flank seat behind the pivot block, the 3-pin charge socket (B-, BM, B+) in the RIGHT flank seat (bench only).
- **INA219 shunt: check the marking before fitting the board.** The firmware assumes a 0.1 ohm shunt. The large
  resistor on the INA219 board must read **R100** (0.1 ohm). R010 (0.01 ohm) or R050 (0.05 ohm) would make every
  current read 10 or 2 times too low, so the stall and safety thresholds would never trip: do not fit such a board
  (use one marked R100, or ask for a firmware change first).


## v34: read this first

The v34 dart (self-righting layout) has **no foot and no kick leg**. Its harness is dart-cad4's routed list
`kedge/pack_v34/wire_cut_list.csv` (45 wires, with the v34 run sheet `kedge/pack_v34/KEDGE_v34_run_sheet.pdf`). The
files in `firmware/dart/wiring/` and the steps further down are the v31 / v32 harness (50 wires + 51), kept for those
builds; where they talk about the foot or the kick, read the v34 notes here instead.

What is different on v34:
- **No foot pair.** Nothing on DRV#2 channel B (BIN1, BIN2, BOUT1, BOUT2 stay empty) and nothing on XIAO D6 / D7. The
  v32 wires 39, 40 (D6 / D7 to DRV#2 BIN1 / BIN2) and 49, 50 (DRV#2 BOUT1 / BOUT2 to the foot) are not fitted. The foot
  N20 is a spare. The firmware never drives D6 / D7 (it holds them low) and refuses keys `4` / `$` (`no foot on v34`).
- **Righting leg on DRV#1 B**, the old kick channel, driven by the old kick N20 (motor pointing down, two couplers):
  XIAO D2 / D3 to DRV#1 BIN1 / BIN2 (v34 wires 34, 35), DRV#1 BOUT1 / BOUT2 to the leg N20 + red / - black (wires 40,
  41, 175 mm).
- Deploy (pods) on DRV#1 A and both drills on DRV#2 A as before (wires 32, 33, 36 to 39, 42 to 45; the right drill's
  leads swapped).
- No series link wire: the cells sit in line and touch through the BM strip (wire 2 is the BM tab).

Pin map (firmware v4.3, dart v34):

| XIAO pin | Goes to | Motor |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 | deploy N20 (pods) |
| D2 / D3 | DRV#1 BIN1 / BIN2 | righting leg N20 (the old kick motor) |
| D8 / D9 | DRV#2 AIN1 / AIN2 | both drill motors |
| D6 / D7 | nothing | (no foot on v34; DRV#2 B empty) |
| D4 / D5 | INA219 + BNO085 SDA / SCL | I2C |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN | logic power |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

v34 meter checks (battery unplugged, meter on beep), in addition to the general ones in step A7 / B10 below:
- DRV#1 BOUT1 beeps to the leg N20 red, BOUT2 to its black. AOUT1 / AOUT2 to the deploy N20 red / black.
- DRV#2 BOUT1 and BOUT2 beep to nothing (no foot). XIAO D6 and D7 beep to nothing.
- Meter on ohms: DRV#1 BOUT1 to BOUT2 reads the leg winding (a few ohms or more), never 0.0.

v34 directions (BENCH_TEST.md has the full table): key `1` swings the drills **down**; key `2` **lifts the leg off the
tail and over the nose** (if it presses into the tail instead: battery unplugged, swap the leg motor's two leads at
DRV#1 BOUT1 / BOUT2); key `3` screws the augers in (drill check at the end of this sheet).

## v31 / v32 harness (history; v34 differs as listed above)

This replaces Appendix A of `kedge/CLAUDE.md` (the v29 list of 53 wires) and the old 53-wire files in `kedge/pack_v30/`.
The new list has 50 wires, plus wire 51 for the optional video switch: `firmware/dart/wiring/wire_cut_list.csv`. Diagram: `firmware/dart/wiring/wiring.svg` /
`wiring.png`. Changes only: `firmware/dart/wiring/changes_from_v29.csv`.
Regenerate everything with `python3 firmware/dart/tools/wires_v4.py`. v4.1 (7 Nov 2026): the lengths and routes now come
from dart-cad's routed list (`kedge/pack_v32/wire_cut_list.csv` for the v32 build, else `pack_v31`; the `route` column
names the wire passages). What the v31 / v32 hull changes for the harness:
- The **BNO085 sits in the sled** (under the MP1584 shelf, turned 90 deg), so its four wires from the INA219 (26, 28, 30,
  32) are 180 mm and run through the keel channel under the cells. Twist SDA and SCL loosely with the GND wire.
- (v31 / v32 only) The **power loop socket (ON plug) is on top of the tail cap**, the charge socket alone at the
  bottom. v34 and v35 have no tail cap: both sockets sit in the flank seats (see "v35: read this first").
- The XIAO is turned 90 deg with its USB-C at a hull window on the right flank: you can flash it with the hull closed
  (battery unplugged first, as always).

What changed:
- DRV8833 #3 leaves the dart and goes to the base station (selector drum). **The dart geometry does not change.** v30 is
  still the default build; the DRV#3 pocket on the keel in the sled simply stays empty.
- DRV#2 channel A now drives **both** drill motors (wired in parallel on AOUT1 / AOUT2). The pair stalls at about
  0.7 A, inside one channel's 1.2 A. The right drill's leads stay swapped so the augers counter-rotate.
- DRV#2 channel B now drives the **foot** motor (it was on DRV#3).
- The pin bridge on DRV#2 (AIN1 to BIN1, AIN2 to BIN2) is **gone**. Channels A and B now have their own inputs.

Pin map (firmware v4 to v4.2, v31 / v32 dart; v34: see the table at the top):

| XIAO pin | Goes to | Motor |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 | deploy N20 |
| D2 / D3 | DRV#1 BIN1 / BIN2 | kick N20 (v34: the righting leg) |
| D8 / D9 | DRV#2 AIN1 / AIN2 | both drill motors |
| D6 / D7 | DRV#2 BIN1 / BIN2 | foot N20 (these two pins twitch at reset: harmless on the slow worm; v34: not wired) |
| D4 / D5 | INA219 + BNO085 SDA / SCL | I2C |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN | logic power |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

Why these pins (checked against the XIAO ESP32S3 and ESP32-S3 datasheets, 7 Nov 2026):
- D0 to D3, D8, D9 (GPIO1 to 4, 7, 8) float at reset and the DRV8833 inputs have their own pull-downs, so those motors
  stay off while the XIAO boots or is being flashed. D2 is GPIO3, a strapping pin that only matters when a special
  eFuse is burned (it is not on the XIAO); the driver's pull-down holds it low, which is harmless.
- D6 / D7 are GPIO43 / 44, the chip's UART0. For about 25 ms after every reset the chip prints its boot text on D6, so
  the foot could twitch a fraction of a turn (v34: nothing is wired there, so nothing twitches). That is also why the
  firmware refuses to compile with "USB CDC On Boot" disabled (Serial would then use D6/D7).
- D4 / D5 are the XIAO's default I2C pins. Both boards have their own 10 k pull-ups to 3V3.
- D10 (GPIO9) is not a strapping pin and is quiet at boot.

## Pad names on the boards

Different DRV8833 boards print different names for the same pad. Use this table when a step says VM, SLP or AIN1:

| This sheet says | Pololu DRV8833 board | Purple generic DRV8833 board | What it is |
|---|---|---|---|
| VM | VIN | VCC (or VM) | motor supply from the battery (6.0 to 8.4 V) |
| GND | GND | GND | ground |
| SLP | SLP | EEP (or nSLEEP) | wake input: gets 3V3 from the XIAO (step B6 checks it first) |
| AIN1 / AIN2 / BIN1 / BIN2 | AIN1 / AIN2 / BIN1 / BIN2 | IN1 / IN2 / IN3 / IN4 (or ANI1 / ANI2 / BNI1 / BNI2) | inputs from the XIAO |
| AOUT1 / AOUT2 / BOUT1 / BOUT2 | AOUT1 / AOUT2 / BOUT1 / BOUT2 | OUT1 / OUT2 / OUT3 / OUT4 (or AO1 / AO2 / BO1 / BO2) | to the motors |
| (not used) | FLT | ULT (or nFAULT) | fault output: leave it unconnected |

INA219: VIN+ and VIN- are the two pads (or the screw terminal) for the current path; VCC, GND, SDA, SCL are the
logic side. BNO085 (Adafruit): VIN, GND, SDA, SCL; leave every other pad (INT, RST, PS0, PS1, DI) unconnected.

## Rules for every step

1. **Battery unplugged.** Pull the power loop plug (the ON switch in the tail) before you touch any wire, and leave it
   out until the step says so. The first XIAO died from wiring with the battery live.
2. USB unplugged while you solder. Never have USB and the power loop plug in at the same time unless a step says so.
3. Heat shrink on before you solder, not after. Keep the iron off the PLA.
4. After each solder joint, tug the wire gently. It must not move.

## Path A: you already wired the v29 harness (convert it)

Do these steps in order. Wire numbers in brackets are the v29 numbers, then the new numbers.

**Step A1. Battery unplugged.** Pull the power loop plug. Unplug USB. Take the cells out if the hull is open.

**Step A2. Battery unplugged. Remove DRV#3.** Unsolder and remove these three wires completely:
- [13] DRV#2 VM to DRV#3 VM (red, 22 AWG)
- [17] DRV#2 GND to DRV#3 GND (black, 22 AWG)
- [27] DRV#2 SLP to DRV#3 SLP (red/white, 28 AWG)
Wires [13] and [17] share the DRV#2 VM and GND pads with wires [12] and [16] (new 12 and 15): leave those in place and
tug them after.
Also unsolder the foot motor wires [52] [53] from DRV#3, and remove the XIAO D6 / D7 wires [42] [43] completely
(desolder them at the XIAO end too and throw them away). Lift DRV#3 out of the sled and put it in a labelled bag for
the base station. The pocket stays empty.

**Step A3. Battery unplugged. Cut the bridge on DRV#2.** In v29 the D8 wire went to AIN1 *and* BIN1 (bridged), and the
D9 wire to AIN2 *and* BIN2. Desolder the jumper wire or solder blob that joins AIN1 to BIN1 and AIN2 to BIN2
(desoldering braid). The 45 mm D8 and D9 wires stay. After this:
- D8 goes to **AIN1 only** ([40], new wire 37)
- D9 goes to **AIN2 only** ([41], new wire 38)
Check with the meter on beep: AIN1 to BIN1 must NOT beep. AIN2 to BIN2 must NOT beep.

**Step A4. Battery unplugged. Move the right drill to channel A.** Unsolder the right drill wires from BOUT1 / BOUT2 and
solder them to the channel A pads, keeping the swap:
- right drill **black** to **AOUT1** (the same pad as the left drill red) ([50], new wire 47)
- right drill **red** to **AOUT2** (the same pad as the left drill black) ([51], new wire 48)
Two wires in one pad hole, one pad at a time: desolder the left drill red from AOUT1 (braid or pump). Strip 3 mm of
it and of the right drill black, twist the two bare ends together, tin them, push them through the hole, solder. Trim
the ends flush on the far side. Check with a magnifier that no strand touches the next pad. Tug both. Then the same on
AOUT2 with the left drill black and the right drill red.

**Step A5. Battery unplugged. Foot inputs to DRV#2 B.** Cut two new 45 mm 28 AWG wires (purple and grey):
- XIAO D6 to DRV#2 **BIN1** (purple, new wire 39)
- XIAO D7 to DRV#2 **BIN2** (grey, new wire 40)

**Step A6. Battery unplugged. Foot motor to DRV#2 B.** The foot wires are now longer, because DRV#2 sits in the board
bay behind the cells, not in the sled. Cut two new 300 mm silicone 26 AWG wires (red and black). Run them forward
along the top of the hull through the disc notches (with the camera wires), out the skin hole, a 60 mm loop round the
kick hub, then down the pole channel:
- DRV#2 **BOUT1** to foot N20 **+ (red)** ([52], new wire 49)
- DRV#2 **BOUT2** to foot N20 **- (black)** ([53], new wire 50)
If the old 255 mm foot wires are already through the pole channel, you may instead solder an 80 mm extension at the
DRV#2 end: joint inside the hull, heat shrunk, never in the hub loop.

**Step A6b. Battery unplugged. Only if you move to the v31 hull: BNO085 to the sled.** Unsolder the four short wires
from the INA219 to the BNO085 (v29 numbers [29] [31] [33] [35]). Cut four new 180 mm 28 AWG wires (red/white, black,
blue, green: new wires 26, 28, 30, 32), run them through the keel channel, and solder INA219 VCC to BNO085 VIN, GND to
GND, SDA to SDA, SCL to SCL. Twist SDA and SCL loosely with the GND wire. Then BENCH_TEST step 7 again (the board is
turned 90 deg, so its axes changed).

**Step A7. Battery unplugged. Meter checks** (meter on beep, nothing powered):
- DRV#2 AOUT1 beeps to the left drill red AND the right drill black.
- DRV#2 AOUT2 beeps to the left drill black AND the right drill red.
- DRV#2 BOUT1 beeps to the foot red, BOUT2 to the foot black.
- No beep between any AOUT pad and any BOUT pad.
- No beep between XIAO D6, D7, D8, D9 (each pair).
- DRV#2 GND beeps to DRV#1 GND, and DRV#2 VM beeps to DRV#1 VM (the pads reheated in step A2).
- Meter on ohms (not beep): AOUT1 to AOUT2 and BOUT1 to BOUT2 read a few ohms or more (that is the motor winding),
  never 0.0.
- VM to GND: a short chirp is a capacitor charging and is fine; a steady beep is a short: find it before power.
Then go to "Power-on check" below.

## Path B: fresh build (the whole harness)

Use `firmware/dart/wiring/wire_cut_list.csv` for colours, gauges and cut lengths. Cut every wire 10 mm longer than listed if you are
unsure; trim at the end. Work in this order. Every step starts with the battery unplugged.

**Step B1. Battery unplugged. Cells and BMS** (wires 1 to 8). Solder the plate tabs before the plates go in their
recesses. The series link (wire 2) carries the full current: 22 AWG. Charge socket pins: 1 = B-, 2 = BM, 3 = B+.
Wire 8: BMS P+ to power loop socket pin 1 (red, 22 AWG).

**Step B2. Battery unplugged. Set the buck before it is wired in** (as in the run sheet step 6.2). With the LiPo
unplugged, clip or solder the MP1584 IN+ / IN- to the fused side of XT60 lead #1 (red to IN+, black to IN-), nothing on
the output, free ends insulated. Meter on beep: IN+ to IN- must not beep steadily (a short). Then plug the LiPo in, put the meter on DC volts across OUT+ and OUT-, turn the small
brass screw until it reads **5.04 V**, and unplug the LiPo. Then fit the capacitor across OUT (long leg OUT+, striped
leg OUT-; rated 10 V or more).

**Step B3. Battery unplugged. Motor rail** (wires 9 to 15). Power loop socket pin 2 to INA219 VIN+, the buck IN+ taps
the same VIN+ pad, INA219 VIN- to DRV#1 VM, then DRV#1 VM to DRV#2 VM. Grounds: BMS P- to buck IN-, buck IN- to DRV#1 GND,
DRV#1 GND to DRV#2 GND. **The chain ends at DRV#2.** There is no DRV#3.

**Step B4. Battery unplugged. 5 V** (wires 16 to 21). Click the u.FL antenna onto the VTX now: never power a VTX
without its antenna. Buck OUT+ to XIAO 5V **through the Schottky diode, stripe
towards the XIAO**. Buck OUT- to XIAO GND. Buck OUT to the VTX, VTX pads on to the camera.

**Step B5. Battery unplugged. Camera video** (wire 22): camera yellow to VTX video in, twisted with the camera ground.

**Step B6. Battery unplugged. Find the SLP pad** (before wires 23, 24). On each DRV8833 board find the pad named SLP,
nSLEEP or EEP. Meter on **ohms** (beep mode only catches a dead short): that pad to VM. **Under 50 ohms means it is
tied to the motor supply on this board: do not connect 3V3 to it.** (Pololu boards pull SLP up through a resistor of
tens of kilohms, which is fine; on a generic board with a solder bridge from SLP to VCC, open the bridge first.)
Then: XIAO 3V3 to DRV#1 SLP (wire 23), DRV#1 SLP to DRV#2 SLP (wire 24).

**Step B7. Battery unplugged. Sensors** (wires 25 to 32). 3V3 and GND from the XIAO to the INA219, then on to the
BNO085. SDA (blue): D4 to INA219 SDA to BNO085 SDA. SCL (green): D5 to INA219 SCL to BNO085 SCL.

**Step B8. Battery unplugged. Driver inputs** (wires 33 to 40): D0, D1 to DRV#1 AIN1, AIN2 (deploy). D2, D3 to DRV#1
BIN1, BIN2 (kick; v34: the leg). D8, D9 to DRV#2 AIN1, AIN2 (drills). D6, D7 to DRV#2 BIN1, BIN2 (foot; **v34: leave
out**). **No bridges between pads.**

**Step B9. Battery unplugged. Motors, leave them hanging outside the hull for now** (wires 41 to 50):
- DRV#1 AOUT1 / AOUT2 to deploy red / black.
- DRV#1 BOUT1 / BOUT2 to kick red / black (v34: the leg N20).
- DRV#2 AOUT1 to left drill red **and** right drill black; DRV#2 AOUT2 to left drill black **and** right drill red
  (two wires per pad, twisted and tinned together exactly as in step A4).
- DRV#2 BOUT1 / BOUT2 to foot red / black (330 mm silicone). **v34: leave out (no foot).**

**Step B10. Battery unplugged. Meter checks:** the list in step A7, plus 5V to GND and 3V3 to GND: no steady beep.
The motors are not connected yet on this path, so AOUT1 to AOUT2 and BOUT1 to BOUT2 read open (`OL`): that is correct.

**Optional, if you have them (recommended). Battery unplugged, USB unplugged before you solder them:**
- 470 to 1000 uF, 10 V or more, across the MP1584 output (long leg to OUT+, short leg to OUT-), as in the build guide.
  It keeps the XIAO running through a short power break at impact (the JST plug is the only power path), so the
  flight state survives. Glue or tape the power loop plug so it cannot shake loose.
- 100 uF, 16 V, across DRV#1 VM and GND (long leg to VM): bulk capacitor for the motor rail (TI asks for 10 uF or more).

## Optional: video power switch (firmware v4.1, skip it on the first build)

Camera and VTX use about two thirds of the battery while the dart waits. With this switch the Jetson (or the web page
buttons `video on` / `video off`) can turn them off between shots; the firmware also turns them off when the battery
is critical and back on when the dart is armed. Without the switch nothing changes: the video is always on and the
firmware's D10 output drives nothing.

Parts: one AO3400A N-channel MOSFET (SOT-23; on a small SOT-23 adapter board it is much easier to solder), one 100 ohm
and one 100 k resistor (1/8 W or 0603), heat shrink.

**Step V1. Battery unplugged, USB unplugged.** Find wire 19 (MP1584 OUT- to VTX GND). Cut it about 30 mm from the VTX.
**Step V2. Battery unplugged.** Solder the MP1584 end of wire 19 to the MOSFET **S** (source) pin, the VTX end to the
**D** (drain) pin. Solder the 100 k resistor from **G** (gate) to **S**.
**Step V3. Battery unplugged.** Cut wire 51 (white, 28 AWG, 120 mm). Solder the 100 ohm resistor to the gate, wire 51
to the other end of that resistor, and wire 51's far end to **XIAO D10**. Heat shrink over everything, nothing bare.
Where it goes (dart-cad): tape the heat-shrunk MOSFET in the pocket beside the VTX over the cells (about 5 x 6 mm of
room each side). Nothing else is modelled for it.

**Step V4. Battery unplugged. Meter on beep:** VTX GND must **not** beep to XIAO GND (the switch is the only path);
MOSFET S must beep to XIAO GND. If VTX GND beeps to XIAO GND, something else (a screw, a shield, the camera ground) joins
them: find it, or the switch does nothing (no harm, just always on).
**Step V5.** Antenna on the VTX, then power on: the page shows `video on` and the RC832 shows a picture. Press
`video off`: the picture goes. Press `video on`: it comes back within about 2 s.

## Power-on check (both paths)

1. **Battery unplugged.** Motors still outside the hull, legs free to turn, nothing touching the augers.
2. USB only, power loop plug out: flash the firmware (README.md). Serial Monitor at 115200. Type `z`: expect `0x40` and `0x4a` (or `0x4b`).
3. Antenna on the VTX. Unplug USB. Insert the power loop plug. Nothing should move, nothing should get warm. Join WiFi `KEDGE`.
4. Open `http://192.168.4.1`. Status line must show `IDLE`, `INA219 ok`, `BNO085 ok`, rail about 7 to 8.4 V, and
   `battery ok` (charge the cells if it says `low` or `critical`).
5. Go through BENCH_TEST.md: steps 0 to 6 (directions, free currents) on the loose motors now, the rest after
   assembly (the table at the top of BENCH_TEST.md says which).

**Drill direction check** (BENCH_TEST.md step 4): hold "drills in" (key `3`) and look at each **sleeve auger** (the
outside, not the motor) from its pivot end, looking toward the tip.
- **v35:** the LEFT sleeve (left-hand flights) must turn **anticlockwise**, the RIGHT sleeve (right-hand flights)
  **clockwise**: then both screw into the ground. The wiring is as listed: the LEFT drill's leads swapped (cut list
  44 / 45), D8 / D9 on AIN1 / AIN2.
- v34 (the mirror): left clockwise, right anticlockwise, the right drill's leads swapped.
Each drill motor drives its sleeve directly through the tip hub, so the sleeve turns the same way as its motor
(`DRILL_SIGN = +1` in `kedge_logic.h`, the default).
- Both wrong: battery unplugged, swap the two thin input wires at DRV#2 AIN1 and AIN2 (D8 and D9). This reverses both
  drills. Check again.
- Then if only one sleeve is wrong: battery unplugged, swap that drill's own two wires on AOUT1 / AOUT2 (on v35 the
  left drill's pair is the swapped one).
- Swapping a motor's two input wires at its driver is the easy way to reverse any motor.

## Totals (cut from the reel, v32 routes; v34: see kedge/pack_v34/wire_cut_list.csv)

| Wire | mm |
|---|---|
| 22 AWG red | 595 |
| 22 AWG black | 405 |
| 24 AWG orange / black | 195 / 195 |
| 26 AWG silicone red / black (foot pair) | 300 / 300 |
| 26 AWG red / black (other motors) | 865 / 960 |
| 26 AWG white / orange | 145 / 95 |
| 28 AWG red/white, black, blue, green, purple, grey, yellow, orange | 365, 360, 240, 240, 210, 210, 120, 120 |
| 28 AWG white (optional video switch, wire 51) | 115 |
