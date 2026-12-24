# GrappStar base station protocol (contract C1)

Firmware `base-3.0.8` (`firmware/base/grappstar_base`), written for the one-motor base (`base/spec/D51.md`, winch D52,
motor drive D53, launcher D54). This file is the contract the Jetson program is written against. Section 10 lists what
changed from `base-2.0.0`.

Nothing here has run on real hardware yet. Every reply and event below comes from the code and its PC simulation
(`test/run_tests.sh`). Numbers marked (params) come from `base/spec/params.py` and change with it.

## The mechanism in one paragraph

One 12 V wiper motor does everything. The driver board (BTS7960) turns it either way; a pair of gears passes the turning
on to the **main shaft**, and every angle in this file is an angle of the main shaft. **FORWARD** (`dir` 1) turns the big
gear through a one-way bearing: it draws the launch carriage back against the springs, and at 431.9 degrees the last
tooth lets the carriage go: that is the shot. **BACKWARD** (`dir` -1) screws a collar into the line drum and winds line
in, while a second one-way bearing holds the big gear where it is. Every change of direction has 36 degrees of play, in
which only the collar moves. The rail is fixed at 34 degrees. **A drawn launcher can only be emptied by a shot.** Three
contacts tell the firmware where things are: `SW_HOME` (carriage at the front), `SW_SEATED` (dart in the launcher,
readable only while the carriage is at the front) and `SW_INDEX` (six bumps on the main gear: the angle count).

## 1. Link

- The ESP32-S3's own USB port (the socket labelled USB, not UART). On the Jetson it shows up as `/dev/ttyACM*`. The baud
  rate does not matter.
- One JSON object per line, UTF-8, at most 256 bytes per line in both directions (the newline not counted). The base
  accepts `\n` or `\r` as the end of a line and ignores empty lines.
