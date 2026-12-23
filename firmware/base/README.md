# GrappStar base station firmware (base-3.0.8)

This is the program for the computer board in the base (ESP32-S3 DevKitC: a black board as long as a finger, with two USB
sockets side by side). It runs the one wiper motor that draws the launcher, fires it and winds the line in, and it reads the
three printed contacts, the motor current and the battery voltage. It fits the one-motor base (`base/spec/D51.md`, printed
parts D54). It has passed its tests on a computer; it has not run a real base yet, so go one step at a time.

## First flash and first look (one page, about 30 minutes)

**The rule: battery unplugged whenever a wire or a plug moves. For this page the battery stays away altogether.**

**A. Once, on the Mac** (skip it if you did it for the dart)

1. Install Arduino IDE 2 (arduino.cc).
2. Arduino IDE > Settings > Additional boards manager URLs, paste:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
3. Tools > Board > Boards Manager: search `esp32`, install **esp32 by Espressif Systems** (3.3.x). No extra library is needed.

**B. Flash**

1. USB cable (one that carries data) into the socket marked **USB**, not the one marked UART.
2. File > Open `firmware/base/grappstar_base/grappstar_base.ino`. The `.h` files open as tabs next to it.
3. Tools > Board > esp32 > **ESP32S3 Dev Module**. Tools > **USB CDC On Boot: Enabled**. Tools > Port: the one that appeared
   (`/dev/cu.usbmodem...`). Change nothing else.
4. Click the arrow (Upload). You should see `Hard resetting via RTS pin`. No port, or an error: hold the BOOT button, tap RST,
   let go of BOOT, upload again, then tap RST once.

**C. First look, USB only.** Two short jumper wires stand in for the contacts: pin **21 to GND** (carriage at the front) and pin
**41 to GND** (dart in the launcher). Pull the USB cable while you put them on.

| Do | You should see | If not |
|---|---|---|
| Tools > Serial Monitor, line ending "Newline", tap RST | a line with `"evt":"BOOT"`, `"fw":"base-3.0.8"`, `"phase":"REST"`, then lines starting `{"tel":` running by ten times a second | nothing at all: wrong socket, or "USB CDC On Boot" was not Enabled. `"phase":"COCKED"`: the wire on pin 21 is off; the base takes that for a drawn launcher, on purpose |
| type `{"id":1,"cmd":"ping"}`, Enter | `{"id":1,"ok":true,"fw":"base-3.0.8",...}` between the other lines (untick Autoscroll to read) | line ending is not "Newline". `BAD_JSON`: a typing mistake, use straight quotes |
| look at `"sw"` | `{"H":1,"S":1}`: both contacts closed | |
| pull the wire off pin 21, put it back | `H` goes away and comes back | wrong pin: count again from the print on the board |
| the same with pin 41 | `S` goes and comes back | the same |
| touch a wire from GND to pin 40 | `I` appears while it touches | the same |

`vbat` and `amps` show nonsense on a bare board (about 9 and 8 were seen): those two pins hang in the air until the resistors of
WIRING.md are fitted. Send no motor command to a board without those resistors.

**D. Next:** wire it (WIRING.md, all with the battery unplugged), then BENCH_TEST.md: first power, which way the motor turns, stop,
and the fault checks, with what you should see at each step. The numbers of your own motor come after that (CALIBRATION.md).

## Flashing again later

Battery unplugged, USB cable from the board to the Mac, Upload. The wiring can stay on. Your bench settings stay in the board.
From a terminal: `arduino-cli compile -u -p <port> --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc firmware/base/grappstar_base`.

## What it does

| Motor | What turns | Jobs |
|---|---|---|
| FORWARD (`dir` 1) | the big gear, through a one-way bearing | draw the launcher (`cock`), let it go (`fire`), back to rest |
| BACKWARD (`dir` -1) | the line drum, through a screw collar; a second one-way bearing holds the big gear | wind line in: between the draw steps, the tow, bringing the dart home |

A shot: `cock` draws the carriage in about 25 small steps and winds the loose line in after each one (about a minute), then
`READY`. `arm` gives a six-digit token that lives 3 seconds, `fire` with that token winds the line tight once more and lets go:
the shot comes about 10 s after the command. After the landing: a gentle wind-in while the dart drills (`creep`), `tow` to
pull the rover, `stop`, and `retrieve` to bring the dart home into the launcher.

There is no way to let a drawn launcher down again: only a shot empties it. Treat it as loaded from the moment you send `cock`.

There is no force sensor. The pull on the line is worked out from the motor current, so it has to be calibrated once with a
luggage scale (CALIBRATION.md). The operator page warns until that is done and refuses a tow.

## Commands by hand

In the Serial Monitor, one line each. The `id` is any whole number; the answer carries the same one.

```
{"id":2,"cmd":"status"}
{"id":3,"cmd":"jog","dir":-1,"ms":500}
{"id":4,"cmd":"stop"}
{"id":5,"cmd":"set","key":"springs","val":1}
{"id":6,"cmd":"clear"}
```

`"ok":false` with an `"err"` means refused, nothing moved. A `FAULT` line says why the base stopped; fix the cause, then `clear`.
Everything is in PROTOCOL.md. On the Jetson the same goes through `python3 -m grappstar base console` (stop the service first:
`sudo systemctl stop grappstar`).

## Files

| File | What |
|---|---|
| `grappstar_base/grappstar_base.ino` | the sketch: pins, USB, PWM, analog inputs, flash. Open this one |
| `grappstar_base/base_logic.h` | all the logic: commands, the steps of the draw, the shot, winding, faults |
| `grappstar_base/config.h` | the default numbers, each with a word on where it comes from |
| `grappstar_base/mech.h` | the angle count and the play of the collar |
| `grappstar_base/drives.h`, `sensors.h`, `persist.h`, `pins.h`, `json_lite.h` | motor output and current trip, contacts, flash records, pin numbers, JSON |
| `grappstar_base/params_gen.h` | GENERATED from `base/spec/params.py`: do not edit |
| `PROTOCOL.md` | every command, answer, event, setting and fault |
| `WIRING.md`, `BENCH_TEST.md`, `CALIBRATION.md` | build it, test it, teach it your motor: in this order |
| `REPORT.md` | how it was tested, what is a guess, what is still open |

## When base/spec/params.py changes

One command, from the repository folder, then upload again:

```
python3 firmware/base/tools/gen_params.py
```

It rewrites `params_gen.h`, checks the numbers against each other and says `ERROR` if they cannot be right. A `WARNING` that the
motor is not measured is normal until stage 2 of the base build (`base/stages/2_motor`) has given its numbers.

## Tests on the computer

```
sh firmware/base/test/run_tests.sh
```

Two to three minutes. It runs the real logic against a simulated base: the whole mission, every refusal and fault, a power cut
at every point, and random commands with broken contacts and wrong gears. Look for `ALL PASS` and
`no invariant violated by the firmware itself`. On a Mac `xcode-select --install` once gives the compiler.

## Safety in short

- No shot without all of these: dart seen in the launcher when the draw began, line wound in, a fresh token, the `fire` command.
- Any doubt about the launcher counts as "drawn". After a power cut nothing moves by itself.
- The motor stops when: the current is too high, the shaft stands still, a contact does not come when it must, the battery sags,
  the Jetson has been silent for 2.5 s, or the board itself hangs.
- The yellow plug (XT60) in the motor's battery wire, the one with the 3 m string, is the real emergency switch: pull it and the motor is dead while the computers
  stay on. It is the only plug you may pull with the battery in.
- The pull is limited: 50 N at most, less when the dart is close (PROTOCOL.md section 2).
