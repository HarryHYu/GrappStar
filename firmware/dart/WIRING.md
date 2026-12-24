# KEDGE dart wiring (firmware v4.8, dart v37)

This sheet is the pin map and the checks. The soldering itself, joint by joint with a picture of every pad, is in
`docs/build/ELECTRONICS_BUILD.md` section 4. The wire list is `kedge/pack_v38/wire_cut_list.csv`: 48 wires, 47 of them laid
through the dart, number 16 is the diode's own lead at the XIAO. The wire numbers below are its numbers. All are fitted on the first build; only the
camera's three (20 to 22) may stay out.

**Which body?** Only the **strong black body** (file `round11_black_3_LAST_the_body_PPA-CF`) is the NEW BODY (round 11). Any other plastic is the PLASTIC TEST BODY, also with a slot in its tail cover (the small plate has such a cover). It gets the two small motors only and
**never a battery cell** (`docs/build/ELECTRONICS_BUILD.md` 4.0 A). This sheet is for it, with the changes in ELECTRONICS_BUILD 4.12.
For the new body: wire 1 is 40 mm and wire 3 is 65 mm long. The rear plate lies on a soft bridge and must be free to move 1 mm, so wire 3 gets a loose bow and
solder on its first 3 mm only. A soft ring lies over each cell's rim, on top of the Kapton. A soft collar sits over the battery spring. The ON plug sits in the key with the crossbar.

**LEFT is your left when the NOSE POINTS AT YOU.** "Seen from the LEFT" = the nose is on your right.

## Rules for every step

1. **Battery unplugged.** Pull the power loop plug (the ON switch in the tail) before you touch any wire, and leave it
   out until the step says so. The first XIAO died from wiring with the battery live.
2. USB unplugged while you solder. Never have USB and the power loop plug in at the same time.
3. Heat shrink on before you solder, not after: on the pins of the two white sockets, the capacitor's legs, the diode and the drill motors' tabs.
   Joints on a board get none. Keep the iron off the PLA.
4. After each solder joint, tug the wire gently. It must not move.
5. **The cells go in late**: after both decks are wired, metered and powered once on the bench supply. From then on the BMS and the 3-pin charge
   socket are live, also with the power loop plug out: tape over both, and touch only the pads you are told to. On a cell only the button is plus,
   the rim round it is minus: a ring of Kapton lies over the rim (`docs/build/ELECTRONICS_BUILD.md`, D12).

## Pins

Pin map (firmware v4.8, dart v37):

| XIAO pin | Goes to | What it drives |
|---|---|---|
| D0 / D1 | DRV#1 AIN1 / AIN2 (wires 33, 34) | deploy motor: swings both drill pods |
| D2 / D3 | DRV#1 BIN1 / BIN2 (35, 36) | righting leg motor (the web page and the code still call this channel "kick") |
| D8 / D9 | DRV#2 AIN1 / AIN2 (37, 38) | both drill motors together |
| D6 / D7 | nothing | (no foot on this dart; DRV#2 B stays empty) |
| D4 / D5 | INA219 + BNO085 SDA / SCL (29 to 32) | the two sensors |
| 3V3 | DRV#1 SLP, DRV#2 SLP, INA219 VCC, BNO085 VIN (23 to 26) | logic power |
| GND | MP1584 OUT-, INA219 GND, capacitor - (17, 27, 48) | |
| D10 | optional video switch (MOSFET gate) | nothing else; leave it empty on the first build |

What the boards are: XIAO = the thumbnail-sized board with the USB-C socket (the computer). DRV#1 and DRV#2 = the two
small motor driver boards (DRV8833). INA219 = the current sensor, the board with one large resistor. BNO085 = the tilt
and motion sensor. MP1584 = the small 5 V supply board with a tiny brass screw. VTX = the video transmitter.

Motors to drivers:

| Driver pad | Wire | Goes to |
|---|---|---|
| DRV#1 AOUT1 / AOUT2 | 39 / 40 | deploy motor red / black |
| DRV#1 BOUT1 / BOUT2 | 41 / 42 | leg motor red / black |
| DRV#2 AOUT1 | 43 and 45 | RIGHT drill red **and** LEFT drill black |
| DRV#2 AOUT2 | 44 and 46 | RIGHT drill black **and** LEFT drill red |

- **The LEFT drill is swapped on purpose**, so the two screws turn opposite ways.
- **Pad names on the driver boards** (Pololu 2130 layout, parts side up, counted from the end with the two SQUARE pads):
  logic row GND, VMM, BIN1, BIN2, AIN2, AIN1, SLP, FLT; motor row GND, **VIN**, BOUT1, BOUT2, AOUT2, AOUT1, AISEN, BISEN.
  **VIN is the motor supply** (these sheets call it VM). In the dart the square end points to the tail and the logic row
  is on the left. A purple generic board prints other names: VCC = VM, EEP = SLP, IN1 to IN4 = AIN1, AIN2, BIN1, BIN2,
  OUT1 to OUT4 = AOUT1, AOUT2, BOUT1, BOUT2.
- FLT (or ULT) and VMM stay empty. On the BNO085 only VIN, GND, SDA and SCL are used.

## Power path

- Cells and BMS, then the power loop plug (2-pin socket at the tail face, left: the ON switch), then the MP1584 IN+ pad
  and the INA219 VIN+ pad (wires 8, 9), INA219 VIN- to DRV#1 VM (10) and on to DRV#2 VM (11). The INA219 therefore reads
  motor current only. All motors together take under 2 A, so 9, 10, 11 and the drivers' grounds 13, 14 are thin 26 AWG; 22 AWG (thick)
  is only on 1, 3, 7, 8 and 12.
- Ground: BMS P- to MP1584 **IN-** (12); from MP1584 **OUT-** on to DRV#1 GND and DRV#2 GND (13, 14), to the XIAO (17) and the VTX (19).
  The MP1584 joins IN- and OUT- on its own board. **Check it with the meter first: IN- beeps to OUT-.** If it does not on your
  board, wire 13 comes from IN- instead.
- MP1584 set to **5.04 V before anything is connected to it**. Its OUT+ goes through the Schottky diode (stripe toward
  the XIAO) to the XIAO 5V pad (15, 16).
- **The capacitor (470 to 1000 uF, 6.3 V or more, the most uF that fits its cup) sits on the XIAO's side of the diode**, XIAO 5V to GND (47, 48; the striped leg is
  minus), not across the MP1584 output: it keeps the XIAO running through a short break in the battery contact. Its two wires (28 AWG)
  are soldered to its legs **before** it goes into its cup; they hang out of the tail at the right until both decks are in.
