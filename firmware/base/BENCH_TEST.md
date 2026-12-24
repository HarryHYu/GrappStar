# Base station bench test

Firmware `base-3.0.8`. First do the page "First flash and first look" in README.md, then wire the box (WIRING.md, with its meter
checks). This page is in two parts: **Part 1** the electronics with the bare motor, before the launcher is built; **Part 2** the
assembled base, from rubber bands to three springs. The geometry and the safety distances for Part 2 are in
`docs/build/TEST_PLAN.md`.

**Rules for all of it**

- Battery unplugged whenever a wire or plug moves. The one exception is the yellow plug (XT60) in the motor's battery wire, outside the box:
  it is the emergency switch, pull it at any time (from the second part on with a string of 3 m).
- The motor does not stop for a finger. Nothing near a turning shaft, no hand on it, sleeves and hair tied back.
- Keep `{"id":9,"cmd":"stop"}` ready to paste. In a hurry any line with the word stop in it stops the motor, also a bare `stop`.

Commands go into the Arduino Serial Monitor (line ending "Newline"), one line each. On the Jetson: `sudo systemctl stop grappstar`,
then `python3 -m grappstar base console`, where `jog dir=-1 ms=500`, `cal seated`, `set springs 1` or a bare `stop` is enough. The Serial Monitor
does not know these short ones: there `cal seated` is `{"id":1,"cmd":"cal","what":"seated"}`.

## Part 1: electronics and bare motor

Set-up, battery unplugged: the motor on its board as in stage 2 of the base build (`base/stages/2_motor`, without the arm) or
clamped to the bench. Three wires with a bare end stand in for the contacts: pin **21 to GND** and pin **41 to GND** joined all the
time (carriage at the front, dart in place), a wire on pin **40** loose, to touch to GND by hand.

| Step | Do | You should see | If not |
|---|---|---|---|
| 1 | USB in, battery still out | telemetry with `"state":"IDLE"`, `"phase":"REST"`, `"sw":{"H":1,"S":1}`, `vbat` about 0, `amps` about 0 | `amps` of several A: the two resistors at pin 1 are missing or loose (WIRING.md section 4) |
| 2 | `{"id":1,"cmd":"jog","dir":-1,"ms":500}` | refused: `"err":"NO_POWER"` | answered `ok`: the battery divider at pin 2 is wrong |
| 3 | hands off, battery in, last | nothing moves; `vbat` within 0.3 V of the meter at the battery plug | moves, smells, gets hot: battery out at once |
| 4 | `{"id":2,"cmd":"cal","what":"current"}` | `ok`, and `amps` 0 | `OUT_OF_RANGE`: over 5 A at rest, wiring of pin 1. `CURRENT_SENSOR` at a later command: this step was left out, or the reading has moved by more than 0.5 A since |
| 5 | the jog of step 2 again | the shaft turns for half a second, **counter-clockwise when you look at its end** (this is BACKWARD, it winds line in); `wiper_deg` goes DOWN by about 30; `amps` about 1.5 to 3 while it turns | clockwise: battery out, swap the two motor wires at M+ and M-, again. No movement: meter between M+ and M- during a jog. Fault `CURRENT_SENSOR`: motor wire open, or the wire to pin 1 |
| 6 | the same with `"dir":1` | the shaft turns clockwise (FORWARD), a little less far; `wiper_deg` goes UP | |
| 7 | step 5 three or four times more | the base stops with `FAULT`, `ANGLE_SENSOR`, "SW_INDEX edge overdue". **That is right:** it has turned 100 degrees and no bump has pressed the contact on pin 40 | it never stops: battery out, report it |
| 8 | touch the pin 40 wire to GND once, then `{"id":3,"cmd":"clear"}`, then step 5 | it runs again (every touch is good for another 100 degrees) | `I` must show in `sw` while you touch |
| 9 | `{"id":4,"cmd":"jog","dir":-1,"ms":1500}` and at once `{"id":9,"cmd":"stop"}` | stops at once, `ABORTED`, `"why":"stop"` | battery out, report it |
| 9b | a strip of tape on the shaft as a flag. Phone on slow motion (240 pictures a second), film step 9 | from the moment the flag slows down until it stands still: at most 36 pictures (0.15 s). Write the number down | more: **no springs with this motor yet**, tell whoever looks after the program. It counts on a motor that stops quickly; in the simulation one that needs 0.2 s could draw too far |
| 10 | the long jog again, and while it runs press the RST button on the board | the motor stops at once, stays off, and the board starts again with a `BOOT` line | the two 10 k resistors at R_EN and L_EN are missing: battery out |
| 10b | only once, with the bare motor: in the sketch take the two slashes off the line `// #define HANG_TEST 1`, flash, long jog. The program hangs on purpose after one second | the motor stops within about a second, then `HELLO` with `"reset":"WATCHDOG"` (or `"PANIC"`). **Put the slashes back and flash again** | it runs on for longer: battery out, and tell whoever looks after the program |
| 10c | motor stopped for a second. Meter (volts): R_EN to GND, then L_EN to GND, at the driver. Then once more during a long jog | about 0 V at rest, about 3.3 V while it runs. So a stuck wire alone cannot start the motor | battery out, report it |
| 11 | battery out. Take one motor wire off its screw. Battery in, long jog | `FAULT` `CURRENT_SENSOR`, "motor on but no current" within half a second | battery out, report it |
| 12 | battery out, motor wire back on | | |

