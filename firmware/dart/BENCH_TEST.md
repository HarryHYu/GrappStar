# KEDGE dart bench test (firmware v5.2, dart v37)

Goal: every motor turns the right way and stops on its own, both sensors work, the current limits are real numbers, the
dart rights itself from its back and its sides, and one full anchor and release runs on soil. About 1 hour.

The dart has three motor channels: the pods (they swing both drills down), the righting leg, and the two drills. Every
direction is set by the wiring, never in the firmware. LEFT is your left when the nose points at you; "seen from the
left" means the nose is on your right.

**First flash and first look: README.md "First flash", then come back here.**

## First: the board alone on a USB cable (20 minutes)

The small computer of the dart, nothing soldered to it, no battery, no motor. A wired dart works too: then the **power loop plug is
out**. The program is already on the board (not flashed yet? README.md "First flash", parts A and B). Click the flat antenna onto the round gold socket, lay
the board on wood or paper, plug the USB cable into the computer. In Arduino IDE: Tools > Port (the board), then Tools > Serial
Monitor, **115200 baud**, "No line ending". Type a letter and press Enter.

| Check | Do | Good (bare board) | If not |
|---|---|---|---|
| Is it alive, and which version? | type `h` | two lines of keys, the first starting `KEDGE v5.2 (v37) ready.` | silent: other port, 115200, tap the tiny R button. An older number: flash again |
| What does it feel? | type `z` | `0 device(s). Expect 0x40 ...`, then `stop` (it stops the motors before it looks) | a wired dart shows `0x40` and `0x4a` or `0x4b` |
| Does it answer stop? | type `s` | `stop` | |
| Does the page open? | phone: WiFi `KEDGE`, password `grappstar` ("no internet" is normal), open `http://192.168.4.1` | heading `KEDGE dart v5.2 (v37)`; `IDLE`, `INA219 MISSING`, `BNO085 MISSING` (`rail -1.00 V` and `battery unknown` are normal here) | antenna not clicked on; turn mobile data off |
| Does the phone's STOP arrive? | press **STOP** on the page | a **new** line `stop` comes in the Serial Monitor | |

On a bare board the line `I2C bus stuck: recovered (9 clocks, Wire restart)` comes again every few seconds. That is right: it looks
for its two sensors. The board gets warm, 50 to 60 C on the silver lid: unplug when done. Nothing can move: there is no motor power.
This shows that the computer, its program, its WiFi and STOP work. It shows nothing about the sensors, the motors or the battery.

## When to run each part

When to run each part:

| Steps | When |
|---|---|
| **Open:** 0 to 2, the direction and the free current in 3 and 5 (step 3.1 and 5.1), and 6 | run sheet step 4.11. Both decks are in the frame, the cells are in, both right-angle motors are connected. **Lid, covers and tail cover are still off**, nothing is on the motor shafts, the drill motors are not connected yet |
| the flat sides of the motor stubs | run sheet step 4.12, straight after that, still open |
| **Drills on, still open:** the direction and the free current in 4 (step 4.1 and 4.2) | run sheet step 4.15. The pods are on and their wires soldered; lid and covers still off |
| **Closed:** the stalls and times in 3 to 5, the holding check 3b, then 7 to 10 | the whole dart is together, pods and leg on (run sheet step 4.22 done) |
| 11, and 12 step 4 (camera picture) | after the Jetson, RC832 and capture card are set up (rover section) |

**While the dart is open:** keep a finger on top of the deploy motor (the one that swings the pods) whenever it runs, so it stays
down in its pocket; the lid does that later. Hold the white socket at the tail with a finger when you pull its plug; the tail cover does that
later. The USB plug goes straight into the XIAO, with the power loop plug out.

You need: charged 18350 cells (XTAR MC2; the two together 7.4 to 8.4 V, under 7.4 V: charge first), multimeter, phone or laptop on WiFi `KEDGE`, a stopwatch, a tray or bucket
of damp soil at least 10 cm deep, a folded towel, and this sheet to write numbers on.

Directions used below (firmware convention, +1 in `/status` `motors`):

