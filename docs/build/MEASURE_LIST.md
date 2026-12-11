# What to measure or confirm (D51 MVP base)

D51 (8 Dec 2026) is the fire-and-reel MVP: one wiper motor, the direction picks cock or reel, a self-clutching winch
drum (D52, 11 Dec 2026), the rail fixed at 34 deg (base/spec/D51.md). Everything that only the old selector drum, aim train, capstan reel, AS5600
or N20 needed is gone from this list (the D50 list is on branch archive/d50-final).

Before printing the base, do A1 to A5, A8, group B, H3 and H4 (caliper and hang tests, no electronics needed): the
parts that depend on them should not be printed until those numbers are in `base/spec/params.py` and the D51
pipeline and the physics have been re-run (see "After you measure"). Tools: caliper, multimeter, kitchen scale,
luggage scale, phone camera, tape measure.

Photo rule: for every caliper reading, take a photo with the caliper on the part and the reading visible. Put the
photos in `originals/measure_2026-11/` so the numbers can be checked later.

## A. Wiper motor (params.py `WIPER`, set `measured=True` when done)

| Item | How | Changes | Reprint |
|---|---|---|---|
| A1 Output shaft diameter | Caliper across the round part of the shaft, 3 places, take the smallest | `WIPER.shaft_d` | Coupler hub |
| A2 Shaft flats or spline | Flats: caliper across the flats (`shaft_flat`). Spline: count the teeth, caliper the outside and root diameter, photo end-on | `WIPER.shaft_flat` | Coupler hub |
| A3 Shaft end thread and length | Thread a nut you know (M6, M8) onto it. Caliper the shaft length from the housing face to the tip | `WIPER.shaft_thread`, `WIPER.shaft_len` | Coupler hub |
| A4 Mount hole pattern | Lay the motor face down on paper, press so the holes mark it. Caliper each hole centre from the shaft centre along two square directions and each hole diameter. Photo of the paper with a ruler | `WIPER.mount_holes` | `frame_motor_adapter`, `frame_can_stay` |
| A5 Housing size | Caliper the gearbox box and the motor can (diameter, length), and how far the shaft sits from each edge | `WIPER.body_box` | Motor plate if it clashes (the audit says) |
| A6 Free speed and free current | After the current scale (G1). Motor clamped, nothing on the shaft (or the base built: the free run then includes the reel drag). Jog it for about 10 s and read `rpm` (SW_INDEX count), `amps` and `vbat`; check rpm by eye too (tape flag, turns in 10 s x 6) | `WIPER.n0_rpm`, `WIPER.free_a` | Nothing; re-run physics |
| A7 Stall torque (optional) | 300 mm bar on the shaft, luggage scale at 90 degrees, jog until the trip and read the peak: N m = kg x 9.81 x 0.30 | `WIPER.stall_nm` as a lower bound | Nothing |
| A8 Mounting boss and hub details | Caliper the boss round the output shaft (`boss_d`, `boss_h`), the hub (`hub_d`, `hub_h`), the threaded length (`thread_len`), where the can starts (`can_x0`), and the bolt and nut sizes (M6 assumed) | `WIPER` boss and hub fields | `frame_motor_adapter`, `frame_can_stay`, coupler hub |

## B. Launch springs (params.py `SPRING`, set `measured=True` when done)

The springs have initial tension, so use three loads. Every range number scales with the energy they store.

