# Base firmware report (base-3.0.0, params 1.8.0-D51, 22 Dec 2026)

How it was tested, what was decided, what is still a guess. The documents to work with are README.md (first flash), WIRING.md,
BENCH_TEST.md, CALIBRATION.md and PROTOCOL.md. Older reports (D50, base-2.0.0) are in git history.

On real hardware so far: base-2.0.0 ran on the bare ESP32-S3 board on 12 Dec 2026 (USB link, commands, telemetry). base-3.0.0
has never run on a board, and no version has ever driven the motor.

## Tests (on a PC)

| What | Result |
|---|---|
| Generator of `params_gen.h` | 21 of 21 |
| Logic checks against a model of motor, springs, line and contacts | 494 of 494, the same with a lighter and a heavier motor shaft (20 and 50 ms instead of 30) |
| Fuzz: random commands, broken contacts, wrong calibration, power cuts, lost links | 150 runs of 300 commands and 100 runs of 400: no safety rule broken by the firmware |
| Random mechanisms: every spring, friction, motor and gear number off by up to 30 % | see below |
| Compile for the ESP32-S3 DevKitC-1 (esp32 core 3.3.12, USB CDC On Boot enabled) | 373,985 bytes (28 %), RAM 32,072 bytes (9 %), no warnings |
| The Jetson program against this firmware | `jetson/REPORT.md` and `systest/REPORT.md` |

Random mechanisms, 300 each, `springs` set to what is fitted: with three, two and one spring and with rubber bands no launcher let go
during the draw, and every shot had a straight line. Of 5000 with three springs 28 stopped the first draw with "no spring
felt" (a new motor whose speed the board does not know yet); `clear` and `cock` again, up to three times, finished all of
them. In larger sweeps of an earlier state the launcher let go by itself during the draw 1 to 4 times in 5000 to 20000 draws.
With one spring fitted but `springs` left at 3, 159 of 300 stopped with a fault and 5 let go during the draw.
**So treat the launcher as loaded from the moment Cock is pressed, and set the number of springs first.**

## Decisions

1. **The angle is counted on the main shaft** with the six bumps of the main gear, and the speed between two bumps is worked out from current
   and battery. The draw goes in about 25 small steps; after each the drum winds the loose line in.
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
`dropA`, `dropFrac`, `resetLoadA`, `dogExtraDeg`, `seatLeadDeg`, `towFullSpeedN`, `towFullSpeedM`) and all numbers of `creep`.

## Open questions for the bench

1. Which way the motor turns with which wire order (BENCH_TEST Part 1), and whether it runs on after a stop for less than 0.3 s.
2. Whether the bumps of the main gear press the lever cleanly at both speeds.
3. The peak current of a draw with one, two and three springs (expected 3.4, 4.5 and 5.8 A).
4. How much line is still loose at the shot (expected under 2 mm, up to 5 mm with one spring).
5. A SW_SEATED lever that is stuck closed cannot be noticed: look that the dart is in before each shot.
