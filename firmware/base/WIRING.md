# Base station wiring (D51)

Board: ESP32-S3 DevKitC-1 (any variant: N8, N8R8, N16R8). Pins come from `grappstar_base/pins.h` (firmware
`base-2.0.0`, the D51 fire-and-reel MVP, `base/spec/D51.md` section 7). Nothing here has been wired and tested on real
hardware yet: check every step with the multimeter. `docs/build/SYSTEM_ELECTRICAL.md` has the same pins in the
electronics guide.

**The rule: battery unplugged whenever a wire or plug moves. Plug the battery in last, after the checks. Never pull a
plug while the battery is in.** The one exception: lead #2's XT60 is the physical motor kill switch and may be pulled
at any time.

D51 is much smaller than D50: one motor driver, one battery divider and three contacts. There is no drum, no N20, no
DRV8833, no buck, no AS5600 and no load cell.

## 1. Pin table

| GPIO | Name in pins.h | Connects to | Note |
|---|---|---|---|
| 4 | `PIN_RPWM` | BTS7960 RPWM | wiper FORWARD (`dir` 1): cock, fire, reset. PWM 20 kHz |
| 5 | `PIN_LPWM` | BTS7960 LPWM | wiper BACKWARD (`dir` -1): take-up, tow, reel in, retrieve. PWM 20 kHz |
| 6 | `PIN_REN` | BTS7960 R_EN | plus 10 k from R_EN to GND |
| 7 | `PIN_LEN` | BTS7960 L_EN | plus 10 k from L_EN to GND |
| 1 | `PIN_WIPER_IS` | BTS7960 R_IS + L_IS through 1 k | plus 680 R and a 1 uF capacitor from GPIO1 to GND (the IS divider and filter) |
| 2 | `PIN_VBAT` | battery divider middle | 100 k from 3S + (at the BTS7960 B+ screw) to GPIO2, 22 k from GPIO2 to GND |
| 21 | `PIN_SW_HOME` | contact `SW_HOME` | carriage on its front stop (uncocked, or released) |
| 41 | `PIN_SW_SEATED` | contact `SW_SEATED` | dart tail on the pusher (readable only with the carriage home) |
| 40 | `PIN_SW_INDEX` | contact `SW_INDEX` | the 6-land index cam on the wiper shaft: the angle count |
| 3V3 | | BTS7960 VCC | logic supply |
| GND | | common ground (section 3) | |

`SW_INDEX` is on GPIO40, not pin 35 as D51.md first said: on N8R8 and N16R8 modules pins 35 to 37 carry the octal
PSRAM. GPIO40 (JTAG MTDO, free while JTAG runs over USB) is a plain input on every DevKitC-1 variant.

Free now (D50 used them): pins 8 and 9 (the old AS5600 I2C, kept free for a later magnet), 10 to 16, 17 and 18, 39,
42, 47.

Pins the firmware avoids on purpose: 0, 3, 45, 46 (boot strapping), 19 and 20 (the USB port), 26 to 32 (flash),
35 to 37 (octal PSRAM on R8 modules), 43 and 44 (UART), 38 and 48 (the RGB LED).

## 2. Resistors and fuses: what goes where

