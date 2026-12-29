# GrappStar Jetson code guide

A map of the software in `jetson/`: what every module does, how a mission runs step by step, how the vision works
and is tuned, how the Jetson talks to the base and the dart, which files configure it, how it is tested and how the
simulator works. Read `JETSON_SETUP.md` first to get it running.

The code is a Python package, `grappstar`, run as `python3 -m grappstar <command>`. Target: Jetson Orin Nano,
JetPack 6.2, Python 3.10. Required packages: numpy (below 2), OpenCV, pyserial. Everything else (the web server, HTTP to the
dart, JSON, threads) is the Python standard library, so nothing extra has to be installed in the field.

It fits the firmware of the same commit: `firmware/base` (one motor, fixed 34 degree rail) and `firmware/dart`. The versions it was tested with stand
in `comms/base.py` (`BASE_FW`, `DART_FW`): an older program on the launcher's board stops the preflight, an older one on the dart is a warning.

## Contents

1. Folder layout
2. The big picture (diagram) and the threads at run time
3. Every module in one table
4. The App: what the page talks to
5. The mission, step by step (diagram)
6. Vision: landing zone, aerial map, flight analysis, targeting, and how they are tuned
7. Talking to the base and the dart
8. Video capture
9. Configuration files and defaults
10. Tests
11. The simulator
12. Words used in the code

---

## 1. Folder layout

```
jetson/
  README.md              setup and operation reference (sections 0 to 13)
  INTERFACES.md          the internal interfaces between modules (for programmers)
  docs/                  JETSON_SETUP.md, CODE_GUIDE.md (this file), C1_NOTES.md, img/ (diagrams), the PDF
  requirements.txt       numpy<2, pyserial, pytest (OpenCV from apt on the Jetson)
  settings.example.json  copy to settings.json (site settings for serve)
  pytest.ini, check_all.sh   test settings; fast and slow suites
  setup/                 install.sh, check_env.py, 99-grappstar.rules, grappstar.service, field.sh, hotspot.sh
  grappstar/             the package (below)
  tests/                 the tests, plus evaluation scripts
  tools/basesim/         the real base firmware logic behind a fake serial port
  calib/  runs/          made at run time: calibrations, mission logs (not in git)
```

The package reads three files from elsewhere in the repository: `base/out/d51/physics/d51_physics.json` (how far the
launcher shoots, per number of springs), `base/spec/params.py` (where the camera sits), and
`firmware/base/grappstar_base/params_gen.h` (only the simulated base). So keep the whole repository on the Jetson, not
just `jetson/`.

## 2. The big picture

![Module structure: who calls whom](img/modules.png)

In words: `cli.py` parses the command. `serve` builds an `App` (app.py) and hands it to the web server
(ui/server.py). The App owns everything live: the base client, the dart client, two cameras, the target and the
mission. The browser only ever calls `App.status()` (about three times a second) and `App.action(name, args)`
(button presses). When the operator presses Start mission, the App creates a `Mission` (mission.py) that runs the
whole shot in its own thread, sends motion commands to the base and the dart, and asks the operator through prompts
shown on the page. After the landing the mission calls `analysis.run_post_flight`, which runs the vision modules on
the buffered dart video and the dart's flight log.

Threads while `serve` runs:

| Thread | Started by | Job |
|---|---|---|
| HTTP server (one thread per request, one per open video stream) | ui/server.py | page, `/api/status`, `/api/action/<name>`, MJPEG streams |
| base reader | comms/base.py `BaseClient` | reads every line from the USB port, matches replies to commands, keeps the latest telemetry, queues events, reconnects |
| base keep-alive | comms/base.py `BaseClient` | sets the base's watchdog (2.5 s) after every connect and sends a `ping` when nothing else was sent: if this program hangs or is closed, the base stops its motor by itself |
| base status | app.py | sends `status` once a second |
| dart poller | comms/dart.py `DartPoller` | `GET /status` at 5 Hz, the only regular dart poll (the dart serves one request at a time) |
| camera "dart", camera "rover" | video/camera.py `Camera` | grab frames, quality check, ring buffer, recording, reconnect |
| mission | mission.py | the steps (only while a mission runs) |
| drag-in | mission.py `_DragIn` | only while the dart drills: the gentle wind-in |
| sim threads | sim/world.py | only with `--sim`: simulated base, dart and cameras |

## 3. Every module in one table

### Entry, glue and logs

