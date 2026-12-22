# GrappStar electronics build

Step-by-step wiring, soldering, flashing, first power-on and bench tests for the three electrical systems:

1. **The KEDGE v37 dart** (section 4): XIAO ESP32S3, two DRV8833, INA219, BNO085, MP1584, 2S BMS, two 18350 cells,
   camera and VTX, four motors.
2. **The base station, D51 MVP** (section 5): one wiper motor on a BTS7960, an ESP32-S3 DevKitC-1, three printed
   contacts. **Provisional**: the D51 firmware pin map is being updated while this is written (section 5.0 says what
   is fixed and what may still change).
3. **The rover side** (section 6): the Jetson Orin Nano, its power, the RC832 video receiver and USB capture for the
   dart camera, and the network links to the base and the dart.

Electronics only. Printed parts, the rail and the reel are in their own guides (they are still being
refined). Where a step depends on a printed part, it names the run sheet.

State of the sources (22 Dec 2026): dart firmware v4.5 (`firmware/dart`), dart CAD v37 of 22 Dec (`kedge/pack_v37`), base spec
D51 v1.1 (`base/spec/D51.md`), base firmware base-1.3.1 committed (D50; the D51 version base-2.0.0 is in progress), Jetson software as in
`jetson/README.md`. Every pin and voltage here was checked against the firmware source. Section 8 lists every place
where the documents disagree and which one this guide follows.

Which file wins if this guide is older than it:

| Topic | Wins |
|---|---|
| Dart pins | `firmware/dart/kedge_dart/kedge_logic.h` (`PINS`, `PIN_SDA_GPIO`, `PIN_VIDEO_GPIO`) |
| Dart wire list (numbers, colours, lengths, routes) | `kedge/pack_v37/wire_cut_list.csv` |
| Base mechanism, switches and GPIOs | `base/spec/D51.md`, then `firmware/base/grappstar_base/pins.h` once it is updated for D51 |
| Base resistor values and BTS7960 details | `firmware/base/WIRING.md` sections 2 and 4 (unchanged by D51) |
| Jetson software set-up | `jetson/README.md` |

## 1. Tools and consumables

### 1.1 Tools

| Tool | Why | Notes |
|---|---|---|
| Temperature-controlled soldering iron, fine conical tip plus a 2 to 3 mm chisel tip | every joint | 330 to 350 C for leaded solder, 360 to 380 C for lead-free. Chisel tip for 14 AWG, XT60 cups and the 22 AWG power pads |
| Brass wool tip cleaner and tip tinner | keeps the tip shiny | a dull grey tip will not melt solder onto a pad |
| Multimeter with continuity beep, ohms, DC volts, diode test and a 10 A range | every check in this guide | crocodile clip probes or clip-on leads, so both hands stay free |
| 4 short clip leads (crocodile both ends) | bench supply, setting the bucks | insulated jaws |
| Helping hands or a small PCB vice | holds boards and wires | |
| Flush cutters, wire strippers for 14 to 30 AWG | | a stripper with 28 and 30 AWG holes saves the thin strands |
| Fine tweezers, magnifier or loupe (10x) | inspect every joint for stray strands | |
| Desoldering braid (2 mm) and a solder pump | INA219 screw terminal, fixing mistakes | |
| Heat gun (or the side of the iron, carefully) | heat shrink | never a lighter near the cells |
| Small insulated screwdriver | MP1584 trim screw | plastic or ceramic trimmer tool is best |
| Silicone soldering mat, safety glasses, small fan or fume extractor | | glasses also when you clip wire ends |
| Marker pen, masking tape for labels, ruler | label every wire end with its number | |
| Arduino IDE 2 on the Mac, USB-C data cable (dart), USB data cable for the DevKitC (micro-USB or USB-C, MEASURE H5) | flashing | a charge-only cable shows no port |
| iMax B6 charger with its leads, XTAR MC2 | charging | |
| Fire-safe surface for charging (tile, concrete or a LiPo bag) | | |

### 1.2 Consumables

| Item | Amount | For |
|---|---|---|
| Solder 0.5 to 0.8 mm rosin core (63/37 leaded is easiest; lead-free works hotter) | 1 small reel | everything |
| No-clean flux pen | 1 | pads that will not wet, two-wire joints, XT60 |
| Heat shrink: 1.5, 2.5, 3.5, 5, 8 mm | assortment | every joint that could touch something, the diode, the 100 k divider resistor |
| Kapton tape | 1 roll | insulating boards from each other and from the cells |
| Double-sided foam tape | small | DRV8833 boards (run sheet 5.3) |
| Isopropyl alcohol and a toothbrush | | cleaning flux off boards |
| Dart wire (from the v37 cut list, totals below, add 20 percent) | see 1.3 | dart harness |
| 14 AWG silicone red and black | about 1 m each | base wiper and battery |
| 18 AWG red and black | about 0.5 m each | Jetson barrel lead |
| 22 AWG red and black | about 0.5 m each | RC832 tap |
| 26 AWG twisted pair (or two 26 AWG wires you twist) | about 3 m | base contacts |
| Dupont female jumper wires, 20 cm | 10 | ESP32 to BTS7960 |
| Small perfboard (about 30 x 40 mm) | 1 | base dividers |
| Resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k; capacitor 1 uF (and optional 100 nF) | 1 set | base (MEASURE C7) |
| Inline fuse holder with a 1 A fuse | 1 | RC832 tap |
| Spare XT60 plugs | 3 | Y harness (if not made yet) |
| 2S JST-XH balance extension lead (3-pin, male to female) | 1 | dart charge lead (section 4.10) |

### 1.3 Dart wire, totals from the v37 cut list (cut length, before the 20 percent spare)

<!-- DART_TOTALS_BEGIN -->
| Gauge | Colour and total mm |
|---|---|
| 22 AWG | black 255, red 565 |
| 24 AWG | black 295, orange 295 |
| 26 AWG | black 635, orange 90, red 430, white 130 |
| 28 AWG | black 605, blue 115, green 115, grey 260, orange 115, purple 250, red 290, red/white 300, yellow 130 |
<!-- DART_TOTALS_END -->

The drill motor leads (43 to 46) must be silicone wire: they flex on every swing.

## 2. Safety rules (all three systems)

Read these before every session. They are short on purpose.

1. **POWER OFF before you touch a wire.** The first XIAO died because it was wired with the battery live. Before you
   solder, cut, move a wire, plug or unplug a sensor, or fit a fuse:
   - Dart: the **power loop plug is out** (the ON switch in the left flank), the bench LiPo is unplugged, and USB is
     unplugged.
   - Base and rover: the **LiPo XT60 is unplugged** from the Y harness.
   Look at the plug in your hand. Then start. Every step in this guide starts with "POWER OFF" for this reason.
2. **Dart: never USB and the power loop plug in at the same time.** Flash with the loop plug out. (The Schottky
   diode protects the USB port, but the rule stays: it costs nothing.)
3. **Base and rover order:** USB cables in first, battery last. Power down: battery out first. Never pull a sensor or
   signal plug while the battery is in. The one exception: lead #2's XT60 is the motor kill switch and may be pulled
   at any time.
4. **Meter before power.** After any wiring: continuity beep across every supply (red to black must not beep
   steadily). A short chirp that stops is a capacitor charging and is fine. Measure every supply voltage before the
   board that uses it is connected (the MP1584 is set before it is wired).
5. **Antennas on before power.** The dart VTX must have its u.FL antenna clicked on before it ever gets 5 V (a VTX
   without an antenna can burn out in seconds). Screw the RC832 antennas on before it is powered.
