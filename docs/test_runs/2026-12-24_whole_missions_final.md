# Whole missions, final run (24 December 2026)

**23 of 23 scenarios passed.** The other test suites that were run also passed. Nothing failed.

This was all simulation. No hardware was used.

## What was tested

| Item | Value |
|---|---|
| Date of the report | 24 December 2026 |
| Time of the run | 23 December 2026, 20:29 to 21:54 UTC |
| Commit | `53709d73977e5cb020ede2816f528130846f1adc` (branch `dart-v1`) |
| Computer | cloud test machine, 4 processor cores, 15 GB memory, Linux |
| Software | Python 3.12, numpy 1.26.4, OpenCV 4.11.0, pyserial 3.5, pytest 9.2.0, g++ 13.3.0, Node 22 |

No program and no test was changed.

## Whole missions

Command: `systest/batch.sh 2` (two at a time). It took about 49 minutes. No scenario had to be run again.
All 345 checks of the harness passed. The time is the mission time that the harness recorded.

| Scenario | Result | Time (s) |
|---|---|---|
| `nominal` | passed | 167 |
| `no_drag_in` | passed | 228 |
| `nominal_uncal` | passed | 170 |
| `tow_stiff` | passed | 136 |
| `stall_cock` | passed | 217 |
| `power_cock` | passed | 216 |
| `power_cock_late` | passed | 216 |
| `power_fire` | passed | 217 |
| `power_creep` | passed | 245 |
| `power_tow` | passed | 236 |
| `power_hold` | passed | 237 |
| `power_retrieve` | passed | 242 |
| `dart_never_anchors` | passed | 386 |
| `dart_drags20` | passed | 245 |
| `snag_retrieve` | passed | 188 |
| `usb_unplug_tow` | passed | 240 |
| `usb_glitch_retrieve` | passed | 213 |
| `serial_garbage` | passed | 212 |
| `nogo_reshoot` | passed | 338 |
| `dart_wifi_drop` | passed | 213 |
| `dart_silent_drilling` | passed | 362 |
| `brownout_tow` | passed | 174 |
| `coast_40ms` | passed | 214 |

## Other suites

The three suites ran one after another, after the missions had ended.

| Suite | Command | Result | Time |
|---|---|---|---|
| Rover computer, fast tests | `cd jetson && python3 -m pytest -q` | 579 passed, 0 failed (29 slow tests not selected) | 26 min |
| Launcher program | `sh firmware/base/test/run_tests.sh` | parameter generator 21 of 21. Logic checks 616 of 616 with each of the three motor shafts. Four random-input runs: no rule broken by the program | 2 min |
| Dart program | `sh firmware/dart/test/run_tests.sh` | logic checks 392, all passed. Random tests passed on both seeds. Replays of past failures passed. Simulator HTTP tests 19 of 19. Rover client tests 10 of 10. Web page checks 13 of 13 | 4 min |

The launcher's random-input runs also list hazard cases (dry fire, loose line). They are listed for information and are not counted as failures.

## What failed and why

Nothing failed.

## Not covered

- The 29 slow tests of the rover computer were not run.
- A passed simulation shows that the programs do what the tests ask. It does not show that the machine works.
