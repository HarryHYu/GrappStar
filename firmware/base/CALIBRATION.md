# Base station calibration (D51)

Firmware `base-2.0.0`. Do BENCH_TEST.md first. Sections (a) to (c) can be done on the bench. The rest needs the base
assembled with the line on the spool and a dart (or a dummy dart of the same weight) tied on. Do them in order: (f)
needs (b) and (d).

- Two ways to send the commands below:
  - on the bench: the Arduino Serial Monitor (line ending "Newline"), as in README.md;
  - on the Jetson: stop the service first (`sudo systemctl stop grappstar`), then run
    `python3 -m grappstar base console`. It keeps one connection, prints telemetry twice a second plus every event,
    and takes a typed JSON line, `key=value` words (for example `reel duty=0.3 until=stop`) or a bare `stop`; `quit`
    ends it.
- Any whole `id` number works.
- Every value you `set` or learn with `cal` is **saved in flash automatically** (once everything has stopped) and is
  kept over a power cycle and over a new upload. Read a value back with `get`, for example
  `{"id":1,"cmd":"get","key":"amps_per_volt"}`. Coming from the D50 firmware: nothing carries over, every value starts
  at its default.
- In the first 60 ms after a start-up commands are refused with `BOOTING`: just send again.
- If something faults, read the `FAULT` line (`code` and `why`), fix the cause, then send `{"id":1,"cmd":"clear"}`.
- `stop` is always there: `{"id":1,"cmd":"stop"}`. Keep it pasted in the box, ready to send.
- **Battery unplugged** before you move any wire, plug, contact or the meter leads. Never pull a plug while the
  battery is in. The one exception: lead #2's XT60 is the physical motor kill switch and may be pulled at any time
  (**motors-safe state**: the motor is dead, the ESP32 and the Jetson stay up).
- **D51 has no de-cock.** Once `cock` has drawn the carriage, only a shot empties the launcher. Every step below that
  cocks says so and ends with a shot into a clear area, tether on.

Nothing here has been tried on the real base yet. Expect to adjust.

## New build

A new build boots `REST` when `SW_HOME` is closed (the carriage on its front stop): there is nothing to declare. If
`SW_HOME` reads open at boot the firmware treats the launcher as drawn (`COCKED`, count unknown). Look at the carriage:
if it really is home, the contact is not touching: fix it (motors-safe), restart. If a contact is known broken and you
have SEEN the carriage on its stop, `{"id":1,"cmd":"cal","what":"rest","force":true}` declares it at rest. A wrong
`force` on a drawn spring makes the next `cock` drive a drawn launcher into its release: never guess.

## (a) Wiper direction

FORWARD (`dir` 1) must turn the big gear the cocking way, through one-way clutch #1. BACKWARD (`dir` -1) must turn
the spincast rotor the winding way while the backstop holds the big gear.

1. Motors on, launcher at rest, the dart seated (or the bench jumpers on), the line slack.
2. `{"id":1,"cmd":"jog","dir":-1,"ms":500}`: the rotor turns and winds a little line. The big gear does not move.
3. `{"id":2,"cmd":"jog","dir":1,"ms":300}`: the big gear turns a little toward the first tooth (the carriage does not
   move yet: the first tooth takes the rack at 9 deg).

If it is the other way round (a forward jog winds line): battery unplugged, swap M+ and M- at the BTS7960. Never
change the firmware for it.

## (b) Wiper current

### Current zero

1. Motors on, wiper stopped (`"amps"` should be near 0 anyway).
2. Send `{"id":1,"cmd":"cal","what":"current"}`. `amps` now reads 0.0 when stopped. `OUT_OF_RANGE` means the zero
   would be over 5 A: something is wrong with the IS wiring (WIRING.md section 4).

### Current scale (multimeter with a 10 A range, low duty only)

Fit the 1 uF capacitor from GPIO1 to GND first (WIRING.md section 2). If WIRING.md section 4 found an onboard IS
resistor, set the computed `amps_per_volt` first.

The meter's 10 A range cannot take a start surge or a stall, so this is done at low duty with nothing loading the
shaft: a slack reel in at 30 percent (the dart unhooked or plenty of slack line).