- Lines that do not start with `{` (text from the chip's start-up) must be ignored.
- Jetson to base: commands. Base to Jetson: replies, telemetry and events, mixed, each a whole line.
- The reply to a command is written first, then the events it caused. Events wait in a queue of 23 lines; when it is full
  the newest is dropped and `ev_drops` in `status` counts it. Telemetry is never queued. So read the port all the time.
- `HELLO` marks a restart of the base. Everything still waiting for an answer has failed.

## 2. Commands and replies

Every command line gets exactly one reply line, in order:

```
-> {"id":17,"cmd":"cock"}
<- {"id":17,"ok":true}
<- {"id":18,"ok":false,"err":"NOT_SEATED"}
```

- `id` comes back first: a whole number (up to 2^53) or a text. Missing, `null` or true/false gives `"id":null`. A number
  like `1.5` is refused with `BAD_ID` (a `stop` or `estop` with such an id is still carried out). Keep text ids under 24
  bytes: a reply that would pass 256 bytes is rebuilt with only `id` (cut to 23), `ok`, `err` (and `token` for `arm`); if
  even that does not fit: `REPLY_OVERFLOW`. Best: whole numbers that count up.
- Not valid JSON: `BAD_JSON`. Over 256 bytes: `TOO_LONG`. No `cmd`: `NO_CMD`. Unknown: `UNKNOWN_CMD`.
- Unknown keys are ignored, a repeated key takes the last value, nested values are skipped.
- Long actions (`cock`, `fire`, `reel`, `tow`, `retrieve`, `creep`) answer `ok:true` as soon as they START. How they end
  is an event (section 4). `jog` ends without an event when its time is up. A refusal answers `ok:false` and nothing moves.
- Before the motor starts, the base writes "moving" into its flash (about 20 ms), so motion begins a little after the reply.
- While an action runs every other action is refused with `BUSY`. `ping`, `status`, `get`, `set`, `stop`, `estop` and
  `clear` always answer.

### Refusals every motor command can give, in this order

| err | meaning |
|---|---|
| `BAD_ARG` | an argument is missing or out of range |
| `FAULTED` | a fault is latched: look, then `clear` |
| `BUSY` | another action runs |
| `BOOTING` | the first 60 ms after start-up |
| `NO_POWER` | battery under 6 V (USB only) |
| `CURRENT_SENSOR` | the motor stands still but the reading says it draws more than 0.5 A: the current wire is off, or `cal current` was never done (BENCH_TEST part 1 step 4). Without that reading nothing may run |
| `HOLDING` | a tow holds the line (state `HOLD`): `cock`, `arm`, `fire`, `jog` and `creep` are refused; `reel`, `tow`, `retrieve` and `stop` are accepted |

### Command list

| cmd | arguments | what it does |
|---|---|---|
| `ping` | | link check; answers `fw`, `t` (ms since start) |
| `status` | | answers `phase`, `ready`, `cock_known`, `taut`, `seated`, `edges`, `peak_a`, `tension_cal`, `springs`, `fw`, `ev_drops`, and `why` (the fault text) when faulted |
| `stop` | | stops the motor at once. A running action ends with `ABORTED` `why:"stop"`. A held tow lets go of the hold (the gearbox still holds the line). Never refused |
| `estop` | | the same as `stop`, with `why:"estop"` |
| `clear` | | clears a latched fault. `STILL_PRESENT` if the cause is still there |
| `cock` | | draws the launcher in small steps, winding the loose line in after each one; ends with `COCKED` and `READY` |
| `arm` | | answers `token` (six digits) and `valid_ms` (3000). Needs `READY` |
| `fire` | `token` | the shot: `FIRED`, then `RESET`. A wrong token uses the arm up (`BAD_TOKEN`, then `NOT_ARMED`) |
| `reel` | `duty` (0 to 1, default 1), `max_n` (default `limit_n`, at most 50), `until` (`stop`, `tension`, `seated`), `max_s` (5 to 600, only with `seated`) | winds line in |
| `tow` | `max_n`, `duty` | `reel` with `until:"tension"`: pulls up to `max_n` and holds |
| `retrieve` | `duty` (last part, default 0.3), `max_n` (default 20), `max_s` | `reel` with `until:"seated"`: brings the dart home into the launcher |
| `creep` | `slack_m` (0 to 2), `max_n` (at most 12, default 6) | the gentle wind-in while the dart drills |
| `jog` | `dir` (1 or -1), `ms` (default 300, at most 1500) | a short manual move |
| `cal` | `what`: `current`, `free`, `factory`, `rest` (`force`), `seated` | calibration and what a person has seen (section 7) |
| `set`, `get` | `key`, `val` | a setting (section 7) |

### `cock`

From rest it draws the carriage in about 25 steps of 17 degrees (about 10 mm each). After every step the motor runs
backward and winds in the line the step made loose. Close to a minute in all; telemetry `step` counts. `COCKED` and
`READY` come together at the end. If it was stopped half way, `cock` again carries on. Already `READY`: both events at
once, nothing moves. **Treat the launcher as loaded from the moment `cock` is sent.**

| err | when |
|---|---|
| `NOT_SEATED` | at rest and no dart in the launcher (no shot without a dart). Only with rubber bands, `springs` 0: `set require_seated false` |
| `SPRINGS_NEED_DART` | the same with `require_seated` off, but `springs` is 1 or more: an empty shot would break the bumpers |
| `NO_SENSOR` | `SW_HOME` or `SW_SEATED` is not fitted |
| `SWITCH_DISAGREE` | the count and `SW_HOME` do not agree: look at the carriage (`cal rest` if it really is at the front) |

### `arm` and `fire`

| err | when |
|---|---|
| `NOT_COCKED` | not drawn |
| `SWITCH_DISAGREE` | `SW_HOME` is closed although the count says drawn |
| `NOT_READY` | drawn, but the line is not wound in (stopped or faulted): send `cock` again |
| `NOT_TAUT` | only with `require_taut true`: the last take-up never felt the line |
| `NOT_SEATED` | the dart was not seen when the cock started, or that was forgotten by a restart, or a `fire` was stopped so late that it may have flown unseen, or `SW_SEATED` is still closed at the end of the draw (a stuck lever): look at the dart (from 2 m away, or close up with the red safety bar in), then `cal seated` |
| `SPRINGS_NEED_DART` | the same with `require_seated` off, but `springs` is 1 or more: look, then `cal seated` |
| `NOT_ARMED`, `TOKEN_EXPIRED`, `BAD_TOKEN` | only `fire`: no token, older than 3 s, or wrong |

`fire` does not shoot at once: it draws the last 14 degrees to full draw, winds the line tight there, and then runs forward
through the play to the release. **The shot comes about 11 s after the command** (up to 30 s when the count was far off). With one
spring or rubber bands about 20 s, in a stiff mechanism up to two minutes; after 120 s it gives up with a fault. `stop` works until the shot, but not in the very last moment: the shaft
runs out for a few hundredths of a second, so a `stop` less than 0.2 s before the release may come too late and the dart still flies.
The program then shows the fault `SWITCH_DISAGREE` ("SW_HOME closed while cocked"): go and look, `cal rest`, `clear`.

### `reel`, `tow`, `retrieve`

- `duty` below 0.27 is raised to 0.27 (below that the current reading is not good enough).
- `max_n` is the pull at the DART. Over 50 N: `BAD_ARG`.
- **Close-tow cap.** With the dart close, the line turns over the front of the launcher and pushes the carriage back. The
  base lowers `max_n` so that this push stays under what the springs hold. With the present params and three springs
  (by `line_m`, about 0.3 m of the line lies inside the launcher): 11 N with `line_m` unknown, 13 N at 0.5 m, 23 N at 1 m, 31 N at 1.5 m, 40 N from 2.3 m, 50 N from 3.9 m. With two
  springs two thirds of that, with one spring a third: the setting `springs` must be right. `get tow_cap_n` gives the present cap; `LIMIT` then carries `"capped":true`. `retrieve` is not capped (20 N).
- A pull ends at `max_n` when the 200 ms average reaches it, or the raw value stays over it for 30 ms, or it rises so fast
  that it will be there in 60 ms (a stiff line).
- `until:"stop"`: at `max_n` `LIMIT` with `holding:false` and back to `IDLE`. After 240 s: `ABORTED` `why:"timeout"`.
- `until:"tension"` (tow): slow start, faster only while the line is loose. At `max_n`: `LIMIT` with `holding:true`, state
  `HOLD`: motor off, the gearbox holds the line. A `tow` that is already at its limit answers at once with `LIMIT`
  `why:"already at the limit"`; if the line was loosened meanwhile, send `stop`, then `tow`. If the carriage is pushed
  off its place, the tow stops: `why:"carriage pushed off its stop"`.
- `until:"seated"` (retrieve): only with the launcher at rest (`NOT_AT_REST`). Full speed while `line_m` is over 1.5 m, then slow
  until `SW_SEATED` closes (`SEATED`, `line_m` = 0). Over `max_n`: fault `DART_STUCK`. Without `max_s` the time limit
  follows from `line_m` plus 1 m, because `line_m` is an estimate; 600 s when it is not known. 4 m take about 80 s in the simulation.

### `creep`: the gentle wind-in while the dart drills

Why: the drills press harder into the ground when the line pulls a little (2 to 3 N), and the dart slides about 0.1 m
toward the rover while its arms swing down.

- `{"cmd":"creep","slack_m":1.0}` starts it. `slack_m` is how much line may lie loose. The first 60 percent of it come in fast (the
  first 4 cm slowly, in case the line is tight already), then it winds 10 mm every 0.8 s: the rest of `slack_m` and 0.15 m
  more at most. Nobody knows exactly how much is loose, and the base cannot feel a dart that only slides along. So it goes on
  slowly before the line can be tight. If it feels about 3 N earlier, the pulses begin there.
- `{"cmd":"creep"}` without `slack_m` keeps it alive. Without one for 1.5 s it stops (`why:"host silent"`). When it has ended:
  `NOT_RUNNING`; a late keep-alive never starts it again. `slack_m` while it runs: `BUSY`.
- It ends by itself with the event `CREEP`: `length` (all wound), `tension` (two pulses in a row reached `max_n`, or one hard
  pull of twice that or over 3 A), `host silent`, or `carriage off its stop`. `stop` always works.
- Refused `NOT_AT_REST` unless the launcher is empty with the carriage at the front, and `DART_SEATED` while the dart is in the launcher.
- The base cannot feel 3 N well (0.2 to 0.3 A), so length and time are the real limits. **All its numbers are guesses, to be set in
  the yard test** (`kedge/DART_PULLTEST.md`); they stand together in `config.h` under `creep`.

### `jog`

- The motor runs for `ms`, then stops by itself. The same `jog` sent again before that extends it.
- `dir` 1 is allowed only at rest, and only until the first tooth moves the carriage (`ABORTED` `why:"the carriage left its
  stop: use cock"`). Drawn: `WOULD_FIRE`. It needs the dart seated like `cock`.
- `dir` -1 winds line in. It stops at 10 N (`ABORTED` `why:"tension limit"`).

## 3. Telemetry

`{"tel":{...}}` 10 times a second, 20 times while the motor runs. The order of the fields is fixed.

| field | meaning |
|---|---|
| `state` | `IDLE`, `READY` (idle, drawn, line wound in), `COCK`, `FIRE` (also the run back to rest), `REEL`, `TOW`, `RETRIEVE`, `CREEP`, `HOLD`, `JOG`, `FAULT` |
| `phase` | `REST`, `COCKING` (partly drawn), `COCKED`, `FIRING`, `RESETTING` |
| `cock_deg` | how far the big gear is drawn, degrees from rest (stops at 411, with one spring or rubber bands at 394; release at 431.9). `null` when not known. The count may run ahead of the truth (up to about 70 degrees, with one spring or rubber bands 90), never behind |
| `wiper_deg` | main shaft angle, counts on over many turns, FORWARD positive |
| `rpm`, `amps` | main shaft speed (signed) and motor current |
| `line_m` | line out, estimated. `null` after a shot until `line_m` is set or `SEATED` |
| `tension_n` | estimated pull at the dart while line is wound or held, else `null` |
| `sw` | only the CLOSED contacts, value 1: `H` `SW_HOME`, `S` `SW_SEATED`, `I` `SW_INDEX` |
| `fault` | latched fault code or `null` |
| `vbat` | battery volts (about 0 with the battery unplugged; `null` only with `vbat_wired false`) |
| `step` | only in `COCK` and `FIRE`: the number of the present step |

```
{"tel":{"state":"IDLE","phase":"REST","cock_deg":null,"wiper_deg":0,"rpm":0,"amps":0,"line_m":null,"tension_n":null,"sw":{"H":1,"S":1},"fault":null,"vbat":12.4}}
{"tel":{"state":"COCK","phase":"COCKING","cock_deg":149.9,"wiper_deg":124.7,"rpm":0,"amps":0,"line_m":null,"tension_n":null,"sw":{},"fault":null,"vbat":12.4,"step":9}}
{"tel":{"state":"READY","phase":"COCKED","cock_deg":410.4,"wiper_deg":217,"rpm":0,"amps":0,"line_m":null,"tension_n":null,"sw":{"I":1},"fault":null,"vbat":12.3}}
{"tel":{"state":"HOLD","phase":"REST","cock_deg":-25.6,"wiper_deg":-1436.8,"rpm":0,"amps":0,"line_m":3.63,"tension_n":29.4,"sw":{"H":1},"fault":null,"vbat":12.2}}
```

A line that would pass 256 bytes is sent with fewer decimals and without the `null` fields (`"lean":true`), and if that is still
too long as `state`, `phase`, `fault`, `"trunc":true`. The Jetson must accept all three.

## 4. Events

`{"evt":"NAME","t":<ms since start>, ...}` (`HELLO` has no `t`). Ignore unknown events and fields.

| evt | fields | when |
|---|---|---|
| `HELLO` | `fw`, `reset` (`POWERON`, `BROWNOUT`, `PANIC`, `WATCHDOG`, `SOFTWARE`, `USB`, `EXTERNAL`, `DEEPSLEEP`, `OTHER`), `pwm` (false: the motor outputs could not be set up and stay off) | once at start-up |
| `BOOT` | `fw`, `record`, `was_moving` (power was lost during a move), `phase`, `cock_known`, `ready`, `home`, `seated` | 60 ms after start-up (section 9) |
| `COCKED` | `ok`, `cock_deg` (or null), `seated` (the dart was there when the cock started) | drawn |
| `READY` | `ok`, `taut` (the last take-up felt the line), `steps` | right after `COCKED`: ready to `arm` |
| `FIRED` | `cock_deg` (or null), `steps` | the carriage flew to the front: the shot. `line_m` becomes null |
| `RESET` | `ok` | the big gear is back at rest |
| `SEATED` | | the dart is home, `line_m` 0 |
| `LIMIT` | `tension_n`, `max_n`, `why` (`tension limit`, `already at the limit`, `stalled at the limit`, `carriage pushed off its stop`), `capped`, `holding` | a pull reached its limit |
| `CREEP` | `why`, `wound_m`, `tension_n` | the gentle wind-in ended |
| `STALL` | | right after a `FAULT` with code `STALL` |
| `FAULT` | `code`, `why` | a fault latched (section 6) |
| `ABORTED` | `what` (the state that ran, or `HOST`), `why` | an action ended early, also by your own `stop`. The host watchdog sends two: the state with `why:"stop"`, then `what:"HOST"`, `why:"host silent"` |
| `OVERFLOW` | | an event did not fit 256 bytes (should never happen) |

## 5. The shot, step by step

| main shaft degrees from rest | what happens |
|---|---|
| 0 | rest: the gap in the big gear's teeth faces the carriage, `SW_HOME` closed |
| about 13.5 | the first tooth has moved the carriage 4 mm: `SW_HOME` opens and sets the count |
| 13.5 to 411 | the draw: 17 degrees forward, then backward until the line is tight, again and again. The last 70 degrees slowly |
| 411 | `COCKED`, `READY` (97 percent of the draw). With `springs` 1 or 0 one step earlier, at 394 |
| 424.8 to 431.9 | `fire`: full draw. The carriage stands on the flat top of the last tooth, the motor current falls: that is how the firmware knows it is there. Here it winds the line tight once more |
| 431.9 | the last tooth lets go: the shot. `SW_HOME` closes and sets the count again |
| 528.8 | the motor stops 25 degrees before the next rest |

How the angle is known: the six bumps under `SW_INDEX` give two edges each, between them a model of the motor runs. In every
step the firmware also feels in the motor current when the springs begin to pull, so the play does not add up. All errors go
one way: the count runs ahead, so a draw ends early and never late. With one spring or rubber bands (`springs` 1 or 0) the pull
is too small to feel: the firmware then counts with more margin, stops the draw earlier, and `fire` goes on in steps until `SW_HOME`
says that the carriage flew.

## 6. Faults and safety

### What the firmware never does

- No shot without: a dart seen at the start of the cock, `READY`, a fresh token, and `fire`. No other command can go past the
  cock stop. A `jog` never draws the launcher more than a little: forward jogs end in a fault when the big gear has turned 60 degrees in all
  and `SW_HOME` has never opened (the contact may be stuck: look before you touch).
- `SW_HOME` closed for 0.1 s while the count says drawn: fault, the count is trusted. The spring cannot let go by itself,
  so the contact is lying.
- `SW_HOME` closing in a `fire` before the count has reached full draw: fault, no `FIRED`. And if the motor still pulls after a "shot", there was none
  (the contact lied): the launcher counts as still drawn. `FIRED` alone proves nothing: only `RESET` with `"ok":true` says that it is empty.
- `SW_HOME` opening while the motor should only wind line in: fault "motor wires?". The two motor wires are swapped and it was drawing the launcher.
- A line that is not perfect but has the word stop in it (`STOP`, a missing bracket, curly quotes, two lines glued together) stops all the same. The answer
  is still an error.
- Host watchdog: with `host_timeout_s` above 0, no line from the Jetson for that long while the motor runs means stop.
  The Jetson program always sets it to 2.5 s.
- If the part of the program that reads the USB port hangs for 2.5 s, the motor stops. If the control loop hangs for 0.6 s
  or the program crashes, the motor is switched off first and then the board restarts.

### Current limits

| state | limit (30 ms over it, ignored for 50 ms after a start) |
|---|---|
| `COCK`, `FIRE` | `cock_trip_a` 8.0 A (params) |
| take-ups | 3.0 A means "tight", not a fault |
| `REEL`, run back to rest | `trip_a` 5.0 A |
| `TOW` | `tow_trip_a` 6.5 A as a 200 ms average (the pull limit comes first) |
| last part of `RETRIEVE` | 1 A more than `max_n` needs, at least 3 A |
| `JOG` backward | 3.0 A |
| always | 17 A |

### Fault codes

| code | why (texts) |
|---|---|
| `STALL` | "wiper stalled" |
| `OVERCURRENT` | "wiper over 8.0 A", "wiper over 6.5 A (200 ms average)" |
| `CURRENT_SENSOR` | "motor on but no current: check its wires" |
| `ANGLE_SENSOR` | "SW_INDEX edge overdue (index cam or contact)", "SW_INDEX contact chattering" |
| `SWITCH_DISAGREE` | "SW_HOME closed while cocking: look first", "SW_HOME closed while cocked", "SW_HOME contact chattering", "SW_HOME opened at the wrong angle", "spring felt, SW_HOME still closed (or cal free)", "SW_HOME closed but the spring still pulls", "SW_HOME closed but the saved state is cocked" |
| `BROWNOUT` | "battery sagged under load" (under `vbat_low` for 0.3 s while the motor runs) |
| `BAD_STATE` | "carriage not drawn (SW_HOME still closed): rack not engaged", "no spring felt: wire, pin, gear, or set springs", "line stays loose: cal free, or line caught", "cocking made no progress", "cocking took too long", "no release seen (SW_HOME did not close)", "fire cycle took too long", "SW_HOME opened while resetting", "reset ended with the carriage off its stop", "cannot write to flash: position not safe" |
| `DART_STUCK` | "final approach: tension over 20 N", "final approach: no SW_SEATED in N s" |

"line stays loose" means: a step of the draw made line loose, the take-up after it felt a pull before that line can have been wound
in, and this added up to more than 20 mm. Either the line hangs somewhere, or something in the mechanism rubs so much that the motor's
current looks like a tight line. Look at the line, then `clear`. If it is free: `cal free` (CALIBRATION.md section 3b), then `cock`.

A fault stops the motor at once and uses up the token. What the launcher is afterwards follows from the contacts and the count:
when in doubt it counts as drawn with the angle unknown. Then `cock` only winds the line in, it never draws further, and the
way out is a shot. Look, `clear`, repeat the action.

After "no release seen" or "fire cycle took too long" the base no longer believes that a dart is in the launcher: `arm` answers
`NOT_SEATED`. **Go and look.** Has it flown, with the carriage at the front: `cal rest`, `clear`, and repair the contact on the right-hand lever.
Is the line between drum and rail **hard like a guitar string**, with the sled about 20 cm back: the sled hangs on it (jammed collar). Then **no command helps**, and
`clear`, `cock` would even answer `COCKED`, `READY`: keep away, the line has to be cut (section 13 of the build guide, `docs/build/GrappStar_Build_Guide.pdf`). Is the line soft, and it is
still drawn with the dart in it: `clear`, `cock`, `cal seated`, then `arm` and `fire`. The Jetson's console refuses all of them until somebody has typed what they saw.

A `stop` in the first half second after a real shot also ends in doubt (with one spring or rubber bands until the big gear is back at rest): fault `SWITCH_DISAGREE`, look, `cal rest`, `clear`.

## 7. Calibration and settings

The pull is worked out from the motor current:

```
T_dart = k_n_per_a x (27 / r_pack) x (I - free_a) + tension_offset_n
```

`r_pack` is the radius of the line on the drum: 20 mm empty, 27 mm with all 9 m. With `line_m` unknown the empty drum counts (the
highest estimate: a pull stops early). `get k_now` gives `k_n_per_a x 27 / r_pack` at the present fill.

Settings (`set` / `get`). Those set on the bench are kept in flash, all others follow the firmware. The motor numbers are refused
with `BUSY` while the motor runs or a tow holds. An unknown key gives `BAD_KEY`, a value outside its range `OUT_OF_RANGE`.

| key | default | range | meaning |
|---|---|---|---|
| `springs` | 3 | 0, 1, 2, 3 | how many launch springs are fitted (0 = rubber bands). With 1 or more no shot goes without a dart. Only at rest (`NOT_AT_REST`). Set it before the first cock and after every change |
| `k_n_per_a` | 16.6 (params) | 0.1 to 200 | newtons per amp at the full drum. Setting it or the offset marks the pull as calibrated (`tension_cal`) |
| `tension_offset_n` | -1.5 (params) | -50 to 50 | offset of that law |
| `free_a` | 1.5 (params) | 0 to 10 | current of the motor running free, in the assembled base. Counts at once, no restart |
| `amps_per_volt` | 12.5 | 1 to 200 | scale of the driver board's current output |
| `offset_a` | 0 | 0 to 5 | its zero |
| `limit_n` | 40 | 1 to 50 | default `max_n` |
| `line_m` | | 0 to 100 | line out |
| `trip_a`, `cock_trip_a`, `tow_trip_a` | 5, 8, 6.5 | 3 to 19 | current limits |
| `vbat_low` | 9.9 | 6 to 12 | low battery under load |
| `cock_stop_deg` | 411 | 300 to 419.8 | where the draw stops |
| `takeup_n` | 5.0 (params) | 0.5 to 15 | "the line is tight" in the take-ups |
| `host_timeout_s` | 0 | 0 to 600 | host watchdog (0 = off; not kept) |
| `require_seated` | true | | `cock`, `arm` and a forward `jog` need the dart (not kept). `false` lets `cock` and `arm` go without one only with `springs` 0 |
| `require_taut` | false | | `arm` needs a take-up that felt the line (not kept) |
| `vbat_wired` | true | | the battery divider is fitted (not kept) |

Only `get`: `fw`, `params`, `tension_cal`, `rail_deg`, `k_now`, `tow_cap_n`.

| `cal` what | does |
|---|---|
| `current` | motor stopped: the present reading becomes zero amps |
| `free` | while line is wound in without a load (at least 0.8 s): the present current becomes `free_a`, at once. Do it in the assembled base before the first `cock` (CALIBRATION.md section 3b) |
| `factory` | all bench settings back to the firmware's own |
| `rest` | a person has seen that the launcher is empty and the carriage at the front. `SWITCH_DISAGREE` if `SW_HOME` is open (`"force":true` when that contact is known to be broken) |
| `seated` | a person has seen the dart in the drawn launcher, tied on |

CALIBRATION.md goes through them one by one.

## 8. A mission

```
-> cock                       <- COCKED {seated:true}, READY           about a minute
-> arm                        <- token
-> fire {token}               <- FIRED, RESET                          the shot after about 10 s
-> set line_m 6.2             (where the dart landed)
   (the dart rights itself; when it says "deploy + drills":)
-> creep slack_m 1.0; creep, creep, ...   <- CREEP {why}
   (the dart says it is anchored)
-> tow max_n 15               <- LIMIT {holding:true}                  the check pull
-> stop; tow max_n 40         <- LIMIT {holding:true}                  each tow round
-> stop                       <- ABORTED {what:HOLD}
   (the dart releases)
-> retrieve                   <- SEATED
```

## 9. Power loss

The gearbox and the one-way bearing hold everything where it stopped. The base writes "moving" into flash before every move and the
final position after it. After a start it never moves by itself; `BOOT` says what is known:

| what it finds | what it reports |
|---|---|
| `SW_HOME` closed | `REST` |
| `SW_HOME` closed, but the record says drawn | the drawn state is kept, fault `SWITCH_DISAGREE`: look at the carriage. Really at the front: `cal rest`, then `clear`. Drawn: repair the contact, `clear` |
| `SW_HOME` open, stopped properly before | `COCKING` or `COCKED` as before, nothing lost |
| `SW_HOME` open, power lost during a move, or no record | `COCKED`, angle unknown, dart not confirmed |

In the last case the only way out is a shot: `cock` (winds the line in), look at the dart, `cal seated`, point the launcher at a free
area with the line tied on, `arm`, `fire`. It may take up to two minutes until the shot.

## 10. Changes

`base-3.0.8`: eleven weak places closed that an independent reviewer found with a second model of the machine (`docs/review/firmware_base.md`, tests in
`docs/review/firmware_base_tests`). All of them need a broken contact, a loose wire, swapped motor wires or a typing mistake. A sticky or stuck `SW_HOME` no longer
leads to a shot in a `cock` or by jogs; no `RESET ok` while the launcher is still drawn; after a `fire` that was stopped at full draw somebody must look
(`cal seated`) before the next one; no second draw after a shot that was not seen; swapped motor wires stop the machine at once; any hurried "stop" stops;
a wrong zero of the current reading over 0.5 A lets nothing run; `clear` really clears "SW_INDEX edge overdue"; `SW_SEATED` that never opened since the last shot
does not count as a dart. Still open: `SW_HOME` and `SW_SEATED` plugged in the wrong way round are not noticed before the first shot, so test each lever by hand.

`base-3.0.7`: the numbers of the springs corrected to the maker's (4.0 N + 0.114 N for each mm, was 7.0 and 0.125): 4.8 m instead of 5.8 m, 5.0 A at the end of a
draw instead of 5.6 A, and a lower pull limit while the dart is close: with two springs 27 N at 2 m and 35 N at 4 m. With three springs it is now half as much
again (before, the third spring was not counted). The setting `springs` must therefore say how many are really fitted.

`base-3.0.6`: both enable pins of the motor driver go low half a second after the motor was switched off, so a driver input that sticks cannot turn
the motor at rest. The numbers for the 9 m of line that go on the drum (it was counted full, 12 m): `k_n_per_a` 16.6 at radius 27 (was 15.4 at 29).
That is the same pull for the same current and the same line on the drum. A `k_n_per_a` you calibrated yourself with an older version: multiply it by 1.074.

`base-3.0.5`: a contact at the front that flickers shut during `fire`, followed by `stop`, could make the base believe the drawn launcher was at rest, and the
next `cock` fired it. After a shot that the base could not see, a second `fire` with an empty launcher was possible. Both are closed. A hang or a crash
now switches the motor off at once and not only after the restart. Replies wait at most 50 ms for a host that does not read. `cal factory` only at rest.

`base-3.0.4`: a `stop` just before the first tooth takes the carriage no longer blocks the next `cock` (it was refused with `SWITCH_DISAGREE`). New
angles for the launcher D59: `SW_HOME` opens at 13.5 degrees (was 9), release at 431.9 (was 432.7).

`base-3.0.3`: same program, new number for the pull: `k_n_per_a` 15.4 (was 18.9, which counted too little friction in the three gears).

`base-3.0.2`: with `springs` 1 or more a shot always needs a dart, also with `require_seated` off (new refusal `SPRINGS_NEED_DART`). A `SW_SEATED`
that is still closed at the end of the draw is stuck and no longer counts as a dart. `seated` in `status` is the reading of the draw while drawn.
A mechanism that rubs so hard that the base cannot tell it from a tight line now always ends in the fault "line stays loose", never in `READY`
with loose line.

`base-3.0.1`: works in a stiffer mechanism. The friction of the assembled base is learned in every run and by `cal free`, which now counts at
once; loose line is never carried on to the shot (new fault "line stays loose"); the real width of the cam's bumps is learned while line is wound
in; a chattering `SW_INDEX` wire at rest no longer moves the angle; a tow on a line that is already pulled harder ends at once. With `springs` 1 or 0 the draw stops one step earlier (394).

From `base-2.0.0` to `base-3.0.0`:

- The cock runs in small steps with a take-up after each; the separate state `TAKE_UP`, the key `takeup_m`, the refusal and status
  field `NEAR_RELEASE` / `near_release`, and `by`, `wound_m`, `tension_n` in `READY` are gone. New: `step` in telemetry, `steps` in `READY` and `FIRED`.
- `fire` answers at once but shoots about 10 s later.
- New: `creep`, state and event `CREEP`; `springs`; refusal and fault `CURRENT_SENSOR`; refusals `DART_SEATED`, `NOT_RUNNING`.
- `cock_stop_deg` 411, `cock_trip_a` 8, 9 m of line on a drum of 20 to 27 mm.
- Bench settings that were never set follow the firmware's params, also after an update.