After every fault: `clear`. Write down: the `amps` of step 5, which way `dir` -1 turned, and how warm the driver board got.

**Now CALIBRATION.md sections 1 and 2. Not optional: before any spring.** Until the current scale is set with a meter in the motor's wire, the driver's own
measurement can be far off (its maker allows 3 to 14 thousand to one where the sketch assumes 8.5), so the 8 A limit of a draw could act anywhere between about 3 and 13 A.

## Part 2: the assembled base

Do them in this order. Before every `cock`: safety glasses on, the free zone clear (20 x 10 m, 15 m only in front of a solid end, see the test day card; only the person at
the crank beside the launcher, behind a board), and the dart or the dummy lies in the launcher, tied to the line. Only with the rubber bands of part B the launcher stays empty. **From the moment you
send `cock` the launcher counts as loaded, and only a shot empties it.**

**The red safety bar**, for every draw with springs:

- It goes from the left straight through both walls of the rail, in front of the drawn yoke (the cross piece that the gear pulls back). The rail
  has two windows for it: **use the window just in front of the yoke, never one behind it.**
- The base stops a draw a little early on purpose, so that it never lets go by itself: with two or three springs it is mostly the rear window
  (yoke 209 mm back or more), with one spring the front window (169 mm or more).
- **No window is free in front of the yoke: nobody goes near.** Do not force the bar, do not turn the crank for it. Look from the side, 2 m away
  and behind the front end, or with the zoom of a phone.
- **`stop`, yellow plug out, then the bar in, only then anyone goes near a drawn launcher**, also just to look at the line. Whoever puts it in stands on the left, behind the front
  end, and touches nothing else.
- **Bar out before `fire`**, then everybody behind the launcher.
- **Nobody in front, also not with the bar in:** it stops the carriage, not the dart.

### A. No springs, no line

| Step | Do | You should see | If not |
|---|---|---|---|
| 1 | Press each green lever by hand (battery out, USB in) | right lever on the rail: `H`; left lever: `S`; lever on the gear stand: `I`. With the carriage at the front `H` is on by itself | bend or clean the contact; the screws must part again by themselves |
| 2 | nothing: this was test 1 of part B of the second building sheet (`HOW_TO_BUILD_2_motor_side.pdf`), with the hand crank, before the two bits of filament went into the small gear. **Now the motor holds the gears: crank off, and it stays off** | | |
| 3 | Carriage at the front (`H` on). Pull the USB cable and plug it in again | `"phase":"REST"` | `COCKED`: `H` is not closed |
| 4 | battery in, `{"id":1,"cmd":"set","key":"require_seated","val":false}`, `{"id":2,"cmd":"jog","dir":-1,"ms":300}`, then **once** `{"id":3,"cmd":"jog","dir":1,"ms":500}`. Watch the gear with the six bumps next to the motor | the first moves its top edge a tooth to the rear, the second about two teeth **to the front of the launcher**. That is FORWARD. The six sided end on the left does not turn yet: there is play first | the other way round: battery out, swap the two motor wires at M+ and M- |
| 5 | `{"id":4,"cmd":"set","key":"line_m","val":6}`, then `{"id":5,"cmd":"reel","duty":0.5,"max_n":50}`, count to three, `{"id":6,"cmd":"stop"}` | after about a tenth of a turn the drum turns and would wind line; `I` comes and goes; the big gear under the rail stands still | the big gear turns back: its one-way bearing sits the wrong way round. The drum stands still: "The drum does not wind" in section 13 of the build guide (`docs/build/GrappStar_Build_Guide.pdf`) |