| Item | How | Changes | Reprint |
|---|---|---|---|
| B1 Free length L0 | Steel rule, hook to hook (inside of the hooks), no load | `SPRING.free_len` | Nothing |
| B2 Rate k and initial tension F0 | Water bottles in a bag, weighed: about 1, 2 and 3 kg. Hang each from ONE spring and measure hook to hook (L1, L2, L3). Or let the computer fit it: `python3 base/physics/calib.py spring L0 W1:L1 W2:L2 W3:L3` (kg:mm). Never more than 3.5 kg, never longer than L0 + 250 mm. Do all three springs; enter the mean, the strongest one decides B4 | `SPRING.k_n_per_mm`, `SPRING.F0_n` | Nothing; re-run physics |
| B3 Wire and outside diameter | Caliper | `SPRING.wire`, `SPRING.od` | Spring anchors only if OD differs by more than 0.5 mm |
| B4 Which preload hole | D30: Century C-243, rated 38.4 N. Full cock 265 mm (about 40 N each); the fallback hole set F (8.5 mm rearward) gives 256.5 mm. If the STRONGEST spring is over 38.4 N at full cock (`calib.py spring` prints it), use set F for all three (the centre spring: the bridge's rear hole). D51 has no spring guard: check all six hooks before each session | spring anchor holes | Nothing |

## C. Parts box: confirm you have these (nothing to buy)

| Item | How | Needed for | If not |
|---|---|---|---|
| C1 (no 608 any more) | | The compact reel runs its stub in plain bushings (D51h) | |
| C2 Two CSK20PP one-way bearings | Parts box (they were sprag #1 and #2 in D50) | Sprag #1 in the drive gear (cock and fire), sprag #2 as the big gear backstop | Tell the coordinator: without the backstop the base can still fire and reel, but never reel while cocked, so the cock slack stays in the line at the shot |
| C3 Two 693ZZ | Parts box (count what is left after the dart) | Lip roller on the carriage, the reel idler (D51g: no line pulleys) | If only 1: the idler runs on its M3 screw axle in a plain printed bore (PPA-CF), slower wear check |
| C4 8 mm steel rod, about 190 mm | Parts box | 2 spring anchor pins (45 long), the spring bridge pin (14 long), reel stub (49 long) and cluster shaft (33 long), each with two 0.5 mm flats filed | Printed PPA-CF pins work for the pegs; the stub must be steel |
| C5 Resistors: 2 x 10 k, 1 x 1 k, 1 x 680 R, 1 x 100 k, 1 x 22 k | Parts box | BTS7960 enable pull-downs, IS divider, battery divider | |
| C6 M3 screws (6, 8, 10, 12, 16, 20 mm; 25 for the rover), M3 nuts and nylocs, M3 x 4 x 5 heat-set inserts, M6 bolts for the motor | Parts box | Every joint | |
| C7 Dyneema 1 mm, 12 m | Parts box | Tether (the compact spool takes 12 m; the rover winches about 4 m) | |
| C8 USB data cable for the DevKitC, XT60 leads with the 20 A fuse | Parts box | Base ESP32, power | |

## D. Labels to read

| Item | How | Changes |
|---|---|---|
| D4 DevKitC board version | Printed on the back (v1.0 or v1.1); the firmware avoids both RGB LED pins | Nothing |
| H5 DevKitC USB socket | Micro-USB or USB-C: the slot fits both, have the right cable | Nothing |

## E. Rover

| Item | How | Changes |
|---|---|---|
| E1 Deck size and mounting holes | Tape the free deck area: the D51 deck is two tiles, about 245 x 305 mm | Deck tiles (drill template) |
| E4 Base launch height | Ground to the main shaft axis when mounted | Physics (range from the pivot) |

## G. Bench and field numbers (TEST_PLAN stages)

| Item | How | Changes |
|---|---|---|
| G1 BTS7960 current sense scale | firmware/base/CALIBRATION.md (meter in series at low duty, compare with `amps`) | firmware (stored on the ESP32) |
| G2 Battery voltage reading | Meter on the LiPo vs `vbat` | firmware |
| G12 Contact gaps | SW_HOME and SW_SEATED: screw head to the nut, back one full turn (0.5 mm). SW_INDEX about 1.5 mm on a low part of the cam: telemetry must show 6 closures per wiper turn | nothing |
| G14 Shear pin (before the first powered cock, D44) | Break THREE spare pins on a torque arm (hub in a vice, 300 mm bar, luggage scale at 90 degrees): about 2.0 to 2.8 kg (7 N m, the d4.8 pin of D51i), within 20 percent of each other | pin diameter if outside 5.5 to 8.5 N m |
| G15 Drum drag (D52) | Drum full, collar OUT (last wiper run FORWARD). Pull the line slowly off the top of the drum with the luggage scale: note the steady pull (the drag pad plus the hub). The range model uses 0.54 N (6.8 m at 34 deg, pad 1.5 N); 0.3 N of line drag gives about 7.6 m but about 2 m of loose line after the landing | finger shim or reprint, physics (range note) |
| G16 Collar action (D52) | By hand, springs off: turn the wiper shaft BACKWARD: within about 30 deg the collar walks 5.5 mm into the drum's teeth and the drum winds; FORWARD: the collar walks back to the mid cheek within about 30 deg and the drum stands; the launch sleeve only starts after about 36 deg. The collar must never turn with the shaft while it walks (if it does, the finger leaf is too light: shim its base 0.2 mm) | finger shim or reprint |
| G17 Cock and fire angles (new, D51) | No springs, by hand then powered: SW_HOME must open about 9 wiper deg after the start (1.5 index bumps), the release must come at about 432.7 deg (7.2 bumps), the rest at 553.8. Report the counts | firmware `D51.shot` |
| G9 Line tension per amp (D51) | Line end tied to a luggage scale on a post, about 2 m out. Reel (BACKWARD) at low duty, stop at about 10, 20 and 30 N, read `amps`; also note the drum fill (line out). Fit `k_n_per_a` and `offset_n` of T = k x (29 / r_pack) x (I - I_free) + offset. Start values 14.8 and -1.5 (D52 winch drum) | firmware `D51.tension` |
| G10 Tow limit | Default 40 N, cap 50 N at the dart. The lip-roller push on the carriage stays under the 19.9 N spring preload (0.8 margin) only beyond 1.6 m at 40 N and 2.4 m at 50 N (params tension.tow_cap_m). Keep the first tows at 40 N and short; check the cover eye for wear after each tow (the line turns 39 deg in it, inside the reel) | firmware |
| G5 Muzzle speed | Phone slow-motion video side-on, tape measure in the flight line: frames for 0.5 m | physics |
| G6 Range at 34 deg | Tape from the ground point under the rail pivot to the first touch-down, three shots, tether on | physics refit (`calib.py range`) |
| G7 Soil holding force | Dart anchored, luggage scale on the tether, pull slowly to 50 N | tow limit |
| G8 Rail friction | Rail on a board, dart in the cradle, tilt until it slides: friction = tan(angle) | physics |

## H. Other parts the CAD assumed

| Item | How | Changes | Reprint |
|---|---|---|---|
| H3 CSK20PP keyway depths | Caliper the inner keyway (2.8 assumed) and outer keyway (1.5 assumed) | sleeve rib, stub rib, drive gear and big gear seats | those parts |
| H4 BTS7960 module | Heatsink height (22 assumed) and the mounting hole spacing (40 x 40 assumed) | `frame_ebay` standoffs | electronics bay |

## After you measure

1. Fill in `docs/build/MEASURE_RESULTS.md` and put the photos in `originals/measure_2026-11/`.
2. Easy way: ask a Claude Code session in the repo to enter the results into `base/spec/params.py` and re-run.
3. By hand, in Terminal on the Mac:

   ```
   cd ~/GrappStar
   bash kedge/setup_mac.sh                                   # once: builds kedge/.venv
   # edit base/spec/params.py: WIPER and SPRING (measured=True), the D51 block for G9 / G15 / G17
   bash base/run_all.sh d51                                   # D51 assembly, audit (must say CLEAN), pack, pages
   cd base/physics && GRAPPSTAR_BUILD=D51 ../../kedge/.venv/bin/python d51.py   # range and motor note
   ```

   If `base/out/d51/audit.txt` does not say CLEAN, do not print: give the file to a Claude session.
4. Reprint only the parts named in the "Reprint" column.
