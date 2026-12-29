# KEDGE dart firmware v5.3 (dart v37, also runs v35 and v36)

This is the program for the small computer in the dart (a Seeed XIAO ESP32S3, the thumbnail-sized board with the USB-C
socket). After landing it turns the dart onto its belly if needed, drills it in, holds, lets go again when asked, records
the flight, and takes commands over WiFi.

## First flash and first look (one page, about 30 minutes)

**The rule: the power loop plug (the ON switch in the dart's tail) is OUT whenever the USB cable is in.** Never both.

**A. Once, on the Mac**

0. The files, if you have none yet (Terminal, about 280 MB, wait for `DONE`):
   `curl -fsSL https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s mac`
1. Install Arduino IDE 2 (arduino.cc).
2. File > Preferences (Mac: Settings) > Additional boards manager URLs, paste:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x). 4.0.0, what Install gives on 29 December
   2026, builds too. Big: about 2 GB to fetch and 7 GB on the disk (seen on Linux).
4. Tools > Manage Libraries: install **Adafruit BNO08x** and say yes to its extra libraries.

**B. Flash**

1. Plug OUT. USB-C cable (one that carries data) from the Mac to the XIAO.
2. File > Open `firmware/dart/kedge_dart/kedge_dart.ino` (in your `GrappStar` folder). A second tab, `kedge_logic.h`, opens with it.
3. Tools > Board > esp32 > **XIAO_ESP32S3**. Tools > Port: the one that appeared (`/dev/cu.usbmodem...`). Change nothing
   else.
4. Click the arrow (Upload). The first build takes a while (39 seconds on a 4 core Linux machine; a Mac was not timed). You should see: `Done uploading` or `Hard resetting via RTS pin`.
   No port, or an error: hold the tiny **B** button on the XIAO, tap **R**, let go of B, upload again, then tap R once.

**C. First sign of life, still on USB.** A bare board is enough.

Tools > Serial Monitor, 115200 baud, "No line ending", tap R. Then type `h`, Enter.
**Good:** `KEDGE v5.3 (v37) ready. 1/! pods down/up  2/@ leg out/back  3/# drills in/out`

| Then | Bare board (nothing soldered) | Wired dart |
|---|---|---|
| on start, or after tapping R (may scroll past) | `INA219 not found: ...` and `BNO085 not found: ...`; later `I2C bus stuck: recovered ...` again and again. **All three are right** | neither "not found" line |
| `z`, Enter | `0 device(s). Expect 0x40 (INA219) and 0x4a or 0x4b (BNO085).` | `I2C device at 0x40` (current sensor) and `0x4a` or `0x4b` (tilt sensor) |
| `b`, Enter (tilt) | nothing to read | roll, pitch and about `1.00 g` when still |
| `4`, Enter | `refused: no foot on this dart` | the same |

Nothing can move on USB alone: the motors get power only from the battery side. A wired dart that does not answer like
the right column: USB out, loop plug out, check wires 25 to 32.

**Red text? The five likeliest, word for word**

| You read | Cure |
|---|---|
| `fatal error: Adafruit_BNO08x.h: No such file or directory` | A, step 4 |
| `fatal error: kedge_logic.h: No such file or directory` | open the `.ino` inside its folder `kedge_dart`, with both files in it |
| `#error "Set Tools > USB CDC On Boot: Enabled. ...` | wrong board: B, step 3. USB CDC On Boot must say Enabled |
| `A fatal error occurred: Could not open /dev/..., the port is busy or doesn't exist.` | close the Serial Monitor, plug in again, pick the port again |
| `A fatal error occurred: Failed to connect to ESP32-S3: No serial data received.` | hold **B**, tap **R**, let go of B, upload, then tap R once |

Empty Serial Monitor and no red text: the port, 115200, then `h` again.
These messages were made on Linux with arduino-cli and esp32 4.0.0. Upload, port and Serial Monitor were **not** tried: that needs the board.

**D. First look on its own power** (wired and meter-checked, WIRING.md; run sheet step 4.11: the lid and all covers are still off)

1. Pull the USB cable. Video antenna clicked on. Hands away from the motors. Put the power loop plug in, a finger on its white socket.
   You should see: nothing moves, nothing gets warm in 30 seconds. Anything hot or smelling: plug out at once.
2. On the phone or Mac join WiFi `KEDGE`, password `grappstar` ("no internet" is normal). Open `http://192.168.4.1`.
   You should see: `IDLE`, `INA219 ok`, `BNO085 ok`, a rail of 7.4 to 8.4 V, `battery ok`.
3. Hold a button on the page: that motor runs (keep a finger on top of the deploy motor, the lid is not on yet). Let go: it stops at
   once. The big STOP button stops everything.
4. Go on with BENCH_TEST.md, step 1. It says which way every motor must turn and which numbers to write down.