Then teach it the friction and the cam: **CALIBRATION.md section 3b** (five minutes, two metres of loose line on the drum). Without that a stiff mechanism
feels like a tight line, and the first draw may stop with "line stays loose" or "spring felt, SW_HOME still closed (or cal free)".

### B. Rubber bands instead of springs, no dart, no line

Two strong rubber bands from the anchors to the carriage, just enough to pull it to the front by themselves.

1. `{"id":1,"cmd":"set","key":"springs","val":0}`. The base then counts the angle and does not wait to feel a spring. (The setting
   stays in the board. Forget it and step 3 is refused: `SPRINGS_NEED_DART`.)
2. `{"id":2,"cmd":"set","key":"require_seated","val":false}`: the launcher may be empty. Only rubber bands allow that. (It goes back to true at every restart.)
3. `{"id":3,"cmd":"cock"}`. About 24 small steps forward and back, about 80 seconds without a line; `step` counts. At the end `COCKED` and `READY`
   (`"taut":false`, there is no line).
4. `{"id":4,"cmd":"arm"}` gives a `token`. Within 3 seconds: `{"id":5,"cmd":"fire","token":123456}` with your number (type it all but
   the number beforehand). After about 20 seconds, in a stiff mechanism up to two minutes, the carriage flies to the front: `FIRED`, then
   `RESET`. Hands stay away all that time.
   **With rubber bands or one spring believe your eyes, not the word `RESET`.** The carriage has flown but no `FIRED` comes within two seconds: send
   `stop` at once. The bands are too weak to press the right-hand lever, or its wire is loose, and the motor would draw again.
5. Do it five times. Look at the gear teeth and the rack after each.
6. Test the stop: `cock`, and in the middle `stop`. It stops; `cock` again carries on to `READY`. Then fire it empty.
7. Test the power cut: in the middle of a `cock` pull the yellow plug AND the USB cable. Nothing may move. USB in, yellow plug in: `BOOT` with
   `"phase":"COCKED"`, `"cock_known":false`. `cock` (it now only winds line), `cal seated`, `arm`, `fire`: it takes up to two minutes
   and empties the launcher.
8. Part B is over: `{"id":6,"cmd":"set","key":"require_seated","val":true}`. From now on nothing flies without a dart.

### C. One spring, then two, then three

**Never shoot an empty launcher with springs on.** A dart takes the energy of the springs away with it. Without one, the rubber bumpers at the
front have to stop the carriage alone: 530 to 750 N with two springs, 870 N with three, and they are made for 559 N. Something breaks. The base
refuses it (`cock` and `arm` answer `NOT_SEATED`, or `SPRINGS_NEED_DART` when `require_seated` is off), but only if it knows about the
springs and the left lever is not stuck. So look yourself, every time: the dart or the dummy lies in the launcher, tied to the line.

For each: battery out, launcher empty, carriage at the front, fit the spring, battery in, and tell the base:
`{"id":1,"cmd":"set","key":"springs","val":1}`, later 2, then 3. The dummy first, the real dart when the dummy flies well.

For every shot:

1. The left lever: `S` is off in `sw` while the launcher is empty. Dart or dummy in, tied to the line: `S` comes on. `S` always on: the lever is
   stuck, bend it free before anything else.