6. **Fuses stay in.** The 3S LiPo can push over 100 A into a short. The 20 A (lead #2) and 10 A (lead #1) fuses and
   the 1 A RC832 fuse are never bypassed. Keep the unfused Y harness legs under 10 cm.
7. **Cells and LiPo.** Never let both ends of an 18350 touch metal at the same time. Charge on a fire-safe surface,
   never unattended, never overnight. A puffed, dented or hot pack or cell: stop, put it outside on concrete, then
   recycle it.
8. **Soldering.** The iron is 350 C: always back in its stand. Heat shrink goes on the wire before you solder. Keep the
   iron off printed parts (PLA softens at about 60 C). Glasses on when you clip wire ends. Wash your hands after
   leaded solder. Ventilate.
9. **Moving parts.** Dart: nothing within reach of the augers (cloth winds in and pulls fingers with it; use a
   printed stick or a pencil to load an auger), the leg sweeps about 115 mm over the nose. Base: the wiper is about
   15 N m and self-locking, hands out of the gears and rail while the battery is in; safety glasses and nobody
   within 1 m beside the rail while it is cocked (D51 has no spring guard and no de-cock).
10. **Something smells, smokes, clicks or gets hot:** pull the power at once (dart: loop plug; base: lead #2 XT60 or the
    main XT60). Do not touch the hot part. Find the cause with the power off before you try again.

**Dart "safe to touch"** (after any arm, auto or release test): press STOP on the page, check the status is not
`ARMED`, `FLIGHT`, `ANCHORING` or `RELEASING`, pull the power loop plug, and only then pick the dart up. An armed dart
can start its auto sequence after a knock.

## 3. Skills used in this guide

### 3.1 Soldering a wire to a pad

1. Cut the wire to its length from the table (if unsure, 10 mm longer; trim at the end). Label both ends with its
   number on a strip of masking tape.
2. Strip 3 mm (28 AWG) to 4 mm (22 AWG). Twist the strands tight. Slide the heat shrink on now.
3. Tin the wire: touch the iron to the strands, feed a little solder into the strands (not onto the tip). It should
   wick in and look shiny, not a blob.
4. Through-hole pad: push the tinned end through from the component side, bend it 45 degrees so it stays. Put the iron
   on the pad and the wire together, count 1, feed solder into the joint (not onto the iron), count 2, take the
   solder away, then the iron. A good joint is a shiny small cone that wets the whole pad ring.
5. Let it cool without moving it (3 s). Trim the end flush on the far side. Look with the magnifier: no strand may
   touch the next pad. Tug the wire gently: it must not move.
6. Slide the heat shrink over the joint only if it cannot touch the board's other pads; otherwise use Kapton tape.

**Two or three wires in one pad** (for example MP1584 IN+ takes wires 8 and 9; MP1584 OUT+ takes 15 and 18):
strip both, twist the bare ends together, tin them as one, push them through and solder. If they will not fit
through the hole, solder one through the hole and lay the other flat on the pad ring on the other face of the board
(a lap joint), tinned first. Check with the magnifier that no strand reaches the next pad, then tug each wire.

**Castellated pads (XIAO, MP1584):** tin the pad first (a small dome of solder), hold the tinned wire on it and
reheat until both flow together. Keep each joint under 3 s so the board does not lift its pad.

**Motor end-cap tabs (N20 and drill motors):** quick joints (under 2 s): the tabs sit in plastic and the brushes are
behind them. Tin the tab first, then the wire, then join. On the two right-angle motors the tabs are cut and
folded flat first (step D5).

**JST-XH sockets (the flank seat headers):** plug the mating plug (or the shorting plug) onto the pins while you
solder, so the pins stay straight when the housing warms up. One pin at a time, heat shrink over each pin.

**Removing the INA219 screw terminal:** braid and iron on each of its two pins from below, or cut the plastic body
away with flush cutters and then heat and pull each pin out with tweezers. Clear the holes with the pump.

### 3.2 Using the multimeter

| Mode | Use | Reading |
|---|---|---|
| Continuity (beep) | is A connected to B; is there a short | steady beep = connected (or a short, if it should not be); a short chirp then silence = a capacitor charging, fine |
| Ohms | resistors, motor windings, the DRV8833 SLP check | `OL` = open circuit (nothing connected) |
| Diode | Schottky direction | 0.15 to 0.45 V one way, `OL` the other way |
| DC volts | every supply | red probe on the positive point, black on ground. A minus sign means your probes are swapped or the polarity is wrong |
| 10 A (red lead in the 10 A socket) | base current calibration only | in series with the load; move the red lead back to V afterwards |

Driver boards (DRV8833, BTS7960) and buck modules have diodes inside: from an output to the supply or ground the meter
may beep weakly or read a few hundred ohms in ONE direction. Swap the probes: a real short beeps both ways.

Always meter **with the power OFF** for beep and ohms. Volts are the only readings taken with power on, and then
with clip probes already attached before the power goes in, where possible.

## 4. KEDGE v37 dart

**LEFT and RIGHT**: LEFT is the side on YOUR left when the NOSE POINTS AT YOU. Seen from behind it is the other way
round. "Seen from the LEFT" means the nose points to your right. Every document and the page use this.

### 4.1 How the dart is powered (read once)

- Two 18350 cells in series (2S): 6.0 V empty, 7.4 V nominal, 8.4 V full. The front spring touches cell 1's base (B-), a
  flat metal strip between the cells is the middle tap (BM), the rear plate touches cell 2's button (B+).
- The OTOTEC 2S BMS watches both cells. Its P+ and P- are the protected output.
- **The ON switch is the power loop.** BMS P+ goes to pin 1 of the 2-pin JST-XH socket at the tail, on the left.
  With the shorting plug in, pin 1 joins pin 2, and pin 2 feeds the dart. Plug out = dart off.
- The 3-pin JST-XH charge socket at the tail, on the right, goes straight to the cells (B-, BM, B+) for balance charging.
- Pin 2 of the loop goes to **MP1584 IN+**, and a second wire goes on from that pad to **INA219 VIN+**. The buck's
  current does not pass through the INA219, so the INA219 measures **motor current only**. INA219 VIN- is the
  **motor rail**: DRV#1, then DRV#2, on the pad marked **VIN** (called VM in this guide). There is no buck for the
  motors; the DRV8833 is rated 2.7 to 10.8 V.
- The MP1584 is set to **5.04 V**. It feeds the XIAO 5V pin **through a Schottky diode** (stripe toward the XIAO), the
  VTX 5 V input, and the camera (through the VTX pads). The diode is there because the XIAO's 5V pin is joined to its
  USB socket: without it, USB 5 V could push current back into the buck and the VTX (Seeed asks for a diode on this
  pin for any external supply). The capacitor sits on the XIAO's side of the diode (XIAO 5V to GND), so it feeds
  only the XIAO through a short power blip at impact.
- The XIAO makes 3.3 V. Its 3V3 pin feeds the INA219, the BNO085 and the SLP (wake) pads of both DRV8833.
- Ground: BMS P- is the main ground (MP1584 IN-, from there the DRV8833 GNDs, and MP1584 OUT- to the XIAO GND; the
  MP1584 joins IN- and OUT- on its own board).

Measured currents (v29 bench at 8 V): worm N20 20 to 27 mA free, about 180 mA stall; drill pair 60 to 70 mA free,
about 700 mA stall. Everything together stays under 2 A; the firmware trips at 2000 mA.

### 4.2 Parts (what you have)

| Part | Qty | State, checks before use |
|---|---|---|
| Seeed XIAO ESP32S3 (plain, not Sense) + its FPC WiFi antenna | 1 + 1 spare | in hand. Click the FPC antenna onto the u.FL socket before any WiFi test |
| DRV8833 carrier (Pololu 2130 layout, 20.3 x 12.7 mm, small board with two rows of 8 holes) | 2 on the dart | in hand (the third is a spare). Pad order: table below |
| INA219 board | 1 | the big resistor must be marked **R100** (0.1 ohm): the firmware assumes it. Remove the screw terminal |
| BNO085 (Adafruit) | 1 | VIN, GND, SDA, SCL only; leave INT, RST, PS0, PS1, DI empty |
| MP1584 buck | 1 for the dart ("BUCK 5V") + 1 for the bench ("BUCK 8V") | label them now with tape, see section 8 item 8 |
| OTOTEC 2S 8 A stick BMS | 1 | pads B-, BM, B+, P-, P+ |
| HIBATT IMR 18350 | 2 | wraps intact (one was re-taped), each 3.0 to 4.2 V on the meter |
| JST-XH 2-pin socket + shorting plug; JST-XH 3-pin socket | 1 each | the shorting plug is the ON switch |
| Schottky diode 1N5817 or SS14 | 1 | the stripe end is the cathode |
| Electrolytic capacitor 470 to 1000 uF, 10 V or more, up to 8 mm x 12 mm | 1 | long leg +, striped side - |
| Battery spring, flat AA-holder plate, thin metal strip | 1 each | front spring B-, rear plate B+, BM strip between the cells |
| Caddx Ant camera | 1 | red +, black -, yellow video |
| HGLRC Zeus nano VTX + BetaFPV u.FL 5.8 GHz antenna | 1 + 1 | **check the VTX label or listing accepts 5 V input** (every doc assumes 5 V); set 25 mW |
| Worm N20, right-angle, self-locking, 12 V | 2 used (deploy, leg) + 1 spare (the old foot motor) | |
| Drill gearmotor M3 x 56 threaded shaft, 100 rpm 12 V | 2 used + 1 spare | |
| Bench: Zeee 3S LiPo, XT60 lead #1 with its 10 A fuse | | bench supply for BUCK 8V and for setting BUCK 5V |

Not on the v37 dart: the foot motor, DRV#3, the kick leg. DRV#2 channel B and XIAO D6 / D7 stay empty.

**DRV8833 pad order** (from the maker's drawing; the photos of the boards in hand show the same board). Lay it parts
side up. One end has two SQUARE pads, one in each row: both are GND. Count from that end:

| Row | 1 (square) | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Logic row | GND | VMM (leave empty) | BIN1 | BIN2 | AIN2 | AIN1 | SLP | FLT (leave empty) |
| Motor row | GND | **VIN** (motor supply, "VM" here) | BOUT1 | BOUT2 | AOUT2 | AOUT1 | AISEN (empty) | BISEN (empty) |

In the dart the square-pad end points to the TAIL, the logic row is on the LEFT and the motor row on the RIGHT. Read
the names printed on the board as you solder; if one differs from this table, the board wins.

### 4.3 Pin map (checked against the firmware)

XIAO ESP32S3 pin to GPIO, from the firmware (`kedge_logic.h` `PINS`; the sketch checks each one against the board's
`Dn` macros at compile time with `static_assert`):

| XIAO pin | GPIO | Goes to (wire) | Job | Firmware |
|---|---|---|---|---|
| D0 / D1 | 1 / 2 | DRV#1 AIN1 / AIN2 (33, 34) | deploy N20 (both pods) | `PINS[DEPLOY] = {1, 2, ..., sign +1}` |
| D2 / D3 | 3 / 4 | DRV#1 BIN1 / BIN2 (35, 36) | righting leg N20 (the old kick channel) | `PINS[KICK] = {3, 4, ...}` |
| D8 / D9 | 7 / 8 | DRV#2 AIN1 / AIN2 (37, 38) | both drills in parallel | `PINS[DRILLS] = {7, 8, ...}`, `DRILL_SIGN +1` |
| D6 / D7 | 43 / 44 | nothing | (foot, not fitted; held low) | `PINS[FOOT] = {43, 44}` |
| D4 / D5 | 5 / 6 | INA219 SDA / SCL, then BNO085 (29 to 32) | I2C, INA219 at 0x40, BNO085 at 0x4A (or 0x4B) | `PIN_SDA_GPIO 5`, `PIN_SCL_GPIO 6` |
| D10 | 9 | nothing on the first build | optional video power switch | `PIN_VIDEO_GPIO 9` |
| 3V3 | | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN (23 to 26) | logic power | |
| 5V | | MP1584 OUT+ through the Schottky (15, 16), capacitor + (47) | XIAO supply | |
| GND | | MP1584 OUT- (17), INA219 GND (27), capacitor - (48) | | |

Other firmware facts used below: PWM 20 kHz, 8 bit; INA219 0.1 ohm shunt, 3.2 A range, current read positive for
VIN+ to VIN-; WiFi access point `KEDGE`, password `grappstar`, address 192.168.4.1; sketch refuses to compile unless
"USB CDC On Boot" is Enabled (otherwise Serial would use D6 / D7). Battery thresholds: `low` under 6.8 V and
`critical` under 6.4 V at rest; fault `LOW_RAIL` under 5.6 V while a motor runs; over-current trip 2000 mA.

**Motor directions** (the firmware convention: key 1 = pods down, key 2 = leg out, key 3 = drills in):

| Key | Must do | Wrong way: POWER OFF, then |
|---|---|---|
| `1` pods down | seen from the dart's LEFT side (nose to your right), the deploy N20 stub turns **ANTICLOCKWISE**, and the pods swing the drills from lying back along the flanks to pointing down and aft | swap wires 39 and 40 at DRV#1 AOUT1 / AOUT2 |
| `2` leg out | seen from the LEFT, the leg N20 stub turns **CLOCKWISE**: the leg lifts off the tail and swings over the nose | swap wires 41 and 42 at DRV#1 BOUT1 / BOUT2 |
| `3` drills in | both augers screw in. Seen from the arm (motor) end looking toward the tip: **LEFT auger (left-hand flights) ANTICLOCKWISE, RIGHT auger (right-hand flights) CLOCKWISE**. | both wrong: swap wires 37 and 38 at DRV#2 AIN1 / AIN2. Only one wrong: swap that drill's own two leads on AOUT1 / AOUT2 |

The direction is set by the leads, not in the firmware (`PINS[DEPLOY]` sign stays +1): the key 1 check above decides.

### 4.4 Wiring table

Pad to pad, from `kedge/pack_v37/wire_cut_list.csv` (48 wires). The lengths are measured along each wire's way
through the CAD, plus 10 percent and at least 25 mm. "Same pad" means a second wire into a pad that already has one
(section 3.1). This table is filled from the cut list by `make_electronics.py`: do not edit it by hand.

<!-- DART_WIRES_BEGIN -->
| # | From | To | Colour | Gauge | Cut mm | Note |
|---|---|---|---|---|---|---|
| 1 | Front spring (B-, cell 1 base) | BMS B- | black | 22 AWG | 35 | solder to the spring tab before the cells go in; out the front bulkhead's left window to the BMS's front end |
| 2 | BM strip tab (between the cells) | BMS BM | white | 26 AWG | 40 | solder before the cells go in; the tab sits 0.4 under the cell tops |
| 3 | Rear plate (B+, cell 2 button) | BMS B+ | red | 22 AWG | 70 | out the rear bulkhead's left window, forward beside cell 2 |
| 4 | BMS B- | Charge socket pin 1 (JST-XH 3-pin, right, tail face) | black | 26 AWG | 155 | balance charge; behind the rear bulkhead to the right header |
| 5 | BMS BM | Charge socket pin 2 (JST-XH 3-pin, right, tail face) | white | 26 AWG | 90 |  |
| 6 | BMS B+ | Charge socket pin 3 (JST-XH 3-pin, right, tail face) | red | 26 AWG | 90 |  |
| 7 | BMS P+ | Power loop socket pin 1 (JST-XH 2-pin, left, tail face) | red | 22 AWG | 80 | the shorting plug is the ON switch |
| 8 | Power loop socket pin 2 | MP1584 IN+ | red | 22 AWG | 175 | round behind the rear bulkhead to the right, forward beside the cells, up over the front bulkhead |
| 9 | MP1584 IN+ (same pad) | INA219 VIN+ | red | 22 AWG | 120 | the buck taps before the shunt |
| 10 | INA219 VIN- | DRV#1 VM (marked VIN) | red | 22 AWG | 65 | motor rail 6.0 to 8.4 V |
| 11 | DRV#1 VM (marked VIN) | DRV#2 VM (marked VIN) | red | 22 AWG | 55 | deck 2 neighbours |
| 12 | BMS P- | MP1584 IN- | black | 22 AWG | 70 | main ground |
| 13 | MP1584 IN- (same pad) | DRV#1 GND | black | 22 AWG | 100 |  |
| 14 | DRV#1 GND | DRV#2 GND | black | 22 AWG | 50 |  |
| 15 | MP1584 OUT+ (5.04 V) | Schottky anode (diode stripe toward the XIAO) | orange | 24 AWG | 120 | set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink, at the XIAO end |
| 16 | Schottky cathode (stripe) | XIAO 5V | orange | 24 AWG | 30 | keep it short: the diode sits on the XIAO's 5V pad |
| 17 | MP1584 OUT- | XIAO GND | black | 24 AWG | 140 |  |
| 18 | MP1584 OUT+ | VTX 5V in | orange | 26 AWG | 90 | down through deck 2's left window |
| 19 | MP1584 OUT- | VTX GND | black | 26 AWG | 80 |  |
| 20 | VTX 5V in (same pad) | Camera + (red) | orange | 28 AWG | 115 | optional for the MVP: fit the camera, do not wire it yet; forward through the front bulkhead's right window, beside the carrier, through the camera hole |
| 21 | VTX GND (same pad) | Camera - (black) | black | 28 AWG | 125 |  |
| 22 | Camera video (yellow) | VTX video in | yellow | 28 AWG | 130 |  |
| 23 | XIAO 3V3 | DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN) | red/white | 28 AWG | 105 | wakes the driver; meter check first (WIRING.md step B6) |
| 24 | DRV#1 SLP | DRV#2 SLP | red/white | 28 AWG | 50 |  |
| 25 | XIAO 3V3 | INA219 VCC | red/white | 28 AWG | 90 |  |
| 26 | INA219 VCC | BNO085 VIN | red/white | 28 AWG | 55 | deck 1 neighbours |
| 27 | XIAO GND | INA219 GND | black | 28 AWG | 75 |  |
| 28 | INA219 GND | BNO085 GND | black | 28 AWG | 60 |  |
| 29 | XIAO D4 | INA219 SDA | blue | 28 AWG | 60 | I2C SDA |
| 30 | INA219 SDA | BNO085 SDA | blue | 28 AWG | 55 |  |
| 31 | XIAO D5 | INA219 SCL | green | 28 AWG | 55 | I2C SCL |
| 32 | INA219 SCL | BNO085 SCL | green | 28 AWG | 60 |  |
| 33 | XIAO D0 | DRV#1 AIN1 | purple | 28 AWG | 105 | deploy (along deck 2's left edge) |
| 34 | XIAO D1 | DRV#1 AIN2 | grey | 28 AWG | 95 | deploy (along deck 2's left edge) |
| 35 | XIAO D2 | DRV#1 BIN1 | purple | 28 AWG | 80 | righting leg (along deck 2's left edge) |
| 36 | XIAO D3 | DRV#1 BIN2 | grey | 28 AWG | 90 | righting leg (along deck 2's left edge) |
| 37 | XIAO D8 | DRV#2 AIN1 (only AIN1: NO bridge to BIN1) | purple | 28 AWG | 65 | drills |
| 38 | XIAO D9 | DRV#2 AIN2 (only AIN2: NO bridge to BIN2) | grey | 28 AWG | 75 | drills |
| 39 | DRV#1 AOUT1 | Deploy N20 + (red) | red | 28 AWG | 120 | v37: over the front bulkhead, down the right channel, across and down the lead passage behind the holder, forward under the cradle's front wall to the end-cap tabs (never across the belly hooks) |
| 40 | DRV#1 AOUT2 | Deploy N20 - (black) | black | 28 AWG | 150 |  |
| 41 | DRV#1 BOUT1 | Leg N20 + (red) | red | 28 AWG | 170 | v37: down the right channel, across and down the lead passage, in at the back of the holder's slot to the end-cap tabs (solder before the holder goes in; 40 mm slack) |
| 42 | DRV#1 BOUT2 | Leg N20 - (black) | black | 28 AWG | 195 |  |
| 43 | DRV#2 AOUT1 | Drill motor RIGHT + (red) | red | 26 AWG | 160 | deck 2's right edge forward, a service loop aft beside the boards (35 mm), out of the right rail's lead slot (x 60.5 to 61.5, z 13.5 to 15.9), into the arm's lead hole on the shoulder's top (silicone wire) |
| 44 | DRV#2 AOUT2 | Drill motor RIGHT - (black) | black | 26 AWG | 225 |  |
| 45 | DRV#2 AOUT1 (same pad as the RIGHT red) | Drill motor LEFT - (black) SWAPPED | black | 26 AWG | 175 | reversed on purpose: the pair counter-rotates (left pod = left-hand auger, as v35) |
| 46 | DRV#2 AOUT2 (same pad as the RIGHT black) | Drill motor LEFT + (red) SWAPPED | red | 26 AWG | 180 |  |
| 47 | Capacitor + (long leg, 470 to 1000 uF) | XIAO 5V (the Schottky's cathode side) | orange | 24 AWG | 145 | v36: on the XIAO side of the Schottky, so it holds the XIAO up through a cell-contact bounce; the can stands in the tail bay |
| 48 | Capacitor - (striped leg) | XIAO GND | black | 24 AWG | 155 |  |
<!-- DART_WIRES_END -->

The picture shows where each wire lands (you look down on both decks, nose at the bottom, pointing at you). The
MP1584's plus and minus sides are a guess in the picture: **read the labels on the board**.

![Both decks from above with the wire numbers](../../kedge/out37/review/boards.png)

**Order.** Both decks are wired on the bench as one piece, then slid into the frame from the tail together. Eight
joints are made last, on top of deck 2: **8, 12, 39 to 42, 47, 48**, then the drill leads 43 to 46. To take the
decks out later you undo only these. Wires 23 and 24 (SLP) may be left out: this driver board wakes itself up.

Two not in the cut list but used during the build: the **bench leads** (two clip leads from BUCK 8V to the MP1584 IN+
and IN- pads, removed before the cells go in) and the **charge lead** (section 4.10).

### 4.5 Wiring diagram

![KEDGE v37 dart wiring (numbers = cut list wires)](electronics/dart_v37.png)

Source `docs/build/electronics/dart_v37.dot`; also as `dart_v37.svg` (zoomable). The run sheet
`kedge/pack_v37/KEDGE_v37_run_sheet.pdf` has the mechanical steps.

### 4.6 Build order with checks

Work on the two decks out of the frame. If they are not printed yet, D1 to D7 can be done on a piece of card with the
boards taped in the places shown in 4.4: deck 1 with the VTX, INA219 and BNO085, deck 2 with the MP1584, DRV#1, DRV#2
and the XIAO. Hold deck 2 over deck 1, 7.6 mm apart, while you cut and solder the wires that go between them.

Each step starts POWER OFF (section 2 rule 1). "Check" lines must all pass before the next step.

**D1. POWER OFF. Parts check and prep (no soldering to each other yet).**
- Meter each board on beep: the INA219 VIN+ to VIN- reads almost 0 ohm (that is the shunt, correct); every other pair
  of power pads must not beep steadily: DRV8833 VM to GND, MP1584 IN+ to IN-, MP1584 OUT+ to OUT-, BMS P+ to P-.
- INA219: read the big resistor: **R100**. Remove the screw terminal (section 3.1).
- **Find the SLP pad on both DRV8833** (pad named SLP, nSLEEP or EEP). Meter on **ohms** from that pad to VIN
  (the motor supply, VM). Check: tens of kilohms or more, or `OL`. **Under 50 ohms means this board ties SLP to the motor
  supply: do not connect 3V3 to it** (on a generic board with a solder bridge from SLP to VCC, open the bridge first).
  A Pololu board pulls SLP up on its own; the 3V3 wire is still fitted, as the firmware docs specify.
- Label the bucks with tape: **BUCK 5V** (goes in the dart) and **BUCK 8V** (bench supply).
- Each 18350: 3.0 to 4.2 V on the meter. Charge them in the XTAR MC2 now (they are loose).
- Schottky diode, loose, meter on diode test: red probe on the plain end (anode), black on the stripe (cathode): 0.15 to
  0.45 V; probes swapped: `OL`. Now you know which way it goes.
- Check: every reading above as stated; INA219 says R100; you know which pad is SLP on each driver.

**D2. Flash the bare XIAO (USB only, nothing soldered to it).** Section 4.7. Click the FPC antenna on first.
- Check: Serial Monitor shows `KEDGE v4.5 (v37) ready.`; `z` finds `0 device(s)`;
  your phone sees the WiFi network `KEDGE`. This proves the XIAO, the cable and the IDE before any soldering. Unplug
  USB.

**D3. POWER OFF. Set BUCK 8V (bench supply) to 8.0 V.**
1. Solder (or clip) BUCK 8V IN+ / IN- to the fused end of XT60 lead #1 (red to IN+, black to IN-). Nothing on the
   output. Free ends taped.
2. Meter on beep: IN+ to IN- must not beep steadily.
3. Clip the meter (DC volts) onto OUT+ (red) and OUT- (black).
4. Hands clear. Plug the LiPo into lead #1. Turn the trim screw slowly until the meter reads **8.0 V** (it can take
   many turns; anticlockwise usually lowers it). Unplug the LiPo.
- Check: 8.0 V, positive. Mark "8.0 V" on its tape.

**D4. POWER OFF. Set BUCK 5V (the dart buck) to 5.04 V.** The same as D3 on the other MP1584, to **5.04 V**. Then
unplug the LiPo and take its input leads off lead #1 (the dart buck gets its input from the dart later, wires 8 and
12).
- Check: 5.04 V (5.00 to 5.08 is fine), positive. Mark "5.04 V".

