# Base station bench test (D51)

No-load checks BEFORE the wiper motor goes into the base, with firmware `base-2.0.0`. Nothing here has run on real
hardware yet, so this is the first time the firmware meets the parts. Go one step at a time.

Each step says what to type, what you should see, and what to do if not. Keep `{"id":9,"cmd":"stop"}` ready to paste.

Two ways to send the commands:

- On the bench: the Arduino Serial Monitor (line ending "Newline"), as in README.md "First contact".
- On the Jetson: stop the service first (`sudo systemctl stop grappstar`), then run
  `python3 -m grappstar base console`. It keeps one connection, prints telemetry twice a second plus every event, and
  takes a typed JSON line, `key=value` words (for example `jog dir=-1 ms=500`) or a bare `stop`; `quit` ends it.

Two rules for the whole test:

- **Battery unplugged** before you touch any wire, jumper or plug. The one exception: lead #2's XT60 is the physical
  motor kill switch and may be pulled at any time.
- Never hold a turning shaft, and never put a hand near a spinning shaft.

## Set-up

1. Battery unplugged. Clamp the wiper motor firmly in a vice or to the bench.
2. Battery unplugged. Fit the printed outer coupler with the index cam on the wiper shaft, and the `SW_INDEX` contact
   on its follower next to it (the same parts as in the base). D51 has no angle sensor: the cam is how the firmware
   counts the shaft, and any motion longer than one cam gap stops with `FAULT` `ANGLE_SENSOR` if the contact never
   changes. Nothing else on the shaft. A strip of tape on the coupler as a flag.
3. Battery unplugged. `SW_HOME` and `SW_SEATED` loose on their wires. Put two jumper wires on:
   - GPIO21 (`SW_HOME`) to GND: the carriage at home. Without it the base boots treating the launcher as drawn.
   - GPIO41 (`SW_SEATED`) to GND: a seated dart (forward jogs at rest need it, like `cock`).
4. Battery unplugged. Wired as in WIRING.md, and the Part B multimeter checks done. The 1 uF capacitor from GPIO1 to
   GND fitted.

## Step 1: USB only

Battery unplugged. Plug USB into the port labelled USB. Open the Serial Monitor.

- Type: `{"id":1,"cmd":"ping"}`
- You should see: `{"id":1,"ok":true,"fw":"base-2.0.0","t":...}`, and telemetry with `"state":"IDLE"`,
  `"phase":"REST"`, `"sw":{"H":1,"S":1}` (plus `"I":1` if the follower sits on a land) and `vbat` about 0.
- If not: no output at all means wrong port or "USB CDC On Boot: Enabled" not set (README.md). Telemetry but no reply
  means the line ending is not "Newline". `BAD_JSON` means a typo (straight quotes only). `BOOTING` means you sent it
  in the first 60 ms after a start-up: send again.
- Type: `{"id":2,"cmd":"status"}`. You should see `"phase":"REST"`, `"seated":true`, `"edges":0`.

## Step 2: contacts, one at a time

Motors-safe (battery unplugged is fine on the bench, USB stays in).

1. Take the GPIO21 jumper off: `H` disappears from `sw`. Put it back: `H` returns.
2. The same with GPIO41: `S` goes and comes back.
3. Turn the coupler slowly by hand, one full turn: `I` must appear and disappear 6 times (24 deg on, 36 deg off).
   Fewer than 6, or flicker while still: adjust the follower or the contact gap.

Watch for a contact that flickers on its own when touched: printed contacts chatter. A chattering `SW_HOME` faults a
cock, a chattering `SW_INDEX` faults any long motion.

## Step 3: battery in, current zero

1. Hands clear. Plug the battery in. Nothing moves. `vbat` reads the battery (within 0.2 V of a meter at the XT60).
2. `{"id":3,"cmd":"cal","what":"current"}`. `amps` reads 0.0.

## Step 4: jog the wiper, and its direction

1. Type: `{"id":4,"cmd":"jog","dir":-1,"ms":500}` (BACKWARD, the winding way).
2. You should see: the shaft turns for half a second, `wiper_deg` in telemetry goes down (negative), `amps` above 0
   while it runs, and `status` `edges` grows. Note which way it turned, seen from the shaft end (CW or CCW): that is
   BACKWARD. In the base it must wind line (CALIBRATION.md (a)).
