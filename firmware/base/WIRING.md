# Base station wiring

For firmware `base-3.0.8`. Board: ESP32-S3 DevKitC (any variant), the black board with two USB sockets side by side. Motor driver:
BTS7960, the board with a big black finned heat sink and four big screw terminals. The pin numbers are the ones in
`grappstar_base/pins.h`. This wiring has not been tested on a real base yet: check every step with the multimeter.

**The rule: battery unplugged whenever a wire or plug moves. Plug the battery in last, after the checks. Never pull a
plug while the battery is in.** The one exception: the fused plug in the motor's battery wire (lead #2) is the motor's emergency
switch and may be pulled at any time.

There are few parts: one motor driver, five resistors for measuring and safety, one capacitor and three printed contacts.

## 1. Pin table

| GPIO | Name in pins.h | Connects to | Note |
|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | motor FORWARD (`dir` 1): draw, fire |
| 5 | `PIN_LPWM` | BTS7960 LPWM | motor BACKWARD (`dir` -1): wind line in |
| 6 | `PIN_REN` | BTS7960 R_EN | plus 10 k from R_EN to GND |
| 7 | `PIN_LEN` | BTS7960 L_EN | plus 10 k from L_EN to GND |
| 1 | `PIN_WIPER_IS` | BTS7960 R_IS + L_IS through 1 k | plus 680 R and a 1 uF capacitor from GPIO1 to GND (the IS divider and filter) |
| 2 | `PIN_VBAT` | battery divider middle | 100 k from 3S + (at the BTS7960 B+ screw) to GPIO2, 22 k from GPIO2 to GND |
| 21 | `PIN_SW_HOME` | contact `SW_HOME` | right green lever on the rail: the carriage is at the front |
| 41 | `PIN_SW_SEATED` | contact `SW_SEATED` | left green lever on the rail: the dart is in the launcher (readable only with the carriage at the front) |
| 40 | `PIN_SW_INDEX` | contact `SW_INDEX` | green lever on the gear stand: the six bumps on the main gear, the angle count |
| 3V3 | | BTS7960 VCC | logic supply |
| GND | | common ground (section 3) | |

Pins the firmware avoids on purpose: 0, 3, 45, 46 (boot strapping), 19 and 20 (the USB port), 26 to 32 (flash),
35 to 37 (octal PSRAM on R8 modules), 43 and 44 (UART), 38 and 48 (the RGB LED).

## 2. Resistors and fuses: what goes where

