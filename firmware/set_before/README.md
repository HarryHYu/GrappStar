# The motor that sets a screw

For the machine in [set_before](../../docs/next_version/set_before/machine/MACHINE.md), or **any other screw** turned by the spare drill motor. Its own little board, its own program. It shares nothing with the launcher or the dart, and does not open any WiFi.

**Nothing here was ever on real parts.** The program was built for the XIAO ESP32S3 (no warnings, 9 % of its memory) and its rules run on a pretended motor.

| File | What |
|---|---|
| [EVENING_D.pdf](EVENING_D.pdf) | three pages: count and wires, build it, then the motor turns both ways, stops by itself and shows how much it can lift |
| [WIRING.md](WIRING.md) | wires, drawing, supply, limits, counting |
| `set_before/` | the program: `set_logic.h` (all rules), `set_before.ino` (pins) |
| `tools/panel.py` | the window with the buttons to hold. `--pretend` tries it without any parts |
| `test/run_tests.sh` | the tests. `run_tests.sh break` also breaks 20 rules on purpose, one by one |

## What it does

1. `ready`, then **hold** "screw in": right until 14 turns or the limit. Then it stands.
2. **Before `letgo`, a person looks:** do the rear wheels stand on the ground? How deep is the screw really? Then the rover pulls gently: does it hold? Only then `letgo`. Under 10 turns it refuses (hold "out again", or `letgo anyway`).
3. **Hold** "lift": left until it is up again. It stands.
4. Drive across. Stuck: **hold** "wind": left until the limit, or 60 turns.

**14 turns do not mean 14 turns deep.** The program counts turns, it does not feel depth. In settled garden soil a 3 kg rover lifts *itself* when the screw is about 4 cm in (96 of 100 calculated cases, the drawing's team). The motor then turns on easily, the limit never comes, the count reaches 14, and the screw is still only about 4 cm in. No sensor sees this. Under 8 cm: hold "out again" and try another spot.

"On the table" (`table`) only turns right or left while held, with the same limits.

No turn contact on your motor? `nocount` ("table, no counter") does the same without counting. It is refused when the limit is above 0.19 A, because then only the count would notice a blocked motor.

**One small wheel** (`wheel`, for [the digging-in test](../../jetson_smart/DIG_IN.md)): the same board and wires as evening D, no rewiring. Hold "forward" or "back". It takes a second to reach full speed, and it stops at **0.10 A** (about 0.05 N m, guessed; `set wheel`, 0.05 to 0.15). The turn contact may be missing: then the turns stay at 0.0 and the film counts them. A blocked wheel is still noticed, because its limit lies below what the driver chip lets through.

## When it stops

| Word | Why | After |
|---|---|---|
| BUTTON | you let go | at once |
| SILENT | no "hold" arrives: cable, computer, window | 0.3 s |
| LIMIT | current over the limit | 0.15 s. A blocked start: 0.6 s |
| TURNS | all turns done | at once |
| NO_COUNT | no turn counted: blocked, or contact dirty. Not for `wheel` and `nocount` | 2 s |
| NO_CURRENT | battery out, a wire off, the cut on the board forgotten | 0.6 s |
| BAD_READING | another button, a word while it runs, more than 0.6 V on the long wire | at once |
| TIME | 45 s for one press, 150 s for winding | |

- **It never starts by itself.** After power on it is OFF. After every stop that was not your own, the button must be up once.
- They are typed in the line at the bottom of the window (`set ohm 0.60`, Enter), with the USB cable in.
- Settings (`set limit 0.19`, `turns`, `min`, `wind`, `wheel`, `ohm`) are forgotten at power off, on purpose.
- **A hanging program** restarts after 1 s with the motor off. Until then the chip's own limit still works, the button does not: pull the battery.

## Open

- The pretended motor is only as good as its numbers: free and standing current were measured on a pair, speed and turning force never.
- Nothing on the machine notices that the rover lifts itself: a person must look.
- If the machine changes, `turns`, `min` and "lift" may change with it.
- Sources: [driver chip](https://www.ti.com/lit/ds/symlink/drv8833.pdf) (10.8 V, 11.8 V, 0.2 V), [driver board](https://www.pololu.com/product/2130) (cut on the back).
