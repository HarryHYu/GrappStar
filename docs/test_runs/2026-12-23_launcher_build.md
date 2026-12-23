# Launcher build, trial run of 23 December 2026

Code built: commit 8c41037 (branch `dart-v1`), no source changes. Command:
`cd base; JOBS=2 STEP_ARGS=--no-assembly bash run_all.sh d51`

**Result: 16 of 18 steps ended with 0. The audit is CLEAN. `pack` and `d51 print pack zip` failed: one stored
print plate (`5b_three_gears`) is older than the model. The script ended with exit 1 after 2411 s.**

## Machine

4 cores, 15 GB memory, no swap. Python 3.13.18, PrusaSlicer 2.7.2, build123d 0.13.0, cadquery-ocp 8.0.1.1.0,
manifold3d 3.5.4, trimesh 5.2.0, numpy 2.6.0rc1 (a release candidate, not pinned in `kedge/requirements.txt`),
scipy 1.18.1, shapely 2.2.0, playwright 1.66.1, pytest 9.2.0, rectpack 0.2.2.

## Steps of run_all.sh

| Step | Exit | Seconds |
|---|---|---|
| assembly export | 0 | 66 |
| audit (ran beside the steps below) | 0 | 1865 |
| render | 0 | 118 |
| sim | 0 | 83 |
| steps | 0 | 84 |
| pack | **2** | 4 |
| bom | 0 | 1 |
| d51 print pack zip | **1** | 1 |
| tether check | 0 | 102 |
| dart on its seat | 0 | 73 |
| build order | 0 | 78 |
| gear stand under load | 0 | 51 |
| what holds it together | 0 | 0 |
| does it stand still on the floor | 0 | 83 |
| assumptions page up to date | 0 | 0 |
| the dart's fit in the launcher | 0 | 373 |
| guide | 0 | 2 |
| step export (`--no-assembly`) | 0 | 478 |

## Results

**Audit: CLEAN.** 94 parts, 38456 states, 1794.5 s; 5 gear meshes checked, 0 failing; 76 allowed contacts.
Last lines of `base/out/d51/audit.log`:

```
  warn winch_gear: overhang 100.8 mm2 steeper than 45 deg: needs supports or a better print_tf
  warn winch_frame: overhang 1066.7 mm2 steeper than 45 deg: needs supports or a better print_tf
  allowed contacts: 76
CLEAN
```

It also warns about four `Allow` rules that never matched, six geared joints without a declared mesh, overhangs on
several printed parts, and several parts with more than one shell (spring hooks 2, dart 30).

- **What holds it together:** HOLDS OK. The smallest margins: x2.4 as drawn; at 30 % infill x2.1 (bridge inner wall, 559 N stop) and x1.9 (deck screws
  of the gear stand and the motor foot when the fuse pins break).
- **Does it stand still on the floor:** KICK OK, stages 4 and 5, with 1, 2 and 3 springs.
- **Tether check:** CLEAN.
- **Dart on its seat:** SEAT OK. Free on its seat and lifted; touches when moved back, down, left or right.
  Dart 255.1 g in its own files, 254.7 g in params.
- **Build order:** BUILD ORDER OK. Two screws have less than 110 mm free (gear stand x -110: 87 mm, motor foot
  x -63: 94 mm); both are marked ok.
- **The dart's fit in the launcher:** FITS. 765 states, no failures. The only new overlap is the dart pod pressing
  the left contact lever (0.407 mm3, 6.0 allowed). At rest: 0.0 mm3 against the carriage.
- **Gear stand under load:** STAND OK.
- **Assumptions:** `python -m tools.assumptions --check` (run again afterwards with D51): "up to date", exit 0.

## The two failed steps

### pack, exit 2

```
ERROR 5b_three_gears.3mf is older than the model: launch_sw_seated has 3.61 cm3 there and 3.55 now
ERROR 5b_three_gears.3mf is older than the model: launch_sw_home has 3.61 cm3 there and 3.55 now
ERROR 5b_three_gears.3mf is older than the model: winch_sw_index has 3.61 cm3 there and 3.55 now
```

Raised at `base/tools/pack.py:677`. Cause: commit aa96e40 added `SW_SINK` (screw heads sunk 1.5 mm deeper) to the
contact lever, `base/cad/parts/launch_d54.py:358` and `:391-392`. The same commit did not remake the stage 5
plate, so `base/stages/5_all_together/5b_three_gears.3mf` and its entry in `base/stages/plates.json` still hold the
old lever. Likely fix (not done here): `python -m tools.stages 5` with D51, then check the sheet and commit.

**Do not print `5b_three_gears` as stored:** its three levers lack the deeper head recess.

### d51 print pack zip, exit 1

Same three faults: `base/tools/d51_pack.py:48` takes over the errors of `pack`, and line 87 returns 1. The zip is
written all the same, so it holds the old plate.

## Tests

Run without `GRAPPSTAR_BUILD`. The launcher tests are in `base/cad/parts/`, so the command used
`cad/parts/test_launch*.py` (there is no `test_launch*.py` directly in `base/`).

| Run | Result |
|---|---|
| as ordered: `tools/tests cad/parts/test_launch*.py physics/test_phys_spec.py` | **25 failed**, 313 passed, 2 skipped |
| the same without `tools/tests/test_build3d.py` | **2 failed**, 333 passed, 2 skipped |
| `tools/tests/test_build3d.py` alone | 3 passed |

### Cause of 23 of the 25 failures: the tests disturb each other

`tools/tests/test_build3d.py:8` imports `tools.build3d`, and `base/tools/build3d.py:23` does
`os.environ.setdefault("GRAPPSTAR_BUILD", "D51")` at import. pytest imports all test files first, so the whole
session runs as D51 although the variable was not set. Tests written for the default build (D50, `spec/params.py:423`)
then fail: missing D50 parts (`KeyError: 'launch_rail_mid'` and others, `test_launch.py:87`), missing wrap phases,
`KeyError: 'drum_coupler_hub'`, other spring and aim numbers. Likely fix (not done): set the variable in that test
and restore it, as `tools/tests/test_stage_parts.py` does, or move the `setdefault` into `main()`.

### The 2 failures that remain (default build D50, not the D51 launcher)

1. `base/cad/parts/test_launch_aim.py:173` `test_engaged_stop_post`: `36.25 - 36.1439 = 0.106`, limit 0.10.
   With the arm 0.3 deg past its engaged angle the idler is 0.006 mm further inside the gear centre distance than
   the test allows. The numbers come from `base/cad/parts/launch_aim.py:160-174`.
2. `base/cad/parts/test_launch_muzzle.py:200` `test_guard_clear_of_rail_stop_arms_dart`: `launch_guard_l_a`
   overlaps the dart by 4.6 mm3 with the dart drawn 130.4 mm from home. By reading, the D50 launcher loads the v34
   dart (`base/cad/parts/launch.py:941`), and the guard was probably not reworked for its pods. Not verified
   further. This test passes in the mixed run only because that run is D51.

## Left on the machine

The environment (`kedge/.venv`) and the outputs in `base/out/d51` are kept. The run changed tracked files under
`base/out/`; none of them is committed.
