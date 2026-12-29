# GrappStar electronics build

Step-by-step wiring, soldering, flashing, first power-on and bench tests for the three electrical systems:

1. **The KEDGE v37 dart** (section 4): XIAO ESP32S3, two DRV8833, INA219, BNO085, MP1584, 2S BMS, two 18350 cells,
   camera and VTX, four motors.
2. **The base station** (section 5): one wiper motor on a BTS7960, an ESP32-S3 DevKitC-1, three printed contacts.
3. **The rover side** (section 6): the Jetson Orin Nano, its power, the RC832 video receiver and USB capture for the
   dart camera, and the network links to the base and the dart.

**Dart: which body do you have?** Only the **strong black body** (printed from `round11_black_3_LAST_the_body_PPA-CF`) ever gets battery cells. Every other body is the plastic test body: it gets the
two small motors only and **never a battery cell**. The slot in the tail cover is no proof: the small plate has a cover with a slot for the plastic body too. Section 4.0.

Electronics only. The printed parts have their own guides (`base/stages/` for the base, the run sheet in `kedge/pack_v38` for the dart).
Where a step depends on a printed part, it names the page.

State of the sources (24 Dec 2026): dart firmware v5.2 (`firmware/dart`), dart CAD v37, print round 10 (`kedge/pack_v38`), base spec
`base/spec/D51.md` with decisions up to D59, base firmware `firmware/base`, Jetson software as in
`jetson/README.md`. Every pin and voltage here was checked against the firmware source. Section 8 lists every place
where the documents disagree and which one this guide follows.

Which file wins if this guide is older than it:

| Topic | Wins |
|---|---|
| Dart pins | `firmware/dart/kedge_dart/kedge_logic.h` (`PINS`, `PIN_SDA_GPIO`, `PIN_VIDEO_GPIO`) |
| Dart wire list (numbers, colours, lengths, routes) | `kedge/pack_v38/wire_cut_list.csv` |
| Base pins | `firmware/base/grappstar_base/pins.h` |
| Base wiring, resistors, BTS7960 details | `firmware/base/WIRING.md` |
| Base mechanism | `base/spec/D51.md` |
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
| Arduino IDE 2 on the Mac, USB-C data cable (dart), USB data cable for the DevKitC | flashing | a charge-only cable shows no port |
| iMax B6 charger with its leads, XTAR MC2 | charging | |
| Fire-safe surface for charging (tile, concrete or a LiPo bag) | | |

### 1.2 Consumables

| Item | Amount | For |
|---|---|---|
| Solder 0.5 to 0.8 mm rosin core (63/37 leaded is easiest; lead-free works hotter) | 1 small reel | everything |
| No-clean flux pen | 1 | pads that will not wet, two-wire joints, XT60 |
| Heat shrink: 1.5, 2.5, 3.5, 5, 8 mm | assortment | every joint that could touch something, the diode, the 100 k divider resistor |
| Kapton tape | 1 roll | round the button of each cell (D12), over the wires on the cells (D13), between boards |
| Thin clear tape | 1 roll | small loops under the dart's boards hold them on their decks (step D7) |
| Isopropyl alcohol and a toothbrush | | cleaning flux off boards |
| Dart wire (from the cut list, totals below, add 20 percent) | see 1.3 | dart harness |
| 14 AWG silicone red and black | about 1 m each | base wiper and battery |
| 18 AWG red and black | about 0.5 m each | Jetson barrel lead |
| 22 AWG red and black | about 0.5 m each | RC832 tap |
| 26 AWG wire (two wires twisted together for each contact) | about 3.5 m | base contacts and hole board (5.2) |
| Female jumper wires, 20 cm | 6 | ESP32 to BTS7960 |
| Small hole board (perfboard), cut to 55 x 31 mm: it slides into two grooves of the base's box | 1 | base dividers |
| Strong string, a little over 3 m | 1 | on the yellow plug of the base: the emergency pull (step B13) |
| Resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k; capacitor 1 uF (and optional 100 nF) | 1 set | base (MEASURE C7) |
| Inline fuse holder with a 1 A fuse | 1 | RC832 tap |
| Spare XT60 plugs | 3 | Y harness (if not made yet) |
| 2S JST-XH balance extension lead (3-pin, male to female) | 1 | dart charge lead (section 4.10) |

### 1.3 Dart wire, totals from the cut list (cut length, before the 20 percent spare)

<!-- DART_TOTALS_BEGIN -->
| Gauge | Colour and total mm |
|---|---|
| 22 AWG | black 105, red 325 |
| 24 AWG | black 125, orange 150 |
| 26 AWG | black 340, orange 85, red 330, white 130 |
| 28 AWG | black 960, blue 115, green 110, grey 240, orange 180, purple 250, red 610, red/white 275, yellow 130 |
<!-- DART_TOTALS_END -->

The drill motor leads (43 to 46) must be silicone wire: they flex on every swing.

## 2. Safety rules (all three systems)

Read these before every session. They are short on purpose.

1. **POWER OFF before you touch a wire.** The first XIAO died because it was wired with the battery live. Before you
   solder, cut, move a wire, plug or unplug a sensor, or fit a fuse:
   - Dart: the **power loop plug is out** (the ON switch, the left socket at the tail), the bench LiPo is unplugged, and USB is
     unplugged.
   - Base and rover: the **LiPo XT60 is unplugged** from the Y harness.
   Look at the plug in your hand. Then start. Every step in this guide starts with "POWER OFF" for this reason.
2. **Dart: never USB and the power loop plug in at the same time.** Flash with the loop plug out. (The Schottky
   diode protects the USB port, but the rule stays: it costs nothing.)
3. **Base and rover order:** USB cables in first, battery last. Power down: battery out first. Never pull a sensor or
   signal plug while the battery is in. The one exception: lead #2's XT60 is the motor's emergency switch and may be pulled
   at any time.
4. **Meter before power.** After any wiring: continuity beep across every supply (red to black must not beep
   steadily). A short chirp that stops is a capacitor charging and is fine. Measure every supply voltage before the
   board that uses it is connected (the MP1584 is set before it is wired).
5. **Antennas on before power.** The dart VTX must have its u.FL antenna clicked on before it ever gets 5 V (a VTX
   without an antenna can burn out in seconds). Screw the RC832 antennas on before it is powered.
