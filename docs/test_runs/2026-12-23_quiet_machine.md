# Test run on a quiet machine, 23 Dec 2026

No code was changed. Launcher program base-3.0.6, commit `8c41037` (branch `dart-v1`).

Machine: 4 cores, 15 GB memory, no swap, system Python 3.13.18, g++ 13.3.0.
Tests ran with Python 3.12.3 (virtual environment outside the repository, first on PATH for every suite): numpy 1.26.4, pyserial 3.5, pytest 9.2.0,
opencv-python-headless 4.11.0.

| Suite | Commit | Tests | Passed | Failed | Minutes |
|---|---|---|---|---|---|
| a) launcher `firmware/base/test/run_tests.sh` | 8c41037 | 612 checks, three times (three motor shafts), 21 generator checks, 450 fuzz seeds | all | 0 | 2.6 |
| b) dart `firmware/dart/test/run_tests.sh` | 8c41037 | 364 logic checks, 2 fuzz seeds, 10 replays, 10 JSON files, 16 + 10 simulator, 12 page checks | all | 0 | 3.8 |
| c) jetson `pytest` | 8c41037 | 467 | 463 | 4 | 19.0 |
| c) jetson `pytest -m slow` | 8c41037 | 19 | 19 | 0 | 6.6 |
| d) testkit | 8c41037 | 32 | 31 (1 skipped) | 0 (1 before `docs` was added) | 0.1 |
| e) whole missions `systest/batch.sh 2` | 8c41037 | 23 | 23 | 0 | 47.1 |

a) ran alone (it starts up to 4 processes itself). b), c) and d) ran at the same time, then c) slow, then e) with nothing else running.

The fuzz runs of a) list hazard cases for information (loose line, dry fire, pull over limit) and report no invariant violated by the firmware.

## Failures

All four jetson failures fail again when run alone. They are not timing problems: the jetson folder did not follow changes of the launcher.

### 1 and 2: the simulated base still says base-3.0.4

- `tests/test_comms_base.py::test_names_match_the_mock_and_the_firmware` (line 161): `"base-3.0.4"` is not in the firmware source.
- `tests/test_xcheck_findings.py::test_mock_refusals_match_basesim` (line 178): `get fw` is `base-3.0.4` from the mock and `base-3.0.6` from the
  real firmware logic. This is the only item that differs; the other 33 are the same.

Cause: `jetson/grappstar/comms/mock_base.py:37` has `FW = "base-3.0.4"`, `firmware/base/grappstar_base/base_logic.h:23` has `base-3.0.6`.
The firmware went to 3.0.5 in `cc633dc` and to 3.0.6 in `90c6750`; `FW` was not changed with either.

`tests/test_cli.py` (lines 20 and 172) and `tests/test_comms_base.py:88` expect `base-3.0.4` from the mock. They pass now and would need the same
change. The docs in `jetson/` also still name 3.0.4.

### 3: built-in shot numbers are older than the physics file

`tests/test_ballistics.py::test_fewer_springs_take_their_own_table` (line 41): one spring, `overrun_m` is 0.32, expected 0.31 within 3 percent
(0.0093). The difference is 3.2 percent.

Cause: `FALLBACK` in `jetson/grappstar/ballistics.py` (line 32 on, `one_spring` at line 37) was not updated when `90c6750` (D60, 9 m of line)
changed `base/out/d51/physics/d51_physics.json` (one spring overrun 0.32 to 0.31 m, range 1.988 to 1.955 m). The other fallback values are within
2 percent. The fallback is used only when the physics file is missing on the rover.

### 4: the flight model was not refitted to the new physics file

`tests/test_realistic_flight.py::test_launcher_model_matches_the_base_physics` (line 26): three springs, 38 deg, the model flies 6.010 m, the
table says 5.916 m: 1.59 percent, limit 1.5.

Cause: the same commit `90c6750` shortened the table ranges (38 deg, 0.5 N: 6.025 to 5.916 m), while the drag constants in
`jetson/grappstar/vision/flight.py:75-76` (`DRAG_K = 0.0093`, `DRAG_C = 0.963`) stayed. Against the older 6.025 m the model is 0.25 percent off.

The test stops at the first miss. All rows, model against table:

| Springs | Rail deg | Range | Time | Apex |
|---|---|---|---|---|
| 3 | 26 | +0.97 % | +0.36 % | +1.25 % |
| 3 | 30 | +1.23 % | +0.34 % | +0.27 % |
| 3 | 34 (built) | +1.45 % | +0.39 % | -0.44 % |
| 3 | 38 | **+1.59 %** | +0.42 % | -1.03 % |
| 3 | 42 | **+1.61 %** | +0.38 % | -1.57 % |
| 2 | 26 | +0.66 % | +0.59 % | +1.77 % |
| 2 | 30 | +0.92 % | +0.47 % | +0.71 % |
| 2 | 34 | +1.11 % | +0.50 % | -0.10 % |
| 2 | 38 | +1.24 % | +0.49 % | -0.77 % |
| 2 | 42 | +1.28 % | +0.48 % | -1.37 % |

Limits: range and time 1.5 percent, apex 4 percent. At the built 34 deg the range is just inside.

## Not failures, but to know

- testkit, first run: `test_report_tables_have_the_same_heads` could not open `docs/report/GrappStar_Report.md`, because the sparse checkout had no
  `docs`. After `git sparse-checkout add docs` it passed alone and in the full suite. The jetson run had already started without `docs`; none of its
  four failures reads that folder.
- testkit `test_figures` is skipped: matplotlib is not in the package list, so the figures were not tested.