2. `cock`, wait for `READY`.
3. Look at the line, from 2 m away, or with the zoom of a phone. Closer only with `stop`, yellow plug out and the **red safety bar in**: from the drum to the dart it must lie straight, not in
   loops. A loop at the shot can catch the dart.
4. **Red safety bar out**, if it was in. Everybody behind the launcher, nobody in front. Only then the plug in again, if it was out.
5. `arm`, `fire` with the number. After the shot wait for `RESET` before anyone goes near.

| Springs | draw | highest `amps` in the draw (`peak_a` in `status`) | shot after `fire` | how far, base on the floor |
|---|---|---|---|---|
| 1 | about 60 s | about 3 | about 20 s, up to two minutes | 1.6 m |
| 2 | about 60 s | about 4 | about 11 s | 3.4 m |
| 3 | about 60 s | about 5 | about 11 s | 4.7 m |

**After 5 shots with springs the motor rests 30 minutes,** yellow plug out, in the shade (calculated, not measured).

These numbers come from the simulation with a guessed motor: write your own beside them. Stop and send them if `peak_a` is
over 7 with three springs, if the motor gets too hot to touch, or if anything creaks. A `FAULT` `OVERCURRENT` "wiper over 8.0 A"
in a draw means something binds or the springs are stronger than planned: do not raise the limit.

### D. Winding in

| Step | Do | You should see |
|---|---|---|
| 1 | after a shot: `{"id":1,"cmd":"set","key":"line_m","val":5}` (your distance along the ground) | `ok` |
| 2 | `{"id":2,"cmd":"creep","slack_m":0.5}` | the line comes in for a second and a half, then the base stops by itself: `CREEP`, `"why":"host silent"`. That is right: only the Jetson, which asks again all the time, keeps it going |
| 3 | `{"id":3,"cmd":"retrieve"}`, walk beside the dart and keep it on its belly | it comes in, slows down for the last 1.5 m, slides into the launcher: `SEATED` |
| 4 | the pull: CALIBRATION.md section 4, before the first tow | |

To pull line out by hand the drum must be free. It is free after a shot. After winding it is locked: `set require_seated false`, then
`{"id":4,"cmd":"jog","dir":1,"ms":800}` frees it. **Once, never a second time:** the first tooth would take the carriage. After it the carriage
must still stand at the front against the soft bumpers. It has moved: no more jog, the launcher counts as loaded, go on with
"When something binds". The drum is still stiff: yellow plug out, a little more grease on the coarse screw and on the ring at its end.
Then `set require_seated true` again.

## When something binds

A draw stops with `STALL` or `OVERCURRENT`, or the 20 A fuse blows. **The launcher is loaded, also half drawn: hands off the hand crank and
the gears.** Near the end of a draw a small turn of the crank lets the carriage go. If anyone has to go near: `stop`, yellow plug out, then the red safety bar in
first, into the window just in front of the yoke. No window is free in front of it: hands off the rail and the springs.

1. Bar out, area clear, dart or dummy in the launcher and tied to the line. `clear`, `cock`. It carries on: `arm`, `fire`, now it is empty.
   (`arm` answers `NOT_SEATED` after a restart: look from 2 m away that the dart is in and tied on, then `cal seated`.)
2. It stops at the same place again: battery out, and empty it by hand as the second building sheet says
   (`base/print_sets/HOW_TO_BUILD_2_motor_side.pdf`, "It is drawn and the motor does not run any more").
3. Only now look for the cause: carriage at the front, battery out, springs off, and the two bits of filament out of the small gear, or
   the motor holds everything. Hand crank on the left end: counter-clockwise turns the launcher, clockwise the winch. Feel for the
   tight spot.
4. Two new bits of plain 1.75 mm filament, **40 mm long**, straight through the small gear. It has three pairs of holes: use the two pairs nearest
   the teeth. Melt one end of each to a head, leave the other end sticking out about 4 mm. Shorter ones disappear inside the gear (it is 33.6 mm
   thick there), and pliers could not get them out again: with a dead motor that is the only way to empty a drawn launcher. Crank off, battery
   in. Do not raise the current limit, never fit a bigger fuse.
