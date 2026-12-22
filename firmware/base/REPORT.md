# Base firmware report (base-3.0.1, params 1.8.0-D51, 22 Dec 2026)

How it was tested, what was decided, what is still a guess. The documents to work with are README.md (first flash), WIRING.md,
BENCH_TEST.md, CALIBRATION.md and PROTOCOL.md. Older reports (D50, base-2.0.0) are in git history.

On real hardware so far: base-2.0.0 ran on the bare ESP32-S3 board on 12 Dec 2026 (USB link, commands, telemetry). base-3.0.1
has never run on a board, and no version has ever driven the motor.

## Tests (on a PC)

| What | Result |
|---|---|
| Generator of `params_gen.h` | 21 of 21 |
| Logic checks against a model of motor, springs, line and contacts | 571 of 571, the same with a lighter and a heavier motor shaft (20 and 50 ms instead of 30) |
| Fuzz: random commands, broken contacts, wrong calibration, power cuts, lost links | 150 runs of 300 commands and 100 runs of 400 in every test run; once more with 1500 and 1000 new ones for this version (518 hours, 8200 shots): no safety rule broken by the firmware |
| Random mechanisms: every spring, friction, motor and gear number off by up to 30 % | see below |
| Compile for the ESP32-S3 DevKitC-1 (esp32 core 3.3.12, USB CDC On Boot enabled) | 375,577 bytes (28 %), RAM 32,152 bytes (9 %), no warnings |
| The Jetson program against this firmware | `jetson/REPORT.md` and `systest/REPORT.md` |

Random mechanisms, 1000 builds per line, with friction in the assembled base. "Taught" means that CALIBRATION.md section 3b was done first:

| Springs (and `springs` set to it) | Friction at the main shaft | Ready | Shot | Wait for the shot, average and longest |
|---|---|---|---|---|
| 3 | 0 to 1.0 N m | 998, two stopped with "wiper over 8.0 A" | 996, two with the same | 14 s, 27 s |
| 2 | 0 to 1.0 N m | 1000 | 1000 | 14 s, 27 s |
| 1, taught | 0 to 1.2 N m | 1000 | 1000 | 33 s, 93 s |
| 1, not taught | 0 to 1.2 N m | 1000 | 999, one gave up after 120 s | 45 s, 111 s |
| 0 (rubber bands), taught | 0 to 1.2 N m | 1000 | 1000 | 37 s, 110 s |
| 0 (rubber bands), not taught | 0 to 1.2 N m | 1000 | 996, four gave up after 120 s | 49 s, 114 s |

No launcher let go during the draw. At most 17 mm of loose line in the draw and 12 mm at the shot. With the wrong number of springs set (one
fitted, `springs` left at 3) 145 of 300 stopped with a fault and 2 let go during the draw.

**So treat the launcher as loaded from the moment Cock is pressed, and set the number of springs first.**

## Decisions

1. **The angle is counted on the main shaft** with the six bumps of the main gear, and the speed between two bumps is worked out from current
   and battery. The draw goes in about 25 small steps; after each the drum winds the loose line in. How wide
   the bumps are at the lever is learned while line is wound in, and kept.
2. **Number of springs is a setting** (`springs` 0 to 3). With 2 or 3 the firmware expects to feel the springs early in the draw and
   stops when it does not; with 0 or 1 it only counts.
3. **A shot needs a token** from `arm`, valid 3 s, one use. Any stop, fault, restart or lost link throws it away.
4. **A drawn launcher stays drawn** through a stop, a lost link and a power cut (the backstop holds it). The state is kept in flash
   and only a shot empties it.
5. **The motor stops by itself** on: a stop command, 2.5 s without a sign of life from the Jetson (when it asked for
   that watchdog), too much current, a stall, a battery under the limit, a sensor that cannot be right, a hung program (0.6 s).
6. **A dart that is seated at the start of the draw** counts as seated while the launcher is drawn. If its lever opens clearly before the carriage lever,
   that is taken back and the fire command is refused.
7. **Pull at the dart is capped at 50 N**, and lower close to the base, because a steep line could lift the carriage. The pull is worked
   out from the motor current. In the simulation it ends within about 10 % of the limit; with a very short, very stiff line it can be
   10 to 18 N more than the base says, because the motor still turns for a moment after the stop.
8. **The gentle wind-in (`creep`)** needs a sign of life every 1.5 s, has a length limit and a pull limit, and is refused while the launcher
   is drawn or armed.
9. SW_INDEX is on GPIO40, not 35 (some modules use 35 to 37 for their memory).

## Numbers that are guesses

CALIBRATION.md says how each is measured. All motor numbers (`P_MAIN_...`: 16.4 turns a minute, 11.9 N m and 12 A stalled, 1.5 A
turning free), `amps_per_volt` 12.5, `k_n_per_a` 17 and its offset, the current trips (`cock_trip_a` 8 A), and in `config.h`
the angles and times around the draw (`kSpeed0`, `slowDps`, `spinMs`, `aheadDeg`, `weakAheadDeg`, `feltLateDeg`, `loadOnA`,
`dropA`, `dropFrac`, `freeUpA`, `lostMaxMm`, `weakStopSteps`, `resetLoadA`, `dogExtraDeg`, `seatLeadDeg`, `towFullSpeedN`, `towFullSpeedM`) and all numbers of `creep`.

## Open questions for the bench

1. Which way the motor turns with which wire order (BENCH_TEST Part 1), and whether it runs on after a stop for less than 0.3 s.
2. Whether the bumps of the main gear press the lever cleanly at both speeds.
3. The peak current of a draw with one, two and three springs (expected 3.4, 4.5 and 5.8 A).
4. How much line is still loose at the shot (expected under 2 mm, up to 5 mm with one spring).
5. A SW_SEATED lever that is stuck closed cannot be noticed: look that the dart is in before each shot.