1. Battery unplugged. Put the meter in series with the motor + wire (BTS7960 M+ to the meter 10 A jack, meter COM to
   the motor red wire). In the MOTOR wire, not the battery wire. Meter on the 10 A DC range.
2. Battery in, motors on. `{"id":2,"cmd":"reel","duty":0.3,"until":"stop"}`.
3. Read the meter once it is steady, and `amps` in telemetry at the same moment. `{"id":3,"cmd":"stop"}`.
4. `new value = old value x meter amps / shown amps`. The old value is 12.5 unless you changed it. Example: meter
   1.8 A, shown 1.5 A: 12.5 x 1.8 / 1.5 = 15.0. Send `{"id":4,"cmd":"set","key":"amps_per_volt","val":15.0}`.
5. Reel again and check they now agree. Then battery unplugged, take the meter out, reconnect the motor wire directly.
6. From now on every higher current comes from `amps` in telemetry, never from the meter.

## (c) Coast after a stop

The index cam cannot tell the direction: the firmware counts every edge in the direction it drives, and an edge after
a stop counts in the last direction. So the shaft must be still before the drive reverses (the firmware waits 300 ms)
and a coast must be short (the count allows 120 ms). The worm should stop the shaft almost at once; check it.

1. Motors on, the line slack. Film the wiper shaft with a phone in slow motion (a paint mark on the coupler helps).
2. `{"id":1,"cmd":"jog","dir":-1,"ms":1000}` and let it end by itself.
3. In the video, count the frames from the moment the motor note stops to the moment the mark stops.

Pass: under 50 ms (the PC tests also pass with 40 ms of coast). Over 100 ms: report it before going on (the count could
miss a direction change).

## (d) Free running current

1. Motors on, the line slack (the dart unhooked or lying loose, nothing pulling).
2. `{"id":1,"cmd":"reel","duty":1.0,"until":"stop"}`. Wait 2 s.
3. `{"id":2,"cmd":"cal","what":"free"}` while it runs (`NOT_RUNNING` if sent in the first 0.8 s or after a stop).
4. `{"id":3,"cmd":"stop"}`. `{"id":4,"cmd":"get","key":"free_a"}`: expect about 1.5 A.

## (e) The take-up

The draw takes the dart back with the carriage, so about 0.24 m of line lies loose at the cock stop. The take-up winds
it in: it stops when `takeup_m` (0.26 m) is wound, or earlier when the tension estimate reaches `takeup_n` (3 N).

**This step cocks the launcher. It ends with a shot.**

1. Motors on, the rover pointed at a clear area at least 6 m long, the tether tied to a dart (or a dummy dart of the
   same weight), everyone behind the launcher. Launcher at rest, dart seated (`S` in `sw`).
2. `{"id":1,"cmd":"cock"}`. Wait for `COCKED` (about 6 s, `"seated":true`), then `READY` (about 6 s more).
3. Read `READY`: `by` (`length` or `tension`) and `wound_m`. Look at the line between the reel eye and the dart
   tail: it should be straight, not loose, and the dart should not be pulled against the pusher.
4. If the line is still loose, raise `takeup_m` by the loose length (for example
   `{"id":2,"cmd":"set","key":"takeup_m","val":0.30}`); if the dart is pulled hard into the carriage, lower it. The
   setting applies from the next cock.
5. Empty the launcher: `{"id":3,"cmd":"arm"}`, then within 3 s `{"id":4,"cmd":"fire","token":<the token>}`. `FIRED`,
   then `RESET`. Retrieve the dart (`{"id":5,"cmd":"retrieve"}`) after it lands.

## (f) Tension (must be done before the first tow)

**Do not tow before this is done.** D51 has no load cell: the firmware stops a tow on its tension ESTIMATE from the
motor current. The Jetson refuses a tow while `tension_cal` is false (`{"id":1,"cmd":"get","key":"tension_cal"}` or
`status`). Setting `k_n_per_a` or `tension_offset_n` sets it to true (saved in flash).
`{"id":1,"cmd":"cal","what":"factory"}` puts every bench value back to its default and clears it again.

The estimate (D51.md section 8):

```
T_dart = k_n_per_a x (25.5 / r_pack) x (amps - free_a) + tension_offset_n
```

