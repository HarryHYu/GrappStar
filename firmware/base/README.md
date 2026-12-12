# GrappStar base station firmware

Firmware `base-2.0.0` for the ESP32-S3 DevKitC-1 in the base station: the D51 fire-and-reel MVP
(`base/spec/D51.md`, params `1.6.0-D51` generated into `params_gen.h`). The D50 drum firmware (`base-1.3.1`) is in git
history only (tag `archive/d50-final`).

Nothing in this folder has run on real hardware yet. The logic passes the PC tests (a simulation). Go slowly the first
time and follow BENCH_TEST.md before the wiper motor goes into the base.

## What it does

One 12 V wiper motor (BTS7960 driver) does everything, and the direction picks the job. Nothing shifts:

| Wiper direction | What turns | Jobs |
|---|---|---|
| FORWARD (`dir` 1, RPWM) | the big gear, through one-way clutch #1 | cock (draw the carriage to the cock stop), fire (run on to the release), reset (back to rest) |
| BACKWARD (`dir` -1, LPWM) | the spincast rotor (geared 1.25 times the wiper through a bevel pair; the reel sits in line behind the rail, D51g): its pickup pin comes out and winds line onto the stationary spool. The backstop (one-way clutch #2) holds the big gear | take-up after the cock, tow, reel in, retrieve (the dart flies tail first back into the carriage) |

The rail is fixed at 34 deg: the rover is placed so the target is at the landing range (about 4.3 m, physics D51g).
There is no de-cock: once cocked, only a shot empties the launcher.

A shot: `cock` draws the carriage back (about 6 s, `COCKED`), then the take-up winds the loose line in (about 6 s,
`READY`). `arm` gives a token, `fire` runs on to the release (`FIRED`) and resets (`RESET`). After the landing: `tow`
pulls the anchored dart to a tension limit and holds (`LIMIT`, state `HOLD`), `stop`, the dart releases, `retrieve`
reels it home into the carriage (`SEATED`).

Three printed contacts tell the firmware where things are:

- `SW_HOME`: the carriage is on its front stop.
- `SW_SEATED`: the dart tail presses the pusher (readable only with the carriage home).
- `SW_INDEX`: a cam with 6 lands on the wiper shaft. It is the angle count (D51 has no AS5600).

The tension at the dart is estimated from the motor current (there is no load cell):
`T = k_n_per_a x (25.5 / r_pack) x (I - free_a) + tension_offset_n`, with the spool pack radius from the line on the
spool. CALIBRATION.md (f) calibrates it with a luggage scale. The mission refuses a tow until that is done.

## Files

| File | What |
|---|---|
| `grappstar_base/grappstar_base.ino` | the sketch: hardware glue (pins, USB, PWM, ADC, flash). Open this one in the Arduino IDE |
| `grappstar_base/pins.h` | every GPIO pin |
| `grappstar_base/config.h` | defaults: the shot angles, duties, trips, tension law, timings |
| `grappstar_base/base_logic.h` | all the logic: commands, states, the take-up, the tension estimate, faults, telemetry |
| `grappstar_base/drives.h` | wiper drive (soft start, reverse pause, current trip) |
| `grappstar_base/sensors.h` | contact debounce and chatter, the index cam angle count |
| `grappstar_base/persist.h` | what is saved in flash |
| `grappstar_base/json_lite.h` | small JSON reader and writer |
| `grappstar_base/params_gen.h` | GENERATED from `base/spec/params.py` (its D51 overlay). Do not edit |
| `tools/gen_params.py` | makes `params_gen.h` |
| `test/run_tests.sh` | builds and runs the PC tests |
| `PROTOCOL.md` | every command, reply, event, setting and fault code |
| `WIRING.md` | pin table, power, step by step build |
| `BENCH_TEST.md` | first checks on the bench, before the motor goes into the base |
| `CALIBRATION.md` | direction, current, coast, the take-up and the tension calibration |
| `REPORT.md` | what was decided and why, test results, open questions |

## Arduino IDE setup (Mac)

1. Install the Arduino IDE 2 from arduino.cc if you do not have it.
2. Arduino IDE > Settings. In "Additional boards manager URLs" add
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json` (skip if it is already there).
3. Tools > Board > Boards Manager. Search `esp32`. Install **esp32 by Espressif Systems**, version **3.3.12**.
   The sketch compiles with this version (checked with arduino-cli 1.1.1). No extra library is needed (D51 has no
   HX711 and no AS5600).
4. File > Open: `firmware/base/grappstar_base/grappstar_base.ino`. All the `.h` files open as tabs next to it.
5. In the Tools menu set exactly these:
   - Board "ESP32S3 Dev Module"
   - "USB CDC On Boot: Enabled" (the sketch refuses to compile otherwise, on purpose)
   - "USB Mode: Hardware CDC and JTAG"
   - Flash Size: 8MB (or the size of your module)
   - Leave the rest at the defaults.
6. Plug a USB cable into the DevKitC port labelled **USB** (the native USB port). This is the same port the Jetson
   uses. Do not use the port labelled UART for this firmware.
7. Tools > Port: pick the one called something like `/dev/cu.usbmodem...`.
8. Click Upload (the arrow). If the upload cannot connect: hold the BOOT button, tap RESET, release BOOT, then Upload
   again. After an upload done this way, tap RESET once.

Coming from the D50 firmware: D51 keeps its records in a new flash namespace (`gsbase51`, records `GSB2` and `GST2`),
so every bench value starts at its default. Calibrate again (CALIBRATION.md).

Command line instead of the IDE (same settings): `arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc
firmware/base/grappstar_base` from the repository folder. It reports about 366 kB of program (27 %) and about 32 kB of
global variables (9 %), with no warnings. A compile only shows the code builds; it says nothing about the hardware.

## First contact

1. Battery unplugged. USB only. If the contacts are not wired yet, put a jumper from GPIO21 to GND (the carriage at
   home) and one from GPIO41 to GND (a seated dart). WIRING.md section 5.
2. Tools > Serial Monitor. At the bottom right set the line ending to **Newline**. The baud rate does not matter (USB).
3. Tap RESET on the board. You should see a `HELLO` line, then a `BOOT` line, then telemetry lines:

   ```
   {"evt":"HELLO","fw":"base-2.0.0","reset":"POWERON","pwm":true}
   {"evt":"BOOT","t":60,"fw":"base-2.0.0","record":false,"was_moving":false,"phase":"REST","cock_known":false,"ready":false,"home":true,"seated":true}
   {"tel":{"state":"IDLE","phase":"REST","cock_deg":null,"wiper_deg":0,"rpm":0,"amps":0,"line_m":null,"tension_n":null,"sw":{"H":1,"S":1},"fault":null,"vbat":0}}
   ```

   The board waits only a short while for the Serial Monitor at start-up, so you may miss `HELLO`. That is fine.
   With the voltage divider wired and USB only, `vbat` reads about 0: that is normal, and motor commands are refused
   with `NO_POWER` until the battery is in. A BARE board (no divider on GPIO2, nothing on GPIO1) floats: it read
   `vbat` about 9 and `amps` 7.8 on the real board (12 Dec 2026), so `NO_POWER` does NOT protect it. Wire the
   divider before the motor driver, and send no motor command to a bare board. Without the GPIO21 jumper (`SW_HOME` open) the base boots `COCKED` with the count unknown: it treats an open
   carriage contact as a drawn spring.
4. Type this in the box at the top and press Enter:

   ```
   {"id":1,"cmd":"ping"}
   ```

   You should get `{"id":1,"ok":true,"fw":"base-2.0.0","t":...}` somewhere between the telemetry lines.
5. Telemetry scrolls fast. Untick "Autoscroll" to read a line, tick it again to follow.
6. Also try `{"id":2,"cmd":"status"}`.
7. Telemetry `sw` lists the closed contacts with one letter each: `H` (`SW_HOME`), `S` (`SW_SEATED`), `I`
   (`SW_INDEX`).

In the first 60 ms after a start-up motor commands, `set` and `cal` are refused with `BOOTING`: send again.

On the Jetson the same commands go through the GrappStar program instead of the Serial Monitor. Stop the service
first (`sudo systemctl stop grappstar`), then run `python3 -m grappstar base console`: one connection, telemetry
twice a second plus every event; type a JSON line, `key=value` words (`reel duty=0.3 until=stop`) or a bare `stop`,
`estop` or `status`, and `quit` to end.

Every command is one line of JSON with a `"cmd"`. The `"id"` is any whole number you like; the reply carries the same
id. A few examples (all in PROTOCOL.md):

```
{"id":3,"cmd":"jog","dir":-1,"ms":500}
{"id":4,"cmd":"stop"}
{"id":5,"cmd":"get","key":"amps_per_volt"}
{"id":6,"cmd":"set","key":"limit_n","val":30}
{"id":7,"cmd":"clear"}
```

A refused command replies with `"ok":false` and an `"err"` code, and nothing moves.

## PC tests

The logic is plain C++ and runs on a computer against a simulated base (`test/sim.h`: the wiper, the launch train, the
spincast reel, the line and the dart, the contacts, faults). On the Mac you need the command line tools once:
`xcode-select --install` (gives `g++` and `python3`). Then, from the repository folder:

```
sh firmware/base/test/run_tests.sh
```

It tests the params generator, then builds `test_base` (the mission and fault tests) and runs it, again with 40 ms of
wiper coast in the plant, then the fuzz test (random commands, faults and plant changes, checking that nothing unsafe
ever happens). Look for `ALL PASS` and `fuzz: no invariant violated by the firmware itself`.

`jetson/tools/basesim` runs the same logic and plant behind a C1 serial port, for the Jetson tests.

## How spec numbers get into the firmware

The shared numbers live in `base/spec/params.py`. After that file changes, run:

```
python3 firmware/base/tools/gen_params.py
```

It runs `params.py` with its D51 overlay and rewrites `grappstar_base/params_gen.h`. Then upload again. Never edit
`params_gen.h` by hand. If a value is missing, the firmware uses its own default from `config.h`, so the build never
breaks.

Bench values (current scale, current zero, free current, the tension law, the trips, the take-up settings) are not in
`params.py`. You set them over USB with `set` or learn them with `cal` (CALIBRATION.md). They are saved in flash and
kept over a power cycle and over a new upload of the same firmware generation.

## Safety summary

- No dry fire: `cock` needs the dart seated (`SW_SEATED` closed) at rest, and that reading counts while drawn. If the
  dart is taken out right at the cock command, `arm` refuses (`NOT_SEATED`). After a restart while drawn the reading is
  lost: the operator looks and confirms with `cal seated`.
- Fire needs `READY` (cocked and taken up) and a fresh 6-digit token from `arm`, valid 3 s, used once.
- There is no de-cock. A drawn launcher is emptied only by a shot: point the rover at a clear area at least 6 m long,
  check the tether is tied to the dart, everyone behind the launcher.
- The worm self-locks and the backstop holds the big gear, so the mechanism stays where it stopped when the power goes.
  The position is saved in flash; after a power cut the base never moves by itself and only trusts what its contacts
  can prove (PROTOCOL.md section 9). An open `SW_HOME` at boot counts as a drawn spring.
- Never forward by jog past the cock stop, never forward from `COCKED`. No backward run close to the release
  (`NEAR_RELEASE`): the pickup pin must be in at the shot.
- `SW_HOME` closing while the count says drawn is a lying contact: `FAULT` `SWITCH_DISAGREE`, and nothing cocks or
  fires on it.
- The tow cap at the dart is 50 N, and lower with the dart close: the line's turn over the lip roller pushes the
  carriage back, more the closer the dart (params `tension.tow_cap_m`: 40 N only beyond 1.6 m, 50 N beyond 2.4 m;
  PROTOCOL.md section 2). The tow also stops
  if the carriage is pushed off its stop.
- `stop` and `estop`: the motor off now.
- Soft start: the wiper ramps up over 300 ms. It always stops for 300 ms before it changes direction (the index cam
  cannot tell the direction, so the coast must be over first).
- Current trips per job (each for 30 ms, ignored for 50 ms after a start): cock and fire 6.5 A, take-up 3 A, reel in
  5 A, tow 6.5 A on the 200 ms average (the tension estimate is the real tow limit), the retrieve approach about 3 A,
  jogs 3 A; 17 A at any time. A shaft that stops with current flowing: `STALL`.
- A missing index cam edge while driving: `ANGLE_SENSOR` (or `STALL`).
- Battery below 9.9 V for 300 ms while the motor runs: `BROWNOUT`.
- After a fault, fix the cause, then send `{"id":1,"cmd":"clear"}`.

And the rule that matters most: **battery unplugged whenever a wire or plug moves.** Plug the battery in last, and
never pull a plug while the battery is in. The one exception: lead #2's XT60 is the physical motor kill switch and
may be pulled at any time (motor dead, the ESP32 and the Jetson stay up).