| Key | Motor | Must do |
|---|---|---|
| `1` | pods (deploy) | the pods swing the drills **DOWN**, from lying back along the sides to pointing down and back, like tent pegs. Seen from the left the deploy stub turns **anticlockwise** |
| `2` | righting leg | the leg **lifts off the tail** (its pad leaves the tail top) and swings up **over the nose**. Seen from the left the leg stub turns **clockwise** |
| `3` | drills | the screws turn to **screw in**, seen from the motor end looking toward the tip: **left anticlockwise, right clockwise**. The motor drives the screw directly, so the screw turns the way its motor does |
| `4` / `$` | (none) | refused: `no foot on this dart`, nothing turns |

If a motor turns the wrong way: **battery unplugged**, swap that motor's two leads at its driver (pods: DRV#1 AOUT1 /
AOUT2, wires 39 / 40; leg: DRV#1 BOUT1 / BOUT2, wires 41 / 42; drills: see WIRING.md "Drill direction check"). Swapping
its two thin input wires (DRV#1 AIN1 / AIN2 or BIN1 / BIN2) does the same. Then check again. Never fix a direction by
changing a sign in the firmware.

**Once the pods and the leg are on: before loading the dart into the launcher, and before every power-on with the battery,** drive the pods with `!`
until they stall at their fold stop, and the leg with `@` until it stalls in its groove (STOP after each). The firmware
counts the pods' and the leg's travel from where they are at power-on and takes that as folded. (Holding `!` until the
pods stop by themselves also tells it that they are folded.)

## Power: the battery, and once the bench supply

Every test in this sheet runs on the dart's own cells with the power loop plug. "Insert the plug" switches it on, "battery unplugged" means the
plug is out.
New body (round 11): the plug sits in its printed key. It goes in only with the tail cover on, so test the open dart with the plug **and** its key in
the 2-pin socket, never in the 3-pin one: without the cover the key alone does not stop it. Keep the cap on the 3-pin socket. Soft collar, soft rings and soft
bridge are in place before any cell goes in (`docs/build/ELECTRONICS_BUILD.md` 4.12).

Only the very first power of all is on the **bench supply**: the two decks alone on the table, before they go into the frame
(`docs/build/ELECTRONICS_BUILD.md` section 4.8, part A). The bench supply is the spare MP1584 (#2) set to **8.0 V**, fed
by the 3S LiPo on XT60 lead #1 (10 A fuse). There are no cells in the dart yet: they go in after this first power, just before the decks slide into the frame.

- Connect it with the LiPo unplugged: bench MP1584 OUT+ to the decks' **MP1584 IN+** pad, bench MP1584 OUT- to the decks' **MP1584 IN-** pad.
  Use small clip leads. Check the polarity twice: red to IN+, black to IN-. USB is out while it is connected.
- You can do step 0 (3 and 4), step 1 (1, 2 and 4) and step 2 (1 to 4) of this sheet like that. "The plug" is then the plug of the LiPo.
- **Before the decks go into the frame: LiPo unplugged, clip leads off.** The bench supply and the dart's own cells never go together.

## Step 0. Set up

1. **Battery unplugged.** Wiring done and meter-checked (WIRING.md). Firmware flashed (README.md).
2. Open dart: nothing touches the motor shafts. Closed dart: the leg and the
   pods free to swing, folded, nothing near the augers. Fingers clear.
3. The u.FL antenna must be clicked onto the VTX before any power (a VTX without its antenna can burn out). Unplug USB.
   Then insert the power loop plug. Nothing moves, nothing gets warm in 30 s. If anything heats: pull the plug.
4. Join `KEDGE`, open `http://192.168.4.1`. The status line must show `IDLE`, `INA219 ok`, `BNO085 ok`, and on the
   third line `battery ok` (on the bench supply at 8.0 V too), rail 7.4 to 8.4 V. Under 7.4 V, or `battery low` or `critical`: charge the cells first.

## Step 1. Power and current sensor

0. **Shunt marking** (once, before the INA219 board goes in): the large resistor on the board must read **R100**
   (0.1 ohm, what the firmware assumes). R010 or R050 makes every current read 10 or 2 times too low: replace the board.
   With the board fitted you can also check it in step 4: the drill pair free current must read about 60 to 70 mA, not
   about 6 or 30.
1. Meter the supply. Open dart, plug in: from the MP1584's IN+ pad (red probe) to its IN- pad (black), both at the front of the upper deck. Closed dart,
   before you put the plug in: pin 3 to pin 1 of the charge socket (red lead in the V socket of the meter; then the cap back on). Compare with
   `rail` on the page: within 0.15 V (the INA219 reads after its shunt, so `rail` can be a few tens of mV lower). **Closed dart, or whenever you metered
   before the plug went in: `rail` may be up to 0.2 V lower** (the video and the computer draw from the cells then; calculated, `firmware/dart/power/POWER.md`).
   0.3 V or more lower: a weak contact. Write both down.
2. With nothing running, `current` reads 0 to 5 mA (the INA219 sees the motor rail only).
   When a motor runs (step 3) the current must read **positive**. A negative current means INA219 VIN+ and VIN- are
   swapped: the firmware then treats the sensor as failed (`INA219 MISSING`). Battery unplugged and swap them.
3. Press `i` on the page: it prints rail, current, and the peak since the last `i`.
4. Battery state: the third status line shows `battery ok 7.xx V`. That number is the resting voltage
   with no motor running; it should match the meter within 0.15 V (metered before the plug went in: 0.2 V).

Pass: INA219 ok, rail agrees with the meter. If `INA219 MISSING`: battery unplugged, check D4/D5 and 3V3/GND to the
INA219. Then, with the plug out, plug in USB: Serial Monitor `z` must list 0x40.

5. (New body, round 11, only. The plastic test body never gets cells.) **A bump must not switch it off. Do this before the first flight** (on the dart's own cells with their Kapton rings, ELECTRONICS_BUILD D12; open dart, motors idle). Lift the rear cell off its contact for a moment with a plastic
   stick, five times. Each time the board starts again by itself: the page comes back within about 10 s. This is what a hard landing can do.
   If it stays dark until you wake the battery board (`docs/build/ELECTRONICS_BUILD.md` section 4.11): write it down and do not fly it yet.

## Step 2. BNO085 and attitude

1. Press `b`: roll, pitch and |a| about 1.00 g with the dart still.
2. Status `IDLE`, no key pressed, hands off the leg and the pods. Tilt the dart nose up: roll or pitch changes by about 90 (which
   one depends on how the chip sits; step 7 maps the axes). Roll it on its side: the other one changes by about 90.
3. Orientation: dart flat on its belly, the third status line says `upright` and `tilt` under 15.
   Lay it on its side: `side` (tilt about 90). On its back: `inverted`. If belly down reads `inverted`, the BNO085 board
   sits upside down on its deck: set `imuUpAxis = -3` in step 10. If belly down reads `side`, the board stands on edge:
   find the up axis in step 7 and set `imuUpAxis` to it. This matters: `/auto` rights the dart first whenever the
   tilt is 15 deg or more, so a wrong axis makes it try to right a dart that already lies on its belly.
4. If `BNO085 MISSING`: battery unplugged, check wires. Then, plug still out, plug in USB: Serial `z` must list 0x4a (or 0x4b).
   If the Serial Monitor stays blank: right port, 115200 baud, tap R on the XIAO.

If a motor on the closed dart does not stop by itself at the end within 8 s (the hold cap), the default stall threshold
is above its real stall current. So press `i` once BEFORE each hold (it resets the peak), then hold, release, and
press `i` again: the peak it prints is the stall current.

The SLP pads were checked before they were wired (WIRING.md, "Find the SLP pad": SLP to VIN 10 kilohm or more, or `OL`). A driver that
does not run any motor now: battery unplugged, look at wires 23 and 24, then with power on SLP must read 3.3 V.

## Step 3. Pods (DRV#1 A)

1. **Open dart:** a finger on top of the deploy motor, a dot of marker on the end of its shaft. Hold `pods down` (key `1`) for 1 s: the
   shaft turns **anticlockwise** seen from the left. `current` while it runs free: about 20 to 30 mA. **It turns, but `current` stays under 15 mA, or it stops by itself after 0.8 s with `draws no current`:
   the current sensor is bridged (wire 9 on VIN-, or solder between VIN- and VIN+), not the motor wire. Battery unplugged, repair it before any other step: the stops at a blocked motor do not work.** Wrong way: battery
   unplugged, swap wires 39 / 40 at DRV#1 AOUT1 / AOUT2, never the firmware.
   The rest of this step is for the **closed dart**: key `1` swings the drills **down**. Lift the dart off the table for this: on a table the tips
   push the tail up and the numbers below come out wrong.
2. Hold `1` until the pods reach the end. They stop by themselves (event `stalled: deploy at ... mA, stopped`).
   Write down that mA: **deploy stall = ____ mA**. While moving freely, `current` reads **deploy free = ____ mA**.
3. Hold `pods up` (`!`) until they fold and stop by themselves.
4. **Pods travel time.** Speed 255. Pods stowed. Hold `1` and time with the stopwatch from the start until the pods hit
   the down stop: **pods travel = ____ ms** (default 1550). This goes into `podsTravelMs` (step 10). The firmware uses
   it to tell a stall in soil (keep milling) from the down stop, so measure it carefully: repeat three times, take the
   middle value. Bring the pods back up with `!`.

## Step 3b. Do the pods hold when they are pushed? (closed dart, battery unplugged)

Why: when the dart lands, the tail slaps down and the pods want to swing on, down, by themselves. Two small printed
couplers stop them (one on each end of the pod motor's shaft, no glue). By calculation each one holds about 0.47 N m,
with friction about twice that. An average landing stays under it, the hardest one does not. This test shows whether the
couplers sit as they should, **without breaking them. Do not hang more on a pod than the table says.**

1. Hold `1` for about 0.8 s, so that both pods hang about half way. STOP. **Plug out**: the motor must hold them with no
   power, as at a landing.
2. Lay the dart belly down on the edge of a table, on a folded towel, the pods and the tail past the edge. Hold the nose
   down with your hand. Put a loop of string round the ARM of one pod (the printed part, never round the screw, never
   on the wires).
3. Measure **R**: from the round cap of the pod (where it turns) to the string, level, not along the arm. Hang this on the string:

| R | Mass for 0.45 N m |
|---|---|
| 5 cm | 0.92 kg |
| 8 cm | 0.57 kg |
| 10 cm | 0.46 kg |

   (Any other R: mass in kg = 4.6 / R in cm. A water bottle on the kitchen scale is fine.)
4. Draw a pen line across the pod and the frame first. Let the weight hang for **10 s**. The line must still fit when you
   take it off, and nothing may click. A little spring back is normal. Then the other pod.
5. The other direction: lay the dart on its back in the same way and do both pods again.
6. Last, dart on its belly again: **both pods together**, the same mass on each (0.45 N m each, 0.9 N m in total), 10 s.
   That is the end of the test. Not more.

Write down: **left pod ok / slipped at ____ kg, right pod ok / slipped at ____ kg, both together ok / slipped.**

- It holds: good.
- It slips with less: stop here and send a photo of both couplers. They are the two round shafts (`coupler_L` and
  `coupler_R`) in `round11_black_1_leg_and_small_pieces_PPA-CF`, 8 g and 51 minutes to print again.
- Afterwards hold `!` until the pods stop by themselves.

**What a slip looks like later, after a hard landing:** the pods hang a little down (up to 3 cm at the tips) although they
should be folded. Hold `!` until they stop. If they do not come up fully, print the two couplers again. The dart can still
anchor like that: the worn side of the coupler only matters for folding.

## Step 4. Drills (DRV#2 A, both motors)

1. **Drills on, lid still off,** the pods folded, hands clear. Hold `drills in` (`3`) for 2 s and watch the threads: on BOTH drills the ridges must seem to crawl
   from the sharp tip toward the motor. (Seen from the motor end the LEFT one turns anticlockwise, the RIGHT one clockwise.) Wrong: WIRING.md "Drill direction check".
2. **Drill pair free = ____ mA** (expect 60 to 70). Closed dart, pods down: press a printed stick or a
   pencil end lightly against one auger flight (never a cloth or fingers: cloth winds in and pulls fingers with it):
   current rises.
   Do not stall both for long (two sticks, never hands). Stalling both reads **drill pair stall = ____ mA** (expect about 700 at 8 V).
   Write it into BOTH `stallMa[DRILLS]` (85 % of it) and `drillPairStallMa` (the number itself) in step 10: the
   deploy guard stops the pods when the drills read 67 % of it, so the augers never go deeper than they can be backed out.
3. Hold `drills out` (`#`): they reverse.

## Step 5. Righting leg (DRV#1 B)

1. **Open dart:** a dot of marker on the end of the leg motor's shaft. Hold `leg out` (`2`) for 1 s: the shaft turns **clockwise** seen from the left. (With the
   leg on, the same key **lifts the leg off the tail** and swings it **over the nose**.) Wrong way: battery
   unplugged, swap wires 41 / 42 at DRV#1 BOUT1 / BOUT2. Check again.
2. **Closed dart.** Battery unplugged. Dart belly down, leg folded in its groove, pods folded. Plug in
   (power on with them folded: the firmware counts the leg's travel from here). Speed 255. Hold `leg out` (`2`) until
   the leg stops by itself on its bed in the nose top (0 to 178 deg; a hold is capped at 8 s: if it is not there yet,
   release and hold again). While it swings, read `current` on the status line: **leg free = ____ mA**. When it stops,
   the event line says `leg travel from folded NNNN ms (at 8.0 V)`: **leg swing = ____ ms** (expect about 3800).
   This goes into `kickSwingMs` (step 10). The firmware measures it, so no stopwatch is needed.
3. Hold `leg back` (`@`) until it lies in its groove and stops by itself: **leg stall = ____ mA** (the
   `stalled: leg at ...` event). Repeat steps 2 and 3 twice more and use the middle value of the three swings.
   Reaching the nose-top bed in air is normal (it is where the leg ends when the dart is already upright); the
   righting folds it back from there.

## Step 6. The unused key

1. Press `4`: the page log says `refused: no foot on this dart` and nothing turns. Same for `$`.

## Step 7. BNO085 axes (for the Jetson flight analysis)

This step needs power for the IMU while you turn the dart by hand: status `IDLE` (not armed), nobody else on the
page or the Jetson, no key pressed, hands off the leg, the pods and the augers.

1. Lay the dart flat, belly down. Open `http://192.168.4.1/flightlog` and look at the last sample: `ax, ay, az`.
   The axis reading about +9.8 points **up**.
2. Stand the dart on its tail, nose up: the axis reading about +9.8 points to the **nose**.
3. Lay it on its right side: the axis reading +9.8 points **left**.
4. Write: **nose = ___ (e.g. +x), left = ___, up = ___**. The Jetson flight analysis needs this mapping.
5. In the dart the BNO085 lies flat on deck 1, parts up (up = +z), with its printed arrow to the nose. If that arrow is Y, the nose is +y (`imuNoseAxis = 2`); if it is X, the nose is +x (`imuNoseAxis = 1`).
   The check in this step decides, not the arrow.
6. The firmware needs two of them too (step 10): `imuUpAxis` = the up axis, `imuNoseAxis` = the nose axis, coded
   1 = x, 2 = y, 3 = z, with a minus sign for a minus axis (up = -z means `imuUpAxis = -3`). With `imuNoseAxis` set the
   firmware works out roll and pitch: after the upload, lay the dart flat: status `upright`, `roll_g` and `pitch_g`
   near zero. Tilt the nose up by about 20 deg (a book under the nose): `nose_up`, `pitch_g` about +20. If it reads -20 the nose
   axis sign is wrong.

## Step 8. Flight log (safe, log only)

1. Open `http://192.168.4.1/arm?on=1&auto=0` (arm, log only: no motors will run). Status shows `ARMED`.
2. Hold the dart over the towel on the floor. Jerk it sharply upwards and let go about 40 cm above the towel.
3. Status should go `FLIGHT` then `LANDED` (or stay `ARMED` if the jerk was under 4 g: jerk harder).
4. Wait until the status shows `LANDED`, then 4 s more (if the towel landing ends as `timeout` that is about 19 s after the jerk, and the log is already frozen by then; `/flightlog` is refused while armed or in flight). Open `http://192.168.4.1/flightlog`: `frozen: true`, `t_launch_ms` and `t_land_ms` set, a few hundred
   samples. Save it. The towel drop usually reads `landing: "timeout"` or `"still"` (soft), which is correct.
5. Open `http://192.168.4.1/stop` to disarm.

**Safe to touch, after any arm or auto test:** press STOP, check the status is not `ARMED`, `FLIGHT`, `ANCHORING` or
`RELEASING` (`IDLE`, `LANDED` or `ANCHORED` is fine), pull the power loop plug (or unplug the bench LiPo), and only then pick the dart up or touch a pod or the leg. An
armed dart can start the auto sequence by itself after a knock.

## Step 8b. Optional video switch (only if you fitted it, WIRING.md "Optional: video power switch")

1. RC832 on, picture visible. Press `video off` on the page: the picture goes within 1 s. Press `video on`: it comes back.
2. Press `arm / disarm` with the video off: arming switches it back on. Press it again to disarm.

## Step 9. Anchor and release on soil (closed dart)

1. **Battery unplugged.** Leg and pods folded. Lay the dart on the damp soil, belly down, nose clear of the tray wall. Plug in.
2. Page: press `AUTO anchor`. Keep the page open. **Does the WiFi break off now? Hands off:** after 3 s of silence the dart stops where it is. Wait until it has been still for one minute, connect again, look, then press `RELEASE` or `AUTO anchor`.
   This is what you should see:
   - `auto: upright (tilt N deg)` (no righting). The pods start to swing down and stop for a moment at about 10 deg while
     the drills come up to speed.
   - **The tail lifts off the ground, up to about 26 deg.** That is normal: the pods stand the dart up on its drill tips.
     `current` rises by about 110 mA. Write that rise down: **pods carrying the tail = ____ mA**.
   - `drills finishing`: the screws pull themselves in, the tail comes back down and the dart slides back about 11 cm.
     This takes 5 to 25 s. Then `ANCHORED`.
   - A **gentle** pull on the line by hand (about the weight of a mug, 2 to 3 N) helps the screws to bite. A strong pull
     (over 5 N) drags the dart out of its holes instead.
   - `auto: anchored, but the tail is up` (warning `tail_up`): the screws did not go in. Release and try again on softer
     or damper soil, with the gentle pull.
   - In firm soil you may see `pods in soil, milling` and the pods go down in pulses (up to 150 s).
   Write down how long each step took and the `soil_mA` value from the status. Take the times from the event lines on the
   web page (not the Serial Monitor: no USB while the battery is in). Note the working currents for `loadMa`.
3. Pull the tether by hand, slowly harder: the dart should hold. The full pull test is `kedge/DART_PULLTEST.md`.
4. Press `RELEASE`: the drills unscrew for about 6 s, the pods go up, `released`. The pods end folded, the leg was never moved. Before lifting the
   dart out of the soil: STOP, status `IDLE`, plug out (the "safe to touch" rule in step 8).
5. If it stops with `FAULT`: write down the fault and the last event, press STOP, and fix the threshold (step 10).
6. Righting from its back. STOP, **battery unplugged**. Leg and pods folded (`@`, `!` to their stops). Lay the
   dart on its back on the soil, nothing within reach of the leg (it sweeps about 115 mm over the nose) or the augers.
   Plug in. Press `AUTO anchor`: `righting 1: leg flip`, the leg pushes the dart end over end over its nose (`going
   over`), folds back into its groove (`leg folded`); if it lands on a flank, `righting 2: pods roll it, drills off`:
   the pods swing down with the drills OFF and roll it onto its belly; then `upright after N righting moves`, deploy +
   drills, `ANCHORED`. Write down the moves and the time. Then `RELEASE`, STOP, battery unplugged.
7. Righting from each flank. Same as 6 with the dart on its left flank, then its right flank (leaning on a pod):
   one `pods roll it` move, then the anchor. If it ends `FAULT` `NOT_UPRIGHT` (`not upright after 6 righting moves`),
   write down the tilt in the event and what the dart did; `RELEASE` folds the pods.
8. Righting on a slope (new in v4.8). The same on a board 60 cm long with a doormat on it, one end 10 cm up (about 10 deg),
   the dart on its flank, nose downhill, line loose: one `pods roll it` move, then `upright after 1 righting move` with a
   tilt of about 10 to 18 deg. Press STOP there: the drills cannot go into a board. If it calls itself upright while it still leans on a pod, write
   that down: it must never do that. (testkit T3 has the full test.)

## Step 10. Write the real thresholds

In `firmware/dart/kedge_dart/kedge_logic.h`, `struct Tuning`, set (all at full speed 255, battery fully charged).
The four-motor arrays are in the order {deploy, leg (the `KICK` channel), drills, foot (not fitted, leave it)}:
`stallMa[0]` is the pods, `stallMa[1]` the leg, `stallMa[2]` the drills. `impactG` is the one exception: it is in
`struct Flight`, not `Tuning`.

| Setting | Rule | Default |
|---|---|---|
| `stallMa[DEPLOY]` | 80 % of pods stall (step 3.2) | 150 |
| `podsDownStallMa` | 90 % of pods stall. It must also be at least 30 mA above "pods carrying the tail" (step 9.2): if it is not, write it down and stop here: the motor is too weak for the tail and the design needs a look | 160 |
| `podsLoadedMa` | half way between pods free and "pods carrying the tail" | 80 |
| `stallMa[KICK]` | 80 % of leg stall (step 5.3) | 150 |
| `stallMa[DRILLS]` | 85 % of drill pair stall | 600 |
| `freeMa[...]` | measured free currents (steps 3 to 5) | 30, 30, 70, (45) |
| `loadMa[...]` | typical working current in soil (step 9) | 40, 70, 420, 130 |
| `podsTravelMs` | pods travel stowed to down at full speed (step 3.4, the middle of three timings, in the air) | 1550 |
| `kickSwingMs` | leg swing from step 5 (the firmware's own `leg travel` number), in ms | 3800 |
| `impactG` | under the `peak_g` of a real landing (step 8 and the first shots), over 2 g | 3.5 |
| `kickMaxMs` | leg fold time limit: 2 x leg swing time, at least 8000 | 15000 |
| `rightedMaxDeg`, `rightTries` | righting (from the study sim): leave unless step 9.6 / 9.7 shows otherwise | 15, 6 |
| `slopeMaxDeg`, `rollTurnDeg`, `rollHalf` | righting on a slope (v4.8, from the ground check simulation): leave unless step 9.8 shows otherwise | 30, 35, 0.47 |
| `legStallMs` | how long the leg may push at its stall | 3000 |
| `drillPairStallMa` | the drill pair stall itself (step 4.2); the deploy guard is 67 % of it (`drillGuardFrac`) | 700 |
| `imuUpAxis`, `imuNoseAxis` | from step 7 (1 = x, 2 = y, 3 = z, minus for a minus axis) | 3, 0 (0 = nose not known: tilt check only) |
| `battLowV`, `battCritV` | leave unless the BMS cuts out earlier than 6.6 V at rest | 6.8, 6.6 |

The PC tests use a motor model with the old bench stall currents (pods and leg 185 mA, drills 700: `Plant` in
`test/test_logic.cpp`, and the `kStall`, `dStall`, `drStall` ranges in `test/fuzz_logic.cpp`). If a stall you
measured is higher, raise the model's number to your measured stall first, or `run_tests.sh` fails (for example
`stallMa[2]` over 700 fails "drill stall threshold below it"). The drill pair stall must stay under 1200 mA (one
DRV8833 channel).

Re-run `test/run_tests.sh`, upload, repeat steps 3 and 5 and step 9 once to see the stops still work.

## Step 11. Jetson link (after the Jetson is set up)

From the Jetson on `KEDGE`: `python3 -m grappstar dart status` (the jetson package).
Phase `IDLE`, fields present. Or simply `curl http://192.168.4.1/status`.

## Step 12. Look at the wires again after the tests

1. **Battery unplugged.** Take the tail cover off (two screws, untie the line) and slide the belly cover off to the tail.
2. Look at each of these:
   - Drill wires: on each side they come out through a narrow upright slot in the rail, one wire above the other. The slot
     grips them: that is wanted. Between the slot and the pod they must bow freely and not be tight with the pod down.
     A wire with a cut or a flat spot at the slot: replace it.
   - The two wires of the pod motor and of the leg motor go up behind the leg motor's holder. None of them may lie where
     the covers slide.
   - The capacitor's two wires (orange, black) come up behind both decks at the right. The tail cover must not pinch them.
   - No wire touches the leg or a screw.
   - DRV#2: the two pads BOUT1 / BOUT2 stay empty.
3. Covers back on (belly cover, then the tail cover, line tied again). Plug in and swing the pods and the leg once each
   way. Watch the drill wires while the pods move. Then fold the pods (`!`) and the leg (`@`) to their stops.
4. Camera (after the RC832 is set up): switch on the RC832 and check the picture.

Bring back: the numbers from steps 1 to 5, 7 and 9. They go into `Tuning` and the REPORT.

## The "in the ground" limits (v4.9)

The dart says "in the ground" from the drills' current. Its two numbers are guesses (`soilInMa` 250, `soilInMs` 1500 in `kedge_logic.h`).
Before trusting them: run `/auto` in real soil and on a hard floor or a board, and write down `soil_mA`, `ground` and `ground_why` each
time. The limit must lie between the two.