| Module | What it does |
|---|---|
| `cli.py`, `__main__.py` | the command line: `serve`, `desk`, `cameras`, `snap`, `base`, `dart`, `mockbase`, `mockdart`, `calibrate`, `replay`, `learn`, `selftest`. Reads `settings.json` as defaults for `serve` |
| `app.py` | `AppConfig` (all start options) and `App` (section 4) |
| `desk.py` | the same as the web page in a window on the Jetson's own screen |
| `mission.py` | `MissionConfig` (every mission number), `Mission` (section 5), `_DragIn`, the fault texts |
| `rover.py` | the hook for the tow: `OperatorRover` asks the operator to drive; `AutoRover` is a template for a rover that can be driven by program |
| `jlog.py` | JSON lines log (`runs/system.jsonl`, `runs/<run>/mission.jsonl`) |
| `replay.py` | re-runs the analysis on a recorded run folder |
| `learn.py` | re-learn on real footage: `extract`, `latency`, `flight`, `terrain` |
| `selftest.py` | quick checks without hardware |
| `analysis.py` | `run_post_flight`: everything after the landing. Every step is guarded: a failure gives UNSURE with the reason, never a crash |
| `ballistics.py` | where the dart lands: reads the physics table, `with_springs(n)` picks the column for the springs that are fitted, `with_range(m)` scales it (distance, speed, loose line) to a measured distance |
| `campose.py` | where the rover camera sits; moves a target from the camera to the front of the rail |

### comms/

| Module | What it does |
|---|---|
| `base.py` | `BaseClient`: USB serial JSON lines. Replies matched by `id`, latest telemetry `tel`, event list with `event_mark()` / `wait_event()`, `wait_tel()`, a helper for every command, `safe_stop()`. Opens the port exclusively and without resetting the board. A `HELLO` line (base restart) fails every waiting command with `BASE_RESET` |
| `dart.py` | `Dart`: HTTP client for the dart: `status`, `key`, `hold` (repeats a key every 0.15 s), `stop`, `arm`, `auto`, `release`, `flightlog`, `wait_phase`. `DartPoller` (5 Hz). `remap_flightlog` (sensor axes to dart axes) |
| `mock_base.py` | `MockBase`: a simulated base with the same commands, refusals, events and telemetry as the firmware, plus a `World` model of the dart and the line |
| `mock_dart.py` | `MockDart`: the dart's HTTP interface on a local port |

### video/

| Module | What it does |
|---|---|
| `frame.py` | `Frame(img, t, idx, quality, bad)`: one picture and its capture time |
| `capture.py` | `V4L2Source`, `GstSource`, `ListSource` (in memory) |
| `camera.py` | `Camera`: one thread per camera, `latest()`, `jpeg()`, ring buffer, `hold(t_from)` pins the flight frames, recording |
| `quality.py` | score 0 to 1 for analog video (snow, dropout, sync loss, freeze); `bad` below 0.4 |
| `deinterlace.py`, `record.py`, `replay.py`, `discover.py`, `synth.py` | line repair, recording with time stamps, playing it back, finding cameras, artificial bad frames for the tests |

### vision/, sim/ and ui/

| Module | What it does |
|---|---|
| `vision/flight.py`, `terrain.py`, `mosaic.py`, `lens.py`, `target.py`, `calibrate.py` | section 6 |
| `sim/world.py` | `SimWorld` for `serve --sim` and the mission tests |
| `sim/flight_video.py`, `analog.py`, `terrain_textures.py`, `checkerboard.py` | artificial dart flights, the analog video chain, ground pictures, checkerboards |
| `ui/server.py`, `ui/static/` | the web server (standard library) and the page (no external libraries, works offline) |

## 4. The App (app.py)

`App(AppConfig).start()` builds the links (or the `SimWorld` with `--sim`), starts the dart poller, loads the lens and
the camera model, starts both cameras. Nothing blocks or crashes when a device is missing; links retry in the background.

`status()` returns one dictionary the page shows: `base` (telemetry, link, `launcher` = REST, LOADED, NOT_KNOWN_SAFE or
UNKNOWN), `dart`, `mission` (state, step, history, open prompt, error, run folder), `cams`, `results`, `target`, `log`,
`config` (tow limit, expected distance, number of springs, wind-in switch, calibration flags), `warn` (what the operator must
know at any moment: a STOP without an answer, a log that is not written, settings that were not used; "" when all is well).

A STOP that a device did not confirm is owed (`stop_owed` in `comms/base.py` and `comms/dart.py`): it is sent again until the
answer comes, first thing after a reconnect, and until then no motion command goes to the base.