6. **Fuses stay in.** The 3S LiPo can push over 100 A into a short. The 20 A (lead #2) and 10 A (lead #1) fuses and
   the 1 A RC832 fuse are never bypassed. Keep the unfused Y harness legs under 10 cm.
7. **Cells and LiPo.** On an 18350 only the button is plus. The whole can is minus, up to the rim right round the button. No metal may touch both. Charge on a fire-safe surface,
   never unattended, never overnight. **Hot, hissing, smelling, smoking or getting bigger: do not touch it, do not carry it, everybody out, door closed, 000.**
   Only a pack or cell that is found puffed or dented **and cold** goes outside on concrete, then to recycling.
8. **Soldering.** The iron is 350 C: always back in its stand. Where a joint gets heat shrink (3.1), it goes on the wire before you solder. Keep the
   iron off printed parts (PLA softens at about 60 C). Glasses on when you clip wire ends. Wash your hands after
   leaded solder. Ventilate.
9. **Moving parts.** Dart: nothing within reach of the augers (cloth winds in and pulls fingers with it; use a
   printed stick or a pencil to load an auger), the leg sweeps about 115 mm over the nose. Base: the motor does not stop
   for a finger, hands out of the gears and the rail while the battery is in; safety glasses, nobody in front, and the
   free zone (20 x 10 m, see the test day card) is clear from the moment the draw begins. Only a shot empties it.
10. **Something smells, smokes, clicks or gets hot:** pull the power at once (dart: loop plug; base: lead #2 XT60 or the
    main XT60). Do not touch the hot part. Find the cause with the power off before you try again.

**Dart "safe to touch"** (after any arm, auto or release test): press STOP on the page, check the status is not
`ARMED`, `FLIGHT`, `ANCHORING` or `RELEASING`, pull the power loop plug, and only then pick the dart up. An armed dart
can start its auto sequence after a knock.

## 3. Skills used in this guide

### 3.1 Soldering a wire to a pad

1. Cut the wire to its length from the table (if unsure, 10 mm longer; trim at the end). Label both ends with its
   number on a strip of masking tape.
2. Strip 3 mm (28 AWG) to 4 mm (22 AWG). Twist the strands tight. If this joint gets heat shrink (see 6), slide it on now.
3. Tin the wire: touch the iron to the strands, feed a little solder into the strands (not onto the tip). It should
   wick in and look shiny, not a blob.
4. Through-hole pad: push the tinned end through from the component side, bend it 45 degrees so it stays. Put the iron
   on the pad and the wire together, count 1, feed solder into the joint (not onto the iron), count 2, take the
   solder away, then the iron. A good joint is a shiny small cone that wets the whole pad ring.
5. Let it cool without moving it (3 s). Trim the end flush on the far side. Look with the magnifier: no strand may
   touch the next pad. Tug the wire gently: it must not move.
6. **Heat shrink** goes over the joints that are not on a board: the pins of the two white sockets, the capacitor's legs, the diode, the two tabs of each
   drill motor. It goes on the wire BEFORE you solder. Joints on a board get none (it does not fit between the pads): there you check with the meter that no
   neighbour beeps, and use Kapton tape where two boards could touch. The two right-angle motors' tabs get none either (nothing may stand more than 1.5 mm off).

**Two or three wires in one pad** (for example MP1584 IN+ takes wires 8 and 9, OUT+ takes 15 and 18, OUT- takes 13, 17
and 19): strip them, twist the bare ends together, tin them as one, push them through and solder. If they will not fit
through the hole, solder one through the hole and lay the other flat on the pad ring on the other face of the board
(a lap joint), tinned first. Check with the magnifier that no strand reaches the next pad, then tug each wire.

**Castellated pads (XIAO, MP1584):** tin the pad first (a small dome of solder), hold the tinned wire on it and
reheat until both flow together. Keep each joint under 3 s so the board does not lift its pad.

**Motor end-cap tabs (N20 and drill motors):** quick joints (under 2 s): the tabs sit in plastic and the brushes are
behind them. Tin the tab first, then the wire, then join. On all four dart motors the tabs are cut short and folded
flat first (step D5).

**JST-XH sockets (the two white plug sockets at the dart's tail):** push the matching plug onto the pins while you
solder, so the pins stay straight when the plastic warms up. One pin at a time, heat shrink over each pin. **Which way round:** one long side of
each white socket has two slots in it. In the dart that side looks toward the MIDDLE, on both sockets.

**Removing the INA219 screw terminal:** braid and iron on each of its two pins from below, or cut the plastic body
away with flush cutters and then heat and pull each pin out with tweezers. Clear the holes with the pump.

### 3.2 Using the multimeter

| Mode | Use | Reading |
|---|---|---|
| Continuity (beep) | is A connected to B; is there a short | steady beep = connected (or a short, if it should not be); a short chirp then silence = a capacitor charging, fine |
| Ohms | resistors, motor windings, the DRV8833 SLP check | `OL` = open circuit (nothing connected) |
| Diode | Schottky direction | 0.15 to 0.45 V one way, `OL` the other way |
| DC volts | every supply | red probe on the positive point, black on ground. A minus sign means your probes are swapped or the polarity is wrong |
| 10 A (red lead in the 10 A socket) | base current calibration only | in series with the load; **move the red lead back to V at once**: left there, the next volts test is a dead short |

Driver boards (DRV8833, BTS7960) and buck modules have diodes inside: from an output to the supply or ground the meter
may beep weakly or read a few hundred ohms in ONE direction. Swap the probes: a real short beeps both ways.

Beep and ohms only **with the power OFF**. Volts is the only test on live parts. **Before each one:** heat shrink on both probe tips, only 2 mm of
metal free; red lead in the **V** socket; volts chosen; one try on a loose battery. Where you can, clip the probes on before the power goes in.

## 4. KEDGE v37 dart

**LEFT and RIGHT**: LEFT is the side on YOUR left when the NOSE POINTS AT YOU. Seen from behind it is the other way
round. "Seen from the LEFT" means the nose points to your right. Every document and the page use this.

### 4.0 First question: which body do you have?

**First the plastic, then the slot.** Which file was the big body printed from? Only `round11_black_3_LAST_the_body_PPA-CF` (rough, black, PPA-CF) makes the body that may get cells. Then hold the round cover of the tail in front of you, belly down, and look to the right of the narrow white socket's opening.

**A slot alone proves nothing:** the new cover from the small plate has it, and it fits on the plastic body. The file 3_dart_test_build_PLA has it too.

![Which body do you have](electronics/which_body.png)

| You see | Your body | What you do now |
|---|---|---|
| any plastic but the strong black one (PLA), **with or without a slot** | **PLASTIC TEST BODY** (the big plate you have printed) | only the motors: section **4.0 A**. **Never a battery cell in this body:** a hard landing opens its battery contact, and its cells do not go in from above without force |
| the **strong black body** and **a slot** beside the narrow socket | **NEW BODY (round 11)** | everything: steps D1 to D17 in 4.6. Where you read "**NEW BODY**", do the step N in section **4.12** as well |
| strong black but no slot, no tail cover yet, or not sure | stop | ask. Do not solder anything into a body before you know |

**One thing, three names:** ON plug, loop plug, shorting plug. It is always the small white plug with 2 holes and a wire loop. It switches the dart on.

**Do not wire the two trays for the plastic body.** Eight wires run through the windows of the upper tray. The boards could not move to the new trays
without unsoldering them. You can do steps D1 to D4 at any time: they are done on the loose boards.

#### 4.0 A. Plastic test body: the two small motors, without cells

**Not before both competitions are handed in: no motor runs from a battery until then. The plastic dart never gets a battery cell inside.**

You need the helper converter at 8.0 V (D3) and about 1.5 hours (a guess). Nothing of this goes to waste: the motors with their wires move to the new body.

1. **Step D5** for the two small motors: tabs, wires, one second of running each. Four pieces of the thinnest wire (28 AWG): 39 red 110 mm, 40 black 125 mm, 41 red 175 mm, 42 black 185 mm.
2. Both motors into the body (run sheet steps 4.3 and 4.4; 4.3 also shortens the leg motor's shaft). A pen dot on the end of each shaft, so that you see it turn. Their four wires come out at the front on the right. **Nothing on the motor shafts:** no arms, no leg, no round shafts. The one exception is the sheet `docs/build/one_motor/ONE_MOTOR.pdf`: there the leg alone lifts the plastic dart, fed by a cable, no cell.
3. A finger on top of the motor that lowers the drills: nothing holds it down yet.
4. Which way do they turn? Set up as on the sheet MOTOR_LEAD: 10 A fuse, glasses, motor taped down, an adult in the room. Helper converter, big battery out. Red clip on the motor's RED wire, black clip on its BLACK wire. Battery in for **one second**, battery out.
   Look from the dart's LEFT side (nose to your right):
   - wires 39 and 40: the shaft turns **anticlockwise**
   - wires 41 and 42: the shaft turns **clockwise**
   - the other way round: that motor's red and black are swapped. Swap the two number labels, solder nothing.
5. Both flat sides of a shaft can now be turned up with short touches. Then clips off, tape on each of the four bare wire ends.

**Stop here.** No cells, no ON plug, no battery board in this body. Lid, covers and nose may go on to try the fit.

#### 4.0 B. New body: plan your time

All times are guesses for somebody who solders for the second time. Nobody has done it yet. Good places to stop are marked with *.

| Step | About | Step | About |
|---|---|---|---|
| D1 parts check | 45 min | D9 thick wires of the trays | 75 min |
| D2 program | 40 min | D10 meter check | 20 min |
| D3, D4 set both converters * | 45 min | D11 first power on the table * | 40 min |
| D5 motors * | 75 min | **D12 to D15 in one go:** cells, trays in, last joints, first power * | 3 h |
| D6 with N6 frame * | 2 h | D16 drills * | 90 min |
| D7 with N7 lower tray * | 100 min | D17 with N17 close it | 60 min |
| D8 thin wires, USB test * | 2 h | **All together** | **about 17 h, seven or eight afternoons** |

From D12 on the cells are live. So start D12 only when you have three hours. If you must stop: ON plug out, cap on the charge socket, tape on every bare end, the dart on tile or concrete.

### 4.1 How the dart is powered (read once)

- Two 18350 cells in series (2S): 8.4 V full, about 7.4 V half full. **Before it is used the pack must read 7.4 to 8.4 V** (3.7 to 4.2 V a cell); **under 7.4 V: charge first**. All battery numbers stand in the table below this list. The front spring touches cell 1's base (B-), a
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
- Ground: BMS P- is the main ground and goes to MP1584 IN- (wire 12). The MP1584 joins its two minus pads, IN- and OUT-,
  on its own board (you check that with the meter in step D4). From **OUT-** the ground goes on to both DRV8833 (13, 14),
  the XIAO (17) and the VTX (19).

**The battery numbers. One table, everything else points here** (thresholds of program v4.8 and of `docs/safety/BATTERY_CARD.md`):

| When | One cell | Both together (the pack) | Then |
|---|---|---|---|
| a loose cell, as you find it | 3.0 to 4.2 V | | under 3.0 V: never charge or use it again |
| fresh from the charger | 4.1 to 4.2 V | 8.2 to 8.4 V | both cells the same within 0.05 V |
| **before the cells go in, and before you start any day** | **3.7 to 4.2 V** | **7.4 to 8.4 V** | **under 7.4 V: charge first** |
| while you work, motors resting | 3.6 V | 7.2 V | stop and charge again |
| the page says `battery low` | under 3.4 V | under 6.8 V | charge now. The video goes off. Under 7.0 V the dart refuses to arm with anchoring on landing |
| the page says `critical` | under 3.2 V | under 6.6 V | the dart refuses to anchor (it can still let go) |
| never below, motors running | 3.0 V | 6.0 V | |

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
| HIBATT IMR 18350 | 2 | each 3.0 to 4.2 V on the meter as you find it (lower: do not use it). All battery numbers: table in 4.1. Bare metal beside the button: do not use it. The re-taped one goes in at the back |
| JST-XH 2-pin socket + shorting plug; JST-XH 3-pin socket | 1 each | the shorting plug is the ON switch. Paint it and its 2-pin socket the same bright colour (nail varnish, pen) |
| Schottky diode 1N5817 or SS14 | 1 | the stripe end is the cathode |
| Electrolytic capacitor 470 to 1000 uF, 6.3 V or more, 8 mm thick, at most 12 mm tall: of those you have, the one with the most uF that fits its cup | 1 | long leg +, striped side - |
| Battery spring, flat AA-holder plate, thin metal strip | 1 each | front spring B-, rear plate B+, BM strip between the cells |
| Caddx Ant camera | 1 | red +, black -, yellow video |
| HGLRC Zeus nano VTX + BetaFPV u.FL 5.8 GHz antenna | 1 + 1 | **check the VTX label or listing accepts 5 V input** (every doc assumes 5 V). Set to 25 mW in step D11 |
| Worm N20, right-angle, self-locking, 12 V | 2, both in the dart (deploy, leg) | 2 in hand, **no spare.** Never turn the shaft by hand |
| Drill gearmotor M3 x 56 threaded shaft, 100 rpm 12 V | 2 used + 1 spare | 3 in hand. The one spare runs in the electronics evenings C and D |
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
`critical` under 6.6 V at rest; fault `LOW_RAIL` under 5.6 V while a motor runs; over-current trip 2000 mA.

**Motor directions** (the firmware convention: key 1 = pods down, key 2 = leg out, key 3 = drills in):

| Key | Must do | Wrong way: POWER OFF, then |
|---|---|---|
| `1` pods down | seen from the dart's LEFT side (nose to your right), the deploy N20 stub turns **ANTICLOCKWISE**, and the pods swing the drills from lying back along the flanks to pointing down and aft | swap wires 39 and 40 at DRV#1 AOUT1 / AOUT2 |
| `2` leg out | seen from the LEFT, the leg N20 stub turns **CLOCKWISE**: the leg lifts off the tail and swings over the nose | swap wires 41 and 42 at DRV#1 BOUT1 / BOUT2 |
| `3` drills in | both augers screw in. Seen from the arm (motor) end looking toward the tip: **LEFT auger (left-hand flights) ANTICLOCKWISE, RIGHT auger (right-hand flights) CLOCKWISE**. | **both wrong: first count the dimples** (one = left drill, two = right: a drill fits on the wrong arm too). Exchanged: change the drills, no wire. Dimples right: swap wires 37 and 38 at DRV#2 AIN1 / AIN2. Only one wrong: swap that drill's own two leads on AOUT1 / AOUT2 |

The direction is set by the leads, not in the firmware (`PINS[DEPLOY]` sign stays +1): the key 1 check above decides.

### 4.4 Wiring table

Pad to pad, from `kedge/pack_v38/wire_cut_list.csv`: 48 wires. 47 of them are threaded through the CAD of the dart by a program; the last one, number 16,
is only the diode's own lead at the XIAO's 5V pad. The lengths are measured along each wire's way
through the CAD, plus 10 percent and at least 25 mm. "Same pad" means a second wire into a pad that already has one
(section 3.1). This table is filled from the cut list by `make_electronics.py`: do not edit it by hand.
**Already cut from an older list?** Cut 9, 10, 13 and 14 again, they are longer now. All others fit.

<!-- DART_WIRES_BEGIN -->
| # | From | To | Colour | Gauge | Cut mm | Note |
|---|---|---|---|---|---|---|
| 1 | Front spring (B-, cell 1 base) | BMS B- | black | 22 AWG | 35 | solder to the spring tab before the spring goes into the frame; out the front bulkhead's left window to the BMS's front end |
| 2 | BM strip tab (between the cells) | BMS BM | white | 26 AWG | 40 | solder it to the tab in your hand; no cell is in yet; the tab sits 0.4 under the cell tops |
| 3 | Rear plate (B+, cell 2 button) | BMS B+ | red | 22 AWG | 70 | out the rear bulkhead's left window, forward beside cell 2 |
| 4 | BMS B- | Charge socket pin 1 (JST-XH 3-pin, right, tail face) | black | 26 AWG | 140 | balance charge; behind the rear bulkhead to the right header |
| 5 | BMS BM | Charge socket pin 2 (JST-XH 3-pin, right, tail face) | white | 26 AWG | 90 |  |
| 6 | BMS B+ | Charge socket pin 3 (JST-XH 3-pin, right, tail face) | red | 26 AWG | 90 |  |
| 7 | BMS P+ | Power loop socket pin 1 (JST-XH 2-pin, left, tail face) | red | 22 AWG | 75 | the shorting plug is the ON switch |
| 8 | Power loop socket pin 2 | MP1584 IN+ | red | 22 AWG | 180 | round behind the rear bulkhead to the right, forward on the RIGHT beside the cells, up over the front bulkhead (never over the cells: they go in later) |
| 9 | MP1584 IN+ (same pad) | INA219 VIN+ | red | 26 AWG | 120 | the buck taps before the shunt; back along the MP1584's right edge, across between the two boards to the LEFT and down the long window (round 7: 26 AWG, all the motors together take under 2 A) |
| 10 | INA219 VIN- | DRV#1 VM (marked VIN) | red | 26 AWG | 70 | motor supply, 6.8 to 8.4 V; up the long LEFT window, straight across the top of DRV#1 to its right row |
| 11 | DRV#1 VM (marked VIN) | DRV#2 VM (marked VIN) | red | 26 AWG | 50 | deck 2 neighbours |
| 12 | BMS P- | MP1584 IN- | black | 22 AWG | 70 | main ground |
| 13 | MP1584 OUT- | DRV#1 GND | black | 26 AWG | 70 | the MP1584's two minus pads are joined on the board (check: meter beeps IN- to OUT-) |
| 14 | DRV#1 GND | DRV#2 GND | black | 26 AWG | 55 |  |
| 15 | MP1584 OUT+ (5.04 V) | Schottky anode (diode stripe toward the XIAO) | orange | 24 AWG | 120 | set and check 5.04 V BEFORE connecting; 1N5817 or SS14 in heat shrink, at the XIAO end |
| 16 | Schottky cathode (stripe) | XIAO 5V | orange | 24 AWG | 30 | keep it short: the diode sits on the XIAO's 5V pad |
| 17 | MP1584 OUT- | XIAO GND | black | 24 AWG | 125 |  |
| 18 | MP1584 OUT+ | VTX 5V in | orange | 26 AWG | 85 | down through deck 2's left window |
| 19 | MP1584 OUT- | VTX GND | black | 26 AWG | 75 |  |
| 20 | VTX 5V in (same pad) | Camera + (red) | orange | 28 AWG | 115 | these three may stay out on the first build (18 and 19 go in): fit the camera, do not wire it yet; over the front bulkhead on the right, beside the carrier, through the camera hole |
| 21 | VTX GND (same pad) | Camera - (black) | black | 28 AWG | 125 |  |
| 22 | Camera video (yellow) | VTX video in | yellow | 28 AWG | 130 |  |
| 23 | XIAO 3V3 | DRV#1 SLP / nSLEEP / EEP pad (NOT VCC or VIN) | red/white | 28 AWG | 100 | wakes the driver; first the meter in ohms: SLP to VIN 10 kilohm or more, or OL (WIRING.md step B6) |
| 24 | DRV#1 SLP | DRV#2 SLP | red/white | 28 AWG | 50 |  |
| 25 | XIAO 3V3 | INA219 VCC | red/white | 28 AWG | 70 | down the short RIGHT window |
| 26 | INA219 VCC | BNO085 VIN | red/white | 28 AWG | 55 | deck 1 neighbours |
| 27 | XIAO GND | INA219 GND | black | 28 AWG | 75 | down the short RIGHT window |
| 28 | INA219 GND | BNO085 GND | black | 28 AWG | 55 |  |
| 29 | XIAO D4 | INA219 SDA | blue | 28 AWG | 60 | I2C SDA; down the short LEFT window |
| 30 | INA219 SDA | BNO085 SDA | blue | 28 AWG | 55 |  |
| 31 | XIAO D5 | INA219 SCL | green | 28 AWG | 55 | I2C SCL; down the short LEFT window |
| 32 | INA219 SCL | BNO085 SCL | green | 28 AWG | 55 |  |
| 33 | XIAO D0 | DRV#1 AIN1 | purple | 28 AWG | 95 | deploy (along deck 2's left edge) |
| 34 | XIAO D1 | DRV#1 AIN2 | grey | 28 AWG | 90 | deploy (along deck 2's left edge) |
| 35 | XIAO D2 | DRV#1 BIN1 | purple | 28 AWG | 90 | righting leg (along deck 2's left edge) |
| 36 | XIAO D3 | DRV#1 BIN2 | grey | 28 AWG | 85 | righting leg (along deck 2's left edge) |
| 37 | XIAO D8 | DRV#2 AIN1 (only AIN1: NO bridge to BIN1) | purple | 28 AWG | 65 | drills |
| 38 | XIAO D9 | DRV#2 AIN2 (only AIN2: NO bridge to BIN2) | grey | 28 AWG | 65 | drills |
| 39 | DRV#1 AOUT1 | Deploy N20 + (red) | red | 28 AWG | 110 | v37: over the front bulkhead, down the right channel, across and down the lead passage behind the holder, forward under the cradle's front wall to the end-cap tabs (never across the belly hooks) |
| 40 | DRV#1 AOUT2 | Deploy N20 - (black) | black | 28 AWG | 125 |  |
| 41 | DRV#1 BOUT1 | Leg N20 + (red) | red | 28 AWG | 175 | v37: down the right channel, across and down the lead passage, in at the back of the holder's slot to the end-cap tabs (solder before the holder goes in; 40 mm slack). On deck 2: cross to the LEFT in front of the deck, back along the MP1584's left edge, across between the two boards to DRV#1 (six wires do not fit on the right) |
| 42 | DRV#1 BOUT2 | Leg N20 - (black) | black | 28 AWG | 185 |  |
| 43 | DRV#2 AOUT1 | Drill motor RIGHT + (red) | red | 28 AWG | 155 | deck 2's right edge forward, a service loop aft beside the boards (35 mm), out of the right rail's lead slot (x 60.5 to 61.5, z 13.5 to 15.9), into the arm's lead hole on the shoulder's top (silicone wire) |
| 44 | DRV#2 AOUT2 | Drill motor RIGHT - (black) | black | 28 AWG | 160 |  |
| 45 | DRV#2 AOUT1 (same pad as the RIGHT red) | Drill motor LEFT - (black) SWAPPED | black | 28 AWG | 170 | reversed on purpose: the pair counter-rotates (left pod = left-hand auger, as v35) |
| 46 | DRV#2 AOUT2 (same pad as the RIGHT black) | Drill motor LEFT + (red) SWAPPED | red | 28 AWG | 170 |  |
| 47 | Capacitor + (long leg, 470 to 1000 uF) | XIAO 5V (the Schottky's cathode side) | orange | 28 AWG | 65 | solder it to the leg BEFORE the capacitor goes into its cup; out to the RIGHT past the rope block, hanging out of the tail; after the decks are in, up behind them to the XIAO. On the XIAO side of the Schottky: it holds the XIAO up through a cell-contact bounce |
| 48 | Capacitor - (striped leg) | XIAO GND | black | 28 AWG | 65 | as 47 |
<!-- DART_WIRES_END -->

The picture shows where each wire lands (you look down on both decks, nose at the bottom, pointing at you). The
MP1584's plus and minus sides are a guess in the picture: **read the labels on the board**.

![Both decks from above with the wire numbers](../../kedge/out37/review/boards.png)

**Order.** Both decks are wired on the bench as one piece, then slid into the frame from the tail together. Eight
joints are made last, on top of deck 2, with everything still open: **8, 12, 39 to 42, 47, 48**. Then come the drill
motors' wires 43 to 46, when the drills go onto the dart. To take the decks out later you undo only these. The other ends of these eight wires are soldered earlier:
8 at the 2-pin socket, 12 at the BMS, 39 to 42 at the two motors, 47 and 48 at the capacitor's legs before it goes into
its cup. All wires are fitted on the first build, 23 and 24 (SLP) and the video sender's 18 and 19 too. Only the camera's three, **20 to 22, may stay out**.

**The cells go in as late as the parts allow** (step D12): after both decks are wired, metered and powered once on the bench supply. Until then nothing in the
frame is live. From then on the BMS and the 3-pin socket are live, also with the loop plug out, and the last eight joints are made next to them.

**Which way the wires lie on deck 2.** Six wires do not fit on one side of the front board (the MP1584), so they are shared out:

| Where | Wires |
|---|---|
| back along the MP1584's RIGHT edge | 8 ends here (it comes forward on the RIGHT beside the cells, not over them); 9; the deploy motor's 39 and 40; further back the right drill's 43 and 44 |
| back along the MP1584's LEFT edge | 12 ends here; the leg motor's 41 and 42 (they cross over in front of deck 2, then go back along this edge and across between the MP1584 and DRV#1); further back the left drill's 45 and 46 |
| through deck 2's long LEFT window, beside DRV#1 | 9 (it crosses between the MP1584 and DRV#1 to get there); 10 (then straight across the top of DRV#1 to its right row); 18, 19 |
| through the two shorter windows in front of the XIAO | right: 25, 27; left: 29, 31 |
| behind both decks at the tail, right (deck 1's right rear corner is cut away for them) | 47, 48 |

Along both long edges no wire may stand higher than the tops of the boards: the top cover's hooks slide over them.

Two not in the cut list but used during the build: the **bench leads** (two clip leads from BUCK 8V to the MP1584 IN+
and IN- pads, taken off before the decks go into the frame) and the **charge lead** (section 4.10).

### 4.5 Wiring diagram

The number on a line is the wire's number in the table, the word is its colour. The parts are cut from one drawing; a board that has wires in two parts is shown in both, and each wire is drawn once.

![Part A: cells, battery board and the two white sockets](electronics/dart_v37_a.png)

![Part B: motor supply and grounds](electronics/dart_v37_b.png)

![Part C: 5 volts and video](electronics/dart_v37_c.png)

![Part D: 3.3 volts and the two sensors](electronics/dart_v37_d.png)

![Part E: orders to the motor drivers, and the motors](electronics/dart_v37_e.png)

The whole drawing on one sheet, to zoom in on a screen: `docs/build/electronics/dart_v37.svg` (source `dart_v37.dot`). The run sheet
`kedge/pack_v38/KEDGE_round10_run_sheet.pdf` has the mechanical steps.

### 4.6 Build order with checks

The order is that of the run sheet's section 4 (`KEDGE_round10_run_sheet.pdf`); keep both open. The run sheet says how the parts go
together, this list says what to solder and what to check.

| Here | Run sheet |
|---|---|
| D1 to D4 | before you start |
| D5 | step 4.2 (the motors' tabs and leads) |
| D6 | steps 4.1 and 4.3 to 4.5 (the frame: contacts, two motors, battery board, sockets, capacitor; no cell) |
| D7 to D11 | step 4.6 (both decks, on the bench) |
| D12 | steps 4.7 and 4.8 (the cells and their soft clamps) |
| D13 | steps 4.9 and 4.10 (decks in, the last joints) |
| D14, D15 | step 4.11 (first power in the dart, direction test of the two right-angle motors) |
| D16 | steps 4.12 to 4.15 (stub flats, the two round shafts, the drills and their wires) |
| D17 | steps 4.16 to 4.22 (closing it up) |

**The lid, the covers and the tail cover go on only after the first power and the direction test.** Until then you see
every joint, and the USB plug goes straight into the XIAO.

Each step starts POWER OFF (section 2 rule 1). "Check" lines must all pass before the next step.

**Eight mistakes that somebody who never soldered is likely to make.** Iron in one hand, solder in the other: the board and the wire must hold still by
themselves (helping hands or tape). All checks are on the meter, the first seven with the ON plug out. The values come from the circuit, nothing was measured.

| Mistake | Put the probes | Right | Wrong | Else it breaks |
|---|---|---|---|---|
| Solder joins two neighbour pads | beep: each pad and the one next to it | silent (GND to 3V3 may chirp) | steady beep, about 0 ohm | wrong motor runs; 5V to GND: the converter is shorted |
| A joint that does not hold | beep: the pad and the far end of its wire | steady beep | silent, or beeps only when pressed | that motor or sensor is dead |
| Driver pads counted from the wrong end or row | beep: XIAO D0 and the pad named AIN1 (the map in D8) | beeps | silent there, beeps on another pad | the wrong motor moves |
| The 3V3 wire on VIN or VMM instead of SLP | beep: XIAO 3V3 and each driver's VIN and VMM | silent | beeps | 8 V on 3.3 V: small computer and sensors die |
| Converter pads taken by their place, not their print | beep: XIAO GND and the pads printed OUT- and OUT+ | OUT- beeps, OUT+ does not | the other way round | 5 V reversed: small computer and video sender die |
| Diode turned round | diode test: red on OUT+, black on XIAO 5V | 0.15 to 0.45 V | OL | nothing powers up; a diode bridged reads 0 and USB pushes into the converter |
| Wires 8 and 12 crossed at the last joints | beep: ON socket pin 2 and IN+, then IN- (the check in D13) | IN+ beeps, IN- does not | the other way round | the battery the wrong way round on every board: they burn |
| A cell turned round (volts, cells in) | charge socket: pin 2 to pin 1, pin 3 to pin 2 (D12) | 3.7 to 4.2 V each | minus or 0 | the spring shorts the cell |

The meter can not see these, so look twice: INA219 VIN+ and VIN- swapped (to the meter the big resistor is a wire), the capacitor turned round, a motor's two wires swapped.

**D1. POWER OFF. Parts check and prep (no soldering to each other yet).**
- Meter each board on beep: the INA219 VIN+ to VIN- reads almost 0 ohm (that is the shunt, correct); every other pair
  of power pads must not beep steadily: DRV8833 VM to GND, MP1584 IN+ to IN-, MP1584 OUT+ to OUT-, BMS P+ to P-.
- INA219: read the big resistor: **R100**. Remove the screw terminal (section 3.1).
- **Find the SLP pad on both DRV8833** (pad named SLP, nSLEEP or EEP). Meter on **ohms** from that pad to VIN
  (the motor supply, VM). Check: **10 kilohm or more, or `OL`**. Less means this board ties SLP to the motor
  supply: do not connect 3V3 to it (on a generic board with a solder bridge from SLP to VCC, open the bridge first; still less than 10 kilohm: use the third board).
  Not on beep: beep only finds a dead short. A Pololu board pulls SLP up on its own through a large resistor; wires 23 and 24 are still fitted.
- Label the bucks with tape: **BUCK 5V** (goes in the dart) and **BUCK 8V** (bench supply).
- Each 18350: 3.0 to 4.2 V on the meter. Charge both in the XTAR MC2 now, **button to the plus sign of the charger, look twice, then let go**: 4.1 to 4.2 V each, the same within 0.05 V. Until step D12 they lie in a plastic box, tape over each button, never loose with keys or tools.
- Schottky diode, loose, meter on diode test: red probe on the plain end (anode), black on the stripe (cathode): 0.15 to
  0.45 V; probes swapped: `OL`. Now you know which way it goes.
- Check: every reading above as stated; INA219 says R100; you know which pad is SLP on each driver.

**D2. Flash the bare XIAO (USB only, nothing soldered to it).** Section 4.7. Click the FPC antenna on first.
- Check: Serial Monitor shows `KEDGE v5.2 (v37) ready.` (a higher number is fine); `z` finds `0 device(s)`;
  your phone sees the WiFi network `KEDGE`. This proves the XIAO, the cable and the IDE before any soldering. Unplug
  USB.

**D3. POWER OFF. Set BUCK 8V (bench supply) to 8.0 V.**
1. The lead alone first: its two bare ends well apart, LiPo in, red probe on the red wire: 11.1 to 12.6 V, **no minus sign**. LiPo out. (A turned round
   lead kills the board at once.) Then solder (or clip) BUCK 8V IN+ / IN- to that fused end of XT60 lead #1 (red to IN+, black to IN-). Nothing on the
   output. Free ends taped.
2. Meter on beep: IN+ to IN- must not beep steadily.
3. Clip the meter (DC volts) onto OUT+ (red) and OUT- (black).
4. Hands clear. Plug the LiPo into lead #1. Turn the trim screw slowly until the meter reads **8.0 V** (it can take
   many turns; anticlockwise usually lowers it). Unplug the LiPo.
- Check: 8.0 V, positive. Mark "8.0 V" on its tape.

**D4. POWER OFF. Set BUCK 5V (the dart buck) to 5.04 V.** The same as D3 on the other MP1584, to **5.04 V**. Then
unplug the LiPo and take its input leads off lead #1 (the dart buck gets its input from the dart later, wires 8 and
12).
- Check: 5.04 V (5.00 to 5.08 is fine), positive. Mark "5.04 V". A drop of nail varnish on the screw; dry, measure again.
- Check (beep, nothing connected): its two minus pads **IN- and OUT- beep to each other**. Wire 13 uses that: it takes the
  ground for the motors from OUT-. If they do not beep on your board, solder wire 13 to **IN-** instead (same pad as 12), cut
  it 100 mm long and lay it back along the MP1584's left edge.

**D5. POWER OFF. Motor leads and a one-second motor test.** The test of point 4 only when both competitions are handed in: no motor runs from a battery until then.
1. All four motors, before any old wire comes off: **a pen dot on the tab of the old RED wire**. Nothing is printed on the motors, and red in the list means this tab.
2. The two right-angle N20s (deploy, leg): melt the old solder and wires off, cut each of the two metal tabs to about 2 mm
   and bend it flat against the motor's back, pointing OUTWARD, away from the little round bump in the middle. Solder a
   28 AWG lead on it: only the bare end (2 mm) lies flat on the tab, and the wire leaves **toward the bump**, not
   outward (outward it would sit on the frame's ledge). Nothing may stand more than **1.5 mm** off the motor's back (the
   bump itself is 1.0 mm). Tug each wire gently. Then hang each motor in the fit test's blue tower (letter L) again, now
   with its wires: a strip of paper still passes under its round end.
   Deploy: wires 39 red, 40 black. Leg: 41 red, 42 black.
3. The two drill motors: cut and fold the tabs the same way, but **no leads yet**: their wires (43 to 46) first go through the
   frame and the arm (step D16).
4. Clip each motor for one second to BUCK 8V's output (LiPo in, then out): it turns. Note nothing else; direction is
   checked later in the dart. The drill motors: clips straight on the tabs.
5. Label each lead with its wire number.
- Check: every motor turns smoothly; ohms across each motor's leads or tabs: worm N20 roughly 20 to 60 ohm, a drill motor
  roughly 10 to 40 ohm (brushed motors vary with rotor position; never 0.0, never `OL`).

**D6. POWER OFF. The frame's own wires: contacts, BMS, sockets, capacitor (wires 1 to 8, 12, 47, 48).** (**Plastic test body: not this step. NEW BODY: with step N6, section 4.12.**) No cell goes in here: the cells wait until D12, so
nothing in the frame is live while you solder. A pad that takes two wires gets both at once.
1. Contacts, run sheet step 4.1: 1 (black) on the front spring, 2 (white) on the outer end of the thin strip's tab (the strip sits between the cells;
   then **Kapton over the tab's face that will look at cell 1**), 3 (red) on the top edge of the rear plate, leaving flat to the left. Each goes out through the window in its wall to
   the BMS, the long thin board on edge at the left: 1 to B-, 2 to BM, 3 to B+. Solder the BMS while it is still loose, then set
   it in its place. Black frame: meter on the highest ohms, probes 10 mm apart on a scratched spot: `OL`. A number: Kapton under spring and plate.
2. Charge socket (3 pins, right): BMS B- to pin 1 (4, black), BM to pin 2 (5, white), B+ to pin 3 (6, red). Lead the wires
   through the window in the rear wall and on **out through the socket's own square hole at the tail**, then solder the socket on out there and let it hang. Pin 1 is the pin marked with the small
   triangle or "1" on the housing. **Look before you solder:** hold each socket as it will sit (pins forward, the two slots toward the middle, dart on its belly) and see whether its pin 1 is at the top or at the bottom. It need not be the same on both. Write both down: the card BEFORE_THE_FIRST_BATTERY goes by these marks, not by height.
3. Power loop socket (2 pins, left), the same way, out through its square hole: BMS P+ to pin 1 (7, red 22 AWG). Pin 2 gets wire 8 (red 22 AWG), which goes round
   behind the rear wall to the RIGHT and forward beside the cells.
4. 12 (black 22 AWG) on BMS **P-**. The free ends of 8 and 12 go up over the front wall and wait there. A bit of tape over
   each bare end.
   Wires 3, 4, 6 and 8 will lie partly on top of the cells. For now push them out to the walls: **the bay of the cells must stay open from above.**
5. Capacitor, still in your hand: 47 (orange, 28 AWG) on its **long leg**, 48 (black, 28 AWG) on its **striped leg**, heat shrink over each leg. Later
   you cannot reach the legs any more.
6. The two right-angle motors into the frame, their leads up behind the leg motor's holder and out at the right (run sheet
   steps 4.3 and 4.4). They wait at the front with 8 and 12.
7. Both sockets and the capacitor into their places (run sheet step 4.5): the sockets into their
   square holes from the tail, pins first, the side with the two slots toward the middle, until 1 mm still stands out; the capacitor into its cup, 47 and 48 out to the RIGHT past the block with the two round holes
   and hanging out of the tail. They sit behind the rear wall and do not stop the cells from going in from above later (checked on the CAD).
- Check (beep): spring to BMS B- and to charge pin 1; the thin strip to BMS BM and charge pin 2; rear plate to BMS B+
  and charge pin 3; BMS P+ to loop pin 1; loop pin 2 to the free end of 8; BMS P- to the free end of 12. Charge pins 1, 2, 3:
  no beep between any two. Loop pin 1 to pin 2: no beep with the shorting plug out, beep with it in.
- **Does the shorting plug go into the wrong socket?** Try it now, with NO cells in: push it gently at the 3-pin charge socket, both ways round, at both ends.
  It must not go in: later it would short a bare cell there. Write down what happens. If it goes in even a little: no cells before that socket has a cap that cannot fall off.
<!-- ON_PLUG_HANDLE_BEGIN -->
- Now put the loop plug into its small printed key (file on_key_x3_PLA.3mf and the fix sheet, in the folder docs/review/attack_wiring/plug_key) and try again, also turned over: it must stop before it goes in. From now on use the loop plug only in its key. The key fills the charge socket: key in, the dart is ON and the cap is off; key out, the cap is on.
<!-- ON_PLUG_HANDLE_END -->
- From now on a cap of tape or heat shrink sits on the charge socket, always, except for charging and measuring. **The shorting plug stays OUT.**

**D7. POWER OFF. Deck 1's own ends, with deck 2 out of the way (wires 9, 10, 18 to 22, 25 to 32).** Not in the frame: on the
bench. Lay each board on its deck as in the picture in 4.4, between its four corner marks, and hold it with a small loop of thin tape UNDER it, sticky side
out (nothing may stick out past the deck's long edges: they slide in the frame).
1. **Click the u.FL antenna onto the VTX now.** Never power the VTX without it.
2. Sensor wires, INA219 (the board with the one big resistor) and BNO085: VCC takes 25 and 26, GND 27 and 28, SDA 29 and 30, SCL 31 and 32. Two
   wires in one pad, both at once. The far ends of 26, 28, 30, 32 go to the BNO085: VIN, GND, SDA, SCL.
3. INA219 power side: 9 on **VIN+**, 10 on **VIN-**. Not the other way round: a swap shows as negative current and the
   firmware reports `INA219 MISSING`.
4. VTX: 18 on 5 V in, 19 on GND: these two are wired on the first build too. The camera's 20 (red), 21 (black) and 22 (yellow, video) go on the VTX's pads as well; these three may stay out on
   the first build.
- Check (beep, on the free ends): 25 to BNO085 VIN, 27 to BNO085 GND, 29 to BNO085 SDA, 31 to BNO085 SCL. 29 to 31: no beep. 25 to 27: no steady
  beep. 9 to 10: beeps (that is the shunt). 18 to 19: no steady beep.

**D8. POWER OFF. Both decks in the tray racks, then the signal wires on deck 2 (wires 17, 23 to 25, 27, 29, 31, 33 to 38).**
The two **tray racks** (open square frames, `tray_rack` on the test build's plate) hold the decks exactly as far apart as the
frame does, 6.4 mm of air between them, and leave both hands free. Slide deck 1 into them from the end, boards up, one rack
near each end. Lay deck 2 with its boards taped on (the MP1584 in front with its input end forward, DRV#1, DRV#2, the XIAO at the
tail with its USB socket pointing out) on the racks' upper ledges. Lead the wires up through deck 2's windows (4.4), close together, and
solder from above. No wire longer than the list says: every spare loop has to fit between the decks.
0. **The flat WiFi antenna stays off its place** beside the XIAO until D0 to D5 are soldered: its place is under 1 mm from those pads and the iron melts it.
1. XIAO **3V3**: 23 and 25 together. XIAO **GND**: 17 and 27 together. D4: 29 (blue). D5: 31 (green).
2. 23: to DRV#1 **SLP** (the pad you found in D1; never VIN or VMM), together with 24, which goes on to DRV#2 SLP. Both are fitted.
3. 33 to 36: D0, D1, D2, D3 to DRV#1 AIN1, AIN2, BIN1, BIN2 (purple, grey, purple, grey).
4. 37, 38: D8, D9 to DRV#2 AIN1, AIN2 only. No bridge to BIN1 / BIN2. DRV#2 BIN1, BIN2, BOUT1, BOUT2 stay empty.
- **Check (beep), the map,** before anything else: one probe stays on the XIAO pin, the other on the driver pad by its NAME. D0 to AIN1, D1 to AIN2, D2 to BIN1,
  D3 to BIN2 (all DRV#1), D8 to AIN1, D9 to AIN2 (DRV#2). Each beeps at its own pad and at none of the other names.
- Check (beep): 3V3 beeps to both SLP pads. SLP does NOT beep to VIN on either board. D0 to D1, D1 to D2, D2 to D3, D4 to D5,
  D8 to D9: none beep. DRV#2 AIN1 to BIN1 and AIN2 to BIN2: none beep. XIAO D6 and D7 beep to nothing. 3V3 to GND: no
  steady beep.
- Check (USB only, nothing else connected): plug USB in, Serial Monitor, type `z`: **`0x40` and `0x4a`** (or
  `0x4b`). Unplug USB. Neither found: re-check 25, 27, 29, 31. Only one found: that board's wires.

**D9. POWER OFF. Motor rail, grounds and 5 V on deck 2 (wires 9 to 11, 13 to 19).**
1. 9: from the INA219 up the long LEFT window, across between the MP1584 and DRV#1, forward along the MP1584's right edge to
   **IN+**. 10: up the same window, then straight across the top of DRV#1 to its right row, **VIN** (the motor supply, VM), together with 11, which goes on to DRV#2 VIN.
   These are 26 AWG: all the motors together take under 2 A.
2. MP1584 **OUT-**: 13, 17 and 19 together. 13 goes to DRV#1 GND, 14 from DRV#1 GND on to DRV#2 GND (each driver has two GND pads,
   the square ones: one for the wire in, the other for the wire on). If IN- and OUT- did not beep in D4, 13 goes to IN-.
3. MP1584 **OUT+**: 15 and 18 together. 15 goes to the Schottky anode (the end WITHOUT the stripe). 16: Schottky cathode
   (stripe) to XIAO **5V**, short: the diode sits at the XIAO. Heat shrink over the diode and both joints.
- **Check (beep), before you go on:** XIAO GND beeps to the pad PRINTED **OUT-** and not to OUT+ (one short chirp is the capacitor).
- Check (diode test): red probe on MP1584 OUT+, black on XIAO 5V: 0.15 to 0.45 V. Probes swapped: a much higher
  reading or `OL` (in the circuit the other boards can give some reading; the loose-diode test in D1 is the real one).

**D10. POWER OFF. Meter check of the two decks** (nothing of the frame connected, USB out):

| Test (beep unless noted) | Must |
|---|---|
| MP1584 IN+ to IN-, OUT+ to OUT- | no steady beep |
| DRV#1 VIN (motor rail) to ground | no steady beep (short chirp OK) |
| MP1584 IN+ to DRV#1 VIN | beeps (through wire 9, the shunt and wire 10); the same for DRV#2 VIN |
| XIAO 5V to GND, XIAO 3V3 to GND | no steady beep |
| Ground net: MP1584 IN- and OUT-, both GND pads of DRV#1 and DRV#2, XIAO GND | all beep to each other |
| 3V3 net: XIAO 3V3, DRV#1 SLP, DRV#2 SLP | all beep to each other; none to VIN |
| Neighbours on the XIAO: left row D0-D1, D1-D2, D2-D3, D3-D4, D4-D5, D5-D6; right row 5V-GND, GND-3V3, 3V3-D10, D10-D9, D9-D8, D8-D7 | none beep steadily (GND-3V3 may chirp) |
| DRV#2 AIN1-BIN1, AIN2-BIN2; DRV#2 BOUT1, BOUT2 | no beep; BOUT pads beep to nothing |
| Diode test across the Schottky (MP1584 OUT+ red, XIAO 5V black) | 0.15 to 0.45 V |

Every line passes, or you do not go on. Look over every joint with the magnifier once more, also between the decks from the side.

**Then ask the wires themselves, on USB only:** `firmware/dart/harness_check/HARNESS_CHECK.pdf`. A small program tests the signal wires, the sensors' wires and the grounds, and names the wire that is
missing, swapped or touching another one. It cannot see everything, the back of its sheet has the meter list for the rest. No LOOK HERE, all ticks: go on. Afterwards load the dart's program again (4.7).

**D11. First power of the two decks alone, on the bench supply.** First measurements 1 to 7 of the card `BEFORE_THE_FIRST_BATTERY.pdf`, with no battery, all ticked. Then section 4.8, part A, still in the racks: measurement 8 is taken there, with steps 2 to 4. A mistake is easy to
mend here, and only here you reach the video sender's button. Then LiPo out, clips off, and slide the racks off at the front end.

**D12. Loop plug OUT, USB out, LiPo away. Now the cells, the two soft clamps and the voltage checks** (run sheet steps 4.7 and 4.8). (**Plastic test body: never. NEW BODY: with step N12, section 4.12.**) Only now: both decks are wired, metered
and were powered once.
1. First the beep check of D6 once more, still without cells (measurement 9 of the card `BEFORE_THE_FIRST_BATTERY.pdf`): spring to charge pin 1, strip to pin 2, rear plate to pin 3, and no beep between the three pins.
   Then each cell in your hand, volts (measurement 10).
2. **A ring of Kapton round the button of each cell**, over the whole rim, only the button free. The rim is minus, and the strip and the rear plate reach across it. Two layers.
   Rings to cut out in their true size, and what to take without Kapton: `docs/review/attack_wiring/plug_key/FIX_SHEET.pdf`, page 1.
3. Tape over the bare ends of 8 and 12. The cap is on the 3-pin socket. The shorting plug is OUT. Push wires 3, 4, 6 and 8 out to the walls, so that the bay is open from above.
4. **Never metal, never foil, no tweezers in the battery bay.** Cell 1 (the better wrap) from above, **flat end to the spring, always: turned round, the spring itself can short the cell**, then the thin strip with wire 2 standing up behind cell 1's button, its tab up and to the left,
   then cell 2, button against the rear plate: it presses the strip against cell 1. Then the two soft clamps. Lay 3, 4, 6 and 8 back on top of the cells, along the walls, flat: the lower deck slides in right over them. **From here on the BMS and the pins of the
   charge socket are live, with the loop plug out too.** No beep test there any more, only volts.
5. A strip of tape over the BMS's pads. Meter ready for live parts (3.2). Cap off the 3-pin socket for the check below, one probe after the other, then back on.
- Check (DC volts): charge pin 3 (red probe) to pin 1: **7.4 to 8.4 V, positive** (under 7.4 V: charge first, section 4.10). Pin 2 to pin 1: 3.7 to 4.2 V (cell 1).
  Pin 3 to pin 2: 3.7 to 4.2 V (cell 2). Loop pin 1 to the free end of wire 12: the same as pin 3 to pin 1 (0 V: the BMS is asleep,
  section 4.11). Loop pin 2 to the free end of wire 12: **0 V**. A cell the wrong way round shows here, while you can still reach it.
- Check (5 minutes): both cells stay cold. Only warm: out with a wooden stick, onto concrete. Hot, hissing, smelling, smoking or getting bigger: do not touch it, everybody out, door closed, 000.
- **Cells out again:** only wooden stick and fingers, rings and watch off. Cell 2 first, tape over its button at once, then cell 1.

**D13. Loop plug OUT, USB out. Decks into the frame, then the last joints (wires 8, 12, 39 to 42, 47, 48).** **The cells are in: the BMS and the 3-pin charge
socket are LIVE, also with the loop plug out.** The cap stays on the 3-pin socket, tape over the BMS's pads. With the iron and with the probes touch only the pads
named below. **A piece of card over the cells while you solder and cut; shake the dart out afterwards.** Lay the frame's own wires up over the front wall and forward, out of the way, 47 and 48 hanging out of the tail at
the right. **One layer of Kapton over wires 3, 4 and 6 on the cells**, and a finger along the lower deck's underside: no sharp point.
Both decks slide in from the tail together (run sheet step 4.9), never by force. Then charge pin 3 to pin 1 once more: the volts of D12, cells cold, cap back on. Then, on top of deck 2 (step 4.10; which way each wire lies: 4.4):
1. 8 to MP1584 **IN+** (same pad as 9). 12 to MP1584 **IN-**.
   **Check (beep) now, before anything lies on top,** ON plug out: ON socket **pin 2** (not pin 1, that one is live) beeps to IN+ and not to IN-.
2. Deploy motor: 39 (red) to DRV#1 AOUT1, 40 (black) to AOUT2, back along the MP1584's RIGHT edge.
3. Leg motor: 41 (red) to DRV#1 BOUT1, 42 (black) to BOUT2: across in front of deck 2, back along the MP1584's LEFT edge, then across
   between the two boards.
4. 47 and 48 up behind both decks: 47 (orange, the capacitor's long leg) to XIAO **5V** (the diode's stripe side), 48 (black, the striped leg)
   to XIAO GND.
5. Kapton over 8 and 12 onto the deck, 10 mm from their pads, and over the four motor wires at the front: a landing pulls on them.
- Check (ohms): AOUT1 to AOUT2 reads the deploy winding (tens of ohms), BOUT1 to BOUT2 the leg winding. Never 0.0.
- Check (beep): no AOUT pad beeps to a BOUT pad. No motor pad beeps steadily to VIN or GND (a weak beep one way only is the
  driver's internal diode, section 3.2).
- Check (polarity, by eye): capacitor long leg on XIAO 5V. A reversed capacitor can burst.

**D14. Meter check in the dart** (loop plug out, USB out). The cells are in: use beep and ohms only on the points below, never on the BMS
or the charge socket.

| Test (beep unless noted) | Must |
|---|---|
| Loop pin 2 to MP1584 IN+ | beeps |
| MP1584 IN+ to IN- | no steady beep |
| DRV#1 VIN to GND, DRV#2 VIN to GND | no steady beep |
| XIAO 5V to GND | chirp (the capacitor), then silence |
| XIAO 3V3 to GND | no steady beep |
| **DC volts:** loop pin 1 (red probe) to MP1584 IN- | the pack: 7.4 to 8.4 V, positive (it proves wire 12 too). 0 V: the battery board is asleep, wake it: loop plug OUT, USB out, **tape over charge pins 2 and 3, heat shrink on the resistor's legs, only the ends bare, two people,** touch a 1 k resistor for one second between charge socket pin 1 (B-) and MP1584 IN- (P-), then measure again (the charger on the 3-pin socket does not wake it: that socket sits on the cells' side) |
| **DC volts:** loop pin 2 to MP1584 IN- | 0 V |

**The wire check a second time** (`firmware/dart/harness_check/HARNESS_CHECK.pdf`): ON plug out, USB in, no LOOK HERE. Then the dart's program again, USB out.

**D15. First power in the dart, on its cells, and the direction test.** First measurements 11 and 12 of the card `BEFORE_THE_FIRST_BATTERY.pdf`: only with all twelve ticked does the ON plug go in. Then section 4.8, part B, then section 4.9, tests T1 to T6 without the drills (key `3` waits for D16). Everything is still
open: **keep a finger on top of the deploy motor while it runs**, so it stays down in its pocket (the lid does that later), and
**hold the white socket with two fingers when you pull its plug** (the tail cover does that later).

**D16. Stub flats, the two round shafts, the drills and their wires (43 to 46). Only step 1 has power, all others: ON plug OUT.**
1. USB out, hands clear of the motors, **ON plug IN**, phone on the page. Set the flats of the motor stubs (run sheet step 4.12): key `1` or `!` in short taps until both deploy stubs' flat sides face straight UP, key `2`
   or `@` until the leg stubs' flat sides face about UP. Loop plug out. Then the two round shafts (step 4.13).
2. On the table (step 4.14): thin 28 AWG silicone wire, at most 1.3 mm thick outside. Push the two wires down through the arm's hole, solder them
   to the drill motor's two tabs (red on the tab with the pen dot from D5), heat shrink on each. Mark both wires with a pen at the lengths the run sheet gives, and leave them long.
**The first time a drill motor meets the driver:** [BENCH_FIRST_HOUR.md](BENCH_FIRST_HOUR.md), stages 5 and 6, says what the program
answers. When both turn right, type `C` once; later `c`, drills in air, warns of one dead or blocked motor.

3. On the dart (step 4.15): the wires go in from outside through the narrow slot in the side rail, one above the other, the arm onto its shaft, the
   cap on. From inside pull each wire until its pen mark sits at the slot's outer edge. A loop of about 35 mm beside the boards, then to DRV#2:
   - RIGHT drill: red to **AOUT1** (43), black to **AOUT2** (44).
   - LEFT drill, **swapped on purpose**: black to **AOUT1** (45, same pad as 43), red to **AOUT2** (46, same pad as 44).
     Two wires per pad, twisted and tinned together (section 3.1): do both drills first, then solder. The swap makes the pair counter-rotate.
- Check (beep): AOUT1 beeps to the right drill red AND the left drill black; AOUT2 to the right black AND the left red.
  Ohms from AOUT1 to AOUT2: the two windings in parallel (roughly 5 to 20 ohm), never 0.0.
- Then the plug in, hands clear of the drills, key `3` and `#`: the drills' part of section 4.9. Plug out again.

**D17. Close it up.** (**NEW BODY: with step N17, section 4.12.**)
1. Last USB flash if you want one, and confirm that OTA works (section 4.7). Later the USB-C socket is behind the
   tail cover's window: a slim plug fits with the cover on, otherwise take the cover off (two screws, the line untied).
2. Then the run sheet's steps 4.16 to 4.22: lid, covers, line, tail cover, leg, nose, motion test. Look before each cover goes on: no wire where
   it slides, 47 and 48 not under the tail cover's edge. **After each cover, ON plug out, meter on beep:** pin 2 of the ON socket to the metal of the USB socket:
   no steady beep. A beep: a wire is pinched, that cover off again.

### 4.7 Flashing the dart firmware

Once, in the Arduino IDE 2 on the Mac:

1. Arduino IDE > Settings > Additional boards manager URLs:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. Tools > Board > Boards Manager: install **esp32 by Espressif Systems** (3.3.12 and 4.0.0 build it; 2.0.17 also compiles).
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
4. Tools > Serial Monitor, 115200 baud, "No line ending". Expect `KEDGE v5.2 (v37) ready. 1/! pods down/up  2/@ leg out/back  3/# drills in/out`. Type `z`, Enter: on a wired dart `0x40` and `0x4a` (or `0x4b`).
   Blank monitor: right port, 115200, tap R.

Upload over WiFi (OTA, no need to open anything): USB out, loop plug in, join `KEDGE` (password
`grappstar`), Tools > Port > network port **kedge**, Upload. Any motor stops and the dart disarms when it starts.

Optional before flashing: `cd firmware/dart/test && ./run_tests.sh --quick` (needs g++ and python3; Mac: run
`xcode-select --install` once) prints `ALL PASS`.

### 4.8 First power-on

**Part A: the two decks alone, on the bench supply (step D11).** In the racks on the bench, nothing of the frame connected.

1. POWER OFF: USB out, LiPo unplugged. VTX antenna on. XIAO FPC antenna on. The decks lie on something that does not conduct.
2. Meter BUCK 8V's output once more: LiPo in, 8.0 V, LiPo out.
3. Clip BUCK 8V OUT+ to the dart's **MP1584 IN+** pad and OUT- to its **MP1584 IN-** pad (the main ground).
   Check twice: red to IN+, black to IN-. Clip the meter (DC volts) from IN+ to IN-.
4. Page `firmware/dart/power/FIRST_TEN_SECONDS.pdf` beside you: who holds the plug, who looks at the meter, and the order of switching off. Hands clear. Plug the LiPo into lead #1. **Eyes on the meter: 8.0 V stays. Under 7.5 V or a minus: plug out at once.** Watch for 30 s: the XIAO LED lights, nothing smells. Hold
   a finger NEAR (not on) each board: nothing warm (the VTX gets warm after a while, that is normal). Anything wrong: unplug the
   LiPo at once.
5. Measure on deck 2 (red probe on the point, black on MP1584 IN-):

| Point | Must read |
|---|---|
| MP1584 IN+ | 8.0 V (the bench supply) |
| DRV#1 VIN, DRV#2 VIN (the motor rail, after the INA219) | 8.0 V (a few mV lower) |
| MP1584 OUT+ | 5.00 to 5.08 V |
| XIAO 5V pin (after the diode) | 4.55 to 4.85 V |
| XIAO 3V3, DRV#1 SLP, DRV#2 SLP | 3.25 to 3.35 V |
| DRV AIN / BIN inputs (no key pressed) | 0 V |

6. Phone: join `KEDGE` (password `grappstar`), open `http://192.168.4.1`. Status must show `IDLE`, `INA219 ok`,
   `BNO085 ok`, rail about 8.0 V, third line `battery ok`. Tilt the decks: roll and pitch follow (key `b`).
7. **Video sender to its lowest power, 25 mW, and to your channel**, with the button on it. Write both down. After 5 minutes it may be warm, not too hot to touch.
8. Unplug the LiPo **first**, count to five. **Then take the clips off,** red first, tape on it: nothing of the bench supply may stay on the decks when they go into the frame.

**Part B: in the dart, on its cells (step D15, run sheet step 4.11).** Decks in the frame, both right-angle motors connected, **no couplers, pods or
leg on, no lid, no covers**: nothing touches the motor shafts. The two drill motors are not connected yet.

1. POWER OFF: loop plug out. Antennas on. Look once more: bench clips gone, no bare wire end anywhere.
2. USB check: plug the USB cable straight into the XIAO (hold deck 2 with a finger while you push). If the computer reports a power problem or the port goes dead: unplug, wait 10 s, plug in again. The
   big capacitor is filling up; nothing is broken. Serial Monitor, `z`: `0x40` and
   `0x4a` (or `0x4b`). Unplug USB.
3. DC volts, loop pin 1 to MP1584 IN-: 7.4 to 8.4 V, positive (0 V: wake the battery board, section 4.11). Loop pin 2 to MP1584 IN-: 0 V.
4. **Insert the power loop plug** (hold the white socket; the same page FIRST_TEN_SECONDS, right column). Nothing moves, nothing gets warm in 30 s.
5. Page: `IDLE`, `INA219 ok`, `BNO085 ok`, rail is 0 to 0.2 V lower than the volts of point 3 (you metered without a load; 0.3 V or more: a weak contact), `battery ok 7.xx V`.
6. Go on with the direction test (section 4.9), a finger on top of the deploy motor.
7. Power off: pull the loop plug, a finger on the white socket.

### 4.9 Bench tests and pass criteria

The full procedure is `firmware/dart/BENCH_TEST.md`. "Open" means run sheet step 4.11: decks in the frame, running on the cells,
nothing on the motor shafts, no lid and no covers yet. "Closed" means the whole dart, run sheet step 4.22 done. Once the pods and the leg are on:
fold the pods (`!`) and the leg (`@`) to their stops before every power-on; the firmware counts
their travel from power-on. Press `i` before each hold to reset the peak current.

| Test | When | How | Pass |
|---|---|---|---|
| T1 Power and current sensor (BT step 1) | open | meter MP1584 IN+ to IN-; compare `rail` on the page; idle `current`; run a motor | rail within 0.15 V of the meter (7.4 to 8.4 V on charged cells); idle current 0 to 5 mA; current POSITIVE while a motor runs |
| T2 BNO085 (BT step 2) | decks alone (part A) or open | key `b`; tilt the decks or the frame nose up, roll them | about 1.00 g at rest; roll or pitch changes about 90 degrees; belly down reads `upright` (tilt under 15) |
| T3 Pods direction (BT step 3.1) | open, a finger on top of the deploy motor | marker dot on the stub; hold `1` for 1 s | stub ANTICLOCKWISE seen from the left; free current about 20 to 30 mA |
| T4 Drills (BT step 4) | drills on (step D16), lid still off | hold `3` for 2 s, watch the threads | on both the ridges crawl from the tip toward the motor (from the motor end: LEFT anticlockwise, RIGHT clockwise); pair free 60 to 70 mA. Closed, later: a pencil on a flight raises the current |
| T5 Leg direction (BT step 5.1) | open | marker dot on the stub; hold `2` for 1 s | stub CLOCKWISE seen from the left; free about 20 to 30 mA |
| T6 No foot (BT step 6) | any | press `4`, then `$` | page says `refused: no foot on this dart`, nothing turns |
| T7 IMU axes (BT step 7) | closed | `/flightlog` last sample with the dart belly down, nose up, on its right side | you know which chip axis is up, nose and left; write `imuUpAxis`, `imuNoseAxis` |
| T8 Flight log (BT step 8) | closed | arm log-only, drop on a towel | `FLIGHT` then `LANDED`; `/flightlog` frozen with samples |
| T9 Pods travel and stall at the stops (BT step 3.2 to 3.4) | closed | hold `1` to the down stop, `!` to the fold stop; time `1` three times | stops by itself (`stalled: deploy at ... mA`); write the stall mA and the middle travel time (default 1550 ms) |
| T10 Leg swing (BT step 5.2, 5.3) | closed | hold `2` to the nose-top bed, `@` back | stops by itself both ends; `leg travel from folded NNNN ms` about 3800 |
| T11 Anchor, release and righting on soil (BT step 9) | closed, damp soil | `AUTO anchor`, then `RELEASE`; then from the back and each flank | `ANCHORED`, holds a gentle pull, `released`; righting reaches `upright after N righting moves` |
| T12 Thresholds (BT step 10) | after T3 to T11 | write the measured numbers into `struct Tuning`, re-run the PC tests, upload, repeat T9, T10 | the stops still work |
| T13 Camera picture (BT step 12.4) | after the rover side (section 6) | RC832 on the VTX channel | clean picture on the RC832 / Jetson page |

Bring back for the REPORT: the numbers from T1 to T5, T7 and T9 to T11.

### 4.10 Charging the dart

The cells sit inside the closed dart, so charge through the 3-pin socket at the tail (right side), power loop plug OUT.

**Make the charge lead once** (POWER OFF, nothing plugged in): the iMax B6 needs its main leads AND the balance lead on
the pack before it will balance charge. Take a 2S JST-XH balance extension (3-pin, male to female). Cut it in the
middle. Rejoin the three wires colour to colour (solder, heat shrink). At the black (pin 1) and red (pin 3) joints,
also solder a 22 AWG tail about 150 mm long, black and red, ending in bare tinned ends in heat shrink sleeves that
leave 8 mm showing (for the B6's crocodile clips). Mark the red tail "+". Cut two more pieces of heat shrink or straw as caps for the bare ends:
**while this lead is in the dart, its two bare ends are the cells themselves, with no fuse and no protection. They must never touch.**

Check the lead: both caps on, then plug it into the dart's charge socket (loop plug out). Take one cap off at a time and hold the ends well apart. Meter the red tail (red probe) to the black tail:
**pack voltage, positive**. The balance plug end: pin 3 to pin 1 the same. Negative: the extension is wired the other
way round from the socket; lead out of the dart, and fix it before the charger ever sees it.

The right lead of the B6: the one with two **round banana plugs** at the charger's end and crocodile clips at the other is the OUTPUT. The one with a round
barrel plug and crocodile clips is the charger's own 12 V INPUT: never near the dart.

Charging:

1. Dart on the fire-safe surface, loop plug out.
2. B6: program **LiIo** (Li-ion), **BALANCE**, **2S**, **0.5 A** (1.0 A at most). LiIo on the B6 stops at 4.1 V per
   cell (8.2 V): a little under full, gentle on the cells. Never the LiPo 3S program.
3. In this order: crocodile clips on the tails (red to the red tail, black to the black tail), **both clips taped down on wood, 10 cm apart**, the balance plug into the B6's 2S
   balance port, and **the lead into the dart LAST**. Start; the B6 must show 2S (it shows "connection break" if a lead is off).
4. Stay nearby. When it finishes: stop the B6, **the lead out of the dart FIRST**, then the clips. Cap back on the charge
   socket: its pins are the bare cells with no fuse.

Alternative: cells out as in D12, then the XTAR MC2, button to its plus sign.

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
| Nothing powers on from the cells, but B+ to B- is right | BMS output off (asleep after the cells went in) or loop plug not making contact | meter P+ to P-; if 0 V, wake it with the 1 k resistor exactly as in D14, last line (in step D12, before the decks are in: the free end of wire 12 instead of IN-); re-seat the plug |
| Pack reads 0 V or one cell 0 V at the charge socket | a cell in backwards, a contact not touching | cells out; check the spring and plates, cell direction (base forward) |
| XIAO resets when a motor starts | weak contact at the cells or the loop plug; capacitor missing | press the cells, check the plug; check the capacitor (47, 48) |
| A motor does not run, others do | its two output wires, its input pair, or SLP not at 3.3 V | beep the pair; meter SLP to ground with power on: 3.3 V |
| Neither DRV8833 runs any motor | SLP at 0 V, motor rail open (wire 10), or a missing driver GND (13, 14) | meter VM and SLP with power on |
| Motor turns the wrong way | normal on a first build | section 4.3 table |
| Drills: one screws in, one out | that drill's leads | swap only that drill's two leads on AOUT1 / AOUT2 |
| `rail` far from the meter | INA219 bus reads after the shunt: tens of mV low is normal; more means a bad joint on wire 8, 9 or 10 | reflow those joints |
| No video on the RC832 | VTX antenna, channel, 5 V missing, camera yellow not on video in | meter VTX 5 V; re-check 20 to 22; step the RC832 channels |
| VTX very hot | powered without its antenna, or set above 25 mW | antenna on; set 25 mW; let it cool before testing again |
| `battery low` / `critical` | cells under 6.8 / 6.6 V at rest (table in 4.1) | charge (section 4.10) |
| WiFi `KEDGE` missing | XIAO not running, or its FPC antenna is off | check the XIAO LED, the antenna; USB serial output |
| Motor or board gets hot at idle | a short, or 3V3 on a pad tied to VM | pull the plug; the checks of D10 and D14; D1 SLP check |

### 4.12 For the NEW BODY (round 11): the steps that are different

Only for the body with the slot in its tail cover (4.0). All other steps stay as they are. What is new: the cells stand against a hard wall at the nose end, a **soft
bridge** behind the rear plate pushes the plate after them, a **soft ring** covers the minus rim of each cell, a **soft collar** sits over the battery spring, and the ON plug has a **key**. All of it is calculated,
nothing is tested yet.

**Wires.** Two lengths are different from the table in 4.4. A wire 3 that is already cut to 70 mm may be used.

| # | Cut mm, new body | Why |
|---|---|---|
| 1 | 40 | the spring sits deeper in the wall |
| 3 | 65 | the plate stands further forward |

**N6. With step D6.** Instead of its point 1:
1. Wire 1 (black, 40 mm) on the spring's plate, wire 2 (white) on the outer end of the thin strip's tab, wire 3 (red, 65 mm) on the top edge of the flat rear plate, leaving to the left.
   **Wire 3: solder only the first 3 mm.** Solder that creeps up makes the wire a stiff bar, and this plate has to move.
2. The spring goes from above into the round pocket in the front wall, its flat side first, its wire up and out to the LEFT. **The soft collar goes over
   its thin end first:** the end stands through the 6 mm hole, the higher side of the collar points up, its longer corner to the LEFT. Never leave it out: without tape, ring and collar a cell
   put in backwards shorts on this spring, and nothing switches that off. The spring's end does not fit through the hole? Stop and ask, do not cut the collar.
3. The soft bridge goes into the pocket in the rear wall: its two legs to the wall, the open side of its raised edge up. The flat plate lies on it, between the raised edges.
4. Leave wire 3 a **loose bow** beside the rear wall. Check: push the plate 1 mm to the tail with a fingernail and let go. It comes back by itself, the wire does not hold it.
5. 1 to B-, 2 to BM, 3 to B+, then go on with point 2 of D6.
6. **The key.** Cut the ON plug's wire loop once in the middle. Lead one wire under the crossbar in the middle of the printed key, the other one over it. Heat shrink on, join both
   behind the bar with solder, heat shrink over the joint. Now the key can not come off. No glue. Then the try at the
   wide socket as in D6, with **this** key. The small older key with the thin tongue does not belong to this body.

**N7. With step D7, before the upper tray goes on.** Pull every wire of the lower tray once, gently. Then the beep checks of D7 again. A broken wire down there costs 12 joints later.
Do the USB test at the end of D8 before you go on: both sensors must answer.

**N12. With step D12.** Instead of its points 2 and 4:
1. On each cell the ring of Kapton over the rim (D12, point 2). **On top of it the soft ring**, over the button: its corner up and to the LEFT. The button must stand a little above the ring: feel it
   with a fingernail. No Kapton? One layer of black electrical tape, never two: the button would disappear.
2. Cell 1 (the better skin) from above, flat end to the nose, always: turned round, the spring itself can short it. Push it forward until the flat end touches the hard wall round the spring.
3. The thin strip with wire 2 behind its button, its tab up and to the left. The solder joint stays outside the cell's edge.
4. Cell 2: push the rear plate back with the button, then press the front end down behind the strip. Hard to get in? A strip of clear plastic packaging in front of the plate works like
   a shoehorn: cell down, strip out. No metal tool, no foil, no tweezers in the battery bay.
5. The two soft clamps.
- Check: push both cells 0.5 mm to the tail with a plastic stick and let go. **They come back by themselves**, ten times. They stay away or rattle: cells out, a slip of card (0.3 to 0.5 mm)
  under the bridge's two legs, again. Only look and feel here: no meter and no metal while you push. Then the volts of D12, hands off the cells.

**N17. With step D17.** The key goes into its own socket only with the tail cover on: its finger needs the slot. Key in: the dart is ON and the charge socket is covered. Key out: the cap goes on
the charge socket. First throws: the soft dummy in the camera's place, not the camera.

## 5. Base station

**Not before both competitions are handed in: no motor runs from a battery until then.**

### 5.0 What it is and in which order

One motor, one motor driver board, one computer board, a small hole board (three of the six resistors and a capacitor sit on it), and three printed
contacts. No voltage converter. That is all the electronics of the base. The program is in `firmware/base`. An older version has run
on the bare computer board, never yet with a motor.

`docs/build/wire_guide_launcher.html` leads through all of it one wire at a time, with a picture and a test for each.

1. On the table: 5.6 steps B1 to B12, with the bare motor. Then `firmware/base/BENCH_TEST.md` Part 1.
2. When the launcher and the winch are built (`base/stages/5_all_together`): everything into the printed box, step B13. Then
   `firmware/base/BENCH_TEST.md` Part 2.

The pins and resistors here are the ones of `firmware/base/WIRING.md`. If the two ever differ, WIRING.md is right.

### 5.1 How the base is powered

- The 3S LiPo (9.9 V empty in use, 12.6 V full) feeds the XT60 Y harness. One leg, **XT60 lead #2 with the 20 A
  fuse**, goes to the BTS7960 B+ / B- screws in 14 AWG. The BTS7960 drives the motor (M+ / M-, 14 AWG). The other leg
  (lead #1) is the rover side (section 6).
- **The plug of lead #2 is the emergency switch**: pull it and the motor is dead, whatever the program does. It is the one plug
  that may be pulled with the battery in. In the launcher it gets a string of 3 m (step B13), so that you can pull it from behind.
- The ESP32-S3 DevKitC-1 takes its power **only from USB** (the Jetson; the Mac on the bench). Never connect the
  battery to its 5V or 3V3 pins.
- The BTS7960 logic (VCC) runs from the ESP32 3V3. The ESP32 GND joins the BTS7960 GND (the module joins it to B-), so
  the signals share a reference.
- Two dividers tell the ESP32 the battery voltage (100 k from B+ to GPIO2, 22 k to GND: 12.6 V reads 2.27 V) and the
  motor current (R_IS + L_IS through 1 k to GPIO1, 680 R and 1 uF to GND: 20 A reads about 1.6 V).
- The three printed contacts each connect a pin to GND when closed: closed reads LOW, the ESP32's own pull-up does the rest.
- Motor FORWARD (RPWM) draws the launcher and fires it. BACKWARD (LPWM) winds line in.

### 5.2 Parts (what you have)

| Part | Qty | What it looks like, checks |
|---|---|---|
| ESP32-S3 DevKitC-1 | 1 | black board as long as a finger, two USB sockets side by side. Any variant works |
| BTS7960 module (IBT-2) | 1 | board with a big black finned heat sink and four big screw terminals (B+, B-, M+, M-). Header: RPWM, LPWM, R_EN, L_EN, R_IS, L_IS, VCC, GND |
| 12 V wiper motor | 1 | two wires used, red and black; the check in step B10 shows if that is right (an old note says green and red, from before it was rebuilt). Any third wire is never connected (tape its end) |
| XT60 lead #2 with 20 A fuse | 1 | yellow plug, thick wires, built (10 A blew when the motor started; keep 20 A) |
| XT60 Y harness | 1 | shared with the rover (step R1 if not made) |
| Resistors 10 k x 2, 1 k, 680 R, 100 k, 22 k; 1 uF capacitor; optional 100 nF | 1 set | meter each resistor on ohms before soldering. A value is missing: the last column of the table in WIRING.md section 2 says what else will do |
| Small hole board | 1 | for the resistors. It slides into two grooves of the printed box |
| Female jumper wires | 6, and about 5 more to cut in half | 6: ESP32 header to BTS7960 header. The halves are the plugs for GPIO1, 2, 21, 40, 41 and the grounds: solder the 26 AWG wires to them, heat shrink over the joint |
| Thin wire (26 AWG) | about 3.5 m | two wires for each contact (50 cm for the two levers on the rail, 40 cm for the one on the gear stand), and the wires of the hole board |
| Printed contacts: three green levers | 3 | plate `5b_three_gears`. Each has two M3 x 8 screws as contacts and one that holds it |
| USB data cable | 1 | into the socket marked **USB**, not UART |
| Strong string, a little over 3 m | 1 | on the yellow plug (step B13) |

### 5.3 Pin map (as in `firmware/base/grappstar_base/pins.h`)

| GPIO | Name in `pins.h` | Connects to | What it does | Resistor |
|---|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | motor FORWARD: draw, fire | |
| 5 | `PIN_LPWM` | BTS7960 LPWM | motor BACKWARD: wind line in | |
| 6 | `PIN_REN` | BTS7960 R_EN | enable | 10 k from R_EN to GND, at the header |
| 7 | `PIN_LEN` | BTS7960 L_EN | enable | 10 k from L_EN to GND, at the header |
| 1 | `PIN_WIPER_IS` | R_IS and L_IS (tied) through 1 k | motor current | 680 R and 1 uF from GPIO1 to GND |
| 2 | `PIN_VBAT` | 100 k from B+ | battery voltage | 22 k from GPIO2 to GND |
| 21 | `PIN_SW_HOME` | contact, other side GND | right lever on the rail: the carriage is at the front | none |
| 41 | `PIN_SW_SEATED` | contact, other side GND | left lever on the rail: the dart is in the launcher | none |
| 40 | `PIN_SW_INDEX` | contact, other side GND | lever on the gear stand: the six bumps of the main gear, the angle count | none |
| 3V3 | | BTS7960 VCC | logic supply | |
| GND | | BTS7960 GND, hole board GND, second wire of each contact | common ground | |
| USB socket | | Jetson or Mac | power and commands | |

### 5.4 Wiring table

The IDs are those of `docs/build/SYSTEM_ELECTRICAL.md` section 3 (P = power, L = logic, S = USB). "Measure" means: hold the wire along its
way in the built base, add 50 mm, cut. **Paper flags for both ends of every wire, to print:** `docs/build/wire_flags/FLAGS_launcher.pdf` (the dart's: `FLAGS_dart.pdf`,
evenings C and D: `FLAGS_evenings.pdf`).

| ID | From | To | Colour | Gauge | Length | Note |
|---|---|---|---|---|---|---|
| P1 | LiPo XT60 | Y harness | red / black | 14 AWG | each Y leg under 100 mm | the only piece without a fuse: short, sleeved, strapped |
| P2 | Y harness, lead #2 (20 A fuse in +) | BTS7960 B+ / B- screws | red / black | 14 AWG | as made | red to B+ |
| P3 | BTS7960 M+ / M- screws | motor red / black | red / black | 14 AWG | measure | never the green wire |
| L1-1 | ESP32 GPIO4 | BTS7960 RPWM | purple (suggested) | jumper | 200 mm | |
| L1-2 | ESP32 GPIO5 | BTS7960 LPWM | grey | jumper | 200 mm | |
| L1-3 | ESP32 GPIO6 | BTS7960 R_EN | blue | jumper | 200 mm | 10 k R_EN to GND soldered at the header |
| L1-4 | ESP32 GPIO7 | BTS7960 L_EN | green | jumper | 200 mm | 10 k L_EN to GND at the header |
| L1-5 | ESP32 3V3 | BTS7960 VCC | red | jumper | 200 mm | |
| L1-6 | ESP32 GND | BTS7960 GND | black | jumper | 200 mm | |
| L1-7 | BTS7960 R_IS and L_IS (tied with a short link at the header) | hole board, IS input | yellow | 26 AWG | about 150 mm | |
| L1-8 | hole board, GPIO1 node (1 k from the IS input; 680 R and 1 uF to GND) | ESP32 GPIO1 | yellow | 26 AWG | under 80 mm | 1 uF at the ESP32 end |
| L1-9 | hole board GND | ESP32 GND | black | 26 AWG | short | |
| L6-1 | BTS7960 B+ screw: 100 k soldered right at the screw, heat shrunk | hole board, GPIO2 node | pink or red/white | 26 AWG | about 150 mm | the long wire carries only the divided voltage |
| L6-2 | hole board, GPIO2 node (22 k to GND, optional 100 nF) | ESP32 GPIO2 | pink or red/white | 26 AWG | short | 12.6 V reads 2.27 V |
| L4-1 | SW_HOME: right lever at the front of the rail | ESP32 GPIO21 and GND | white to the pin, black to GND | 26 AWG | 500 mm, plus the 100 mm of the plug half | bare end once round each contact screw, under the head. Calculated from the drawings: down the side plate and over the deck to the computer board it is about 550 mm |
| L4-2 | SW_SEATED: left lever at the front of the rail | ESP32 GPIO41 and GND | white to the pin, black to GND | 26 AWG | 500 mm, plus the plug half | the same |
| L4-3 | SW_INDEX: lever on the gear stand | ESP32 GPIO40 and GND | white to the pin, black to GND | 26 AWG | 400 mm, plus the plug half | the same. Put the wires in before the lever goes on |
| S1 | ESP32 socket marked USB | Jetson USB-A | | USB data cable | | not the socket marked UART |

14 AWG carries what the motor takes when it is blocked (12 A by the present guess, the 20 A fuse ends it); the signal wires carry
milliamps.

### 5.5 Wiring diagram

The number on a line is the wire's number in the table, the word is its colour. The parts are cut from one drawing; a board that has wires in two parts is shown in both, and each wire is drawn once.

![Part A: battery and motor, thick wires](electronics/base_d51_a.png)

![Part B: motor driver to computer board, six jumper wires](electronics/base_d51_b.png)

![Part C: the hole board](electronics/base_d51_c.png)

![Part D: the three levers and the USB cable](electronics/base_d51_d.png)

The whole drawing on one sheet, for a screen: `docs/build/electronics/base_d51.svg` (source `base_d51.dot`).

### 5.6 Build order with checks

Every step starts POWER OFF: the LiPo unplugged from the Y harness. For steps B1 to B12 the motor is screwed to its board as in
stage 2 of the base build (`base/stages/2_motor`, without the test arm) or clamped to the bench, a tape flag on its shaft.

**B1. Parts check.** Meter each resistor on ohms and label it (10 k, 10 k, 1 k, 680 R, 100 k, 22 k). BTS7960 on beep: B+ to B- and
M+ to M- no steady beep.
- Check: values within 5 percent.

**B2. Flash the bare ESP32 (USB only).** Section 5.7. Check: the `BOOT` line and running telemetry.

**B3. POWER OFF. BTS7960 pull-downs.** On the UNDERSIDE of the board, where the header's pins come through: a 10 k from R_EN to GND and a 10 k from L_EN
to GND (there is only one GND pin on the header: both go to it). They keep the motor off while the ESP32 restarts or is flashed. On the top side the jumper
plugs would no longer fit. Heat shrink the legs.
- Check (ohms): R_EN to GND about 10 k, L_EN to GND about 10 k.

**B4. POWER OFF. Look for an onboard IS resistor.** Tie R_IS and L_IS together with a short link, on the underside too. Ohms from that point to
GND: `OL` means none (the default scale 12.5 is right). A reading Rb means: `Rx = 1680 in parallel with Rb`, then
`amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5); write it down, you send it to the base in 5.8.

**B5. POWER OFF. Hole board.** The IS input, 1 k from it to the GPIO1 node, 680 R from the node to GND, 1 uF from the node to GND
(a capacitor like a small can: striped leg to GND). The board is 55 x 31 mm; keep 3 mm free at both short ends, they slide in the grooves of the box. The GPIO2 node with 22 k to GND (and 100 nF to GND if you have it).
Wires L1-7, L1-8, L1-9, L6-2.
- Check (ohms): GPIO1 node to GND about 680 R (it may creep while the capacitor charges); GPIO2 node to GND about 22 k;
  IS input to the GPIO1 node about 1 k.

**B6. POWER OFF. The 100 k at the B+ screw (L6-1).** Turn the BTS7960 over: the B+ screw terminal's pins are
soldered through the board. Solder one leg of the 100 k to the B+ pin's joint on the underside (that is
"right at the screw"; if you cannot reach it, clamp the leg under the B+ screw together with the red wire of lead #2 in
B10). Heat shrink the whole resistor, then run the long 26 AWG wire from its other leg to the GPIO2 node.
- Check (ohms): B+ screw to the GPIO2 node about 100 k.

**B7. POWER OFF. Logic jumpers (L1-1 to L1-6).** RPWM to GPIO4, LPWM to GPIO5, R_EN to GPIO6, L_EN to GPIO7, VCC to
3V3, GND to GND. Label both ends. A strip of tape over the plugs once everything is tested (they shake loose on a rover).
- Check (beep): each jumper end to end; 3V3 does NOT beep to GND (a chirp is fine); 3V3 does NOT beep to B+.

**B8. POWER OFF. Stand-ins for the contacts.** The levers come later. Now: a wire from GPIO21 to GND and one from GPIO41 to GND (carriage at the
front, dart in place), and a loose wire on GPIO40, to touch to GND by hand.
- Check (beep): GPIO21 and GPIO41 beep to GND, GPIO40 does not.

**B9. USB-only check.** Plug USB (socket marked USB) into the Mac. Serial Monitor, line ending Newline: the `BOOT` line, then telemetry with
`"state":"IDLE"`, `"phase":"REST"`, `"sw":{"H":1,"S":1}`, `vbat` and `amps` about 0. Take the wire off GPIO21: `H` goes; off GPIO41: `S`
goes; touch the GPIO40 wire to GND: `I` comes. Put them back. Unplug USB.
- `amps` shows several A: the resistors at GPIO1 are missing or loose (B5).

**B10. Power side.** Three things, in this order.
1. **Which way round is lead #2?** Its two bare ends held well apart, not on the module yet. Battery in. Meter on DC volts, red probe on the RED wire: the battery
   voltage, POSITIVE. Battery out. (The module has no protection: the wrong way round it burns before the fuse does.)
2. **The motor's wires.** Motor loose, battery out, meter on ohms. Between its two wires: a few ohms or less while you turn the shaft a little. From each wire to
   the motor's bare metal: `OL`. If one of them is not `OL`: stop, do not connect the motor, ask first (its metal case would carry 12 V in one direction).
3. POWER OFF. Lead #2 to the BTS7960: red to B+, black to B- (14 AWG; the 100 k from B6 at the B+ screw). Motor red to M+, black to M- (which way round
   only decides the direction). Tighten every screw firmly, then tug each wire. A third motor wire is taped off.
- Check (beep): B+ to B- no steady beep (a chirp is the module's capacitor). M+ to M- beeps (that is the motor's winding,
  about 1 ohm: normal). M+ to B+ and M+ to B-: no steady beep both ways round (section 3.2).
- Check (beep): ESP32 GND to BTS7960 GND, hole board GND and B- all beep (common ground).

**B11. First power-on.** Section 5.8.

**B12. Bench test with the bare motor.** `firmware/base/BENCH_TEST.md` Part 1, twelve steps. **One hand on the yellow plug:** the program does not notice when the Mac goes
silent, and closing the Serial Monitor does not stop the motor. Stop it with the yellow plug of lead #2, never by pulling another cable.

**B13. Into the base** (`base/stages/5_all_together`, page "Electronics"). POWER OFF. ESP32 into its place in the box, sockets to the
outside, the small bar over its end; motor driver on its two pins, 2 screws; hole board into its two grooves; the fuse with a cable tie.
Box onto the deck, 1 screw. The stand-in wires of B8 off, the six wires of the real levers on (L4-1 to L4-3; there are four GND pins, so two of
the levers share one plug for GND). Tie each pair where it enters the box. Repeat the checks of B7 and B10, USB out; then tape over all plug wires. The string on the yellow plug: tie the half that comes from the battery to the deck, and the string, 3 m
or more, to the other half; leave that wire a little loose.
- Check (beep): each lever pressed: its GPIO beeps to GND; let go: it does not. The right lever is pressed by the carriage while
  it stands at the front.
- No wire may cross a gear, the drum or the way of the carriage.

### 5.7 Flashing the base firmware

| Setting | Value |
|---|---|
| Boards Manager | esp32 by Espressif Systems, 3.3.x (tested with 3.3.12) |
| Library | none |
| Sketch | `firmware/base/grappstar_base/grappstar_base.ino` (all `.h` files open as tabs) |
| Tools > Board | **ESP32S3 Dev Module** |
| USB CDC On Boot | **Enabled** (the sketch refuses to compile otherwise) |
| Everything else | leave it as it is |
| Port | the socket marked **USB**, not UART |
| arduino-cli | `--fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc` (on this board `cdc` means Enabled; on the XIAO it is the opposite) |

Upload with the battery unplugged (USB only). If it cannot connect: hold BOOT, tap RST, let go of BOOT, upload, tap RST. What you
should see, line by line: `firmware/base/README.md`, "First flash and first look".

### 5.8 First power-on and tests

1. POWER OFF. All checks of B3 to B10 done, also the volts and the direction of lead #2. **For the very first time take the motor's two wires off M+ and M-.**
   Steps 2 to 5, then battery out, motor on, and steps 2 to 5 again. Nothing on the motor's shaft but the tape flag.
2. Plug USB in first. Telemetry shows `"state":"IDLE"`.
3. Hands clear of the motor. Plug the LiPo into the Y harness, last. Nothing moves.
4. Meter: BTS7960 B+ to B- = battery voltage, positive. GPIO2 to GND = battery x 22 / 122 (12.0 V gives 2.16 V).
   `vbat` in telemetry within 0.3 V of the meter at the XT60.
5. Anything hot, a smell, or a motor that moves by itself: pull the plug of lead #2 at once.
6. Only if B4 found an onboard resistor: `{"id":1,"cmd":"set","key":"amps_per_volt","val":54.5}` with your number.

The commands and what must happen are in one place only, so that they are always those of the program you flashed:

| What | Where |
|---|---|
| Bare motor: refused without a battery, turns both ways, stops, restarts, notices a missing wire | `firmware/base/BENCH_TEST.md` Part 1 |
| Teach it your motor: current zero, current scale, battery | `firmware/base/CALIBRATION.md` sections 1 to 3 |
| Built base: levers, direction, friction, rubber bands, one, two and three springs, winding in | `firmware/base/BENCH_TEST.md` Part 2 |
| Pull on the line with a luggage scale, before the first tow | `firmware/base/CALIBRATION.md` section 4 |

### 5.9 Troubleshooting

| Symptom | Likely cause | Fix (POWER OFF first) |
|---|---|---|
| No output in the Serial Monitor | socket marked UART used, charge-only cable, USB CDC On Boot disabled | socket marked USB, data cable, settings in 5.7 |
| `"phase":"COCKED"` on the bench | GPIO21 is open: the base takes that for a drawn launcher, on purpose | the stand-in wire of B8 |
| `vbat` about 0 with the battery in | divider open (100 k or 22 k), wire L6 | ohms: B+ to the GPIO2 node 100 k, node to GND 22 k |
| `vbat` reads wrong by a fixed ratio | other resistor values | the firmware assumes exactly 100 k / 22 k |
| Motor command refused `NO_POWER` | battery out, lead #2 pulled, fuse, divider open | as above |
| Every motor command refused `CURRENT_SENSOR` | `amps` over 2.5 A while the motor stands: resistors or wire at GPIO1 | B5, then `cal current` |
| Command accepted, motor does not move, then `FAULT` `CURRENT_SENSOR` | motor wire off, R_EN / L_EN wire, VCC | beep P3, L1-3, L1-4, L1-5 |
| `FAULT` `ANGLE_SENSOR` with the bare motor | right: no bump has pressed the contact on GPIO40 for 100 degrees | touch the GPIO40 wire to GND, `clear` |
| Motor twitches while the ESP32 restarts or is flashed | 10 k pull-downs missing | B3 |
| `amps` far off | onboard IS resistor not accounted for | B4 |
| A contact always reads closed | its two screws touch, or a wire is pinched | the screw heads must stand a little less than 1 mm apart; bend the lever |
| ESP32 restarts when the motor starts | B- screw or the GND wire L1-6 loose | tighten B-, tug test; never run with B- off |

More, for the built base: chapter 13 of the build guide.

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

The same runs, with the reasons, are in `docs/build/SYSTEM_ELECTRICAL.md` section 3.

### 6.4 Wiring diagram

The number on a line is the wire's number in the table, the word is its colour. The parts are cut from one drawing; a board that has wires in two parts is shown in both, and each wire is drawn once.

![Part A: power](electronics/rover_a.png)

![Part B: cables](electronics/rover_b.png)

![Part C: radio and WiFi](electronics/rover_c.png)

The whole drawing on one sheet, for a screen: `docs/build/electronics/rover.svg` (source `rover.dot`).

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

**R6. First power-on** (the short form of SYSTEM_ELECTRICAL.md section 4):
1. POWER OFF. Jetson barrel and ESP32 USB unplugged. Pull the 20 A, 10 A and 1 A fuses.
2. Meter on beep, no steady beep anywhere: the Y harness male XT60 pins, BTS7960 B+ / B-, the barrel plug, the RC832
   lead.
3. Balance lead of the LiPo: each cell 3.7 to 4.2 V.
4. Fuses in only for this check, lead ends apart and taped: LiPo in, meter the free ends of lead #2 and lead #1: battery
   voltage, positive. LiPo out, fuses out. Connect lead #2 to the BTS7960 (red to B+). Tug both wires.
   **B- must beep to the minus contact in lead #2's open yellow plug, with the USB cable OUT.** With USB in it can beep through the computers, also when the black wire is loose.
5. Fit the 20 A fuse. LiPo in. BTS7960 B+ to B-: battery voltage, positive (negative: unplug at once). LiPo out.
6. Fit the 10 A and 1 A fuses. LiPo in. Barrel plug (not in the Jetson): centre positive, battery voltage. LiPo out.
7. Barrel into the Jetson; ESP32 USB into the Jetson (cables first, battery last).
8. LiPo in: the Jetson boots (green LED), the RC832 lights, the ESP32 LED lights once the Jetson's USB is up.
9. First short run of the motor, one hand on the yellow plug: meter on volts, screw B- to the black contact in the battery's small white plug: **under 0.1 V**. More: a bad
   screw or plug, and the motor current goes through the computers. Yellow plug out.
10. Shut-down order every time: base `estop`, then `sudo shutdown now` on the Jetson and wait for its LED to go off, then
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
| J5 Range walk | carry the dart away slowly while watching `dart status` and the picture | both hold well beyond the longest shot (about 4.8 m with three springs, worked out, not measured); note the distance where either drops. **Then lay it on the ground at 10 m**, on its belly and on its back: both still hold. Do this before the first shot |
| J6 Brownout margin | draw the launcher with a low pack | the Jetson does not reboot; if it does, charge earlier (3.7 V per cell at rest) |
| J7 Video latency | jetson/README section 12 step 1, after the first shots | `dart_video_latency_s` set from the measurement |

### 6.8 Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Jetson does not start on the LiPo | barrel polarity or size, 10 A fuse, input range | POWER OFF; meter the barrel (centre +); MEASURE D2 |
| Jetson turns off when the base motor runs | low pack, loose barrel | charge (3.6 V per cell at rest is the latest); tight barrel |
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
4. Look at the base on the page: `REST` means that the launcher is empty. Anything else: treat it as loaded and stay out of its way.

Power down:
1. Base: is the launcher drawn? Only a shot empties it, and it stays drawn with the power off. Empty it first.
2. Dart: STOP on the page, status not `ARMED`, `FLIGHT`, `ANCHORING` or `RELEASING`; pull the loop plug.
3. Base: `estop`.
4. Jetson: `sudo shutdown now`, wait for the LED to go off.
5. Unplug the LiPo, at the end of every session: nothing else stops the Jetson from emptying it. Under 9.0 V at rest: do not recharge it.

## 8. Where the documents disagree, and what is still open

Checked on 24 Dec 2026 against `kedge_logic.h`, `kedge_dart.ino`, `firmware/base/grappstar_base/pins.h`, `base/spec/D51.md` and the dart's cut
list and run sheet. Rows that were solved are gone.

| # | Where | What | This guide |
|---|---|---|---|
| 1 | Dart, deploy direction | the program does not know which way is down; the two leads decide (wires 39, 40) | the key 1 check is mandatory (4.3) |
| 2 | Dart, drill directions | sheets of older darts (v34) show the mirror image | left ANTICLOCKWISE, right CLOCKWISE, the LEFT pair swapped (wires 45, 46) |
| 3 | Dart, wire numbers | v37 has 48 wires (47 threaded through the dart, 16 is the diode's own lead); in lists of older darts every number from 16 on is one lower | `kedge/pack_v38/wire_cut_list.csv` |
| 4 | Dart, DRV8833 pad order | wire lists before 22 Dec used an assumed order | the maker's drawing (4.2), and the names printed on the board |
| 5 | Dart, MP1584 plus and minus sides | the photos do not show which side is plus | read the labels on the board |
| 6 | The two MP1584 boards | some older sheets number them the other way round | labels "BUCK 5V" (dart) and "BUCK 8V" (bench supply: the one-second motor test and the first power of the two decks). The base uses none |
| 7 | Dart, INA219 | the program assumes the resistor marked R100 | check it (D1) |
| 8 | Dart, SLP pads | the driver boards also wake up by themselves; the wires 23 and 24 are an extra | fit them, after the meter check of the pad: SLP to VIN 10 kilohm or more (D1) |
| 9 | `kedge/CLAUDE.md` sections 3 and 4 | parts and pins of the v29 dart; section 4 is marked as history, the parts list of section 3 is not (3 DRV8833, 3 worm motors, the capacitor across the MP1584's output) | 2 DRV8833, 2 worm motors, the capacitor on the XIAO's side of the diode, the pins of 4.3 |
| 10 | Dart, video transmitter | nobody has written down its rated input; it gets 5 V | read the label before the first power (4.2) |
| 11 | Rover, Jetson and RC832 inputs | still to be read off the labels (MEASURE_LIST D1, D2) | before the first power-on of the rover |
| 12 | Base, wires of the two levers on the rail | building sheets printed before 24 December say about 40 cm; down the side plate and over the deck it is about 55 cm (calculated). The present sheet says 60 cm | 50 cm and the 10 cm of the plug half (L4-1, L4-2). Levers on already: solder a piece on |
| 13 | Base, red safety bar | it goes into the window just in front of the drawn yoke, never behind it (`firmware/base/BENCH_TEST.md` part 2). With the sled at the front there is no such place | springs off and sled at the front: the bar stays out; sled back: yellow plug out, bar in, only then a hand |
| 14 | Base, resistor at GPIO1 | 680 ohm in the tables; `firmware/base/WIRING.md` section 2 prefers 470 ohm if you have one (a fault puts 3.3 V on the pin, not 4.8 V) | 680 ohm, or 470 ohm and `amps_per_volt` 18.1 |
| 15 | Base, blocked motor | 12 A in `base/spec/params.py`, 18 A in older pages; both are guesses | stage 2 of the base build measures the strength; the 20 A fuse and the program's 8 A limit cover both |

## 9. Sources

- Dart: `firmware/dart/kedge_dart/kedge_logic.h`, `kedge_dart.ino`, `firmware/dart/WIRING.md`, `BENCH_TEST.md`,
  `README.md`, `kedge/pack_v38/wire_cut_list.csv` (from `kedge/wires37.py`, lengths from `kedge/wirepath37.py`),
  `kedge/runsheet37.py` (`kedge/pack_v38/KEDGE_round10_run_sheet.pdf`), `kedge/CLAUDE.md` sections 2 to 5; DRV8833 pads: Pololu's
  pinout drawing of carrier 2130.
- Base: `firmware/base/WIRING.md`, `README.md`, `BENCH_TEST.md`, `CALIBRATION.md`, `grappstar_base/pins.h` (all in `firmware/base`),
  `base/spec/D51.md`, `base/stages/5_all_together`.
- Rover: `docs/build/SYSTEM_ELECTRICAL.md`, `jetson/README.md`, `docs/build/MEASURE_LIST.md`.
- Diagrams: `docs/build/electronics/*.dot`; this file and its PDF are rebuilt with `python3 docs/build/make_electronics.py`.