**D5. POWER OFF. Motor leads and a one-second motor test.**
1. The two right-angle N20s (deploy, leg): melt the old wires off, cut each tab to about 2 mm, bend it flat against the
   motor's back, pointing outward, and solder a 28 AWG lead flat along it. Nothing may stand more than 1.2 mm off the
   motor's back, or the motor does not fit its pocket (try it in the fit coupon's motor gauge). Deploy: wires 39 red,
   40 black. Leg: 41 red, 42 black. The two drill motors: 26 AWG silicone leads, tabs cut and folded the same way: right
   drill 43 red, 44 black; left drill 46 red, 45 black. Lengths as in 4.4. Label each lead with its wire number.
2. Clip each motor for one second to BUCK 8V's output (LiPo in, then out): it turns. Note nothing else; direction is
   checked later in the dart.
- Check: every motor turns smoothly; ohms across each motor's leads: worm N20 roughly 20 to 60 ohm, a drill motor
  roughly 10 to 40 ohm (brushed motors vary with rotor position; never 0.0, never `OL`).

**D6. POWER OFF. Sensors: XIAO to INA219 to BNO085 (wires 25 to 32).**
Solder in this order: 25 (XIAO 3V3 to INA219 VCC), 27 (XIAO GND to INA219 GND), 29 (D4 to SDA, blue), 31 (D5 to SCL,
green), then from the INA219 on to the BNO085: 26 (VCC to VIN), 28 (GND), 30 (SDA), 32 (SCL). Twist 30 and 32 loosely
with 28.
- Check (meter on beep, nothing powered): XIAO 3V3 beeps to INA219 VCC and BNO085 VIN. XIAO D4 beeps to both SDA pads,
  D5 to both SCL pads. D4 does NOT beep to D5. 3V3 does NOT beep steadily to GND.
- Check (USB only, battery side not even built yet): plug USB in, Serial Monitor, type `z`: **`0x40` and `0x4a`** (or
  `0x4b`). Unplug USB. Neither found: re-check 25 to 32. Only one found: that board's four wires.

