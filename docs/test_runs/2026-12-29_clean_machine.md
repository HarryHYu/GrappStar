# The clean machine test, 29 December 2026

Fresh clones of `dart-v1` in empty folders, an empty home folder, new virtual environments. Linux, 4 cores, Python 3.11, 3.12 and 3.13, Node 22. Other jobs ran beside, so the times are on the long side. Left out: firmware on a board, the base station, the Jetson itself.

## Three worst

1. `sh scripts/run_all_checks.sh` ([REPRODUCE.md](../../REPRODUCE.md)) **ends with 10 failed tests** (4 are named on that page), 1 other number and 1 report sentence that the programs no longer give.
2. **Python 3.11 cannot do it,** although that page allows it: `scripts/reproduce/packages_sums.txt` pins numpy 2.5.5, which needs 3.12.
3. **The alarm study still uses the old hold of 49 N** (`jetson_smart/stuck_alarm/study.py` line 139; today 38 N). "92 % saved with the anchor" rests on it.

## Commands

| Command | Page | Result | Time | What was missing or wrong |
|---|---|---|---|---|
| the sparse clone and `sparse-checkout` | REPRODUCE.md | works | 1 min | nothing; 1.7 GB (page: about 1.4) |
| `sh scripts/run_all_checks.sh` | REPRODUCE.md | **fails** | 33 min | see below |
| the four lines of the pretend mission | README_long.md | works in a virtual environment | 10 s | without one: "externally managed" on new Ubuntu or Homebrew. **Page repaired** |
| `sh firmware/base/test/run_tests.sh` | README_long.md | works | 2 min | g++ |
| `sh firmware/dart/test/run_tests.sh` | README_long.md | **fails** | 4 min | Node with playwright, for its web page test |
| `cd jetson && python3 -m pytest -q` | README_long.md | works (all pass) | 38 min | page says about 15 minutes |
| `sh systest/batch.sh 2` | README_long.md | not run as written | | its 23 missions passed inside run_all_checks |
| `scripts/check_all.sh`, `bash base/run_all.sh d51`, `run_all_checks.sh more pages` / `all` | README_long, REPRODUCE | not run | | 1 hour or more each |
| `curl ... get.sh \| bash -s mac` | START_HERE.md | works | 30 s | **788 MB on disk; the page says about 280 MB** |
| `... get.sh \| bash -s jetson` | START_HERE.md | not run | | for the Jetson |
| `python3 testkit/analyse.py` | testkit | fails on a fresh Python | | numpy; the page never said how to make `kedge/.venv`. **Repaired**, `testkit/requirements.txt` |
| `testkit/tools/make_sheets.py`, `pytest -q tests` | testkit | works | 72 s | reportlab. 146 tests pass |
| `node testkit/tests/enter_sums_test.js` | testkit | works | 19 s | Node |
| the other five `.js` tests | testkit | work | 8 min | `npm install playwright` and its Chromium. **Now said** |
| `what_would_change.py` | docs/report | works | 72 s | scipy, not said. **Said now**, `docs/report/requirements.txt` |
| `predictions/score.py`, `collect.py`, `make_page.py` | predictions | work | 10 s | playwright for `make_page.py` |
| `is_it_normal/make_page.py`, its tests | is_it_normal | work | 10 s | trimesh, manifold3d, playwright, not said before |
| `measure_it/club.py club.csv` | MEASURE_IT.md | works | 1 s | |
| `free_with_programs/cases.py`, `test_slip_back.py` | free_with_programs | works | 5 s | the named `pip install` is right |
| `test_nothing_yet.py` | AFTER_THE_NUMBERS | works | 1 s | |
| `cart.py ...`, `garden_pulls/fill.py`, `after_a_test.py FILE` | AFTER_THE_NUMBERS | unclear | | need files that exist only after real pulls; scipy |
| `sh make_cart_paper.sh real` | AFTER_THE_NUMBERS | fails | | `latexmk` (LaTeX), not said on the page |
| `make_report.py --pdf-only` | AFTER_THE_NUMBERS | fails in the short copy | | files under `kedge/sim_righting` are not in it |

There is no folder `simulation/` and no `docs/START_HERE`; the page meant is `docs/build/START_HERE.md`.

## The 10 failures of run_all_checks

| Why | Tests |
|---|---|
| playwright or its browser is not installed by the script; they should say "can not run here" | dart firmware tests, `base/tools/tests/test_web.py`, `anchor_tests/results/test_results.py`, `wheels_first/.../test_calculator.py`, `which_way/anchor_page/test_page.py` |
| the print files in `testkit/desk_model` have no settings inside | `test_settings_inside.py`, `test_25_facts.py` |
| `site/src/check_physics.py`: rover names on a page differ from the list | 1 |
| `scripts/check_links.py`: 3 broken paths in film notes (`docs/media/src/toons`, `voice`) | 1 |
| the new front page had lost a warning under its pictures | `test_pictures_honest.py`, **repaired** |

## Where a page and a program disagree (not decided here)

- The report says a force is "30 to 43 N"; the program now gives 30 to 41 N (`scripts/reproduce/ledger.py` names it).
- [MOON_MARS.md](../next_version/moon_mars/MOON_MARS.md) says "about 5 m here" for Earth; its own `flight.py` prints 5.6 m, the launcher sum 4.8 m from the rover.
- "Dry sand 6 N" is the program's dry **firm** sand; its dry loose sand is 3.8 N.
- The alarm page says 92 % with the anchor, on the old 49 N.
- One landing of 20 differs from the saved file on this processor (known, on the page).