| Part | From | To | Why | If you do not have it |
|---|---|---|---|---|
| 10 k | BTS7960 R_EN | GND (BTS7960 header) | keeps the bridge off while the ESP32 resets or is flashed | any value from 4.7 k to 47 k |
| 10 k | BTS7960 L_EN | GND (BTS7960 header) | same | any value from 4.7 k to 47 k |
| 1 k | R_IS + L_IS (tied) | GPIO1 | series protection for the pin | any value from 1 k to 4.7 k |
| 680 R | GPIO1 | GND | turns the IS current into a voltage (`amps_per_volt` = 8500 / 680 = 12.5) | any value from 470 R to 680 R, then `set amps_per_volt` to 8500 / your value. If you have a 470 R, take it (`amps_per_volt` 18.1): in a fault the module sends up to 7 mA, that is 3.3 V at the pin with 470 R and 4.8 V with 680 R, a little more than the pin likes. Never more than 680 R |
| 1 uF capacitor (strongly recommended) | GPIO1 (at the ESP32 end of the IS wire) | GND | smooths the IS pulses (the sketch already averages 16 reads across the PWM period) | 1 uF to 2.2 uF, ceramic best. The pull on the line is worked out from this reading: fit it |
| 100 k | BTS7960 B+ screw (soldered right at the screw) | the long wire to GPIO2 | battery divider top: the long wire carries only the divided voltage | leave the divider out (both resistors) and send `{"id":1,"cmd":"set","key":"vbat_wired","val":false}` after every start-up: no `vbat`, no battery checks |
| 22 k | GPIO2 | GND | battery divider bottom (12.6 V reads 2.27 V) | as above: the firmware assumes exactly 100 k / 22 k |
| 20 A fuse | battery + (XT60 lead #2) | BTS7960 B+ | main fuse | none: never run without it |

Optional: 100 nF from GPIO2 to GND (steadies `vbat`).

## 3. Power

```
3S battery + --> 20 A fuse (XT60 lead #2) --> BTS7960 B+ screw --+--> 100 k (at the screw) --> long wire --> GPIO2 --> 22 k --> GND
3S battery - -----------------------------------------------> BTS7960 B-

BTS7960 M+ / M-  --> wiper motor red / black (never the green park switch wire)
ESP32 power: USB from the Jetson (from the Mac on the bench)
```

- **Motor:** battery, then the 20 A fuse, then BTS7960 B+ and B-. Use thick wire (14 AWG) on B+, B-, M+ and M-.
  Never connect the motor's green wire (a park switch): tape its end off.
- **ESP32:** powered over USB from the Jetson (on the bench: from the Mac). Never connect the battery to the ESP32
  5V or 3V3 pins.
- **Common ground:** ESP32 GND and the BTS7960 logic GND must be joined.
- **Battery divider:** it feeds `vbat` in telemetry, the battery checks (`NO_POWER` under 6 V, `BROWNOUT` under
  9.9 V while the motor runs) and the motor model behind the angle count (the speed at a duty depends on the battery).
  With the battery unplugged `vbat` reads about 0.

## 4. BTS7960 details

- **10 k pull-downs on R_EN and L_EN.** While the ESP32 resets or is being flashed its pins float, and a floating
  enable pin can let the motor twitch. Solder both on the UNDERSIDE of the board, from the EN pin's joint to the one GND pin's joint (on the top side the jumper
  plugs would no longer fit). BENCH_TEST.md step 10 checks them.
- **RPWM and LPWM.** Battery out, ESP32 board not plugged in: measure ohms from RPWM to GND and from LPWM to GND at the driver. Anything under
  about 100 k is fine. Open: solder a 10 k there too. At rest the program switches both enable pins off, so one stuck wire alone cannot turn the motor.
- **VCC** to ESP32 3V3, **GND** to ESP32 GND.
- **IS divider:** tie R_IS and L_IS together, a 1 k resistor to GPIO1, a 680 R resistor from GPIO1 to GND. The IS pin
  gives motor amps divided by 8500: at 20 A that is 2.35 mA, about 1.6 V at GPIO1. So `amps_per_volt` = 12.5 (the
  default).
- **Check for an onboard IS resistor first.** Unpowered, R_IS and L_IS tied, meter (ohms) from that point to GND. Open
  means no onboard resistor: 12.5 is right. A resistance Rb changes the scale:
  `Rx = 1680 in parallel with Rb`, then `amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5).
  Set it with `{"id":1,"cmd":"set","key":"amps_per_volt","val":54.5}` (your number), then calibrate it
  (CALIBRATION.md).
- **Which way is FORWARD.** FORWARD must turn the hand crank end (left side of the launcher) counter-clockwise. The motor sits
  behind a pair of gears, so its own shaft then turns clockwise. You see it on the bare motor in BENCH_TEST.md
  part 1, steps 5 and 6: FORWARD is clockwise when you look at the end of the motor's shaft. If it is the other way round:
  battery unplugged, swap the two motor wires at M+ and M-.

## 5. Contact switches

Each contact is a printed green lever with two screws: when the lever is pressed, the two screw heads touch. A wire end sits
under each head.

- One wire of each contact goes to its pin, the other to GND. All the GND wires may share one GND pin.
- No resistors needed. Telemetry `sw` shows only the closed ones.

| Contact | Pin | Letter in `sw` | Closed means |
|---|---|---|---|
| `SW_HOME`, right lever on the rail | 21 | `H` | the carriage is at the front. Opens after the first 4 mm of a draw, closes again at the shot |
| `SW_SEATED`, left lever on the rail | 41 | `S` | the motor pod on the launcher's left side presses it (in the dart's papers this is the RIGHT pod). It is read as the draw begins; while the launcher is drawn it is open |
| `SW_INDEX`, lever on the gear stand | 40 | `I` | it sits on one of the six bumps of the main gear (24 of every 60 degrees) |

A broken wire looks like an open contact, and an open `SW_HOME` counts as a drawn launcher: the safe side.

## 6. Build order, step by step

You need: multimeter, the 20 A fuse lead (XT60 lead #2), resistors 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF to 2.2 uF capacitor.

### Part A: build

1. Battery unplugged. Solder the two 10 k pull-downs on the underside of the BTS7960 board: R_EN to GND and L_EN to GND.
2. Battery unplugged. Check the BTS7960 for an onboard IS resistor (section 4). Write the number down.
3. Battery unplugged. Wire the IS divider: R_IS and L_IS tied, 1 k to GPIO1, 680 R from GPIO1 to GND, and the 1 uF
   capacitor from GPIO1 to GND at the ESP32 end.
4. Battery unplugged. BTS7960 logic: RPWM GPIO4, LPWM GPIO5, R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND.
5. Battery unplugged. Battery divider: solder the 100 k right at the BTS7960 B+ screw, run the long wire from its
   other end to GPIO2, 22 k from GPIO2 to GND. Optional 100 nF from GPIO2 to GND.
6. Battery unplugged. Contacts: one wire to the pin from section 5, the other to GND. Launcher not built yet: a wire from pin
   21 to GND and one from pin 41 to GND instead.
7. Battery unplugged. USB check with no power wiring yet: plug USB into the port labelled USB, do "First look" in
   README.md, close each contact and watch `sw`. Now `vbat` and `amps` must read about 0. Unplug USB.
8. The fused XT60 lead, NOT on the module yet, its two ends held well apart: battery in, red probe on the red wire: battery voltage, POSITIVE. Battery out.
   (The BTS7960 has no protection against a reversed battery.) Then, battery unplugged: lead + to BTS7960 B+, - to B-. Use 14 AWG. The 20 A fuse in the + lead.
9. Battery unplugged. Motor loose, meter on ohms: a few ohms or less between its two wires; from each wire to the motor's bare metal `OL`. Not `OL`: stop and ask.
   Then the motor to M+ and M- (red to M+, black to M-).
10. Battery unplugged. Ground: check ESP32 GND and BTS7960 GND are joined.

### Part B: checks with the multimeter (still unplugged)

11. Beep mode: **B+ to B- must NOT beep.** A very short chirp is fine (capacitors charging from the meter). A steady
    beep is a short: stop and find it.
12. Beep mode: ESP32 GND to BTS7960 GND must beep (common ground). ESP32 3V3 to GND must not beep; 3V3 must not beep
    to B+.
13. Ohms: GPIO2 to GND about 22 k (a bit less is fine). R_EN to GND and L_EN to GND about 10 k.
14. Every motor and power screw terminal tight, no bare strand touching its neighbour.

### Part C: first power

15. Battery unplugged. Plug USB in first. The Serial Monitor shows telemetry with `"state":"IDLE"`.
16. The very first time with the motor's wires off M+ and M-; when all is good, battery out, motor on, and once more. Hands clear of the motor. Plug the battery in, last. Nothing should move. Compare the battery voltage at the XT60
    with `vbat` in telemetry. If anything is hot, smells or the motor moves on its own: unplug the battery at once.
17. Go on with BENCH_TEST.md.