`action(name, args)` calls `act_<name>`. Errors come back as `{"ok": false, "msg": ...}`, never as exceptions.

| Action | Does |
|---|---|
| `preflight`, `start`, `recover`, `abort` | only the checks; a mission; bring the dart home after an abort |
| `answer` {prompt_id, choice, text} | answer the open prompt (the text must match what the operator saw) |
| `stop`, `estop`, `clear` | stop (mission first, then base, then dart); the same with the base first and nothing else in the way; clear a base fault |
| `target_click` {u, v}, `target_auto`, `target_range` {range_m, bearing_deg} | set the target from a tap, the orange marker, or a typed distance |
| `cock`, `retrieve`, `jog` | manual base moves (refused while a mission runs) |
| `dart_key` {c, ms}, `dart_stop` | manual dart keys (at most 400 ms per press, the page repeats while held) |
| `set` {key, val} | page settings: `tow_limit_n`, `tip_pull_n`, `check_n`, `retrieve_limit_n`, `range_m`, `drag_in` |
| `record` {on}, `analyse` | manual recording; the landing analysis once more |

The rail has no aim: the App compares the target with the expected landing distance and tells the operator how far to turn and
drive the rover.

## 5. The mission, step by step

![Mission steps and branches](img/mission.png)

### 5.1 The frame every step runs in

- **One thread.** `Mission.start()` runs `_sequence()` (or `_recover_sequence()`).
- **Steps.** `_do(name, fn)` sets the step and runs `fn`. When `fn` raises a known error (base refusal or fault, timeout,
  lost link, dart error, `StepFailed`), base and dart are stopped and the operator is asked: **Retry** (clears the
  fault, runs the step again), **Skip** (only CHECK and LANDING_ZONE), **Abort**, or what fits the step, for example
  "Release and reshoot".
- **Prompts.** `ask(text, choices, danger)` blocks until the page answers. Prompt ids are unique across missions, so an old
  card on a phone can never answer a new prompt.
- **STOP.** `abort()` sets a flag that every wait checks. All motion commands go through `self.go` (`_Motion`), which takes the
  same lock as STOP: nothing can be sent after STOP was pressed, and STOP cannot slip between `arm` and `fire`.
- **Events.** Before each command the mission takes `event_mark()` and then waits only for events after that mark, so an old
  event can never satisfy a new wait.

### 5.2 The steps

| Step | Base | Dart | Waits for | Operator |
|---|---|---|---|---|
| PREFLIGHT | `ping`, `status` | `/status` | no fault, launcher at rest (or already READY), dart seated, battery over 10.8 V, dart ready, cameras, pull calibrated, a target | warnings: Continue or Abort; then **Base may move** |
| AIM | nothing | | the target sits at the expected distance | **Rover in place** |
| COCK | `cock` | | `COCKED` and `READY` (about a minute; gives up after 130 s) | **Cock** |
| ARM | | `/arm?on=1&auto=0` (it only records) | | |
| FIRE | `arm` (token, 3 s), `fire token` | | `FIRED` (about 10 s) | **Fire**, then **FIRE NOW** |
| FLIGHT | line out | `/status` | the dart says LANDED, or the video goes still | if nothing: Dart is down, or Abort |
| LANDING_ZONE | `set line_m` | `/flightlog` | the analysis (section 6) | **Anchor** or **Retrieve and reshoot** |
| ANCHOR | `creep` while the dart says `deploy + drills` or `drills finishing` | `/auto` | ANCHORED (up to 260 s) | `ground` not_in: Release and reshoot, or Use a hand anchor; not_sure or `arms_on_stops` not true: Release and reshoot, or Pull gently (5 N) |
| CHECK | `tow` to 15 N; at 12 N or less `creep` until it says `tension` | | `LIMIT` (or `CREEP` `tension`), then 2 s of hold, line still | failed: Release and reshoot, or Retry (release, anchor, check again) |
| TOW | `tow` to the tow limit, `stop` between rounds | `moving` watched | `LIMIT` each round; stops at once when the dart says that its anchor moves | **Start pulling** or **Let the dart go**; each round: **Take up slack**, **Rover free**, Abort; less than 0.6 m of line left: who came to whom, then it lets go |
| RELEASE | `stop` | `/release` | "released" (up to 180 s) | |
| RETRIEVE | `retrieve` | | `SEATED` | |

Branches:

- **Reshoot** (NO GO, or Release and reshoot): release if it may be dug in, `retrieve`, then back to AIM. At most 3 times.
- **Recover dart** (after an aborted mission): release if needed; a drawn launcher is offered a shot into a clear area,
  the only way to empty it; `retrieve`.
