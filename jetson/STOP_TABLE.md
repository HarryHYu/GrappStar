# STOP on a bad line: what still moved?

One pretend mission for each STOP: 12 steps, STOP and ESTOP from 0.5 s before to 0.5 s after a command of that step, and while a question is open. Counted is every pretend motor that still turned
later than 0.5 s after STOP. **Nothing here was tried on the real launcher, dart or WiFi**: launcher, dart, WiFi and cable are programs (`tests/stop_bench.py`), run on 24 December 2026.

| The line | STOPs | before: still moved | before: last movement, s after STOP | now: still moved | now: last movement, s after STOP | now: it ran for, s |
|---|---|---|---|---|---|---|
| all links good | 108 | 0 | 0 | 0 | 0 | 0 |
| every request reaches the dart 0.3 s late | 108 | 3 | 1.11 | 2 | 0.81 | 0.05 |
| the dart does it at once, its answer comes 1.5 s late | 108 | 1 | 1.41 | 1 | 0.65 | 0.14 |
| the dart gets every start command again 0.3 s later | 108 | 3 | 4.14 | 1 | 0.81 | 0.05 |
| no request reaches the dart from STOP on, for 1 s | 108 | 6 | 1.45 | 6 | 1.45 | 0.95 |
| every line from the launcher comes 0.8 s late | 108 | 15 | 2.01 | 0 | 0 | 0 |
| the cable to the launcher drops at STOP, for 1 s | 108 | 18 | 1.04 | 17 | 1.04 | 0.54 |
| the program dies before it has answered STOP and is back after 1.5 s | 108 | 18 | 6.03 | 19 | 1.56 | 1.05 |

"Before: last movement" ends at 6 s because the bench stops looking then. The time it ran is counted from 0.5 s after STOP on.

**With good links, and with a launcher that answers slowly: 0.** What is left cannot be repaired on the Jetson, because the message itself comes late or not at all:

- The start command is still in the WiFi when STOP is pressed. The dart gets it after the STOP and begins, until the next stop reaches it. The Jetson now sends the stop again and again, so that is
  a few tenths of a second instead of up to 4 seconds.
- No WiFi to the dart: from dart program 5.1 on, a step that was started over WiFi stops by itself after 3 s without a word (tested in the simulated dart only).
  The anchor on landing does not: it runs without a link on purpose, **only its own plug stops it then.**
- No cable to the launcher, or the Jetson dies: the launcher stops by itself 2.5 s after the last word from the Jetson (here in quick time, so the seconds of the launcher in these two rows are too small).
  The page then says STOP IS NOT CONFIRMED: **pull the yellow plug by its string.**
- The Jetson starts again: the new program stops a dart or launcher that it finds working.

In a real browser with a pretend machine (one try each): finger on STOP 41 ms, key Esc 2 ms, STOP on a second page 45 ms, page closed 48 ms, phone without WiFi 2.3 s, STOP pressed without
WiFi and the WiFi back after 1.5 s: 1.6 s.

What was wrong before: STOP waited behind a command that the launcher had not answered yet; a stop that overtook the start command was not repeated; a new program did not look what was already running.
Run it yourself, about 25 minutes: `python3 tests/stop_bench.py 1 6`. A short choice runs with the slow tests: `tests/test_stop_everywhere.py`.