3. Type: `{"id":5,"cmd":"jog","dir":1,"ms":500}` (FORWARD, the cocking way).
4. You should see: the shaft turns the other way, `wiper_deg` goes up.

Keep forward jogs short on the bench: with `SW_HOME` jumpered closed, the firmware expects the carriage to leave home
within about 220 deg of forward travel, and stops with `FAULT` `BAD_STATE` "carriage not drawn (SW_HOME still closed):
rack not engaged" after that (`clear`). That is correct behaviour.

If the shaft does not turn at all: battery unplugged, check RPWM, LPWM, R_EN, L_EN and the motor wires (WIRING.md
section 4). If it turns but `edges` stays 0: the index cam contact (Step 2).

## Step 5: coast after a stop

Do CALIBRATION.md (c) here: film a 1 s backward jog in slow motion and count the coast after the motor stops. Pass:
under 50 ms. Write the number down.

## Step 6: fault test, the index cam

1. Battery unplugged. Hold the `SW_INDEX` follower off the cam with a strip of tape (the contact stays open).
2. Plug the battery in. Type: `{"id":6,"cmd":"jog","dir":-1,"ms":1500}`.
3. You should see: the shaft turns for about one cam gap (well under a second), then stops with
   `{"evt":"FAULT",...,"code":"ANGLE_SENSOR","why":"SW_INDEX edge overdue (index cam or contact)"}`.
4. Battery unplugged, take the tape off, battery in, `{"id":7,"cmd":"clear"}`. The same jog runs the full 1.5 s again.
5. If the motor ran the full 1.5 s in step 3: battery unplugged, do not go on, report it.

## Step 7: fault test, stall (optional: skip if unsure)

**Never hold the shaft with your hands or fingers.** A wiper motor is strong enough to hurt you. Only do this with a
proper stop. Skip it if you do not have one: the PC tests check stall detection.

1. Battery unplugged. Fix a solid arm to the coupler. Clamp a padded block to the bench so the arm hits it after about
   a quarter turn BACKWARD.
2. Plug the battery in. Stand clear. Type: `{"id":8,"cmd":"jog","dir":-1,"ms":1500}`.
3. You should see: the arm hits the block, and within a fraction of a second the motor stops with
   `FAULT` `OVERCURRENT` "wiper over 3.0 A" (the jog trip), or `STALL` followed by a `{"evt":"STALL",...}` line, or
   `ANGLE_SENSOR` (no cam edge). Any of them is a correct stop.
4. `{"id":9,"cmd":"status"}` shows `peak_a`. Write it down. `{"id":10,"cmd":"clear"}`. Battery unplugged before you
   remove the arm.

## Step 8: stop and estop

- Type: `{"id":11,"cmd":"jog","dir":-1,"ms":1500}`, then at once `{"id":12,"cmd":"stop"}`.
- You should see: the motor stops at once. `{"evt":"ABORTED",...,"what":"JOG","why":"stop"}`.
- Same again with `{"id":13,"cmd":"estop"}`: `ABORTED` with `"why":"estop"`.
- If the motor keeps running: unplug the battery. Report it.

## Step 9: brownout (optional)

This needs the battery below 12 V (check `vbat`). It raises the low-battery level for a moment so a normal battery
looks low.

1. Type: `{"id":14,"cmd":"set","key":"vbat_low","val":12}`
2. Type: `{"id":15,"cmd":"jog","dir":-1,"ms":1500}`
3. You should see: after about 0.3 s the motor stops with `FAULT` `BROWNOUT` "battery sagged under load".
4. **Set it back first** (it is saved in flash): `{"id":16,"cmd":"set","key":"vbat_low","val":9.9}`. Check with
   `{"id":17,"cmd":"get","key":"vbat_low"}`.
5. Then `{"id":18,"cmd":"clear"}`. (Clearing before you set it back gives `STILL_PRESENT`.)

## Done

Battery unplugged. Write down: which way BACKWARD turns (CW or CCW from the shaft end), the coast time, the `peak_a`
values, anything odd. Then build the base and go on with CALIBRATION.md.