| Part | From | To | Why | If you do not have it |
|---|---|---|---|---|
| 10 k | BTS7960 R_EN | GND (BTS7960 header) | keeps the bridge off while the ESP32 resets or is flashed | any value from 4.7 k to 47 k |
| 10 k | BTS7960 L_EN | GND (BTS7960 header) | same | any value from 4.7 k to 47 k |
| 1 k | R_IS + L_IS (tied) | GPIO1 | series protection for the pin | any value from 1 k to 4.7 k |
| 680 R | GPIO1 | GND | turns the IS current into a voltage (`amps_per_volt` = 8500 / 680 = 12.5) | any value from 470 R to 1 k, then `set amps_per_volt` to 8500 / your value (1 k: 8.5) |
| 1 uF capacitor (strongly recommended) | GPIO1 (at the ESP32 end of the IS wire) | GND | smooths the IS pulses (the sketch already averages 16 reads across the PWM period) | 1 uF to 2.2 uF, ceramic best. The tension estimate leans on this reading more than D50 did: fit it |
| 100 k | BTS7960 B+ screw (soldered right at the screw) | the long wire to GPIO2 | battery divider top: the long wire carries only the divided voltage | leave the divider out (both resistors) and send `{"id":1,"cmd":"set","key":"vbat_wired","val":false}` after every start-up: no `vbat`, no battery checks |
| 22 k | GPIO2 | GND | battery divider bottom (12.6 V reads 2.27 V) | as above: the firmware assumes exactly 100 k / 22 k |
| 20 A fuse | battery + (XT60 lead #2) | BTS7960 B+ | main fuse | none: never run without it |

Optional: 100 nF from GPIO2 to GND (steadies `vbat`).

## 3. Power

```
3S LiPo + --> 20 A fuse (XT60 lead #2) --> BTS7960 B+ screw --+--> 100 k (at the screw) --> long wire --> GPIO2 --> 22 k --> GND
3S LiPo - -----------------------------------------------> BTS7960 B-

BTS7960 M+ / M-  --> wiper motor red / black (never the green park switch wire)
ESP32 power: USB from the Jetson (from the Mac on the bench)
```

- **Wiper:** 3S LiPo, then the 20 A fuse, then BTS7960 B+ and B-. Use thick wire (14 AWG) on B+, B-, M+ and M-.
  Never wire the wiper's green park switch wire.
- **ESP32:** powered over USB from the Jetson (on the bench: from the Mac). Never connect the battery to the ESP32
  5V or 3V3 pins.
- **Common ground:** ESP32 GND and the BTS7960 logic GND must be joined.
- **Battery divider:** it feeds `vbat` in telemetry, the battery checks (`NO_POWER` under 6 V, `BROWNOUT` under
  9.9 V while the motor runs) and the motor model behind the angle count (the speed at a duty depends on the battery).
  With the battery unplugged `vbat` reads about 0.

## 4. BTS7960 details

- **10 k pull-downs on R_EN and L_EN.** While the ESP32 resets or is being flashed its pins float, and a floating
  enable pin can let the motor twitch. Solder each resistor between the EN pin and a GND pin on the BTS7960 header.
- **VCC** to ESP32 3V3, **GND** to ESP32 GND.
- **IS divider:** tie R_IS and L_IS together, a 1 k resistor to GPIO1, a 680 R resistor from GPIO1 to GND. The IS pin
  gives motor amps divided by 8500: at 20 A that is 2.35 mA, about 1.6 V at GPIO1. So `amps_per_volt` = 12.5 (the
  default).
- **Check for an onboard IS resistor first.** Unpowered, R_IS and L_IS tied, meter (ohms) from that point to GND. Open
  means no onboard resistor: 12.5 is right. A resistance Rb changes the scale:
  `Rx = 1680 in parallel with Rb`, then `amps_per_volt = 8500 x 1680 / (Rx x 680)` (two onboard 1 k give about 54.5).
  Set it with `{"id":1,"cmd":"set","key":"amps_per_volt","val":54.5}` (your number), then calibrate it
  (CALIBRATION.md).
- **Which way is FORWARD.** RPWM high (`dir` 1) must turn the big gear the cocking way (through one-way clutch #1). If
  the first forward jog winds line instead (the rotor turns, the carriage does not move), swap M+ and M- at the
  BTS7960 (battery unplugged). BENCH_TEST.md step 4 checks it.

## 5. Contact switches

Each printed contact is an M3 screw head touching an M3 nut.

- One side of each contact to its GPIO, the other side to GND.
- The ESP32 uses its internal pull-up. Closed = LOW = shown as closed in telemetry.
- No resistors needed. All the GND sides may share one GND wire.

| Contact | GPIO | Telemetry `sw` key | Closed means |
|---|---|---|---|
| `SW_HOME` | 21 | `H` | the carriage sits on its front stop. It opens when the first rack tooth takes the carriage (9 wiper deg) and closes again at the release |
| `SW_SEATED` | 41 | `S` | the dart tail presses the pusher. The carriage plunger reaches the lever only at HOME, so it is open whenever the carriage is drawn |
| `SW_INDEX` | 40 | `I` | the follower sits on one of the 6 cam lands (24 deg closed, 36 deg open per 60 deg) |

On the bench, before the mechanism is built: a jumper from GPIO21 to GND stands for the carriage at home (needed for
`cock` to start), GPIO41 to GND for a seated dart. `SW_INDEX` must really turn with the wiper for any motion to run
long (a still contact while driving is `ANGLE_SENSOR` within a cam gap).

## 6. Build order, step by step

You need: multimeter, the 20 A fuse lead (XT60 lead #2), 2 x 10 k, 1 k, 680 R, 100 k, 22 k, a 1 uF to 2.2 uF capacitor
(strongly recommended), optionally a 100 nF capacitor.

### Part A: build

1. Battery unplugged. Solder the two 10 k pull-downs: R_EN to GND and L_EN to GND on the BTS7960 header.
2. Battery unplugged. Check the BTS7960 for an onboard IS resistor (section 4). Write the number down.
3. Battery unplugged. Wire the IS divider: R_IS and L_IS tied, 1 k to GPIO1, 680 R from GPIO1 to GND, and the 1 uF
   capacitor from GPIO1 to GND at the ESP32 end.
4. Battery unplugged. BTS7960 logic: RPWM GPIO4, LPWM GPIO5, R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND.
5. Battery unplugged. Battery divider: solder the 100 k right at the BTS7960 B+ screw, run the long wire from its
   other end to GPIO2, 22 k from GPIO2 to GND. Optional 100 nF from GPIO2 to GND.
6. Battery unplugged. Contacts: one side to the GPIO from section 5, other side to GND. Not built yet: the bench
   jumpers (section 5).
7. Battery unplugged. USB check with no power wiring yet: plug USB into the port labelled USB, do "First contact" in
   README.md, close each contact and watch telemetry `sw` (BENCH_TEST.md step 2). Unplug USB.
8. Battery unplugged. Power: fused XT60 lead + to BTS7960 B+, - to B-. Use 14 AWG. The 20 A fuse in the + lead.
9. Battery unplugged. Wiper motor to M+ and M- (red to M+, black to M-). On the bench the motor is clamped with
   nothing attached (BENCH_TEST.md).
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
16. Hands clear of the motor. Plug the battery in, last. Nothing should move. Compare the battery voltage at the XT60
    with `vbat` in telemetry. If anything is hot, smells or the motor moves on its own: unplug the battery at once.
17. Go on with BENCH_TEST.md.