**D7. POWER OFF. Driver logic: SLP and inputs (wires 23, 24, 33 to 38).**
1. 23: XIAO 3V3 to DRV#1 **SLP** (the pad you found in D1; never VIN or VMM). 24: DRV#1 SLP to DRV#2 SLP.
2. 33 to 36: D0, D1, D2, D3 to DRV#1 AIN1, AIN2, BIN1, BIN2 (purple, grey, purple, grey).
3. 37, 38: D8, D9 to DRV#2 AIN1, AIN2 only. No bridge to BIN1 / BIN2. DRV#2 BIN1, BIN2, BOUT1, BOUT2 stay empty.
- Check (beep): 3V3 beeps to both SLP pads. SLP does NOT beep to VM on either board. D0 to D1, D1 to D2, D2 to D3,
  D8 to D9: none beep. DRV#2 AIN1 to BIN1 and AIN2 to BIN2: none beep. XIAO D6 and D7 beep to nothing.
- Check (USB only): `z` still finds 0x40 and 0x4a. Unplug USB.

**D8. POWER OFF. BMS, sockets and the cell contacts (wires 1 to 7).** Cells NOT in.
1. Front spring lead (B-) to BMS B- (1, black 22 AWG). BM strip to BMS BM (2, white 26 AWG; solder it to the strip
   before the cells go in). Rear plate lead (B+) to BMS B+ (3, red 22 AWG): the run sheet's first steps place them.
2. Charge socket: BMS B- to pin 1 (4, black), BM to pin 2 (5, white), B+ to pin 3 (6, red). Plug the 3-pin plug on
   while you solder (section 3.1). Pin 1 is the pin marked with the small triangle or "1" on the housing: write down
   which end it is.
3. Power loop socket: BMS P+ to pin 1 (7, red 22 AWG).
- Check (beep): spring lead to BMS B- and to charge pin 1; BM strip to BMS BM and charge pin 2; rear plate to BMS B+
  and charge pin 3; BMS P+ to loop pin 1. Charge pins 1, 2, 3: no beep between any two. Loop pin 1 to pin 2: no beep
  with the shorting plug out, beep with it in.

**D9. POWER OFF. Main rail and grounds (wires 8 to 14).**
1. 9: MP1584 IN+ (BUCK 5V) to INA219 **VIN+**. 10: INA219 **VIN-** to DRV#1 VIN (VM). 11: DRV#1 VIN to DRV#2 VIN.
2. 13: MP1584 IN- to DRV#1 GND. 14: DRV#1 GND to DRV#2 GND (each board has two GND pads, the square ones: use one for
   the wire in, the other for the wire on).
3. With the decks in the frame (last joints): 8: loop pin 2 to MP1584 IN+ (same pad as 9). 12: BMS P- to MP1584 IN-
   (same pad as 13).
- Check (beep): loop pin 2 to MP1584 IN+ and INA219 VIN+. INA219 VIN- to both DRV VIN pads. BMS P- to MP1584 IN- and
  both DRV GND pads. **VIN+ / VIN- not swapped** on the INA219: wire 9 is on VIN+ (a swap shows as negative current and
  the firmware reports `INA219 MISSING`).
- Check (beep): loop pin 2 to BMS P-: no steady beep. Both VM pads to GND: no steady beep.

**D10. POWER OFF. 5 V branch, VTX and camera (wires 15 to 22, 47, 48).**
1. **Click the u.FL antenna onto the VTX now.** Never power the VTX without it.
2. 15: MP1584 OUT+ to the Schottky anode (the end WITHOUT the stripe). 16: Schottky cathode (stripe) to XIAO **5V**,
   short: the diode sits at the XIAO. Heat shrink over the diode and both joints.
3. 17: MP1584 OUT- to XIAO GND. 18: OUT+ to VTX 5 V in. 19: OUT- to VTX GND.
4. 20, 21: VTX 5 V and GND pads (same pads) to the camera red and black. 22: camera yellow to VTX video in, twisted with
   21. They run forward through the front wall's right window. (The camera can wait: leave 20 to 22 out on the first
   build.)