- Deck 2's sides: the deploy motor's wires 39, 40 lie on the RIGHT of the MP1584 (with wire 9), the leg motor's 41, 42 cross over in front of
  the deck and lie on its LEFT. Six wires do not fit on one side.
- The other wires, from pad to pad:

| Wire | From | To |
|---|---|---|
| 1 | Front spring (under cell 1's flat base) | BMS B- |
| 2 | BM strip tab (the thin strip between the cells) | BMS BM |
| 3 | Rear plate (at cell 2's button) | BMS B+ |
| 4 | BMS B- | Charge socket pin 1 |
| 5 | BMS BM | Charge socket pin 2 |
| 6 | BMS B+ | Charge socket pin 3 |
| 7 | BMS P+ | Power loop socket pin 1 |
| 18 | MP1584 OUT+ | VTX 5V in |
| 20 | VTX 5V in (same pad) | Camera + (red) |
| 21 | VTX GND (same pad) | Camera - (black) |
| 22 | Camera video (yellow) | VTX video in |
| 27 | XIAO GND | INA219 GND |
| 28 | INA219 GND | BNO085 GND |

- 3-pin charge socket at the tail face, right: bench only, its pins are the bare cells. A cap sits on it, except for charging and measuring. **The power loop plug never goes in
  there: it would short a cell.** Try that once before the cells go in (ELECTRONICS_BUILD, D6).
- **Before use the pack must read 7.4 to 8.4 V** (3.7 to 4.2 V a cell). **Under 7.4 V: charge first.**
- **INA219 marking.** The large resistor must read **R100** (0.1 ohm). R010 or R050 makes every current read 10 or 2
  times too low, and the motor stops would never trip: do not fit such a board.

**Battery unplugged. Find the SLP pad** (before wires 23 and 24; it is part of step D1 in the electronics guide, and some papers call it "step B6"). On each motor driver find the pad named SLP,
nSLEEP or EEP. Meter on **ohms** (beep mode only catches a dead short): that pad to VM. **It must read 10 kilohm or more, or `OL`.
Less means it is tied to the motor supply on this board: do not connect 3V3 to it.** On the Pololu layout the board pulls SLP up through a
large resistor, which is fine; wires 23 and 24 are fitted all the same. On a generic board with a solder bridge from
SLP to VCC, open the bridge first and measure again.

## Meter checks before the first power

Battery unplugged (power loop plug out), USB unplugged. First on the bench, before the two decks get their first power, with no cell in the dart; then
once more in the dart, after the last joints. **By then the cells are in and the BMS is live: keep the meter's
probes off the BMS and off the 3-pin charge socket.** Everything below is measured at the pads of the boards (the motors' own tabs cannot be reached any more). Meter on beep:

- No beep between any AOUT pad and any BOUT pad. No beep between XIAO pins next to each other.
- DRV#2 BOUT1, BOUT2 and XIAO D6, D7 beep to nothing.
- DRV#1 GND beeps to DRV#2 GND and to both minus pads of the MP1584 (IN- and OUT-). DRV#1 VM beeps to DRV#2 VM.
- VM to GND, 5V to GND, 3V3 to GND: a short chirp is a capacitor charging and is fine. A steady beep is a short: find it
  before power.
- Meter on ohms, only in the dart with the motors soldered on: DRV#1 AOUT1 to AOUT2 (the deploy motor) and BOUT1 to BOUT2 (the leg motor) read about 20 to 60 ohms.
  After run sheet step 4.15 also DRV#2 AOUT1 to AOUT2: both drill motors side by side, about 5 to 20 ohms. Never 0.0, never `OL`.
- By eye, after step 4.15: DRV#2 AOUT1 holds the RIGHT drill's red and the LEFT drill's black. AOUT2 holds the RIGHT drill's black and the LEFT drill's red.
- Meter on volts, in the dart, loop plug still out: loop socket pin 1 (red probe) to MP1584 IN- (black): 7.4 to 8.4 V, no minus sign. 0 V: the BMS is asleep
  (`docs/build/ELECTRONICS_BUILD.md` section 4.11).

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
**Step V3. Battery unplugged.** Cut a white wire (28 AWG, 120 mm). Solder the 100 ohm resistor to the gate, the wire
to the other end of that resistor, and the wire's far end to **XIAO D10**. Heat shrink over everything, nothing bare.
Tape the heat-shrunk MOSFET beside the VTX. No place is modelled for it.

**Step V4. Battery unplugged. Meter on beep:** VTX GND must **not** beep to XIAO GND (the switch is the only path);
MOSFET S must beep to XIAO GND. If VTX GND beeps to XIAO GND, something else (a screw, a shield, the camera ground) joins
them: find it, or the switch does nothing (no harm, just always on).
**Step V5.** Antenna on the VTX, then power on: the page shows `video on` and the RC832 shows a picture. Press
`video off`: the picture goes. Press `video on`: it comes back within about 2 s.

## Power-on check

This is run sheet step 4.11: both decks in the frame, all joints made, **lid, covers and tail cover still off**, nothing on the motor
shafts, the two drill motors not connected yet (they come with step 4.15). (The two decks alone were powered once before that, on the bench supply:
`docs/build/ELECTRONICS_BUILD.md` section 4.8, part A.)

1. **Battery unplugged.** Look over the joints. Nothing touches the motor shafts.
2. USB only, power loop plug out: the cable goes straight into the XIAO. Flash the firmware if it is not on yet (README.md). Serial
   Monitor at 115200. Type `z`: expect `0x40` and `0x4a` (or `0x4b`).
3. Antenna on the VTX (it can burn out without one). Unplug USB. Insert the power loop plug, a finger on the white socket (the tail
   cover holds it later, not yet; the same when you pull the plug). Nothing moves, nothing gets
   warm. Join WiFi `KEDGE`.
4. Open `http://192.168.4.1`. The status must show `IDLE`, `INA219 ok`, `BNO085 ok`, rail 7.4 to 8.4 V, and
   `battery ok` (under 7.4 V, or if it says `low` or `critical`: charge the cells first).
5. Go on with BENCH_TEST.md. While the deploy motor runs keep a finger on top of it: the lid that holds it down is not on yet.

## Drill direction check

(BENCH_TEST.md step 4.) Hold "drills in" (key `3`) and look at each screw from its motor end toward its tip: the **LEFT
screw turns anticlockwise, the RIGHT screw clockwise**. Then both pull themselves into the ground. Each motor drives its
screw directly, so the screw turns the way its motor does.

- Both wrong: **first count the dimples** on the drills, one = left, two = right. A drill fits on the wrong arm too. Exchanged: change the drills, touch no wire.
- Both wrong and the dimples right: battery unplugged, swap the two thin wires at DRV#2 AIN1 and AIN2 (37, 38). Check again.
- Only one wrong: battery unplugged, swap that drill's own two wires at AOUT1 / AOUT2.

The other two motors, seen from the LEFT: key `1` turns the deploy stub **anticlockwise** (the drills swing down), key
`2` turns the leg stub **clockwise** (the leg lifts off the tail and goes over the nose). Wrong way round: battery
unplugged, swap that motor's two wires at its driver (39 / 40, or 41 / 42). Always fix a direction in the wiring, never by
changing a sign in the firmware.

## Why these pins (for whoever changes them)

- D0 to D3, D8, D9 (GPIO1 to 4, 7, 8) float at reset and the DRV8833 inputs have their own pull-downs, so the motors stay
  off while the XIAO boots or is being flashed. (D2 is GPIO3, which the chip also reads at start: it only chooses a debugging
  port, so nothing changes here.)
- D6 / D7 are GPIO43 / 44, the chip's own serial port: it prints its boot text there for about 25 ms after every reset.
  Nothing is wired there. It is also why the sketch refuses to compile with "USB CDC On Boot" disabled.
- D10 (GPIO9) is quiet at boot.
