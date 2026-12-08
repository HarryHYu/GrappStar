# GrappStar base station protocol (contract C1)

Firmware `base-2.0.0` (`firmware/base/grappstar_base`), the D51 fire-and-reel MVP (`base/spec/D51.md`, params
`1.6.0-D51` as built into `params_gen.h`). This file is the contract the Jetson implements against. Section 10 lists
what changed from the D50 drum firmware (`base-1.3.1`, kept in git history only: tag `archive/d50-final`).

Nothing here has run on real hardware. Every reply and event below comes from the code and the PC simulation
(`test/run_tests.sh`).

## The mechanism in one paragraph

One 12 V wiper motor (BTS7960 driver) does everything. FORWARD (`dir` 1, RPWM) turns the big gear through one-way
clutch #1: it draws the launch carriage back to the cock stop (395 wiper deg from rest), and later runs on to the
release (432.7) and resets to rest (one big gear turn is 553.8 wiper deg). BACKWARD (`dir` -1, LPWM) turns the spincast
rotor (geared 1.25 times the wiper through a bevel pair: the spincast reel sits in line behind the rail, D51g): its
pickup pin comes out and winds line onto the stationary spool, while the backstop
(one-way clutch #2) holds the big gear, so a cocked launcher stays cocked. The rail is fixed at 34 deg. There is no
de-cock: a cocked launcher is only emptied by a shot. Three contacts tell the firmware where things are: `SW_HOME`
(carriage on its front stop), `SW_SEATED` (dart in the carriage, readable only with the carriage home) and `SW_INDEX`
(a 6-land cam on the wiper shaft: the angle count).

## 1. Link

- The ESP32-S3 DevKitC-1 native USB port (USB CDC, the port labelled USB). On the Jetson it shows up as `/dev/ttyACM*`.
  The baud rate is ignored.
- Newline-terminated JSON objects, UTF-8, no spaces added by the base. At most 256 bytes per line in both directions
  (the newline not counted). The base accepts `\n` or `\r` as the end of a line and ignores empty lines.
- Lines that do not start with `{` (ROM boot text after a reset) must be ignored by the Jetson. Resync on the next
  line that parses.
- Jetson to base: one command object per line. Base to Jetson: replies, telemetry and events, interleaved, each a
  whole line (the base never writes half a line).
- Output buffering: the reply to a command is written first, then any events it raised. Events wait in a queue of
  23 lines; when it is full the newest event is dropped and `status` field `ev_drops` counts it. Telemetry is never
  queued: a telemetry line that does not fit the USB buffer is dropped. So read the port continuously.
- `HELLO` (section 4) marks a restart of the base. Anything pending on the old session failed.

## 2. Commands and replies

Every command line gets exactly one reply line, in order:

```
-> {"id":17,"cmd":"cock"}
<- {"id":17,"ok":true}
<- {"id":18,"ok":false,"err":"NOT_SEATED"}
```

- `id`: echoed first. An integer (echoed as an integer, up to 2^53) or a string. Missing, `null` or a boolean gives
  `"id":null`. A number that is not an exact integer (`1.5`) is refused with
  `{"id":null,"ok":false,"err":"BAD_ID"}` (a `stop` or `estop` with such an id is still carried out). Keep string ids
  under 24 bytes: a reply that would pass 256 bytes is rebuilt with only `id` (cut to 23), `ok`, `err` (and `token`
  for `arm`); if even that does not fit: `{"id":null,"ok":false,"err":"REPLY_OVERFLOW"}`. Use unique increasing
  integers.
- Field order in a reply: `id`, then `val` from `get`, then `ok`, then `err` or the extra fields.
- Not valid JSON: `BAD_JSON`. Over 256 bytes: `TOO_LONG`. No `cmd`: `NO_CMD`. Unknown `cmd`: `UNKNOWN_CMD` (also every
  D50 command: `mode`, `aim`, `wrap`, `unwrap`, `tidy`, `decock`).
- Unknown keys are ignored, a repeated key takes the last value, nested values are skipped.
- Long actions (`cock`, `fire`, `reel`, `tow`, `retrieve`) reply `ok:true` as soon as they START. Completion is an
  event (section 4). `jog` ends silently when its time runs out (watch `state`). A refusal replies `ok:false` with
  `err` and nothing moves.
- Before the motor starts the base writes a "moving" record to flash (about 20 ms): motion begins slightly after the
  reply.
- While an action runs, every other action is refused with `BUSY`. `ping`, `status`, `get`, `set`, `stop`, `estop` and
  `clear` always answer (`set` and `cal` only after the first 60 ms: `BOOTING`).

### Common refusals

Checked by every action that moves the motor, in this order, after the argument checks (`BAD_ARG`):

| err | meaning |
|---|---|
| `FAULTED` | a fault is latched: `clear` first |
| `BUSY` | another action runs |
| `BOOTING` | the first 60 ms after start-up (the contacts are still settling) |
| `NO_POWER` | battery under 6 V (USB only) |
| `HOLDING` | a tow holds the line (state `HOLD`): `cock`, `arm`, `fire` and `jog` are refused; `reel`, `tow`, `retrieve` and `stop` are accepted |

### Command list

| cmd | arguments | reply extras | what it does |
|---|---|---|---|
| `ping` | | `fw`, `t` | link check |
| `status` | | `phase`, `ready`, `cock_known`, `taut`, `near_release`, `seated`, `edges`, `peak_a`, `tension_cal`, `fw`, `ev_drops`; `why` (fault text, cut to 32) when faulted | the launcher and the latch state |
| `stop` | | | stops the motor at once. A running action ends with `ABORTED` `why:"stop"`. A held tow lets go of the hold (the worm still holds the line). Never refused |
| `estop` | | | the same as `stop` (D51 has nothing to park), `why:"estop"` |
| `clear` | | | clears a latched fault. `STILL_PRESENT` if the cause is still there (a lying contact, a low battery) |
| `cock` | | | from rest: draws the carriage to the cock stop (`COCKED`), then the take-up winds the cock slack in (`READY`). Already drawn: only what is missing (the rest of the draw, or the take-up). Already `READY`: `COCKED` and `READY` at once. Refusals below |
| `arm` | | `token` (six digits), `valid_ms` (3000) | the fire token. Needs `READY` |
| `fire` | `token` (number or numeric string) | | runs on from the cock stop to the release (`FIRED`), then resets to rest (`RESET`). A wrong token burns the arm (`BAD_TOKEN`, then `NOT_ARMED`) |
| `reel` | `duty` (0 to 1, default 1), `max_n` (N at the dart, default `limit_n`, at most 50), `until` (`stop`, `tension`, `seated`), `max_s` (5 to 600, `seated` only) | | winds line in (BACKWARD). Details below |
| `tow` | `max_n`, `duty` | | `reel` with `until:"tension"`: holds at `max_n` (`LIMIT` `holding:true`, state `HOLD`) |
| `retrieve` | `duty` (approach duty, default 0.3), `max_n` (default 20), `max_s` | | `reel` with `until:"seated"`: full duty down to 1.5 m of line, then the approach duty until `SW_SEATED` closes (`SEATED`) |
| `jog` | `dir` (1 or -1), `ms` (default 300, at most 1500), `motor` (only `"wiper"`) | | deadman move. Details below |
| `cal` | `what`: `current`, `free`, `factory`, `rest` (`force`), `seated` | | bench calibration and operator confirmations (section 7) |
| `set` | `key`, `val` | | a setting (section 7) |
| `get` | `key` | `val` | a setting, or `fw`, `params`, `require_seated`, `require_taut`, `vbat_wired`, `tension_cal`, `rail_deg`, `k_now`, `tow_cap_n` |

`cock` refusals (after the common ones):

| err | when |
|---|---|
| `NOT_SEATED` | at rest without `SW_SEATED` closed (no dry fire). Bench only: `set require_seated false` |
| `HOLDING` | a tow holds the line: `stop` first |
| `NO_SENSOR` | `SW_HOME` (or `SW_SEATED` with `require_seated`) not fitted |
| `SWITCH_DISAGREE` | the count says drawn but `SW_HOME` reads home: check by eye (`cal rest` if it really is at rest) |

`arm` and `fire` refusals (after the common ones):

| err | when |
|---|---|
| `NOT_COCKED` | not drawn |
| `SWITCH_DISAGREE` | `SW_HOME` closed while the count says cocked |
| `NOT_READY` | cocked but the take-up has not run (stopped or faulted): send `cock` again |
| `NOT_TAUT` | only with the bench option `require_taut true`: the take-up never felt `takeup_n` |
| `NOT_SEATED` | the dart was not seen in the carriage when the cock started (or the reading was lost by a restart while drawn): look, then `cal seated` |
| `NOT_ARMED`, `TOKEN_EXPIRED`, `BAD_TOKEN` | `fire` only: no token, older than 3 s, or wrong |

#### `reel` in detail

- `duty` below 0.27 is raised to 0.27 (the current reading needs it).
- `max_n` is the tension at the DART. Over 50 N is refused `BAD_ARG`. `max_n` 0 or below: `BAD_ARG`.
- The close-tow cap (D51g, params `tension.tow_cap_m`): with the dart ahead and below, the line turns over the lip
  roller and pushes the carriage back by T (1 - cos a), a = the rail angle plus the line's angle down to the dart. The
  closer the dart, the bigger the push. At 40 N the carriage stays on its stop only with the dart beyond 1.6 m, at 50 N
  beyond 2.4 m (params). The firmware fits that geometry to the two points and lowers `max_n` of a `tow` or a reel in
  to the cap for the dart distance, estimated as `line_m` minus 0.3 m (the line inside the base); the cap follows
  `line_m` down while the line comes in. `line_m` unknown: the dart counts as at the lip (about 10 N). With the
  params of `1.6.0-D51`: about 13 N at 0.5 m of line out, 23 N at 1 m, 40 N at 1.9 m, 50 N from 2.7 m. `get tow_cap_n`
  gives the cap now; a capped pull's `LIMIT` carries `"capped":true` and the capped `max_n`. `retrieve` is not capped
  (its approach limit is 20 N).
- The tension estimate (section 7) is averaged over 200 ms. A pull stops at `max_n` when the average reaches it, or the
  raw estimate stays at or over it for 30 ms, or the raw estimate plus its rise rate times 60 ms reaches it (a stiff
  line). The duty tapers over the last 30 percent of `max_n`.
- `until:"stop"` (reel in): `LIMIT` `holding:false` at `max_n`, state back to `IDLE`. Ends with `stop`, or `ABORTED`
  `why:"timeout"` after 240 s.
- `until:"tension"` (the tow): starts at the minimum duty and speeds up only while the line is still slack (under
  25 percent of `max_n`). At `max_n`: `LIMIT` `holding:true`, state `HOLD` (the worm holds the line, the motor is off).
  A `tow` sent again while holding at the limit answers at once with `LIMIT` `why:"already at the limit"`. After the
  rover makes slack, send `stop`, then `tow` again (a held estimate stays at the limit otherwise). While the launcher is
  at rest, `SW_HOME` opening during a tow (the lip push beat the spring preload anyway) stops it: `LIMIT`
  `why:"carriage pushed off its stop"`, holding.
- `until:"seated"` (retrieve): needs the launcher at rest with `SW_HOME` closed (`NOT_AT_REST` otherwise; the dart flies
  tail first back into the carriage only at HOME). Already seated: `SEATED` at once. Full duty while `line_m` is over
  1.5 m, then the approach duty. Over `max_n` (default 20 N): `FAULT` `DART_STUCK` "final approach: tension over 20 N".
  No `SW_SEATED` within `max_s`: `FAULT` `DART_STUCK` "final approach: no SW_SEATED in N s". Without `max_s` the limit is
  the longer of 20 s and 10 s plus 1.5 times the time at the slowest line speed (v = 0.13 x duty - 0.01 m/s, at least
  0.02) for the line above 1.5 m at full duty and the last 1.5 m at the approach duty; 600 s with `line_m` unknown.
- `NEAR_RELEASE`: refused while drawn close to the release (a fire run that was stopped): a backward run would push the
  pickup pin out, and the pin must be in at the shot. Fire, or stop and `cock` again.

#### `jog` in detail

- Deadman: the motor runs for `ms`, then stops by itself. Sending the same `jog` again before it ends extends it.
- `dir` 1 (FORWARD) turns the big gear: allowed only at rest (from rest toward the first tooth) and while cocking short
  of the cock stop. It stops by itself 15 deg before the cock stop (`ABORTED` `why:"would pass the cock stop"`).
  Refused `WOULD_FIRE` when cocked, firing, or cocking with the count unknown. At rest it needs the dart seated like
  `cock` (`NOT_SEATED`).
- `dir` -1 (BACKWARD) winds the reel (line in). It stops by itself at 10 N (`ABORTED` `why:"tension limit"`).
  `NEAR_RELEASE` as for `reel`.

## 3. Telemetry

`{"tel":{...}}` at 10 Hz, 20 Hz while the motor runs. Field order is fixed as below.

| field | type | meaning |
|---|---|---|
| `state` | string | `IDLE`, `READY` (idle, cocked and taken up), `COCK`, `TAKE_UP`, `FIRE` (also the reset), `REEL`, `TOW`, `RETRIEVE`, `HOLD`, `JOG`, `FAULT` |
| `phase` | string | `REST`, `COCKING` (partly drawn), `COCKED`, `FIRING`, `RESETTING` |
| `cock_deg` | number \| null | big gear angle, wiper deg forward from rest (cock stop 395, release 432.7). Null while the count is unknown (a fresh build before its first draw, a restart while drawn). The count only errs ahead of the truth (up to about 36 deg) |
| `wiper_deg` | number | wiper angle from the index cam, multi-turn, FORWARD positive |
| `rpm` | number | wiper rpm, signed (measured between cam edges, else the nominal speed at the duty) |
| `amps` | number | wiper current (A) |
| `line_m` | number \| null | line out estimate: counts down while the reel winds. Null after a shot until `set line_m` or `SEATED`, and after a start-up without a saved record |
| `tension_n` | number \| null | the tension estimate at the dart while the reel winds or holds (`TAKE_UP`, `REEL`, `TOW`, `HOLD`, `RETRIEVE`, backward `JOG`); null otherwise. There is no load cell in D51 |
| `sw` | object | CLOSED contacts only, value 1 (absent = open): `H` `SW_HOME` (carriage on its front stop), `S` `SW_SEATED` (dart tail on the pusher; open whenever the carriage is drawn, seated or not), `I` `SW_INDEX` (on a cam land) |
| `fault` | string \| null | latched fault code (section 6) |
| `vbat` | number \| null | battery volts. About 0 with the battery unplugged. Null only when `vbat_wired` is false |

Examples (simulation: at rest with the dart in, ready to fire, holding a tow):

```
{"tel":{"state":"IDLE","phase":"REST","cock_deg":null,"wiper_deg":0,"rpm":0,"amps":0,"line_m":0,"tension_n":null,"sw":{"H":1,"S":1},"fault":null,"vbat":12.4}}
{"tel":{"state":"READY","phase":"COCKED","cock_deg":394.5,"wiper_deg":289.6,"rpm":0,"amps":0,"line_m":0,"tension_n":null,"sw":{"I":1},"fault":null,"vbat":12.4}}
{"tel":{"state":"HOLD","phase":"REST","cock_deg":-14.2,"wiper_deg":-1499.5,"rpm":0,"amps":0,"line_m":3.15,"tension_n":30.4,"sw":{"H":1},"fault":null,"vbat":12.4}}
```

Line length forms: normal (every field, unknown as `null`); lean (if the normal line passes 256 bytes: one decimal less,
null fields left out, `"lean":true` at the end; an absent field means null); truncated (`state`, `phase`, `fault`,
`"trunc":true`). The Jetson must accept all three.

## 4. Events

`{"evt":"NAME","t":<ms since boot>, ...}` (`HELLO` has no `t`). Ignore unknown events and unknown fields.

| evt | fields | when |
|---|---|---|
| `HELLO` | `fw` (`base-2.0.0`), `reset` (`POWERON`, `BROWNOUT`, `PANIC`, `WATCHDOG`, `SOFTWARE`, `USB`, `EXTERNAL`, `DEEPSLEEP`, `OTHER`), `pwm` (false: a PWM pin failed and the bridge stays disabled: do not run) | once at start-up. Treat it as a new session |
| `BOOT` | `fw`, `record` (a saved state was found), `was_moving` (power was lost mid-motion), `phase`, `cock_known`, `ready`, `home`, `seated` | 60 ms after start-up, once the contacts settled (section 9) |
| `COCKED` | `ok`, `cock_deg` (null when unknown), `seated` (the dart was seen in the carriage at the cock) | drawn to the cock stop (or already drawn) |
| `READY` | `ok`, `taut` (the take-up felt `takeup_n`), `tension_n`; after a take-up run also `by` (`length` or `tension`) and `wound_m` | the take-up ended (or at once when already taken up). Fire only from `READY` |
| `FIRED` | `cock_deg` (where the release was seen; null when the count was unknown) | `SW_HOME` closed during `fire`: the carriage was released. `line_m` becomes null |
| `RESET` | `ok` | the big gear is back at rest after a shot |
| `SEATED` | | `SW_SEATED` closed during `retrieve` (`line_m` set to 0), or at once when already seated |
| `LIMIT` | `tension_n`, `max_n`, `why` (`tension limit`, `already at the limit`, `carriage pushed off its stop`), `capped` (only when the close-tow cap lowered `max_n`), `holding` | a reel reached `max_n` (holding for a tow) |
| `STALL` | | the wiper stalled (right after the `FAULT` with code `STALL`) |
| `FAULT` | `code`, `why` | a fault latched (section 6) |
| `ABORTED` | `what` (the state that was running, or `HOST`), `why` (`stop`, `estop`, `timeout`, `would pass the cock stop`, `tension limit`, `host silent`) | an action ended without completing. A `stop` you sent yourself also gives one. The host watchdog sends two: the stopped state with `why:"stop"`, then `what:"HOST"` |
| `OVERFLOW` | (no `t`) | an event did not fit 256 bytes (should never happen) |

Example (simulation): `cock` from rest: reply `{"id":2,"ok":true}`, about 6 s later
`{"evt":"COCKED","t":6445,"ok":true,"cock_deg":394.5,"seated":true}`, about 6 s after that
`{"evt":"READY","t":12025,"ok":true,"taut":true,"tension_n":3.1,"by":"tension","wound_m":0.243}`.

## 5. The shot cycle and the take-up

Wiper deg forward from rest (params D51, the launch train of `base/spec/D51.md`):

| angle | what happens |
|---|---|
| 0 | rest: the big gear tooth gap faces the rack, the carriage is on its front stop (`SW_HOME` closed) |
| 9 | the first tooth takes the rack: the carriage starts back, `SW_HOME` opens. The count is re-zeroed here |
| 335 to 395 | the last 60 deg of the draw at slow duty (140 of 255) |
| 395 | the cock stop (`cock_stop_deg`, at most 30 deg short of the release) |
| 432.7 | the relieved last tooth lets the rack go: the carriage flies forward and closes `SW_HOME` (the shot). The count is re-zeroed here too |
| 528.8 | the reset stops here (25 deg before the next rest: never into the next draw) |
| 553.8 | one big gear turn: the next rest |

The take-up (D51.md state 3): the draw takes the dart back with the carriage, so about 0.241 m of line lies loose
between the reel eye and the dart tail. After the cock stop the wiper runs BACKWARD at 30 percent: the backstop holds
the big gear and the rotor winds the loose line in. The main stop is the wound length: `takeup_m` (0.26 m, about 1.3
wiper turns with a full spool) of line counted from the end of the cock, from the index count and the spool radius
(the full spool while the dart is seated). It stops earlier if the tension estimate reaches `takeup_n` (3 N): 3 N is
only about 0.2 A above free running, so the current is a poor main signal. A stopped take-up carries on where it was
at the next `cock`.

The fire run starts from the cock stop, so the pickup pin is pulled in (22.4 deg of forward travel) long before the
release.

The angle count: `SW_INDEX` reads 6 lands per wiper turn (24 deg closed, 36 deg open). Both edges of a land are
references. Between edges the count runs on a motor model (duty, battery voltage, current). A missing edge while
driving (cam or contact broken) is `FAULT` `ANGLE_SENSOR`, or `STALL` if the current says the shaft stopped. The two
`SW_HOME` edges re-zero the count, resolved at the next cam edge so the count can only run ahead of the truth: the
launcher then stops early, never late.

## 6. Faults and safety

### Interlocks (as the firmware applies them)

- No dry fire: `cock` needs `SW_SEATED` closed at rest; the reading is latched for the draw (`SW_SEATED` cannot read a
  drawn carriage). If `SW_SEATED` opens well before `SW_HOME` in the first part of a cock (the dart taken out at the
  command), the latch is cleared and `arm` says `NOT_SEATED`.
- Fire only from `READY` (cocked and taken up) with a fresh token from `arm`.
- Never forward by jog past the cock stop, and never forward at all from `COCKED`.
- No backward run close to the release (`NEAR_RELEASE`).
- `SW_HOME` closed for 100 ms while the count says drawn (and no fire runs): `FAULT` `SWITCH_DISAGREE` "SW_HOME closed
  while cocked". The spring cannot let go by itself (worm and backstop), so the contact is lying: trust the count.
- A chattering `SW_HOME` at the start of a cock faults before its edge can set the count.
- The tow cap at the dart is 50 N, lower with the dart close (the close-tow cap, section 2); the tow stops if the
  carriage is pushed off its stop anyway.
- Host watchdog: with `host_timeout_s` above 0, no line from the Jetson for that long while the motor runs is `stop`
  plus `ABORTED` `what:"HOST"`.

### Current protection (D8, D33)

| state | trip (30 ms over, ignored for 50 ms after a start) |
|---|---|
| `COCK`, `FIRE` | `cock_trip_a` 6.5 A |
| `TAKE_UP` | 3.0 A |
| `REEL` (reel in) and the reset | `trip_a` 5.0 A |
| `TOW` | `tow_trip_a` 6.5 A on the 200 ms average (the tension estimate is the real limit) |
| `RETRIEVE` approach | 1 A above what `max_n` needs, at least 3 A |
| `JOG` | 3.0 A (forward: 6.5 A) |
| any state | 17 A hard trip (fuse 20 A) |

A trip is `FAULT` `OVERCURRENT`. A shaft that stops with current flowing (no cam edge, current near the stall current
for the duty) is `FAULT` `STALL`.

### Fault codes

| code | why (examples) |
|---|---|
| `STALL` | "wiper stalled" |
| `OVERCURRENT` | "wiper over 6.5 A", "wiper over 6.5 A (200 ms average)" |
| `ANGLE_SENSOR` | "SW_INDEX edge overdue (index cam or contact)", "SW_INDEX contact chattering" |
| `SWITCH_DISAGREE` | "SW_HOME closed while cocked", "SW_HOME opened at the wrong angle", "SW_HOME contact chattering", "SW_HOME closed but the saved state is cocked" |
| `BROWNOUT` | "battery sagged under load" (under `vbat_low` for 300 ms while the motor runs) |
| `BAD_STATE` | "carriage not drawn (SW_HOME still closed): rack not engaged", "carriage slipped home while cocking", "no release seen (SW_HOME did not close)", "release at the wrong angle", "reset ended with the carriage off its stop", "cocking took too long", "take-up took too long", "fire cycle took too long" |
| `DART_STUCK` | "final approach: tension over 20 N", "final approach: no SW_SEATED in N s" |

### Fault response

A fault stops the motor at once, cancels the token, and settles the phase on what the contacts and the count support:
a fault during a fire run before the release leaves the launcher `COCKED` with `near_release` (no backward run; fire
again to empty it); a fault with the count lost (`ANGLE_SENSOR`) leaves a drawn launcher `COCKED` with the angle
unknown (`cock` only takes up, it never drives forward again; the only way on is a shot, which runs until `SW_HOME`
closes). `clear` (when the cause is gone), then repeat the action.

## 7. Calibration and settings

The tension law (D51.md section 8, physics D51):

```
T_dart = k_n_per_a x (25.5 / r_pack) x (I - free_a) + tension_offset_n
```

`r_pack` (mm) is the spool pack radius from the line on the spool: 18 mm empty, 25.5 mm full (20 m). With `line_m`
unknown the empty spool is assumed (the highest estimate: a tow stops early, never late), except while the dart is
in the carriage (seated, or seated at the cock while drawn): then all the line is on the spool. `get k_now` gives `k_n_per_a x 25.5 / r_pack` at the present fill.

Settings (`set` / `get`; kept in flash unless noted; the motor and tension constants, the trips, the cock stop and the
take-up settings are refused `BUSY` while the motor runs or a tow holds):

| key | default | range | meaning |
|---|---|---|---|
| `k_n_per_a` | params `tension.k_n_per_a` (11.7 in `1.6.0-D51`) | 0.1 to 200 | tension law slope (N per A at the full spool). Setting it (or the offset) marks the tension calibrated (`tension_cal`) |
| `tension_offset_n` | params `tension.offset_n` (-1.5) | -50 to 50 | tension law offset (the rotor and drag disc) |
| `free_a` | 1.5 | 0 to 10 | free running current |
| `amps_per_volt` | 12.5 | 1 to 200 | BTS7960 IS scale |
| `offset_a` | 0 | 0 to 5 | current zero |
| `limit_n` | 40 | 1 to 50 | default `max_n` for `reel` and `tow` |
| `line_m` | | 0 to 100 | line out (not a flash setting: the position record keeps it) |
| `trip_a` | 5.0 | 3 to 19 | reel-in trip |
| `cock_trip_a` | 6.5 | 3 to 19 | cock and fire trip |
| `tow_trip_a` | 6.5 | 3 to 19 | tow trip (200 ms average) |
| `vbat_low` | 9.9 | 6 to 12 | brownout threshold |
| `cock_stop_deg` | 395 | 300 to 402.7 | the cock stop (at least 30 deg short of the release) |
| `takeup_n` | 3.0 | 0.5 to 15 | take-up early stop (tension) |
| `takeup_m` | 0.26 | 0.05 to 1.0 | take-up main stop (wound length) |
| `host_timeout_s` | 0 | 0 to 600 | host watchdog (0 = off; not kept across a boot) |
| `require_seated` | true | bool | `cock` needs `SW_SEATED` (not kept across a boot) |
| `require_taut` | false | bool | `arm` also needs a take-up that felt `takeup_n` (bench option, not kept across a boot) |
| `vbat_wired` | true | bool | the battery divider is fitted (not kept across a boot) |

`cal` actions:

| what | does |
|---|---|
| `current` | motor stopped: the present IS reading becomes the zero (`offset_a`) |
| `free` | during a slack reel in (running at least 0.8 s, not a tow or take-up): the present current becomes `free_a` |
| `factory` | the bench settings back to the defaults; `tension_cal` false |
| `rest` | the operator saw the launcher empty with the carriage home: phase `REST`, count unknown. `SWITCH_DISAGREE` if `SW_HOME` is open (`"force":true` when the contact is known broken) |
| `seated` | while drawn: the operator saw the dart in the carriage and tied on (the latch lost by a restart) |

CALIBRATION.md walks through all of them.

## 8. Typical mission (D51.md section 6)

```
-> cock                       <- COCKED {seated:true}, READY {by, wound_m}
-> arm                        <- token
-> fire {token}               <- FIRED, RESET
-> set line_m 4.8             (the landing estimate)
   (the dart anchors itself)
-> tow max_n 15               <- LIMIT {holding:true}        the check pull
-> stop; tow max_n 40         <- LIMIT {holding:true}        each tow round (the rover makes slack in between)
-> stop                       <- ABORTED {what:HOLD}
   (the dart releases)
-> retrieve duty 0.3 max_n 20 max_s N   <- SEATED
```

In the PC simulation a cock takes about 6 s and the take-up about 6 s more; the fire cycle about 1.2 s; a retrieve of
4 m about 50 s.

## 9. Power loss and the saved state

The worm self-locks and the backstop holds the big gear, so the mechanism stays where it stopped. The base keeps a
position record in flash: at every motion start it is written with "moving" set (the motor starts only once that write
is done), and again with the final state once the motor stopped. At the next start the base never moves by itself; the
`BOOT` event says what is known:

- `SW_HOME` closed: `REST`. The count comes back from an idle record at rest, else it is unknown until the next draw.
  An idle record that says drawn while `SW_HOME` reads home: the contact is lying or the carriage was let down by hand:
  the drawn state is kept and `FAULT` `SWITCH_DISAGREE` "SW_HOME closed but the saved state is cocked" (check by eye,
  `cal rest` if it is really at rest).
- `SW_HOME` open with an idle drawn record: `COCKING` or `COCKED` as saved, with the take-up flags.
- Power lost during a fire run before the release: `COCKED`, count unknown, `near_release` set (fire to empty it).
- `SW_HOME` open otherwise (a cut while cocking, no record): `COCKED` with the count unknown and the seated reading lost.
  `cock` runs only the take-up; `arm` says `NOT_SEATED` until the operator looks and sends `cal seated`. Then fire.
- `line_m` comes back from an idle record; otherwise null (send `set line_m`).

Recovery after `BOOT`:

| what the base reports | recovery |
|---|---|
| phase `REST`, `H` and `S` closed | none |
| phase `REST`, `S` open, line out | `retrieve` (after the dart releases) |
| phase `COCKED` or `COCKING` | the only way out is a shot: `cock` (take-up), look at the dart, `cal seated` if asked, point the rover at a clear area at least 6 m long with the tether on, `arm`, `fire` |
| `FAULT` `SWITCH_DISAGREE` at boot | look at the carriage: at rest, `cal rest` and `clear`; drawn, fix the contact and `clear` |

## 10. Changes for the Jetson in base-2.0.0

Against the D50 contract (`base-1.3.1`):

- Gone: `mode`, `aim`, `wrap`, `unwrap`, `tidy`, `decock` and `cal decock`, `cal cock_rest`, `cal drum`, the drum jogs
  (`jog` `motor:"drum"`), the HX711 load cell, the AS5600. Gone telemetry fields: `mode`, `drum_deg`, `drum_pos`,
  `pitch_deg`, `cock`, `wraps`. Gone events: `MODE`, `AIMED`, `WRAPPED`, `TIDIED`, `UNWRAPPED`. Gone errors with them
  (`NOT_IN_LAUNCH`, `WRAPS_ON`, `BACKSTOP`, `LOADED_UNKNOWN`, `PHASE_UNKNOWN` and the rest).
- New: `tow` and `retrieve` as their own commands (both are `reel` with `until` set); `cal rest` and `cal seated`;
  `READY` (the take-up done, with `by` and `wound_m`), `COCKED` `seated`; telemetry `phase`, `cock_deg`, state `READY`
  and `TAKE_UP`; `sw` keys `H`, `S`, `I` only; errors `NOT_READY`, `NOT_TAUT`, `NEAR_RELEASE`, `WOULD_FIRE`.
- `tension_n` in telemetry is now the current estimate while the reel winds or holds (there is no load cell).
- The tow cap at the dart is 50 N (was 70), and lower with the dart close: `LIMIT` `capped`, `get tow_cap_n` (D51g).
- `estop` is the same as `stop`.
- The rail is fixed at 34 deg (`get rail_deg`): the rover is placed so the target is at the landing range (about
  4.3 m, physics D51g).