5. 47, 48 (last joints, decks in the frame): capacitor long leg (+) to XIAO **5V** (the diode's stripe side), striped leg
   (-) to XIAO GND. Heat shrink each leg.
- Check (diode test): red probe on MP1584 OUT+, black on XIAO 5V: 0.15 to 0.45 V. Probes swapped: a much higher
  reading or `OL` (in the circuit the other boards can give some reading; the loose-diode test in D1 is the real one).
- Check (beep): MP1584 OUT+ to VTX 5 V and camera red; OUT- to XIAO GND, VTX GND, camera black. OUT+ to OUT-: no
  steady beep. XIAO 5V to GND: a chirp (the capacitor charging) then silence. 3V3 to GND: no steady beep.
- Check (polarity, by eye): capacitor long leg on XIAO 5V. A reversed electrolytic can burst.

**D11. POWER OFF. Deploy and leg motors (wires 39 to 42).** The motors in the frame, their leads up over the front wall,
both decks slid in (run sheet section 4).
1. 39, 40: DRV#1 AOUT1 to deploy red, AOUT2 to deploy black.
2. 41, 42: DRV#1 BOUT1 to leg red, BOUT2 to leg black.
- Check (ohms): AOUT1 to AOUT2 reads the deploy winding (tens of ohms), BOUT1 to BOUT2 the leg winding. Never 0.0.
- Check (beep): no AOUT pad beeps to a BOUT pad. No motor pad beeps steadily to VM or GND (a weak beep one way only is the driver's internal diode, section 3.2).

**D12. POWER OFF. The whole-harness meter check** (cells out, bench supply not connected, USB out):

| Test (beep unless noted) | Must |
|---|---|
| Loop pin 2 (rail +) to BMS P- (ground) | no steady beep |
| INA219 VIN- (motor rail) to ground | no steady beep (short chirp OK) |
| MP1584 OUT+ to OUT- | no steady beep |
| XIAO 5V to GND | chirp (the capacitor), then silence |
| XIAO 3V3 to GND | no steady beep |
| Ground net: BMS P-, MP1584 IN- and OUT-, DRV#1 GND, DRV#2 GND, XIAO GND, INA219 GND, BNO085 GND | all beep to each other |
| 3V3 net: XIAO 3V3, DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN | all beep to each other; none to VM |
| Neighbours on the XIAO: left row D0-D1, D1-D2, D2-D3, D3-D4, D4-D5, D5-D6; right row 5V-GND, GND-3V3, 3V3-D10, D10-D9, D9-D8, D8-D7 | none beep steadily (GND-3V3 may chirp) |
| DRV#2 AIN1-BIN1, AIN2-BIN2; DRV#2 BOUT1, BOUT2 | no beep; BOUT pads beep to nothing |
| Ohms: DRV#1 AOUT1-AOUT2, BOUT1-BOUT2 | motor winding, never 0.0 |
| Charge socket pin 3 to pin 1 (no cells yet) | no steady beep |
| Diode test across the Schottky (MP1584 OUT+ red, XIAO 5V black) | 0.15 to 0.45 V |

Every line passes, or you do not go on. Look over every joint with the magnifier once more.

**D13. First power-on on the bench supply (cells NOT in).** Section 4.8, part A.

**D14. Direction and free-current tests on the bench supply.** Section 4.9, tests T1, T2, T3, T5 and T6 (T4, the
drills, comes after D16).

**D15. Cells in and first power-on on the cells.** Section 4.8, part B.

**D16. POWER OFF. Drill leads (wires 43 to 46), decks in the frame, covers off.** The run sheet's drill lead step gives
the route (a loop beside the boards, out through the narrow slot in each side rail, down through the arm) and the
length to leave outside.
1. RIGHT drill: red to DRV#2 **AOUT1** (43), black to **AOUT2** (44).
2. LEFT drill, **swapped on purpose**: black to **AOUT1** (45, same pad as 43), red to **AOUT2** (46, same pad as 44).
   Two wires per pad, twisted and tinned together (section 3.1). The swap makes the pair counter-rotate.
- Check (beep): AOUT1 beeps to the right drill red AND the left drill black; AOUT2 to the right black AND the left red.
  AOUT1 to AOUT2 must not beep; ohms there reads the two windings in parallel (roughly 5 to 20 ohm), never 0.0.
- Then section 4.9 test T4 (drill directions), with the drill motors still on the bench.

**D17. Before the covers go on:** last USB flash, and confirm OTA works (section 4.7). The USB-C socket is behind the
tail cover's window: a slim plug fits with the cover on, otherwise take the cover off (two screws).

### 4.7 Flashing the dart firmware

Once, in the Arduino IDE 2 on the Mac:

1. Arduino IDE > Settings > Additional boards manager URLs:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. Tools > Board > Boards Manager: install **esp32 by Espressif Systems** (3.3.12 tested; 2.0.17 also compiles).
3. Tools > Manage Libraries: install **Adafruit BNO08x** (1.2.7 tested) and say yes to its dependencies (Adafruit
   BusIO, Adafruit Unified Sensor). The INA219 library is not needed (the sketch reads the chip directly).
4. File > Open `firmware/dart/kedge_dart/kedge_dart.ino` (the folder name must stay `kedge_dart`; `kedge_logic.h`
   opens as a second tab).

Board settings:

| Setting | Value |
|---|---|
| Tools > Board | esp32 > **XIAO_ESP32S3** |
| USB CDC On Boot | **Enabled** (the default for this board; Disabled makes the sketch refuse to compile, on purpose) |
| Everything else | default |
| arduino-cli users | on this board `CDCOnBoot=default` means Enabled and `CDCOnBoot=cdc` means Disabled |

Upload over USB:

1. **Power loop plug out.** Plug the XIAO into the Mac with a USB-C data cable.
2. Tools > Port: the new `/dev/cu.usbmodem...`.
3. Upload. Wait for "Hard resetting via RTS pin".
   No port, or the upload fails: hold the XIAO's **B** (boot) button, tap **R** (reset), release B, upload again, then
   tap R once.
4. Tools > Serial Monitor, 115200 baud, "No line ending". Expect `KEDGE v4.5 (v37) ready. 1/! pods down/up ...`
   (v37 uses the same firmware). Type `z`, Enter: on a wired dart `0x40` and `0x4a` (or `0x4b`).
   Blank monitor: right port, 115200, tap R.

Upload over WiFi (OTA, no need to open anything): USB out, loop plug in, join `KEDGE` (password
`grappstar`), Tools > Port > network port **kedge**, Upload. Any motor stops and the dart disarms when it starts.

Optional before flashing: `cd firmware/dart/test && ./run_tests.sh --quick` (needs g++ and python3; Mac: run
`xcode-select --install` once) prints `ALL PASS`.

### 4.8 First power-on

**Part A: on the bench supply (cells not in, D13).**

1. POWER OFF: no cells, USB out, LiPo unplugged, power loop plug OUT (it stays out on the bench supply, so nothing
   feeds back into the BMS). VTX antenna on. XIAO FPC antenna on. No couplers, pods or leg on: nothing
   touches the motor shafts.
2. Meter BUCK 8V's output once more: LiPo in, 8.0 V, LiPo out.
3. Clip BUCK 8V OUT+ to the dart's **MP1584 IN+** pad and OUT- to its **MP1584 IN-** pad (the main ground).
   Check twice: red to IN+, black to IN-. Clip the meter (DC volts) from IN+ to IN-.
4. Hands clear. Plug the LiPo into lead #1. Watch for 30 s: the XIAO LED lights, nothing moves, nothing smells. Hold
   a finger NEAR (not on) each board: nothing warm. Anything wrong: unplug the LiPo at once.
5. Measure (red probe on the point, black on ground):

| Point | Must read |
|---|---|
| MP1584 IN+, INA219 VIN+ | 8.0 V (the bench supply) |
| INA219 VIN- (motor rail), DRV#1 VM, DRV#2 VM | 8.0 V (a few mV lower) |
| MP1584 OUT+ | 5.00 to 5.08 V |
| XIAO 5V pin (after the diode) | 4.55 to 4.85 V |
| XIAO 3V3, INA219 VCC, BNO085 VIN, DRV#1 SLP, DRV#2 SLP | 3.25 to 3.35 V |
| VTX 5 V pad, camera red | 5.00 to 5.08 V |
| DRV AIN / BIN inputs (no key pressed) | 0 V |

6. Phone: join `KEDGE` (password `grappstar`), open `http://192.168.4.1`. Status must show `IDLE`, `INA219 ok`,
   `BNO085 ok`, rail about 8.0 V, third line `battery ok`.
7. Unplug the LiPo. Leave the clips on for the bench tests (section 4.9).

**Part B: on the cells (D15).**

1. POWER OFF: LiPo unplugged, **bench clips removed** (nothing of the bench supply may stay in the dart), USB out,
   loop plug out.
2. Cells in: cell 1 BASE forward against the spring, the BM strip against its button, cell 2 base against the strip,
   button against the rear plate.
3. Meter (no plug in yet): charge socket pin 3 (red probe) to pin 1: **7.4 to 8.4 V, positive** (cells charged in D1).
   Pin 2 to pin 1: 3.7 to 4.2 V (cell 1). Pin 3 to pin 2: 3.7 to 4.2 V (cell 2). BMS P+ to P-: the same as pin 3 to 1.
   Loop socket pin 1 to ground: the pack voltage. Loop pin 2 to ground: 0 V (plug out).
4. Antennas on. Hands clear. **Insert the power loop plug.** Nothing moves, nothing gets warm in 30 s.
5. Page: `IDLE`, `INA219 ok`, `BNO085 ok`, rail matches the metered pack voltage within 0.15 V, `battery ok 7.xx V`.
6. Power off: pull the loop plug.

### 4.9 Bench tests and pass criteria

The full procedure is `firmware/dart/BENCH_TEST.md` (the differences are in this table). Before
every power-on with the motors fitted: fold the pods (`!`) and the leg (`@`) to their stops first; the firmware counts
their travel from power-on. Press `i` before each hold to reset the peak current.

| Test | When | How | Pass |
|---|---|---|---|
| T1 Power and current sensor (BT step 1) | bench supply | meter VIN+ to ground; compare `rail` on the page; idle `current`; run a motor | rail within 0.15 V of the meter; idle current 0 to 5 mA; current POSITIVE while a motor runs |
| T2 BNO085 (BT step 2) | bench or cells | key `b`; tilt the decks nose up, roll them | about 1.00 g at rest; roll or pitch changes about 90 degrees; belly down reads `upright` (tilt under 15) |
| T3 Pods direction and stall (BT step 3) | bench supply, deploy N20 in the frame | marker dot on the stub; hold `1` for 1 s | stub ANTICLOCKWISE seen from the left; free current about 20 to 30 mA |
| T4 Drills (BT step 4) | after D16, drill motors on the bench | hold `3` for 2 s, watch each shaft from the motor's back end | LEFT anticlockwise, RIGHT clockwise; pair free 60 to 70 mA; a pencil on a flight raises the current |
| T5 Leg direction (BT step 5.1) | bench supply, leg N20 in the frame | marker dot on the stub; hold `2` for 1 s | stub CLOCKWISE seen from the left; free about 20 to 30 mA |
| T6 No foot (BT step 6) | any | press `4`, then `$` | page says `refused: no foot on v34`, nothing turns |
| T7 IMU axes (BT step 7) | cells, assembled | `/flightlog` last sample with the dart belly down, nose up, on its right side | you know which chip axis is up, nose and left; write `imuUpAxis`, `imuNoseAxis` |
| T8 Flight log (BT step 8) | cells | arm log-only, drop on a towel | `FLIGHT` then `LANDED`; `/flightlog` frozen with samples |
| T9 Pods travel and stall at the stops (BT step 3.2 to 3.4) | assembled | hold `1` to the down stop, `!` to the fold stop; time `1` three times | stops by itself (`stalled: deploy at ... mA`); write the stall mA and the middle travel time (default 1400 ms) |
| T10 Leg swing (BT step 5.2, 5.3) | assembled | hold `2` to the nose-top bed, `@` back | stops by itself both ends; `leg travel from folded NNNN ms` about 3800 |
| T11 Anchor, release and righting on soil (BT step 9) | assembled, damp soil | `AUTO anchor`, then `RELEASE`; then from the back and each flank | `ANCHORED`, holds a gentle pull, `released`; righting reaches `upright after N righting moves` |
| T12 Thresholds (BT step 10) | after T3 to T11 | write the measured numbers into `struct Tuning`, re-run the PC tests, upload, repeat T9, T10 | the stops still work |
| T13 Camera picture (BT step 12.4) | after the rover side (section 6) | RC832 on the VTX channel | clean picture on the RC832 / Jetson page |

Bring back for the REPORT: the numbers from T1 to T5, T7 and T9 to T11.

### 4.10 Charging the dart

The cells sit inside the closed dart, so charge through the 3-pin socket at the tail (right side), power loop plug OUT.

**Make the charge lead once** (POWER OFF, nothing plugged in): the iMax B6 needs its main leads AND the balance lead on
the pack before it will balance charge. Take a 2S JST-XH balance extension (3-pin, male to female). Cut it in the
middle. Rejoin the three wires colour to colour (solder, heat shrink). At the black (pin 1) and red (pin 3) joints,
also solder a 22 AWG tail about 150 mm long, black and red, ending in bare tinned ends in heat shrink sleeves that
leave 8 mm showing (for the B6's crocodile clips). Mark the red tail "+".

Check the lead: plug it into the dart's charge socket (loop plug out). Meter the red tail (red probe) to the black tail:
**pack voltage, positive**. The balance plug end: pin 3 to pin 1 the same. Negative: the extension is wired the other
way round from the socket; fix it before the charger ever sees it.

Charging:

1. Dart on the fire-safe surface, loop plug out.
2. B6: program **LiIo** (Li-ion), **BALANCE**, **2S**, **0.5 A** (1.0 A at most). LiIo on the B6 stops at 4.1 V per
   cell (8.2 V): a little under full, gentle on the cells. Never the LiPo 3S program.
3. Charge lead into the dart. Balance plug into the B6's 2S balance port; crocodile clips: red to the red tail, black
   to the black tail. Start; the B6 must show 2S (it shows "connection break" if a lead is off).
4. Stay nearby. When it finishes: unplug the B6 clips, then the lead from the dart. Cover the charge socket (a piece of
   tape): its pins are the bare cells with no fuse.

Alternative: take the cells out (opening the dart) and charge them in the XTAR MC2.

### 4.11 Troubleshooting

| Symptom | Likely cause | Fix (POWER OFF first) |
|---|---|---|
| No serial port on the Mac | charge-only cable; XIAO not in boot mode | data cable; hold B, tap R, release B, upload |
| Sketch does not compile: "Set Tools > USB CDC On Boot: Enabled" | setting Disabled | Tools > USB CDC On Boot: Enabled |
| Serial Monitor blank | wrong port or baud; missed the start text | port, 115200, tap R |
| `z` finds nothing | SDA / SCL swapped or open; 3V3 or GND missing to the sensors | beep D4 to both SDA, D5 to both SCL, 3V3 and GND to VCC / VIN |
| `z` finds only 0x40 or only 0x4a | that board's four wires | beep wires 26, 28, 30, 32 (BNO085) or 25, 27, 29, 31 (INA219) |
| Page: `INA219 MISSING` while `z` sees 0x40 | VIN+ and VIN- swapped (negative current) | swap wires 9 and 10 at the INA219 |
| `current` reads about 10 times too high or low | INA219 shunt is not R100 | fit a board with R100 (the firmware assumes 0.1 ohm) |
| Nothing powers on from the cells, but B+ to B- is right | BMS output off (asleep after the cells went in) or loop plug not making contact | meter P+ to P-; if 0 V, connect the charger for a few seconds (section 4.10) to wake the BMS; re-seat the plug |
| Pack reads 0 V or one cell 0 V at the charge socket | a cell in backwards, a contact not touching | cells out; check the spring and plates, cell direction (base forward) |
| XIAO resets when a motor starts | weak contact at the cells or the loop plug; capacitor missing | press the cells, check the plug; check the capacitor (47, 48) |
| A motor does not run, others do | its two output wires, its input pair, or SLP not at 3.3 V | beep the pair; meter SLP to ground with power on: 3.3 V |
| Neither DRV8833 runs any motor | SLP at 0 V, motor rail open (wire 10), or a missing driver GND (13, 14) | meter VM and SLP with power on |
| Motor turns the wrong way | normal on a first build | section 4.3 table |
| Drills: one screws in, one out | that drill's leads | swap only that drill's two leads on AOUT1 / AOUT2 |
| `rail` far from the meter | INA219 bus reads after the shunt: tens of mV low is normal; more means a bad joint on wire 8, 9 or 10 | reflow those joints |
| No video on the RC832 | VTX antenna, channel, 5 V missing, camera yellow not on video in | meter VTX 5 V; re-check 20 to 22; step the RC832 channels |
| VTX very hot | powered without its antenna, or set above 25 mW | antenna on; set 25 mW; let it cool before testing again |
| `battery low` / `critical` | cells at 6.8 / 6.4 V at rest | charge (section 4.10) |
| WiFi `KEDGE` missing | XIAO not running, or its FPC antenna is off | check the XIAO LED, the antenna; USB serial output |
| Motor or board gets hot at idle | a short, or 3V3 on a pad tied to VM | pull the plug; D12 checks; D1 SLP check |

## 5. Base station, D51 MVP

### 5.0 Status of this section (read first)

**PROVISIONAL.** D51 (`base/spec/D51.md` v1.1, 8 Dec 2026) is binding for the mechanism, the switches and the GPIO
numbers. The firmware (`firmware/base`) is being updated to D51 (base-2.0.0) while this is written; until it is
committed, the D50 firmware `base-1.3.1` still expects the drum, the AS5600 and 12 contacts, so flash the D51
version once it lands. What is fixed and what is not:

| Item | Status |
|---|---|
| GPIO numbers (D51 section 7) | fixed: they are the D50 `pins.h` numbers carried over (RPWM 4, LPWM 5, R_EN 6, L_EN 7, IS 1, VBAT 2, SW_HOME 21, SW_SEATED 41, SW_INDEX 40). base-2.0.0 moved SW_INDEX from GPIO35 to GPIO40 on 8 Dec so it works on every DevKitC-1 module (GPIO35 to 37 are octal PSRAM on N8R8 / N16R8) |
| Resistors, IS divider, battery divider, 10 k pull-downs | fixed (unchanged from D50, `firmware/base/WIRING.md` sections 2 and 4) |
| Removed from the base | fixed: no MP1584 buck, no 2 A fuse, no DRV8833, no N20, no AS5600, no HX711, no SW_GAP, SW_RAIL_LOW, SW_ARM, drum-code or dog contacts |
| Wire lengths | provisional: the D51 CAD (electronics bay position) is not final. Measure on the built frame |
| Firmware commands in 5.7 and 5.8 | provisional: use the D51 `firmware/base/BENCH_TEST.md` when it is updated. The commands shown (`ping`, `status`, `stop`, `estop`, `cal`, `set`, `jog` with `motor` `wiper`) and the telemetry switch keys `H`, `S`, `I` are in the base-2.0.0 work in progress |

### 5.1 How the base is powered

- The 3S LiPo (9.9 V empty in use, 12.6 V full) feeds the XT60 Y harness. One leg, **XT60 lead #2 with the 20 A
  fuse**, goes to the BTS7960 B+ / B- screws in 14 AWG. The BTS7960 drives the wiper (M+ / M-, 14 AWG). The other leg
  (lead #1) is the rover side (section 6).
- The ESP32-S3 DevKitC-1 takes its power **only from USB** (the Jetson; the Mac on the bench). Never connect the
  battery to its 5V or 3V3 pins.
- The BTS7960 logic (VCC) runs from the ESP32 3V3. The ESP32 GND joins the BTS7960 GND (the module joins it to B-), so
  the signals share a reference.
- Two dividers tell the ESP32 the battery voltage (100 k from B+ to GPIO2, 22 k to GND: 12.6 V reads 2.27 V) and the
  wiper current (R_IS + L_IS through 1 k to GPIO1, 680 R and 1 uF to GND: 20 A reads about 1.6 V; `amps_per_volt`
  12.5 with no onboard IS resistor).
- The three printed contacts (M3 screw head on an M3 nut) each connect a GPIO to GND when closed. The ESP32's
  internal pull-up does the rest: closed reads LOW.
- Wiper: FORWARD (RPWM) cocks and fires; BACKWARD (LPWM) takes up, tows, reels and reloads. Stall about 18 A.

### 5.2 Parts (what you have)

| Part | Qty | Checks |
|---|---|---|
| ESP32-S3 DevKitC-1 | 1 | read the module can: **ESP32-S3-WROOM-1-N8** (or N8R2). Any variant works now (SW_INDEX is on GPIO40, which is free on N8, N8R2, N8R8 and N16R8). USB socket type (MEASURE H5) |
| BTS7960 module (IBT-2) | 1 | header: RPWM, LPWM, R_EN, L_EN, R_IS, L_IS, VCC, GND; screws B+, B-, M+, M- |
| 12 V wiper motor, rebuilt to 2 wires | 1 | red and black used; the green park wire is never wired (tape its end) |
| XT60 lead #2 with 20 A fuse | 1 | built (10 A blew on wiper inrush; keep 20 A) |
| XT60 Y harness | 1 | shared with the rover (section 6.4 step R1 if not made) |
| Resistors 10 k x 2, 1 k, 680 R, 100 k, 22 k; 1 uF capacitor; optional 100 nF | 1 set | meter each resistor on ohms before soldering (MEASURE C7) |
| Small perfboard | 1 | the dividers |
| Dupont female jumpers | 10 | ESP32 header to BTS7960 header |
| 26 AWG twisted pair | about 3 m | three contacts |
| Printed contacts SW_HOME, SW_SEATED, SW_INDEX (M3 screw + M3 nut each) | 3 | from the D51 CAD |
| USB data cable to the Jetson | 1 | port marked USB on the DevKitC |

No longer needed on the base in D51: MP1584 #2, the 2 A inline fuse, DRV8833 #3, the N20, the AS5600 and its magnet,
the HX711 (D51 section 2).

### 5.3 Pin map (D51 section 7, cross-checked with `pins.h`)

| GPIO | Name (`pins.h`, D51) | Connects to | Role | Check |
|---|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | wiper FORWARD: cock, then fire and reset | PWM 20 kHz (pins.h `PWM_HZ`) |
| 5 | `PIN_LPWM` | BTS7960 LPWM | wiper BACKWARD: take-up, tow, reel in, reload | |
| 6 | `PIN_REN` | BTS7960 R_EN | enable | 10 k to GND at the header |
| 7 | `PIN_LEN` | BTS7960 L_EN | enable | 10 k to GND at the header |
| 1 | `PIN_WIPER_IS` | R_IS + L_IS through 1 k | current (ADC1_CH0) | 680 R and 1 uF to GND |
| 2 | `PIN_VBAT` | 100 k from B+ | battery (ADC1_CH1) | 22 k to GND |
| 21 | `SW_HOME` | contact, other side GND | carriage on its front stop | internal pull-up, closed = LOW |
| 41 | `SW_SEATED` | contact, other side GND | dart tail on the pusher | |
| 40 | `SW_INDEX` | contact, other side GND | 6 lands per wiper turn (on the coupler cam, the contact block on the reel bracket) = the angle encoder | free on every DevKitC-1 variant (JTAG MTDO pin, used as a plain input) |
| 3V3 | | BTS7960 VCC | logic | |
| GND | | BTS7960 GND, perfboard GND bus, contact GND sides | common ground | |
| USB (native port) | | Jetson USB-A | power and JSON lines | not the UART port |

Avoided on purpose (D50 rules, still true): 0, 3, 45, 46 (strapping), 19, 20 (USB), 26 to 32 (flash), 43, 44 (UART),
38, 48 (RGB LED). Freed by D51: 8, 9 (kept free for a later AS5600), 10 to 18, 39, 40, 42, 47.

### 5.4 Wiring table

IDs follow `docs/build/SYSTEM_ELECTRICAL.md` section 3 (P = power, L = logic, S = USB). Lengths marked "measure" are
provisional (the D51 electronics bay is not final): route along the frame, add 50 mm, cut, trim at the end.

| ID | From | To | Colour | Gauge | Length | Note |
|---|---|---|---|---|---|---|
| P1 | LiPo XT60 | Y harness male XT60 | red / black | 14 AWG | each Y leg under 100 mm | the only unfused run: short, sleeved, strapped |
| P2 | Y harness, lead #2 (20 A fuse in +) | BTS7960 B+ / B- screws | red / black | 14 AWG | lead #2 as made (measure to the bay) | red to B+ |
| P3 | BTS7960 M+ / M- screws | wiper red / black | red / black | 14 AWG silicone | measure, about 200 mm | never the green park wire |
| L1-1 | ESP32 GPIO4 | BTS7960 RPWM | purple (suggested) | Dupont 26 to 28 AWG | 200 mm jumper | |
| L1-2 | ESP32 GPIO5 | BTS7960 LPWM | grey | Dupont | 200 mm | |
| L1-3 | ESP32 GPIO6 | BTS7960 R_EN | blue | Dupont | 200 mm | 10 k R_EN to GND soldered at the header |
| L1-4 | ESP32 GPIO7 | BTS7960 L_EN | green | Dupont | 200 mm | 10 k L_EN to GND at the header |
| L1-5 | ESP32 3V3 | BTS7960 VCC | red | Dupont | 200 mm | |
| L1-6 | ESP32 GND | BTS7960 GND | black | Dupont | 200 mm | |
| L1-7 | BTS7960 R_IS and L_IS (tied with a short link at the header) | perfboard IS input | yellow | 26 AWG | measure, about 150 mm | |
| L1-8 | perfboard: 1 k from the IS input to the GPIO1 node; 680 R and 1 uF from the node to GND | ESP32 GPIO1 | yellow | 26 AWG | short, under 80 mm | 1 uF at the ESP32 end |
| L1-9 | perfboard GND bus | ESP32 GND | black | 26 AWG | short | |
| L6-1 | BTS7960 B+ screw: 100 k soldered right at the screw, heat shrunk | perfboard GPIO2 node | pink or red/white | 26 AWG | measure | the long wire carries only the divided voltage |
| L6-2 | perfboard GPIO2 node (22 k to GND, optional 100 nF) | ESP32 GPIO2 | pink or red/white | 26 AWG | short | 12.6 V reads 2.27 V |
| L4-1 | SW_HOME contact | ESP32 GPIO21 and GND | twisted pair | 26 AWG | measure (rail front stop to the bay) | one wire to the pin, one to GND |
| L4-2 | SW_SEATED contact | ESP32 GPIO41 and GND | twisted pair | 26 AWG | measure | |
| L4-3 | SW_INDEX contact | ESP32 GPIO40 and GND | twisted pair | 26 AWG | measure (coupler to the bay) | |
| S1 | ESP32 USB port (native, marked USB) | Jetson USB-A | | USB data cable | | not the UART port |

Gauges: 14 AWG carries the 18 A wiper stall; the signal wires carry milliamps.

### 5.5 Wiring diagram

![Base station D51 MVP wiring (provisional)](electronics/base_d51.png)

Source `docs/build/electronics/base_d51.dot` (also `base_d51.svg`).

### 5.6 Build order with checks

Every step starts POWER OFF: the LiPo unplugged from the Y harness. The wiper motor is clamped in a vice with nothing
on its shaft and a tape flag on the shaft for the bench steps (the base frame comes later).

**B1. Parts check.** Meter each resistor on ohms and label it (10 k, 10 k, 1 k, 680 R, 100 k, 22 k). Read the ESP32
module marking (section 5.2). BTS7960 on beep: B+ to B- and M+ to M- no steady beep.
- Check: values within 5 percent; module N8 / N8R2.

**B2. Flash the bare ESP32 (USB only).** Section 5.7. Check: the `HELLO` line and telemetry appear.

**B3. POWER OFF. BTS7960 pull-downs.** Solder a 10 k from R_EN to a GND pin and a 10 k from L_EN to a GND pin on the
BTS7960 header (keeps the bridge off while the ESP32 resets or is flashed). Heat shrink the legs.
- Check (ohms): R_EN to GND about 10 k, L_EN to GND about 10 k.

**B4. POWER OFF. Look for an onboard IS resistor.** Tie R_IS and L_IS together with a short link. Ohms from that point to
GND: `OL` means none (the default scale 12.5 is right). A reading Rb means: `Rx = 1680 in parallel with Rb`, then
`amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5); write it down for 5.8.

**B5. POWER OFF. Perfboard dividers.** On the perfboard: IS input pad, 1 k from it to the GPIO1 node, 680 R from the node
to the GND bus, 1 uF from the node to GND (electrolytic: striped leg to GND). The GPIO2 node with 22 k to GND (and
100 nF to GND if you have it). Wires L1-7, L1-8, L1-9, L6-2.
- Check (ohms): GPIO1 node to GND about 680 R (it may creep while the capacitor charges); GPIO2 node to GND about 22 k;
  IS input to the GPIO1 node about 1 k.

**B6. POWER OFF. The 100 k at the B+ screw (L6-1).** Turn the BTS7960 over: the B+ screw terminal's pins are
soldered through the board. Solder one leg of the 100 k to the B+ terminal pin's joint on the underside (that is
"right at the screw"; if you cannot reach it, clamp the leg under the B+ screw together with the lead #2 red wire in
B10). Heat shrink the whole resistor, then run the long 26 AWG wire from its other leg to the perfboard GPIO2 node.
- Check (ohms): B+ screw to the GPIO2 node about 100 k.

**B7. POWER OFF. Logic jumpers (L1-1 to L1-6).** RPWM to GPIO4, LPWM to GPIO5, R_EN to GPIO6, L_EN to GPIO7, VCC to
3V3, GND to GND. Label both ends. A dab of hot glue over the Dupont housings once tested (they shake loose on a rover).
- Check (beep): each jumper end to end; 3V3 does NOT beep to GND (a chirp is fine); 3V3 does NOT beep to B+.

**B8. POWER OFF. Contacts (L4-1 to L4-3).** Twisted pair to each printed contact: one wire to the screw, one to the nut
(solder, or an M3 ring under the nut). At the ESP32: SW_HOME to GPIO21, SW_SEATED to GPIO41, SW_INDEX to GPIO40, the
three GND wires to one GND pin. Contacts not built yet: leave the pairs loose with their ends apart.
- Check (beep): pin to its contact side; with the contact pressed closed, the GPIO beeps to GND; open, it does not.

**B9. USB-only check.** Plug USB (port marked USB) into the Mac. Serial Monitor (line ending Newline): `HELLO`, then
telemetry with `vbat` about 0. Close each contact by hand (or touch its two wires together): the matching switch in
telemetry `sw` changes (`H` SW_HOME, `S` SW_SEATED, `I` SW_INDEX; the same keys in D50 and in the D51 work in progress).
Unplug USB.

**B10. POWER OFF. Power side.** Lead #2 to the BTS7960: red to B+, black to B- (14 AWG; the 100 k from B6 at the B+
screw). Wiper red to M+, black to M-. Tighten every screw firmly, then tug each wire. Green park wire taped off.
- Check (beep): B+ to B- no steady beep (a chirp is the module's capacitor). M+ to M- beeps (that is the wiper winding,
  about 1 ohm or less on ohms: normal). M+ to B+ and M+ to B-: no steady beep both ways round (section 3.2).
- Check (beep): ESP32 GND to BTS7960 GND, perfboard GND and B- all beep (common ground).

**B11. First power-on.** Section 5.8.

**B12. Bench tests.** Section 5.8.

**B13. In the base (after the frame is built).** POWER OFF, move the boards into the electronics bay, re-run B7 to B10
checks, then the direction check in the base (5.8 test W4).

### 5.7 Flashing the base firmware

| Setting | Value |
|---|---|
| Boards Manager | esp32 by Espressif Systems **3.3.12** |
| Library | base-1.3.1 (D50) needs HX711 by Rob Tillaart 0.6.6. The D51 work in progress (base-2.0.0) includes no extra library: follow the D51 README once it lands (provisional) |
| Sketch | `firmware/base/grappstar_base/grappstar_base.ino` (all `.h` files open as tabs) |
| Tools > Board | **ESP32S3 Dev Module** |
| USB CDC On Boot | **Enabled** (the sketch refuses to compile otherwise) |
| USB Mode | **Hardware CDC and JTAG** |
| Flash Size | **8MB** |
| Everything else | default |
| Port | the DevKitC port marked **USB** (the native port), not UART |
| arduino-cli | `--fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc` (on this board `cdc` means Enabled; on the XIAO it is the opposite) |

Upload with the battery unplugged (USB only). If it cannot connect: hold BOOT, tap RESET, release BOOT, upload, tap
RESET. Then `python3 firmware/base/tools/gen_params.py` only when params change (never edit `params_gen.h` by hand).

### 5.8 First power-on and bench tests (provisional commands)

First power-on:
1. POWER OFF. All B checks done. Wiper clamped, nothing on its shaft, tape flag on.
2. Plug USB first (Mac on the bench, or the Jetson). Telemetry shows the idle state.
3. Hands clear of the motor. Plug the LiPo into the Y harness (lead #2 fused). Nothing moves.
4. Meter: BTS7960 B+ to B- = battery voltage, positive. ESP32 GPIO2 to GND = battery x 22 / 122 (12.0 V gives 2.16 V).
   Telemetry `vbat` within 0.3 V of the meter at the XT60.
5. Anything hot, a smell, or a motor moving by itself: pull lead #2's XT60 at once.

Bench tests (commands as JSON lines, line ending Newline; `{"id":9,"cmd":"stop"}` ready to paste):

| Test | How | Pass |
|---|---|---|
| W1 Link | `{"id":1,"cmd":"ping"}` | `"ok":true` with the firmware name |
| W2 Contacts | close each contact by hand | its key in `sw` changes, the others do not |
| W3 Current zero | motor stopped: `{"id":4,"cmd":"cal","what":"current"}` | `"ok":true`, `amps` 0.0 |
| W4 Wiper direction | short forward jog: `{"id":5,"cmd":"jog","motor":"wiper","dir":1,"ms":500}` | shaft turns, soft start; mark the direction. In the built base a FORWARD run must cock (carriage moves back); if not: POWER OFF, swap M+ and M- |
| W5 Backward | short backward jog (`dir -1`) once the D51 firmware allows it on the bench | turns the other way |
| W6 Free current | 1.5 s forward jog, then `status` | `peak_a` a few amps at most on the bare motor |
| W7 SW_INDEX | POWER OFF, turn the coupler one full turn by hand; then with USB on, watch `sw` while turning slowly | 6 closures per turn (each land is 24 degrees wide, every 60 degrees, D51 v1.1), clean (no flicker at each edge) |
| W8 Stop and kill switch | start a jog, send `stop`; start another, pull lead #2's XT60 | the motor stops each time; the ESP32 stays alive on USB; motor commands then refused (`NO_POWER`) |
| W9 Current scale | meter in series on its 10 A range at low duty (`firmware/base/CALIBRATION.md` (b)) | `amps` agrees with the meter; set `amps_per_volt` if not |
| W10 Tension | luggage scale at the line end (CALIBRATION (f), MEASURE G9) | before the first tow |

### 5.9 Troubleshooting

| Symptom | Likely cause | Fix (POWER OFF first) |
|---|---|---|
| No output in the Serial Monitor | UART port used, charge-only cable, USB CDC On Boot disabled | port marked USB, data cable, settings in 5.7 |
| `vbat` about 0 with the battery in | divider open (100 k or 22 k), wire L6 | ohms B+ to GPIO2 node 100 k, node to GND 22 k |
| `vbat` reads wrong by a fixed ratio | other resistor values | the firmware assumes exactly 100 k / 22 k |
| Motor command refused `NO_POWER` | battery out, lead #2 pulled, divider open | as above |
| Command accepted, motor does not move | fuse, B+ / B- screw, R_EN / L_EN wire, VCC | meter B+ to B- powered; beep L1-3, L1-4, L1-5 |
| Motor twitches while the ESP32 resets or flashes | 10 k pull-downs missing | B3 |
| `amps` far off | onboard IS resistor not accounted for | B4, then W9 |
| A contact always reads closed | wire pinched to the frame, or the GND side on the signal pin | beep the pair; check the pin is GPIO, the other is GND |
| SW_INDEX never changes | wired to the wrong pin (it must be GPIO40), or the cam lever not closing | read the module marking; adjust the contact |
| Wiper current returns through USB (ESP32 resets on big loads) | B- screw loose | tighten B-, tug test; never run with B- off |

## 6. Rover side: Jetson, video receiver and networking

### 6.1 What connects to what

- **Power:** the same 3S LiPo and Y harness as the base. Lead #2 (20 A) goes to the base (section 5). **Lead #1 (10 A
  fuse, 18 AWG)** feeds the Jetson through a 5.5 x 2.5 mm barrel plug (centre positive), and through a **1 A inline
  fuse** tap the RC832 receiver. The Jetson branch is separate from the wiper, so a blown 20 A fuse does not reboot it.
- **Base link:** USB from a Jetson USB-A port to the DevKitC port marked USB. It powers the ESP32 and carries the JSON
  lines (`firmware/base/PROTOCOL.md`). The base has no WiFi link. The Jetson names it `/dev/grappstar-base` by its USB
  serial number (the base and the dart XIAO have the same USB ID 303a:1001).
- **Dart link:** WiFi. The dart's XIAO is an access point: SSID **KEDGE**, password **grappstar**, address
  **192.168.4.1** (firmware `WiFi.softAP("KEDGE", "grappstar")`). The Jetson's built-in WiFi joins KEDGE.
- **Dart video:** analog, one way: Caddx Ant, Zeus VTX 5.8 GHz, RC832 on the rover, yellow RCA AV out to the DIGITNOW
  USB capture, Jetson (`/dev/grappstar-dartcam`).
- **Rover camera** (optional): Razer Kiyo X on USB (`/dev/grappstar-rovercam`).
- **Operator:** a phone or laptop opens the Jetson's page on port 8080, by one of three routes (6.6).

### 6.2 Parts (what you have)

| Part | Qty | Checks |
|---|---|---|
| Jetson Orin Nano Super dev kit with its own supply | 1 | its DC input range (label on the supply and the NVIDIA dev kit page, MEASURE D2): the plan assumes it runs on 9.9 to 12.6 V |
| Lockmaner RC832 5.8 GHz receiver, its antennas and power lead | 1 | its input voltage (label, MEASURE D1; most take 7 to 24 V) |
| DIGITNOW USB AV capture | 1 | yellow RCA video in |
| Yellow RCA lead | 1 | MEASURE C10 |
| Razer Kiyo X | 1 | optional for fire-and-reel |
| XT60 lead #1 with its 10 A fuse | 1 | built |
| 5.5 x 2.5 mm barrel plug with lead | 1 | MEASURE C9 |
| Inline fuse holder + 1 A fuse, 22 AWG red and black | 1 | MEASURE C8 |
| Spare XT60s and 14 AWG | | Y harness, if not made |
| USB data cables | 2 to 3 | base ESP32 (micro-USB or USB-C), dongle and camera have their own |
| Optional: USB WiFi adapter with Linux AP mode, or a travel router | | operator options B / C |

### 6.3 Wiring table

| ID | From | To | Colour | Gauge | Length | Note |
|---|---|---|---|---|---|---|
| P1 | LiPo XT60 | Y harness | red / black | 14 AWG | Y legs under 100 mm | shared with the base |
| P7 | lead #1 fused end | barrel plug 5.5 x 2.5 mm | red (centre +) / black (sleeve) | 18 AWG | measure to the Jetson, about 300 mm | meter centre positive before the first plug-in |
| P8 | lead #1 fused end (tap) | 1 A inline fuse, then RC832 power + / - | red / black | 22 AWG | fuse right at the tap, about 300 mm to the RC832 | polarity as on the RC832 label |
| S1 | Jetson USB-A | base ESP32 port marked USB | | USB data cable | | not charge-only |
| S2 | Jetson USB-A | DIGITNOW capture | | its own USB plug | | |
| S3 | RC832 AV out (yellow) | DIGITNOW video in (yellow) | | yellow RCA | | video only, audio not used |
| S4 | Jetson USB-A | Kiyo X | | its own USB plug | | optional |

Runs from `docs/build/SYSTEM_ELECTRICAL.md` section 3. D51 removes P4, P5, P6 (the drum buck, its DRV8833 and N20) and
L2, L3, L5 (drum driver logic, AS5600, HX711).

### 6.4 Wiring diagram

![Rover side: power, video and networking](electronics/rover.png)

Source `docs/build/electronics/rover.dot` (also `rover.svg`).

### 6.5 Build order with checks

Every step starts POWER OFF (LiPo unplugged).

**R1. POWER OFF. XT60 Y harness (if not made).** One male XT60 in, two female out, 14 AWG, legs under 10 cm. Tips:
chisel tip at 380 to 400 C, flux, pre-fill each XT60 cup with solder, push the tinned wire in while the cup is molten;
mate a spare XT60 onto the one you solder so the pins stay aligned when the housing softens. Heat shrink over each cup
(slide it on first). Red to the + cup (marked on the housing).
- Check (beep): male + to both female +; male - to both female -; + to - on every connector: no beep.

**R2. POWER OFF. Barrel lead (P7).** Lead #1's fused end to the barrel pigtail: red to the centre wire, black to the
sleeve wire (identify them with the meter on beep: probe inside the plug's centre hole, and the outer sleeve).
Soldered splice, heat shrink each wire, then a larger sleeve over both.
- Check: with the LiPo in, the barrel plug NOT in the Jetson, meter red probe in the centre hole, black on the sleeve:
  battery voltage, **positive**. LiPo out.

**R3. POWER OFF. RC832 tap (P8).** 22 AWG red from lead #1's fused + (spliced at the barrel joint or at the lead's end),
the 1 A inline fuse right at the tap, on to the RC832 power lead +; black from - to the RC832 power lead -. Read the
RC832 label first.
- Check: LiPo in (RC832 unplugged from its lead): the lead's plug reads battery voltage with the polarity the label
  shows. LiPo out.

**R4. Antennas and video.** Screw the antennas onto the RC832. Yellow RCA from the RC832 AV out to the DIGITNOW video in.
DIGITNOW into a Jetson USB-A port. Kiyo X into another.

**R5. Base USB.** The DevKitC port marked USB to a Jetson USB-A port (data cable). For the first base pairing only the
base may be plugged in by USB (jetson/README.md section 4).

**R6. First power-on** (SYSTEM_ELECTRICAL.md section 4, D51 version):
1. POWER OFF. Jetson barrel and ESP32 USB unplugged. Pull the 20 A, 10 A and 1 A fuses.
2. Meter on beep, no steady beep anywhere: the Y harness male XT60 pins, BTS7960 B+ / B-, the barrel plug, the RC832
   lead.
3. Balance lead of the LiPo: each cell 3.7 to 4.2 V.
4. Fuses in only for this check, lead ends apart and taped: LiPo in, meter the free ends of lead #2 and lead #1: battery
   voltage, positive. LiPo out, fuses out. Connect lead #2 to the BTS7960 (red to B+).
5. Fit the 20 A fuse. LiPo in. BTS7960 B+ to B-: battery voltage, positive (negative: unplug at once). LiPo out.
6. Fit the 10 A and 1 A fuses. LiPo in. Barrel plug (not in the Jetson): centre positive, battery voltage. LiPo out.
7. Barrel into the Jetson; ESP32 USB into the Jetson (cables first, battery last).
8. LiPo in: the Jetson boots (green LED), the RC832 lights, the ESP32 LED lights once the Jetson's USB is up.
9. Shut-down order every time: base `estop`, then `sudo shutdown now` on the Jetson and wait for its LED to go off, then
   unplug the LiPo.

**R7. Jetson software** (full text: `jetson/README.md` sections 2 to 6). In short:
1. Install with internet (home WiFi or Ethernet), `apt` only (snap is broken on JetPack 6.2).
2. `bash setup/install.sh --no-apt` with only the base plugged in: answer `y`, it saves the base's USB serial; replug;
   `ls -l /dev/grappstar-base` shows `-> ttyACM0`.
3. `python3 -m grappstar base ping` (expect `"ok": true`), `python3 -m grappstar base console`.
4. Cameras: `python3 -m grappstar cameras`; `/dev/grappstar-dartcam` and `/dev/grappstar-rovercam` exist (the dongle
   ID 534d:0021 and the Kiyo ID 1532:0e06 are verified: fix `setup/99-grappstar.rules` from `lsusb` if a name is
   missing). Formats: `v4l2-ctl -d /dev/grappstar-dartcam --list-formats-ext`; start with `--fourcc YUYV`.
5. Join the dart (dart powered):

```
nmcli device                                   # WiFi interface, usually wlP1p1s0
sudo nmcli device wifi connect KEDGE password grappstar ifname wlP1p1s0 name kedge
sudo nmcli connection modify kedge ipv4.never-default yes ipv6.method ignore \
    connection.autoconnect yes connection.autoconnect-priority 10 connection.autoconnect-retries 0
ping -c 3 192.168.4.1
python3 -m grappstar dart status
```

   KEDGE has no internet: `never-default` keeps the Jetson's internet route on home WiFi or Ethernet.

### 6.6 Networking summary

| Link | How | Address | Notes |
|---|---|---|---|
| Jetson to base | USB serial (JSON lines) | `/dev/grappstar-base` | no WiFi on the base |
| Jetson to dart | Jetson built-in WiFi joins the dart AP | dart `192.168.4.1`, Jetson `192.168.4.x` | the ESP32 AP takes about 4 clients |
| Dart video to Jetson | 5.8 GHz analog, RC832, DIGITNOW | `/dev/grappstar-dartcam` | match the RC832 to the VTX band and channel |
| Operator, option A (start here) | phone joins KEDGE too | `http://192.168.4.x:8080` (x from `ip -4 addr show wlP1p1s0` on the Jetson) | nothing to buy; all video shares the dart's small radio (not verified how well it copes) |
| Operator, option B | Jetson hotspot GRAPPSTAR-ROVER on a USB WiFi adapter | `http://10.42.0.1:8080` | adapter must support Linux AP mode |
| Operator, option C | travel router on the Jetson Ethernet | the Jetson's router address, port 8080 | most reliable, one more box to power |

### 6.7 Tests and pass criteria

| Test | How | Pass |
|---|---|---|
| J1 Power | R6 | the Jetson boots on the LiPo; RC832 and ESP32 LEDs on |
| J2 Base link | `python3 -m grappstar base ping`, then `base console` | `"ok": true`; telemetry; `vbat` within 0.3 V of the meter |
| J3 Dart link | dart on cells, `python3 -m grappstar dart status` (or `curl http://192.168.4.1/status`) | phase `IDLE`, fields present (BENCH_TEST step 11) |
| J4 Dart video | power the dart (VTX antenna on); step the RC832 channels | a clean picture on the RC832 output; then on the operator page via the DIGITNOW |
| J5 Range walk | carry the dart away slowly while watching `dart status` and the picture | both hold beyond the expected range (about 3.5 to 4.5 m, D51 section 3); note the distance where either drops |
| J6 Brownout margin | run the wiper with a low pack | the Jetson does not reboot; if it does, charge earlier (3.7 V per cell at rest) |
| J7 Video latency | jetson/README section 12 step 1, after the first shots | `dart_video_latency_s` set from the measurement |

### 6.8 Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Jetson does not start on the LiPo | barrel polarity or size, 10 A fuse, input range | POWER OFF; meter the barrel (centre +); MEASURE D2 |
| Jetson turns off when the wiper runs | low pack, loose barrel | charge (3.6 V per cell at rest is the latest); tight barrel |
| No `/dev/grappstar-base` | serial not saved, UART port, charge-only cable | jetson/README section 4; port marked USB; `lsusb` shows 303a:1001 |
| Snow on the dart video | wrong channel, missing antenna, too far | match the VTX channel; antennas; closer |
| Black dart picture on the page | wrong fourcc, dongle name missing | try `--fourcc MJPG`; fix the udev rule from `lsusb` |
| KEDGE not listed | dart off, or the XIAO FPC antenna off | dart power and antenna; `nmcli device wifi list` |
| Jetson loses internet after joining KEDGE | `never-default` not set | the `nmcli connection modify` line in R7 |

## 7. Whole-system power order

Power up:
1. Rover: cables in (barrel, USB), then the LiPo. The Jetson boots, the base ESP32 comes up on USB.
2. Dart: pods and leg folded (drive `!` and `@` to stall after power-on if unsure), VTX antenna on, insert the power
   loop plug. The Jetson joins KEDGE by itself (priority 10).
3. RC832 picture on, operator page open.

Power down:
1. Dart: STOP on the page, status not `ARMED`, `FLIGHT`, `ANCHORING` or `RELEASING`; pull the loop plug.
2. Base: `estop`.
3. Jetson: `sudo shutdown now`, wait for the LED to go off.
4. Unplug the LiPo.

## 8. Where the documents disagree (cross-check results)

Checked on 8 Dec 2026 against `kedge_logic.h`, `kedge_dart.ino`, `pins.h` (committed D50 and the D51 version in
progress), `base/spec/D51.md`, the dart's cut list and run sheet (dart rows brought to v37 on 22 Dec). What this guide uses is in the last column.

| # | Where | What disagrees | This guide |
|---|---|---|---|
| 1 | Deploy direction | the firmware sign stays +1; the leads decide (cut list wires 39, 40) | the key 1 check is mandatory (4.3) |
| 2 | Drill directions | older sheets (v34) have the mirror: "left clockwise, right anticlockwise", right drill swapped | since v35: left ANTICLOCKWISE, right CLOCKWISE, the LEFT pair swapped (wires 45, 46) |
| 3 | Sketch header comment and `kedge_logic.h` `DRILL_SIGN` comment | may still say "right drill leads swapped" | comment only, no code effect; the left pair is swapped |
| 4 | Wire numbers | v37 has 48 wires: the Schottky's own lead became number 16, so every number from the old 16 on moved up by one, and the capacitor's leads are 47 and 48 | `kedge/pack_v37/wire_cut_list.csv` |
| 5 | Firmware banner | v4.5 prints `KEDGE v4.5 (v37) ready.` | matches |
| 6 | `firmware/dart/WIRING.md` older notes | sockets "in the flank seats" (v34, v35) or "on the tail cap" (v31, v32) | v37: both at the tail face, left 2-pin ON loop, right 3-pin charge |
| 7 | DRV8833 pad order | wire lists before 22 Dec used an assumed pad order | the maker's drawing (4.2), and the names printed on the board |
| 8 | MP1584 numbering | older sheets number the bucks differently ("MP1584 #1 / #2") | labels "BUCK 5V" (dart) and "BUCK 8V" (bench) |
| 9 | Capacitor | up to v35 across the MP1584 output; since v36 on the XIAO's side of the diode | wires 47, 48 at the XIAO (4.4) |
| 10 | MP1584 plus and minus sides | the photos do not show clearly which side is plus | read the labels on the board |
| 11 | Charging | build guide: "B6, Li-ion (LiIo) 2S balance, 1.0 A through the tail balance socket": the B6 also needs its main leads on the pack, and no doc says how with only a 3-pin socket; LiIo stops at 4.1 V per cell | the charge lead in 4.10, 0.5 A |
| 12 | INA219 shunt | the firmware assumes 0.1 ohm (`INA_CAL 4096`); no build doc says to check the board | check R100 (D1) |
| 13 | `kedge/CLAUDE.md` section 3 parts list | DRV8833 x 3, "N20 3 needed"; since v34 the dart uses 2 DRV8833 and 2 worm N20 | 2 and 2 |
| 14 | `kedge/CLAUDE.md` section 4 | v29 pin map (DRV#3, bridged DRV#2); already marked superseded there | firmware v4.3 |
| 15 | `firmware/dart/WIRING.md` step B1 | "series link (wire 2) ... 22 AWG"; there is no series link any more (the cells touch through the BM strip) and wire 2 is the 26 AWG BM tab | v37 cut list |
| 16 | Base: `firmware/base/pins.h` and `WIRING.md` (committed) | still D50: AS5600 (8, 9), drum N20 DRV8833 (15, 16), 12 contacts, HX711 (17, 18), LPWM comment "aim"; D51 drops all of these. The uncommitted D51 `pins.h` in progress (base-2.0.0) matches D51 section 7 exactly | D51 section 7 (provisional until committed) |
| 17 | `docs/build/SYSTEM_ELECTRICAL.md` and the build guide safety page | D50: MP1584 #2 at 9.0 V, 2 A fuse, DRV8833 #3, drum N20, AS5600, HX711, "never connect the DRV8833 VM to the LiPo, it runs from the 9.0 V buck" | D51: none of these on the base |
| 18 | The task list for D51 electronics named "buck, AS5600, maybe HX711" | D51 section 2: "No longer needed: N20, DRV8833 #3, MP1584 #2, AS5600, HX711" | D51 |
| 19 | GPIO35 for SW_INDEX | RESOLVED 8 Dec: base-2.0.0 moved SW_INDEX to GPIO40, free on every module variant (GPIO35 to 37 are octal PSRAM on N8R8 / N16R8) | none |
| 20 | `firmware/dart/WIRING.md` vs base decision D9 | the dart wires 3V3 to the DRV8833 SLP; the base (D50) left SLP unwired because the Pololu board pulls it high. Both work; D51 has no DRV8833 on the base | dart as its WIRING.md (SLP meter check first) |
| 21 | VTX supply | every doc feeds the Zeus nano VTX 5 V from the MP1584; no doc records its rated input | check the label before the first power (4.2) |
| 22 | Jetson DC input and RC832 input | still open in MEASURE_LIST (D1, D2) | check before the first rover power-on |

## 9. Sources

- Dart: `firmware/dart/kedge_dart/kedge_logic.h`, `kedge_dart.ino`, `firmware/dart/WIRING.md`, `BENCH_TEST.md`,
  `README.md`, `kedge/pack_v37/wire_cut_list.csv` (from `kedge/wires37.py`, lengths from `kedge/wirepath37.py`),
  `kedge/runsheet37.py` (`kedge/pack_v37/KEDGE_v37_run_sheet.pdf`), `kedge/CLAUDE.md` sections 2 to 5; DRV8833 pads: Pololu's
  pinout drawing of carrier 2130.
- Base: `base/spec/D51.md`, `base/spec/DECISIONS.md`, `firmware/base/WIRING.md`, `README.md`, `BENCH_TEST.md`,
  `CALIBRATION.md`, `firmware/base/grappstar_base/pins.h`.
- Rover: `docs/build/SYSTEM_ELECTRICAL.md`, `jetson/README.md`, `docs/build/MEASURE_LIST.md`.
- Diagrams: `docs/build/electronics/*.dot`; this file and its PDF are rebuilt with `python3 docs/build/make_electronics.py`.