- **TOW refused** while the base says that the pull is not calibrated: the estimate could be far off.

### 5.3 The gentle wind-in (`_DragIn`)

While the drills go in, the dart slides about 0.1 m toward the rover, and the drills are pressed into the ground better when the line pulls a
little. So, only in the two drilling steps of the dart, the base takes in most of the loose line and then a centimetre at a time
(about 12 mm a second, slower than the screws can go in).

- It starts when the dart reports `deploy + drills`, once per anchor try.
- It is kept alive by every fresh dart status (5 times a second). It ends when the dart reports any other step, gives no
  answer, or the switch on the page is turned off; when the base says it is done (length, pull, or 1.5 s without a
  sign of life); on STOP.
- It can never make the anchor fail: whatever goes wrong with it is written into the log (`drag_in_end`), and the dart goes on.
- The base cannot feel a dart that only slides along (1 to 2 N). So the most important number is how much line really lies loose
  after a landing (`drag_in_slack_m`, 0 = the physics says about 0.8 m): set too high, the dart is pulled along.
- It pulls while the arms are on their way down, when only their motor's worm gear holds them. So `drag_in_max_n` is 2.5 N and not
  the firmware's 6 N: in the firmware's simulator the line then peaks at 5 to 7 N instead of 9 to 14 N (13 instead of 20 N on a very
  stiff line). Only the first 8 cm run with 4 N: after a shot the motor's own run-up reads like 6 to 7 N, and with 2.5 N from the
  start the base stopped there every time, with the line still loose. No drill is in the ground yet at that moment.
- Its numbers (`drag_in_slack_m`, `drag_in_max_n` here, `creep...` in the base's `config.h`) are guesses for the yard test.

### 5.4 The rover must not tip

The line pulls about 55 cm above the ground. A light rover tips onto its nose, and the pull falls while it does, so no limit is
reached and the winch goes on. `tip_cap_n(cfg)` is two thirds of the tipping pull measured by hand (`tip_pull_n`), or 15 N while it is
unknown. It caps the check pull, the tow and the retrieve. The rest is eyes: the page says "Watch the rear wheels. They lift: STOP."

### 5.5 More than 5 N only when the arms are on their stops

Each newton of pull puts 60 to 70 N mm on the arm motor's gear while the arms are not on their stops (calculated; the gear is
assumed to carry about 600 N mm, never measured). The dart says it in `/status` `arms_on_stops` (firmware v4.7). Only `true`
allows more than `gentle_pull_n` (5 N): not `false`, not `null` (after every restart), not a missing field (older program). The
warnings do not decide: with `depth_limited` while the drills finish the arms are already down. The mission looks after the
anchor, before the check pull and before every tow. `shot["pull_cap_n"]` then caps every pull of that shot (`tow_max_n`) and ends
with the next AIM.

`shot["arms_out"]` is true from `/auto` until a release ends without `pods_time_limit`. It makes the retrieve gentle and asks
somebody to look at the dart first. Retrieve and jog under Manual follow the same rule.

**The dart restarts.** Its phase is `IDLE` then and it has forgotten that it is anchored, so the mission remembers it
(`dart_anchored`, `arms_out`, handed to the next mission by `Mission.remember`). A restart in the middle of an anchor or a release
is reported at once (`wait_phase(restart_fails=True)`). Before the next `/auto` the arms are folded with `/release`: without that
the dart cannot count its arms and would end with `null`, so with 5 N at most.

### 5.6 A STOP that came too late

A STOP less than about 0.2 s before the release can come too late (base-3.0.6). The base then stands in the fault `SWITCH_DISAGREE`
"SW_HOME closed while cocked" and keeps it until somebody has looked. `look_first(status, telemetry)` recognises it, the page says "The
dart probably flew: go and look", and Recover dart asks what the operator saw before it sends `cal rest`.

`base-3.0.8` has more cases in which nobody knows whether the spring is drawn (table `LOOK` in `mission.py`): a contact at the front that
never opened, a spring that still pulls after the "shot", no release seen, swapped motor wires. All of them end the same way: GO AND LOOK on
the page, **Clear fault** refuses, and **Recover dart** asks. Swapped motor wires end the mission with what to do. Besides that:

- `FIRED` alone does not prove a shot. Until `RESET` the page says that the launcher may not be empty (`launcher_state` = `NOT_KNOWN_SAFE`),
  and a fault in that time ends the mission with the launcher counted as loaded.