The board gets hot after a while with its WiFi on: 50 to 60 C on its silver lid in a warm room, too hot to keep a finger on for long. That is normal; pull the plug when you are not using it.

## Is this board too hot?

Both small boards side by side on the table, nothing connected, not lying on metal, each with its antenna clicked on.

| Do | Good | Not good |
|---|---|---|
| Not plugged in. Meter on ohms: 3V3 to GND, then 5V to GND, on both boards | both boards about the same | much lower than on the other board: a short. Look under it with a torch for solder or metal |
| Plug it in. A finger on the silver lid for the first minute | warm at most | too hot to touch within one minute: this board is broken, use the other |
| Same sketch on both, 15 minutes each, standing free in the air | both get equally hot | one gets much hotter: use the other |
| Meter on volts, plugged in: 5V to GND, 3V3 to GND | 4.75 to 5.25 V, and 3.2 to 3.4 V | 5V higher: another cable or socket. 3V3 wrong: this board is broken |

## What is new in 5.3 (29 December 2026)

Found by checking the program on a computer. None of it was tried on a real dart.

- **Lying on its back, it no longer believes "upright"** when the tilt sensor sends only half of its data, or when it still slides.
- **STOP gets through faster.** One forgotten browser window could hold it up for 5 seconds, now 1 second. It also no longer stops a running anchor.
- **AUTO works again after you made the motors slower with `-`.** Before, it stopped with "wire open" although no wire was open.
- **A stuck leg can be cleared by hand:** hold `@` until the leg stops. Before, only pulling the plug helped. So look at the leg: the dart now believes you.
- **A weak leg motor** ends in "cannot turn over", no longer in a leg fault that stays.
- **RELEASE after switching on also folds the leg.** It may have been out when the power went. The leg motor runs for about 2 seconds.
- **The page no longer shows old advice** ("press AUTO") when the dart is armed, or "restarted in flight" when it did not.

## Flashing again later over WiFi

USB unplugged, power loop plug in, Mac on WiFi `KEDGE`. Tools > Port > network port `kedge`, Upload. All motors stop and
the dart disarms when the upload starts.

## Files

| File | What |
|---|---|
| `kedge_dart/kedge_dart.ino` | the sketch (hardware: pins, PWM, I2C, WiFi, web page, HTTP API) |
| `kedge_dart/kedge_logic.h` | all control logic (sequences, safety, flight detection, flight log), plain C++ |
| `WIRING.md` | pin map, meter checks, motor directions |
| `BENCH_TEST.md` | how to check every motor and sensor, and the numbers to write into the firmware |
| `API.md` | the HTTP interface the Jetson uses (contract C2), every status field and fault |
| `FAILURE_MODES.md` | what can go wrong and what the firmware does about it |
| `test/` | PC tests of the logic (motor model, synthetic flights) and a random-operation test |
| `sim/` | the real sketch compiled on Linux against simulated hardware, serving the real web page |
| `tools/sync_kedge_fw.sh` | copies this firmware into `kedge/fw/` (run it after every change; run_tests.sh checks it) |

## For arduino-cli users

```
arduino-cli core install esp32:esp32 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli lib install "Adafruit BNO08x"
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3 --warnings all firmware/dart/kedge_dart
```

v4.8, 23 Dec 2026: esp32 core 3.3.12, Adafruit BNO08x 1.2.7: no warnings from the sketch, 1,028,763 B flash (30 %),
70,996 B RAM (21 %). On this board `CDCOnBoot=default` means Enabled and `CDCOnBoot=cdc` means Disabled (the sketch then
refuses to compile, on purpose).

## Driving it

- Web page: join `KEDGE`, open `http://192.168.4.1`. Hold a button or key to run, release to stop.
- Serial Monitor: type a key and press Enter, each press runs 1.5 s.
- Page buttons `video on` / `video off` (optional switch, WIRING.md); third status line: battery, orientation, video.
- Keys: `1`/`!` pods down/up, `2`/`@` righting leg out (over the nose)/back (fold), `3`/`#` drills in/out (`4`/`$`
  refused: no foot), space or `s` STOP,
  `a` auto-anchor, `r` release, `A` arm/disarm (auto-anchor on landing), `+`/`-` speed, `i` current, `b` attitude,
  `p` status, `f` flight log summary, `z` I2C scan, `h` help.
- Jetson: see `API.md`.

## Safety built in

- All motors are off from the first lines of `setup()`. If the chip resets, the DRV8833 inputs fall low and the
  motors coast.
- Every manual run has a deadman (350 ms on WiFi, 1.5 s per Serial key) and a total hold cap (8 s, 2 s without the
  INA219). A motor driven into an end stop stops on stall.