`r_pack` is the spool pack radius from the line on the spool (18 mm empty, 25.5 mm full with 20 m). So the line out
must be known (`line_m`) while you calibrate: with `line_m` unknown the firmware assumes the empty spool (it reads high
on purpose). Defaults come from params (`tension.k_n_per_a` and `tension.offset_n`, physics D51g): 11.7 and -1.5 in
`1.6.0-D51`; `{"id":1,"cmd":"get","key":"k_n_per_a"}` shows the value in your build.

You need a luggage scale, a solid post about 3 m in front of the launcher, and (b) and (d) done (do not change
`free_a` afterwards). Keep the post at least 2.7 m of line away: closer, the close-tow cap (PROTOCOL.md section 2)
lowers the pulls below the numbers you ask for.

1. Motors-safe state. Launcher at rest. Pull out about 3 m of line by hand from the carriage (the dart out of the
   carriage) and tie the line end to the luggage scale; hook the scale to the post. Measure the line out from the
   carriage to the scale (for example 3.1 m).
2. Motors on. Tell the base the line out: `{"id":2,"cmd":"set","key":"line_m","val":3.1}`.
3. Stand to the side of the line, never in line with it. First pull:

   ```
   {"id":3,"cmd":"tow","max_n":10}
   ```

   Wait for `LIMIT` (`"holding":true`). Write down its `tension_n` (the estimate E1) and the scale reading S1 (the worm
   holds the line, so the scale stays put).
4. Second pull, from the hold: `{"id":4,"cmd":"tow","max_n":25}`. `LIMIT` again: E2 and S2.
5. Fit:
   - a = (S2 - S1) / (E2 - E1)
   - b = S1 - a x E1
   - new `k_n_per_a` = a x old `k_n_per_a`
   - new `tension_offset_n` = a x old `tension_offset_n` + b

   Example: E1 10.2 with S1 8.6 N, E2 25.3 with S2 23.9 N: a = 15.3 / 15.1 = 1.013, b = 8.6 - 10.33 = -1.73.
   With the old k 11.7: k = 1.013 x 11.7 = 11.85, offset = 1.013 x -1.5 - 1.73 = -3.2.
6. Set them: `{"id":5,"cmd":"set","key":"k_n_per_a","val":11.85}` and
   `{"id":6,"cmd":"set","key":"tension_offset_n","val":-3.2}` (your numbers). `stop` first if a tow holds (`BUSY`).
7. Check: `{"id":7,"cmd":"stop"}`, unhook the scale from the post by hand, slowly (25 N is about 2.5 kg: hold it
   firmly), hook it again with the line slack, then `{"id":8,"cmd":"tow","max_n":20}`: the scale should read 20 N
   plus or minus 2 N at `LIMIT`. Over 3 N off: repeat the pulls.
8. `stop`, release the scale as in step 7, untie the line. `retrieve` (or reel in by hand-guided jogs) to bring the
   line home; `SEATED` sets `line_m` to 0.

Keep every load under 40 N during calibration. A `FAULT` `OVERCURRENT` during a pull means the load went too high or
the line jammed: `clear` and use lower loads. The tension constants cannot be set while the motor runs or a tow holds
(`BUSY`).

## (g) Cock and release check

**This step cocks the launcher. It ends with a shot.**

1. As (e) step 1: clear area, tether on, everyone behind.
2. `{"id":1,"cmd":"cock"}`. At `COCKED`: `cock_deg` about 395. Look at the carriage: drawn back about 0.22 m, the
   rack still in the big gear (not at the relieved last tooth). `H` is gone from `sw`.
3. `arm`, `fire`. Read `FIRED`: `cock_deg` is where the firmware saw the release, nominally 432.7. The count only errs
   ahead, so expect 432 to 470. Report anything outside 425 to 470 with the numbers (the firmware itself faults
   `BAD_STATE` "release at the wrong angle" only when it is more than 90 deg off).
4. After `RESET`, `H` is back in `sw` and `phase` is `REST`.
5. If the carriage at the cock stop is closer to the release than you like, lower the stop:
   `{"id":2,"cmd":"set","key":"cock_stop_deg","val":385}` (300 to 402.7: it always stays at least 30 deg short of the
   release, so the pickup pin is pulled in before the shot).