- A `fire` stopped at full draw: the base forgets that a dart is in it. The mission asks, then sends `cal seated`.
- A lever at the dart that never opened since the last shot is stuck and does not count as a dart (`seat_stuck`).

## 6. Vision

All dart vision runs once per shot, after the landing, on the frames the dart camera buffered from 2 s before the
fire, plus the dart's IMU flight log when it arrived. The entry point is `analysis.run_post_flight`:

1. **Lens**: every frame is rectified to the canonical 100 degree pinhole view (`vision/lens.py`), because every
   algorithm below was written and tuned for that view.
2. **Flight**: `vision.flight.analyze_flight` (phases, attitude, range).
3. **Landing frames**: up to 15 sharp good frames after the landing (or the whole landed window when most of it is
   black: a hole or water must not be hidden by the link check).
4. **Rest tilt**: from the still gravity vector in the flight log after landing, the nose elevation, compared with the
   expected flat-ground poses (`REST_POSES_DEG = (0, -60)` in analysis.py). Roll (spin about the nose) is never used.
5. **Terrain**: `vision.terrain.analyze_landing` with that tilt.
6. **Mosaic**: `vision.mosaic.build_mosaic`.
7. Files into the run folder: `landing.png`, `mosaic.png`, `flight.json`.

### 6.1 Landing zone (vision/terrain.py)

The question: can the dart anchor here? Pipeline:

0. **Dark landing check** first, on all frames: if 60 % or more of the landing frames have a central median grey below
   30 the verdict is NO_GO at once (a hole, crevasse, dark water, or the nose buried). A perfectly flat black frame
   is reported as "unknown, the link may be down: look before winching".
1. **Frames**: drop bad ones, keep the sharpest few (Laplacian variance).
2. **Region**: the ground below a levelled horizon when the dart lies on its belly or leans, else the central square
   (60 % of the short side), resized to 192 x 192.
3. **Features** (28 numbers, `FEATURE_NAMES`): brightness and colour moments, green, dark and specular fractions,
   contrast per octave (difference of Gaussians), edges, texture histograms (LBP), orientation entropy, coherence,
   autocorrelation, crack fraction. Ratios wherever possible so exposure and distance matter less.
4. **Classifier**: z-scored features, a regularised linear discriminant (LDA), then up to two prototypes per class;
   probabilities by softmax over distances. Classes: `bedrock`, `hard_ground`, `loose_soil`, `sand_dust`,
   `vegetation`, `water_void`, plus `unknown` (low confidence or far from every class).
5. **Score** 0 to 100: probability weighted mean of the base scores, hard ground 90, loose soil 65, vegetation 55,
   sand 25, bedrock 15 (30 with visible cracks), water 0, unknown 45. Minus points for slope over 10 degrees (from
   the rest tilt, else a rough texture cue). Low image quality pulls the score towards 50.
6. **Verdict**: GO at 60 or more, UNSURE from 40, NO_GO below 40 (`GO_MIN`, `UNSURE_MIN`). Very poor quality clamps it
   to UNSURE. The operator always decides: the verdict only orders the prompt's buttons.

Tuning: the class prototypes (`_PROTOTYPES_JSON` inside terrain.py) were learned from procedural textures at many
scales, blurs and exposures plus the landing frames of simulated realistic flights. On your own footage,
`python3 -m grappstar learn extract runs/...`, sort the pictures into class folders, then
`python3 -m grappstar learn terrain labelled` writes `calib/terrain_prototypes.json`, which is used from the next
start (delete it to go back). An ONNX model can replace the classifier (`serve --model file.onnx`,
`OnnxTerrainModel`; needs onnxruntime).

### 6.2 Aerial map (vision/mosaic.py)

While the dart arcs down its nose camera sweeps the ground around the landing point. `build_mosaic`:

1. Good frames between the start of the flight and the impact that mostly see ground (sky under 50 %), thinned, shrunk
   to 480 px wide.
2. Ground mask (no sky, no hazy band under the horizon).
3. ORB features, ratio test 0.75, RANSAC homography (4 px). A link between frames counts only with enough inliers and
   a sane scale, shear and perspective; up to 3 failed frames are bridged. The longest run of linked frames is
   chained to its last frame (nearest the landing).
4. Warp into one canvas, feathered blending, size capped.
5. Landing point: landed frames matched to the reference, else the image centre of the last flight frame (the dart
   flies nose first), corrected with the flight path and the attitude. A red marker is drawn.

Synthetic result (README section 13): landing marker median 0.06 m from the true impact point.