- WiFi client gone: manual motors stop at once. An anchor or release that was started over WiFi stops after 3 s without a word (below).
  The anchor on landing and one started over USB carry on (they have their own limits).
- Over-current trip 2000 mA, low rail (under 5.6 V while driving), sequence time limits, jam detection in release.
- All safety runs in its own task every 5 ms with a 2 s watchdog; a stuck web client or Serial port cannot block it.
- After a brownout or watchdog reset the dart boots with motors off and reports `FAULT` until `/stop`, `/auto`, `/release` or `/arm`.
- INA219 missing: manual keys only (on timers), auto and release refused. BNO085 missing: no arming, no flight log.
- A stuck I2C bus is recovered (9 clocks and a Wire restart). If the web loop hangs for 30 s while nothing moves, the
  dart is not armed or in flight, and no OTA upload runs, it restarts itself.
- `/auto` refuses when the battery is critical (6.6 V at rest; `/release` always runs; arming with auto needs 7.0 V). In soil the pods are
  milled down in pulses (up to 150 s; loam about 90 s). Released drills that stick are rocked before `DRILL_JAM`.
- A dart on its side or back is righted first (one motor at a time, drills off, 6 moves at most, then fault
  `NOT_UPRIGHT`); the leg's far stop in air is normal; the pods never deploy with the leg out.
- The deploy guard stops the pods when the drill pair reaches 67 % of its stall (`depth_limited`): the main safeguard
  that the drills can still be backed out in firmer loam.
- v4.5: the drills are at full speed before their tips touch the ground, they run on until the tail is back down, and an
  anchor with the tail still up says so (`tail_up`).
- v4.6: a pod that slipped on its motor in a hard landing (it hangs a little low) no longer spoils the count. `/auto`
  waits up to 4 s for a silent tilt sensor before it decides.
- **Power on with the leg and the pods folded** (drive them to stall toward fold with `@` and `!` before loading the
  dart). The firmware counts their travel from power-on to tell a jam from the fold stop.

A step that was started over WiFi stops when the dart has heard nothing for 3 seconds (motors off, leg and arms stay as
they are), says in which step when the link is back, and goes on only at AUTO or RELEASE. So keep the page open meanwhile.

## Leg out in front (v5.0, a switch, off)

With the switch on, the leg swings out in front after the arms, presses the nose up, and the drills turn up to 90 s with
about twice the push (calculated). **It is off as delivered.** Turn it on only after both say yes:

1. The 10 minute table test in `kedge/round11/LEG_HOLD.md` (does the leg's worm creep back while the drills shake it?).
2. The kitchen scale test in `docs/next_version/drill_bite/TABLE_CHECK.md`.

Then set `#define KEDGE_LEG_FRONT 1` in `kedge_dart/kedge_logic.h`, run `test/run_tests.sh`, and load. The dart's page then
says `drills: LEG OUT IN FRONT first`. Rope stays loose while it drills. After a long try the drill motors rest 10 minutes;
on the plain (not black) dart do at most three tries in a row, then wait half an hour. The program does not count the three.
Details and the simulated grounds: `docs/test_runs/LEG_OUT_SWITCH.md`.

## Tuning

The current limits and travel times in `kedge_logic.h` (`struct Tuning`) are guesses from motor data and older bench
numbers at 8 V. Measure the real ones with BENCH_TEST.md steps 3 to 5 and 9 and write them in at step 10. Then run the PC
tests, `tools/sync_kedge_fw.sh`, and upload.

## PC tests

```
cd firmware/dart/test && ./run_tests.sh
```

Needs g++ and python3 (Mac: run `xcode-select --install` once for g++). Prints every check and `ALL PASS`, runs the
fuzz test, then checks the JSON files the tests wrote (into `test/out/`).

If `make` is found it also runs the whole simulator suite below (about 2 minutes). That part needs Linux, make,
node 18 or newer and Playwright with Chromium (`npm i playwright && npx playwright install chromium`). Without node the
browser check is skipped; node without Playwright makes the run fail. `./run_tests.sh --quick` runs only the logic
and fuzz checks (seconds, any OS).

## Simulator (Linux, optional)

Needs Linux, g++, make, pthread, python3, and for the page check node 18+ with Playwright and Chromium
(`npm i playwright && npx playwright install chromium`).

```
cd firmware/dart/sim && make && python3 test_sim.py      # 23 HTTP tests against the real sketch
python3 test_jetson_client.py                            # 10 tests: the Jetson's own dart client against the real sketch (C2)
node test_page.js                                        # 13 checks of the web page in headless Chromium (one logged 409 is expected)
./kedge_sim --port 8790                                  # then open http://localhost:8790 (the real web page)
```

`/sim/launch`, `/sim/state` and `/sim/set?k=v` drive the simulated hardware (see `sim/sim_main.cpp`).