### 6.3 Flight analysis (vision/flight.py)

- **Phases** ON_RAIL, LAUNCH, FLIGHT, IMPACT, LANDED from video motion energy (frame to frame difference on a
  160 px grey copy) and, when the flight log is there, from the IMU: launch is the run over 4 g, impact the last run
  over 3.5 g after the push, landed when the reading stays at 1 g for 0.3 s. The BNO085 saturates near 78 m/s^2, so a
  saturated push only gives a lower bound on the speed.
- **Clock alignment**: dart time to Jetson time from `t_ms` samples of `/status` (`Dart.clock_offset`), else by
  matching the IMU launch spike to the video launch. The capture delay of the analog video
  (`dart_video_latency_s`, default 0.06 s) is subtracted.
- **Attitude** from the flight log quaternions, else roll and pitch from the horizon. **Horizon** per frame from a
  sky mask (bright, blue, smooth) and a robust line fit.
- **Range**: launch angle (IMU, else the fixed 34 degrees, else the horizon), muzzle speed (IMU, else `fuse_speed`: a
  search that fuses the flight time, the horizon track, the last frame with sky and the speed of the shot table as a
  starting guess), then a flight model with air drag and the pull of the line, fitted to the shot table, from the front
  of the rail (0.48 m up). Range is measured from the ground under the front of the rail.
- **Line out told to the base**: `Mission.tell_line_out` sends `set line_m` from the IMU-backed range (times 1.05
  plus 0.3 m, plus the loose line that the drum still gives off after the landing), or else from the shot table. A video-only range is never trusted for this.
- **Tuning**: `VID_T_LATE`, `VID_T_EARLY`, `VID_IMPACT_LATE_TYP`, `TRACK_SIGMA_DEG`, `POST_IMPACT_RISE_DEG`,
  `PRIOR_SIGMA` (top of the section in flight.py) can be overridden by `calib/flight_tuning.json`, which
  `learn flight shots.csv` writes from tape-measured shots together with `table_scale` (real range / table range,
  applied by ballistics.py to the expected distance and the range estimate; a shot that lands short is taken as a slower shot).

Synthetic result: range with the flight log median 1.2 % error (90 % of shots within 2.1 %), video only median 5.8 %.

### 6.4 Targeting (vision/target.py, campose.py, ballistics.py)

- `CameraModel(fx, fy, cx, cy, height_m, pitch_deg, roll_deg)` intersects the pixel's ray with flat ground: distance and
  direction from the point under the camera (positive = right).
- Where the numbers come from: `calib/intrinsics.json` (checkerboard pictures) and `calib/rovercam.json` (board flat on the
  ground: height, tilt), else the camera position in `base/spec/params.py` plus `deck_height`, else a Kiyo X guess
  (flagged as rough on the page).
- `campose.target_info_pivot` moves the result to the ground point under the front of the rail and the launch line.
- `detect_orange` finds the largest safety-orange blob for Auto target.
- `ballistics.py` gives the expected landing distance: 4.8 m with three springs, 3.5 m with two, 1.7 m with one (physics,
  34 degrees); the number of springs comes from the base (`set springs`), a measured distance from `range_m`.

### 6.5 Dart lens (vision/lens.py)

The Caddx Ant is a fisheye and the 720 x 480 NTSC capture squeezes a 4:3 picture (pixels about 0.89 as wide as tall).
`DartLens` uses OpenCV's fisheye model. Order of trust: `calib/dartcam.json` from
`python3 -m grappstar.vision.calibrate dart --images ...`, else `dart_hfov_deg` and `dart_aspect` from the settings,
else a 135 degree equidistant guess. `rectify(img)` is one `cv2.remap` per frame (about 1 ms). A field of view 15
degrees wrong moves the range under 3 % but bends the map edges: calibrate once (README section 7b).

### 6.6 How the vision was tuned, and what is still synthetic

Every threshold was set on synthetic flights (`sim/flight_video.py` profile `caddx`): the launcher speed from
the shot table with scatter, the dart's attitude and skid from the dart physics, the fisheye with an unknown field of
view, auto exposure lag, motion blur, analog noise, interlacing, capture delay, snow, torn and no-signal frames, in
daylight, overcast, low light and with a weak link. `python3 tests/eval_realistic.py --n 48` runs the whole analysis
on 48 such flights and prints the numbers in README section 13. None of it has seen real footage yet. After the first
real shots re-learn, in this order: capture delay (`learn latency`), range factor (`learn flight`), ground classes
(`learn terrain`), and check `REST_POSES_DEG` (README section 12).

## 7. Talking to the base and the dart

### 7.1 Base: contract C1 (comms/base.py)

Full contract: [`firmware/base/PROTOCOL.md`](../../firmware/base/PROTOCOL.md). Jetson side notes:
[`C1_NOTES.md`](C1_NOTES.md).

- **Link**: the ESP32-S3's own USB port, `/dev/ttyACM*`. One JSON object per line, at most 256 bytes.
- **Jetson to base**: `{"id": 17, "cmd": "tow", "max_n": 40}`. Every command gets exactly one reply, in order. Long actions reply
  when they start; how they end is an event.
- **Base to Jetson**: telemetry 10 times a second (20 while moving) and events (`COCKED`, `READY`, `FIRED`, `RESET`, `SEATED`,
  `LIMIT`, `CREEP`, `FAULT`, `ABORTED` ...).
- **Safety is in the firmware, not in the Jetson**: current limits, stall, contacts, the fire token, the watchdog. The
  Jetson adds prompts and the order of things on top.

### 7.2 Dart: contract C2 (comms/dart.py)

Full contract: [`firmware/dart/API.md`](../../firmware/dart/API.md) (firmware `kedge-dart-v5.2`, dart v37).

- **Link**: the dart is a WiFi access point, SSID `KEDGE`, password `grappstar`, `http://192.168.4.1`, plain HTTP GET.
  It serves one request at a time: 1 s timeouts, never poll `/status` faster than 5 Hz in total (the client spaces
  all calls 0.2 s apart and the mission reads the poller's cached status).
- **Answers**: 200 accepted (text event lines, or JSON for `/status` and `/flightlog`); **409 refused** with
  `refused: <reason>` (an answer, never retried blindly: `DartRefused`); 400 missing parameter; 503 flight log busy.
- **Endpoints used**: `/status` (phase, fault, battery, motors, seq, armed, landed, roll, pitch, warnings, `moving`,
  `t_ms` ...), `/key?c=&ms=` (hold to run, repeated every 0.15 s), `/stop`, `/auto` and `/auto?force=1`, `/release`,
  `/arm?on=1&auto=0`, `/flightlog` (`hz`, `t_launch_ms`, `t_land_ms`, `samples` of `[t_ms, qw, qx, qy, qz, ax, ay, az]`).
  `/video?on=` exists in the firmware but the Jetson does not use it.
- **Phases**: IDLE, ARMED, FLIGHT, LANDED, ANCHORING, ANCHORED, RELEASING, FAULT. Keys: `1`/`!` pods down/up, `2`/`@`
  righting leg out/fold, `3`/`#` drills in/out (`4`/`$` refused: no foot).
- **IMU axes**: the flight log is in the BNO085's own axes; `remap_flightlog(fl, imu_axes)` turns it into dart body
  axes (x nose, y left, z up) with the `imu_axes` setting from the bench test.
- **WiFi gaps**: waits give up only after 10 s with no answer at all. The dart itself stops a sequence that was started over WiFi after
  3 s without a request (`seq` `aborted`), and the wait then ends with that.

## 8. Video capture

- The dart camera: capture dongle, YUYV 720 x 480 at 30 fps, quality check on, 15 s ring buffer (RAM cap follows the
  window: 400 to 1200 MB), deinterlace off. The rover camera: Kiyo X, MJPG 1280 x 720 at 15 fps, 2 s buffer, no
  quality check.
- The format is always set explicitly, before the size: on JetPack the default JPEG path broke in August.
- `--gst` uses GStreamer pipelines instead of OpenCV's V4L2 backend (`nvjpegdec` for MJPG); not the default.
- At FIRE the mission calls `hold(t_fire - 2 s)`: those frames are never dropped until the analysis is done (JPEG
  packed in RAM if needed; a forgotten hold ends after 300 s).
- At ARM both cameras record to `runs/<run>/dart_shot<n>.avi` and `rover_shot<n>.avi` with frame time sidecars, so
  `replay` and `learn` see exactly what the mission saw.
- The page shows MJPEG streams at up to 12 fps (`/stream/dart.mjpg`, `/stream/rover.mjpg`).

## 9. Configuration files and defaults

| File | Written by | Read by | Holds |
|---|---|---|---|
| `jetson/settings.json` | you (copy of `settings.example.json`) | `cli.py serve` | defaults for every `serve` option; unknown names give a warning |
| `calib/intrinsics.json`, `calib/rovercam.json` | `calibrate intrinsics`, `calibrate mount` | campose | rover camera lens and position |
| `calib/dartcam.json` | `vision.calibrate dart` | lens | dart fisheye |
| `calib/flight_tuning.json` | `learn flight` | flight.py, ballistics.py | `table_scale`, video timing |
| `calib/terrain_prototypes.json` | `learn terrain` | terrain.py | the re-learned ground types |
| `base/out/d51/physics/d51_physics.json` | base physics | ballistics.py, sim | the shot table |
| `setup/99-grappstar.rules` | install.sh | udev | fixed device names |

Every mission number is in `MissionConfig` at the top of `mission.py`, with a word on where it comes from.

Environment variables: `GRAPPSTAR_BALLISTICS` (another shot table), `GRAPPSTAR_FLIGHT_TUNING`, `GRAPPSTAR_TEST_TIMEOUT`.

## 10. Tests

```bash
cd jetson
python3 -m pytest                  # fast suite, about 20 minutes (pytest.ini adds -m "not slow")
python3 -m pytest -m slow          # the real base firmware logic and the real dart firmware simulator; needs g++ and make
(cd ../firmware/dart/sim && make)  # build the dart simulator first, else its tests are skipped
bash check_all.sh                  # both
python3 -m pytest tests/test_mission.py -x -q    # one file, stop at the first failure
```

On a PC use a virtual environment with `numpy<2`, `opencv-python-headless`, `pyserial`, `pytest`. The last counts are in
`REPORT.md`.

| Area | Files | What is checked |
|---|---|---|
| Base client | `test_comms_base.py`, `test_comms_serial.py`, `test_base_realsim.py` | the protocol against the simulated base, the same probes against the real firmware logic |
| Dart client | `test_comms_dart.py`, `test_dart_v31.py`, `test_dart_v4_round11.py`, `test_dart_realsim.py` | refusals, WiFi gaps, hold to run, flight log, against the mock and the real dart firmware |
| Mission | `test_mission.py`, `test_drag_in.py`, `test_mission_realsim.py` | whole missions with a scripted operator, faults at each step, STOP, recovery, the gentle wind-in |
| App and page | `test_app_unit.py`, `test_app_sim.py`, `test_ui.py`, `test_ui_page.py`, `test_cli.py` | actions, the simulator end to end, the server's checks, the page |
| Video and vision | `test_video_*.py`, `test_flight.py`, `test_terrain*.py`, `test_mosaic.py`, `test_lens.py`, `test_target*.py`, `test_ballistics.py`, `test_learn.py` | accuracy on artificial flights, verdicts, lens, targets |
| Reviews | `test_review*.py`, `test_xcheck_findings.py` | one test for every bug found by the reviews |

`systest/` in the repository root runs whole missions with the real base firmware, the real dart firmware and this program together.

## 11. The simulator

`python3 -m grappstar serve --sim` builds a `SimWorld` (sim/world.py) instead of the hardware links: a `MockBase`, a `MockDart`,
a shared model of the dart and the line, an artificial dart flight that plays when the base fires (`--sim-landing` picks the
ground, `--sim-seed` another flight), and a rover view with an orange marker.

Others:

- `python3 -m grappstar mockbase --pty` prints a `/dev/pts/N` path that the real client opens like the USB port.
- `tools/basesim`: the real firmware logic with its simulated mechanics behind a serial port (`make`, `./basesim --pty`).
- `firmware/dart/sim` (`kedge_sim`): the real dart program on a PC behind its HTTP interface.

## 12. Words used in the code

| Word | Meaning |
|---|---|
| C1, C2 | the two contracts: base serial protocol, dart HTTP interface |
| D45, D51, D54 ... | numbered design decisions in `base/spec/DECISIONS.md` |
| cock, fire, RESET, phase | launcher drawn, released, back at rest; `phase` REST, COCKING, COCKED, FIRING, RESETTING |
| take-up | winding in the line that a draw step has made loose |
| creep, drag-in | the gentle wind-in while the dart drills |
| fire token | 6-digit number from `arm`, valid 3 s, needed by `fire` |
| SW_SEATED (S), SW_HOME (H), SW_INDEX (I) | dart in the launcher; carriage at the front; the bumps of the main gear |
| line_m | the base's estimate of the line that is out |
| tension_n, tension_cal | the pull worked out from the motor current; whether it was calibrated |
| verdict | GO, UNSURE, NO_GO for the landing ground |
| hold (camera) | frames pinned from 2 s before the shot until the analysis has them |
| run folder | `runs/<YYYYMMDD-HHMMSS>/`, one per mission |
