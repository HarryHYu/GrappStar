# GrappStar Jetson code guide

A map of the software in `jetson/`: what every module does, how a mission runs step by step, how the vision works
and is tuned, how the Jetson talks to the base and the dart, which files configure it, how it is tested and how the
simulator works. Read `JETSON_SETUP.md` first to get it running.

The code is a Python package, `grappstar`, run as `python3 -m grappstar <command>`. Target: Jetson Orin Nano,
JetPack 6.2, Python 3.10 (the code keeps to 3.10 syntax; the tests also pass on 3.13). Required packages: numpy (below
2), OpenCV, pyserial. Everything else (the web server, HTTP to the dart, JSON, threads) is the Python standard library,
so nothing extra has to be installed in the field. onnxruntime is optional.

This guide describes the Jetson code on branch `dart-v1` as of 8 Dec 2026 (commit `543b10b`; nothing under
`jetson/grappstar/` has changed since `451d8b6`, 11 Nov 2026). That code is written for the D50 base (selector drum,
aim, capstan wraps) and the v34 dart with firmware v4.3. Section 12 describes the D51 MVP base that is replacing D50 and what it
means for this code. Section 13 lists things in the code that look broken or out of date.

## Contents

1. Folder layout
2. The big picture (diagram) and the threads at run time
3. Every module in one table
4. The App: what the page talks to
5. The mission state machine, step by step (diagram)
6. Vision: landing zone, aerial map, flight analysis, targeting, and how they are tuned
7. Talking to the base and the dart (protocol summaries)
8. Video capture
9. Configuration files and defaults
10. Tests: how to run them, what they cover, the result on 8 Dec 2026
11. The simulator
12. D51 MVP base: the new sequence and what changes here (diagram)
13. Things that look broken or out of date
14. Words used in the code

---

## 1. Folder layout

```
jetson/
  README.md              setup and operation reference (sections 0 to 13)
  INTERFACES.md          the internal interfaces between modules (for programmers)
  REPORT.md, REPORT_VISION.md, CONTRACT_REQUESTS.md   history of the work rounds
  docs/                  JETSON_SETUP.md, CODE_GUIDE.md (this file), C1_NOTES.md, img/ (diagrams), the PDF
  requirements.txt       numpy<2, pyserial, pytest (OpenCV from apt on the Jetson)
  settings.example.json  copy to settings.json (site settings for serve)
  pytest.ini, check_all.sh   test settings; fast and slow suites
  setup/                 install.sh, check_env.py, 99-grappstar.rules, grappstar.service, hotspot.sh
  grappstar/             the package (below)
  tests/                 about 45 test files plus evaluation scripts
  tools/basesim/         C++ harness: the real base firmware logic behind a fake serial port
  calib/  runs/          made at run time: calibrations, mission logs (not in git)
```

The package reads three files from elsewhere in the repository when they exist: `base/out/ballistics.json` (the
launcher's range table, C3), `base/spec/params.py` (camera mounting position, the default tension constant), and
`firmware/base/grappstar_base/params_gen.h` (only the mock base, for its version string). So keep the whole
repository on the Jetson, not just `jetson/`.

## 2. The big picture

![Module structure: who calls whom](img/modules.png)

In words: `cli.py` parses the command. `serve` builds an `App` (app.py) and hands it to the web server
(ui/server.py). The App owns everything live: the base client, the dart client, two cameras, the target and the
mission. The browser only ever calls `App.status()` (polled about three times a second) and `App.action(name, args)`
(button presses). When the operator presses Start mission, the App creates a `Mission` (mission.py) that runs the
whole shot in its own thread, sends motion commands to the base and the dart, and asks the operator through prompts
shown on the page. After the landing the mission calls `analysis.run_post_flight`, which runs the vision modules on
the buffered dart video and the dart's flight log.

Threads while `serve` runs:

| Thread | Started by | Job |
|---|---|---|
| HTTP server (one thread per request, one per open video stream) | ui/server.py | page, `/api/status`, `/api/action/<name>`, MJPEG streams |
| base reader | comms/base.py `BaseClient` | reads every line from the USB port, matches replies to commands, keeps the latest telemetry, queues events, reconnects |
| base-status | app.py | sends `status` once a second (the shot phase is only in the status reply) |
| dart poller | comms/dart.py `DartPoller` | `GET /status` at 5 Hz, the only regular dart poll (the dart serves one request at a time) |
| camera "dart", camera "rover" | video/camera.py `Camera` | grab frames, quality check, ring buffer, recording, reconnect with backoff |
| mission | mission.py | the step machine (only while a mission runs) |
| base-keepalive | mission.py | `ping` every 0.4 s during a mission, so the base's host watchdog (2.5 s) stops the motors if the Jetson stalls |
| sim threads | sim/world.py | only with `--sim`: mock base, mock dart HTTP server, flight renderer |

## 3. Every module in one table

### Entry, glue and logs

| Module | What it does |
|---|---|
| `__main__.py` | `python3 -m grappstar` calls `cli.main()` |
| `cli.py` | the command line: `serve`, `cameras`, `snap`, `base`, `dart`, `mockbase`, `mockdart`, `calibrate`, `replay`, `learn`, `solve`, `selftest`. Reads `settings.json` as defaults for `serve`. Also `base console` (type commands, watch telemetry) and `base fire` (bench shot) |
| `app.py` | `AppConfig` (all start options) and `App` (section 4) |
| `mission.py` | `MissionConfig` (every mission number), `Mission` (section 5), helpers `dart_seated`, `sw_closed`, `approach_max_s`, `k_is_factory`, the dart fault texts |
| `rover.py` | `RoverDrive` hook for the tow: today `OperatorRover` asks the operator to drive; `AutoRover` is a template for a drivable rover |
| `jlog.py` | `JLog`: JSON lines log (`runs/system.jsonl`, `runs/<run>/mission.jsonl`), keeps the last 200 human lines for the page |
| `replay.py` | `replay_run(folder)`: re-runs the post-flight analysis on a recorded run folder (video, flight log) and summarises the log |
| `learn.py` | re-learn on real footage: `extract` (landing pictures to sort), `latency` (capture delay), `flight` (range factor and video timing from tape-measured shots), `terrain` (classifier with your labelled pictures) |
| `selftest.py` | eight quick checks without hardware (mock base, mock dart, ballistics, terrain, targeting, flight analysis, web page) |
| `analysis.py` | `run_post_flight`: lens rectification, flight analysis, landing frames, dark landing check, rest tilt from the IMU, terrain verdict, mosaic, files `landing.png`, `mosaic.png`, `flight.json`. Every step is guarded: a failure gives UNSURE with the reason, never a crash |
| `ballistics.py` | contract C3: loads `base/out/ballistics.json` (else the placeholder in `data/`), `solve(range)` gives the rail pitch, flight time, line out, apex; applies `calib/flight_tuning.json` `table_scale` |
| `campose.py` | rover camera model: calibration file, else the camera position in `base/spec/params.py`, else guesses; moves a target from the camera to the rail pivot and launch line (camera 0.15 m ahead and 0.19 m right of the line) |

### comms/

| Module | What it does |
|---|---|
| `base.py` | `BaseClient`: USB serial JSON lines (contract C1). Reader thread, replies matched by `id`, latest telemetry `tel`, event list with `event_mark()` / `wait_event()`, `wait_tel()`, helpers for every command, `safe_stop()`. Opens the port exclusively and without resetting the ESP32 (DTR high, RTS low). A `HELLO` line (base restart) fails every waiting command with `BASE_RESET`. Also `PipeEnd` / `pipe_pair` for the in-process mock |
| `dart.py` | `Dart`: HTTP GET client for the KEDGE dart (contract C2): `status`, `status_cached`, `key`, `hold` (repeat a key every 0.15 s), `stop`, `safe_stop`, `arm`, `auto`, `release`, `flightlog`, `wait_phase`, `clock_offset`. `DartPoller` (5 Hz). `remap_flightlog` (IMU chip axes to dart body axes) |
| `mock_base.py` | `MockBase`: a simulated base that answers C1 like the firmware (same refusal codes and order, events, telemetry, drum and launcher timing on a scaled clock), plus a `World` model of the dart and line. `serve_pty` puts it on a pseudo terminal |
| `mock_dart.py` | `MockDart`: the dart HTTP API v4.3 on a local port (phases, righting, anchoring, release, flight log, refusals, fault injection hooks) |

### video/

| Module | What it does |
|---|---|
| `frame.py` | `Frame(img, t, idx, quality, bad)`: one BGR image and its capture time (`time.time()`) |
| `capture.py` | `V4L2Source` (OpenCV V4L2 with the format set before the size), `GstSource` and pipeline builders (YUYV, MJPG with `nvjpegdec` or `jpegdec`), `ListSource` (in memory) |
| `camera.py` | `Camera`: background thread per camera; `latest()`, `jpeg()` (for the stream), ring buffer `buffer(seconds, since)`, `hold(t_from)` pins the flight frames (JPEG-packs them in RAM when over the cap), recording, `status()` |
| `quality.py` | `frame_quality(img)`: score 0..1 for analog video (snow, dropout, sync loss, freeze); `bad` below 0.4 |
| `deinterlace.py` | none, bob, blend, linear (default none: the vision was tuned on interlaced frames) |
| `record.py` | `Recorder`: MJPG AVI plus `<file>.frames.jsonl` with each frame's time, quality and bad flag; JPEG folder fallback |
| `replay.py` | `FileSource`: plays a recording back as a frame source with the original time stamps |
| `discover.py` | `find_cameras()`: `/dev/video*`, by-id names, formats from `v4l2-ctl`, role guess (Kiyo = rover, MS2109 = dart) |
| `synth.py` | synthetic bad analog frames (snow, blue screen, torn, rolled) for tests |

### vision/

| Module | What it does |
|---|---|
| `flight.py` | `analyze_flight`: flight phases from video motion and the IMU, clock alignment, attitude, horizon per frame, trajectory and range (section 6.3) |
| `terrain.py` | `analyze_landing`: landing ground class and GO / UNSURE / NO_GO verdict with reasons and a report image (section 6.1). Also a command line for re-learning the prototypes |
| `mosaic.py` | `build_mosaic`: aerial map stitched from the flight frames with the landing point marked (section 6.2) |
| `lens.py` | `DartLens`: the dart camera's fisheye model; turns every dart frame into a 100 degree pinhole view (section 6.5) |
| `target.py` | `CameraModel` (pixel to ground range and bearing on flat ground), `detect_orange`, `turn_advice`, `target_info` (section 6.4) |
| `calibrate.py` | rover camera intrinsics (checkerboard), mounting (board on the ground, or a marker), default Kiyo X model; dart fisheye calibration (`calibrate dart`) |

### sim/ and ui/

| Module | What it does |
|---|---|
| `sim/world.py` | `SimWorld` for `serve --sim` and the mission tests: mock base and mock dart linked through a shared `World`, a rover view with an orange marker, a pre-rendered dart flight played when the base fires |
| `sim/flight_video.py` | `render_flight`: synthetic dart flight video and a matching C2 flight log; profile `caddx` adds the real launcher speed, dart attitude, fisheye and the analog link |
| `sim/analog.py` | the analog chain model: auto exposure, sensor noise, sharpening, composite colour smear, FM noise, interlacing, YUYV or MJPG capture |
| `sim/terrain_textures.py` | procedural textures for the six ground classes |
| `sim/checkerboard.py` | synthetic checkerboard pictures through any lens (tests the dart calibration) |
| `ui/server.py` | stdlib `ThreadingHTTPServer`: page, status, actions (with the session token and same-origin checks), MJPEG streams, snapshots, result files, log download |
| `ui/static/` | `index.html`, `app.js`, `style.css`: the operator page (no external libraries, works offline) |

## 4. The App (app.py)

`App(AppConfig).start()` builds the links (or the `SimWorld` with `--sim`), starts the dart poller, loads the dart
lens and the rover camera model (logging which one it uses, and warning when uncalibrated), starts both cameras and
optionally an ONNX terrain model. Nothing blocks or crashes when a device is missing; links retry in the background.

`status()` returns one JSON-able dict the page renders: `base` (latest telemetry plus link, `seated`, shot `phase`,
`launcher` = REST, LOADED, NOT_KNOWN_SAFE or UNKNOWN), `dart` (latest `/status` plus link), `mission` (state, step,
history, open prompt, error, shot data, run folder), `cams`, `results` (flight, terrain, mosaic summaries, files),
`target`, `log` (last 12 lines), `config` (drag, tow limit, ballistics table name, calibration flags).

`action(name, args)` calls `act_<name>`. Errors come back as `{"ok": false, "msg": ...}`, never as exceptions.

| Action | Does |
|---|---|
| `start`, `recover`, `preflight` | start a mission; bring the dart home after an abort; run only the preflight checks |
| `answer` {prompt_id, choice, text} | answer the open prompt (the text must match what the operator saw) |
| `stop`, `estop`, `abort`, `clear` | STOP (mission abort, base stop first, then dart stop); ESTOP (base estop first, never delayed by the dart); clear a base fault |
| `target_click` {u, v}, `target_auto`, `target_range` {range_m, bearing_deg} | set the target from a tap, the orange marker, or a typed range; each recomputes the ballistic solution |
| `aim` {deg or range_m}, `mode` {to}, `neutral`, `unwrap`, `jog`, `decock` | manual base moves (refused while a mission runs) |
| `dart_key` {c, ms}, `dart_stop` | manual dart keys (at most 400 ms per press, the page repeats while held) |
| `set` {key, val} | page settings: `drag_n`, `tow_limit_n`, `check_n`, `retrieve_limit_n` (1 to 55 N). Base calibration stays on the CLI |
| `record` {on} | manual recording of both cameras |
| `analyse` | re-run the landing analysis on the dart buffer |

Targets: a tap gives a pixel; `campose.target_info_pivot` turns it into range and bearing from the ground point
under the rail pivot (the reference of the ballistics table, decision D29) and the launch line; `ballistics.solve`
then gives the pitch. The launcher has no yaw, so the page tells the operator how far to turn the rover.

## 5. The mission state machine

![Mission steps and branches](img/mission.png)

### 5.1 The framework every step runs in

- **One thread.** `Mission.start()` runs `_sequence()` (or `_recover_sequence()`) in a thread. The App passes it the
  base, dart, cameras, ballistics table, log, config, rover hook, a function that returns the current target, the
  run folder and the analysis function.
- **Steps.** `_do(name, fn)` sets the step (shown on the page, logged) and runs `fn`. If `fn` raises a known error
  (base refusal or fault, timeout, link loss, dart error, `StepFailed`), the base is stopped unless the firmware is
  already safing after a fault, dart motors are stopped if they could be running, and the operator gets a prompt:
  **Retry** (clears the fault and runs the step again), **Skip** (only CHECK, LANDING_ZONE, TIDY and COCK),
  **Abort**, or step specific choices (for example "Release and reshoot"). In launcher steps with the shot phase
  unknown it offers **Decock and re-aim** instead.
- **Prompts.** `ask(text, choices, danger)` shows a prompt and blocks until the page answers. Prompt ids are unique
  across missions, so a stale card on a phone can never answer a new prompt.
- **STOP.** `abort()` sets a cancel flag that every wait checks every 0.25 s, so STOP interrupts any step at once. All
  motion commands go through `self.go` (`_Motion`), which takes the same lock as STOP: nothing can be sent after
  STOP was pressed, and STOP can never slip between `arm` and `fire`. ESTOP aborts without a mission stop afterwards
  (a stop would cancel the firmware's estop move to NEUTRAL).
- **Watchdog.** During a mission the base's `host_timeout_s` is set to 2.5 s and a keepalive thread pings every
  0.4 s; on every exit it is set back to 0.
- **Events.** Before each command the mission takes `event_mark()` and then waits only for events after that mark
  (`wait_evt`), so an old event can never satisfy a new wait. The base answers a command first, then sends its events.
- **End.** On abort or failure the base and dart are stopped; if the spring may be drawn, the error says to press
  Decock. Recording stops and the dart video hold is released on every exit.

### 5.2 The steps (D50 base, `Mission._sequence`)

| Step | Base (C1) | Dart (C2) | Waits for | Operator |
|---|---|---|---|---|
| PREFLIGHT | `ping`, `status` | `/status` | checks: no fault, magnet, shot phase REST, drum not between parks, wraps 0, dart seated, base battery over 10.8 V, dart phase IDLE or ARMED, dart battery and current sensor, cameras connected, tension calibration, a target set | warnings: Continue or Abort; then **Base may move** |
| LAUNCH_MODE | `mode LAUNCH` | | `MODE` event (60 s) and telemetry `drum_pos` LAUNCH | |
| AIM | `aim deg` (pitch from `ballistics.solve`) | | `AIMED` (60 s) | **Aim** (the prompt says how far to turn the rover) |
| COCK | `cock` | | `COCKED` (40 s) | **Cock** |
| ARM | | `/arm?on=1&auto=0` (log only; refused while ANCHORED: release first) | | if the IMU is silent: Fire without IMU or Abort |
| FIRE | `arm` (gets a 6-digit token, valid 3 s), `fire token` | | `FIRED` (30 s). If FIRED is lost but the line is out, it carries on | **Fire**, then **FIRE NOW**. The dart video ring is pinned from 2 s before the shot |
| FLIGHT | telemetry `line_m` | `/status` via the poller | landed when the dart says LANDED, or two of (dart, line still for 1 s, video still), or the line still 3 s after the fire; 10 s limit | if nothing detected: Dart is down or Abort |
| LANDING_ZONE | `set line_m` (estimate) | waits for the dart to leave FLIGHT, `/flightlog` (riding out WiFi gaps of 10 s) | the analysis (section 6) | verdict prompt: GO gives **Anchor** first; NO GO and UNSURE give **Retrieve and reshoot** first |
| RAIL_LOW | `aim` to the lowest pitch if above 15 deg (D45) | | `AIMED` | |
| BASE_NEUTRAL | `mode NEUTRAL` after the launcher `RESET` | | `RESET`, then `MODE` | |
| WRAP | `wrap` | | `WRAPPED` (90 s; about 37 s from NEUTRAL) | |
| ANCHOR | | `/auto` (rights the dart first if needed, then pods and drills) | phase ANCHORED (260 s) | NOT_UPRIGHT: Release and reshoot or Force anchor; warnings: Tow anyway or Release and reshoot |
| TIDY | `tidy ms=3000 duty=0.3` | | `TIDIED` | |
| FLY_IN | `mode REEL` | | `MODE` | |
| CHECK | `reel until=tension max_n=check_n (15 N)` | | `LIMIT`, then a 2 s hold; with a load cell the tension must not fall below 70 % | failure: Release and reshoot |
| TOW | `reel until=tension max_n=tow_limit (40 N)`, `stop` between rounds | `moving` flag watched | `LIMIT` each round (60 s); stops at once if the dart says its anchor is moving | each round: **Take up slack**, **Rover free** or Abort (rover.py) |
| RELEASE | `stop` first (the worm holds the line) | `/release` | phase IDLE with `seq` "released" (180 s) | |
| RETRIEVE | `reel until=stop` on the capstan | | telemetry `line_m` down to 1.5 m, then `stop` | if the dart reaches the cradle on the capstan: slacken by hand, then Unwrap |
| UNWRAP | `unwrap` | | `UNWRAPPED`, `MODE` NEUTRAL | |
| FINAL_APPROACH | `retrieve duty=0.3 max_s=<firmware formula>` | | `SEATED` (DART_STUCK fault after `max_s`) | |
| LAUNCH_READY | `mode LAUNCH` | | `MODE` | |
| DONE | | | | the run folder is shown |

Branches:

- **Reshoot** (NO GO before the wrap, "Release and reshoot" at ANCHOR or CHECK): `reshoot()` releases the dart if it
  may be dug in, then `bring_home()`: RETRIEVE and UNWRAP only when the capstan is wrapped, then FINAL_APPROACH on the
  take-up. Then **Shoot again** goes back to LAUNCH_MODE. After 3 reshoots the mission ends at LAUNCH_READY.
- **Check failed**: release, bring home, LAUNCH_READY, DONE (start a new mission to shoot again).
- **Recover dart** (`act_recover`, after an aborted mission with the dart out): release if anchored, decock check,
  unwrap or wrap as the drum position needs, bring home, LAUNCH_READY.
- **TOW refused** when there is no load cell and the base's tension constants are still factory values (the base's
  `tension_cal` flag, or `k_n_per_a` equal to a known default): the estimate cannot be trusted (a test reached 61 N
  against a 40 N limit). Calibrate (firmware/base/CALIBRATION.md) or release.

`MissionConfig` holds every number above (`check_n`, `tow_limit_n`, timeouts, `approach_m`, `takeup_duty`,
`max_reshoots`, `rail_low_above_deg`, ...). `serve` sets `tow_limit_n`, `drag_n` and `imu_axes` from the command line
or `settings.json`; the page can change `tow_limit_n`, `check_n`, `retrieve_limit_n` and `drag_n`.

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

Synthetic result (README section 13): landing marker median 0.07 m from the true impact point.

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
- **Range**: launch pitch (IMU rail attitude, else the commanded pitch, else the horizon), muzzle speed (IMU, else
  `fuse_speed`: a search that fuses the flight time, the horizon pitch track, the last frame with sky and the C3
  table speed as a prior), then a ballistic model with drag fitted to the C3 table, from the rail exit (0.42 m up,
  0.10 m ahead of the pivot). Range is measured from the ground under the pivot.
- **Line out told to the base**: `Mission.tell_line_out` sends `set line_m` from the IMU-backed range (times 1.05
  plus 0.3 m) or else the ballistic solution's line out, capped by the table's maximum range. A video-only range is
  never trusted for this (a long estimate would seat the dart on the capstan).
- **Tuning**: `VID_T_LATE`, `VID_T_EARLY`, `VID_IMPACT_LATE_TYP`, `TRACK_SIGMA_DEG`, `POST_IMPACT_RISE_DEG`,
  `PRIOR_SIGMA` (top of the section in flight.py) can be overridden by `calib/flight_tuning.json`, which
  `learn flight shots.csv` writes from tape-measured shots together with `table_scale` (real range / table range,
  applied by ballistics.py to the aim and the range estimate).

Synthetic result: range with the flight log median 1.2 % error (90 % of shots within 3.2 %), video only median 4.4 %.

### 6.4 Targeting (vision/target.py, campose.py, ballistics.py)

- `CameraModel(fx, fy, cx, cy, height_m, pitch_deg, roll_deg)` intersects the pixel's ray with flat ground: range and
  bearing from the camera foot point (bearing positive = right).
- Where the numbers come from: `calib/intrinsics.json` (`calibrate intrinsics`, checkerboard pictures) and
  `calib/rovercam.json` (`calibrate mount`, board flat on the ground: height, pitch, roll), else the camera position
  in `base/spec/params.py` FRAMEWORK plus `deck_height`, else a Kiyo X guess (82 degree diagonal, flagged
  uncalibrated on the page).
- `campose.target_info_pivot` moves the result to the pivot ground point and the launch line (camera 0.15 m ahead,
  0.19 m right of the line).
- `detect_orange` finds the largest safety-orange blob for Auto target.
- `ballistics.solve(range, drag)` interpolates the C3 table (pitch rows 6 to 47 deg, drag columns), prefers the
  higher pitch when two exist (D29), and reports "too close" or "too far" outside the reach (2.64 to 4.8 m with the
  D50 table at 0.25 N). Line out = straight distance plus sag, times 1.10.

Synthetic result: targeting at 2.8 to 4.75 m within 4 % and 1 degree.

### 6.5 Dart lens (vision/lens.py)

The Caddx Ant is a fisheye and the 720 x 480 NTSC capture squeezes a 4:3 picture (pixels about 0.89 as wide as tall).
`DartLens` uses OpenCV's fisheye model. Order of trust: `calib/dartcam.json` from
`python3 -m grappstar.vision.calibrate dart --images ...`, else `dart_hfov_deg` and `dart_aspect` from the settings,
else a 135 degree equidistant guess. `rectify(img)` is one `cv2.remap` per frame (about 1 ms). A field of view 15
degrees wrong moves the range under 3 % but bends the map edges: calibrate once (README section 7b).

### 6.6 How the vision was tuned, and what is still synthetic

Every threshold was set on synthetic flights (`sim/flight_video.py` profile `caddx`): the real launcher speed from
the C3 table with scatter, the dart's attitude and skid from the dart physics, the fisheye with an unknown field of
view, auto exposure lag, motion blur, analog noise, interlacing, capture delay, snow, torn and no-signal frames, in
daylight, overcast, low light and with a weak link. `python3 tests/eval_realistic.py --n 48` runs the whole analysis
on 48 such flights and prints the numbers in README section 13. None of it has seen real footage yet. After the first
real shots re-learn, in this order: capture delay (`learn latency`), range factor (`learn flight`), ground classes
(`learn terrain`), and check `REST_POSES_DEG` (README section 12).

## 7. Talking to the base and the dart

### 7.1 Base: contract C1 (comms/base.py)

Full contract: [`firmware/base/PROTOCOL.md`](../../firmware/base/PROTOCOL.md) (firmware `base-1.3.1`). Jetson side
notes: [`jetson/docs/C1_NOTES.md`](C1_NOTES.md).

- **Link**: the ESP32-S3 DevKitC-1 native USB port (USB CDC), `/dev/ttyACM*`, baud ignored. Newline-terminated JSON
  objects, at most 256 bytes. Lines not starting with `{` (boot text) are ignored.
- **Jetson to base**: `{"id": 17, "cmd": "aim", "deg": 32.5}`. Every command gets exactly one reply, in order:
  `{"id": 17, "ok": true}` or `{"id": 17, "ok": false, "err": "NOT_IN_LAUNCH"}`. Long actions reply when they start;
  completion is an event.
- **Base to Jetson**: telemetry `{"tel": {...}}` at 10 Hz (20 Hz while moving): `state`, `mode`, `drum_deg`,
  `drum_pos`, `wiper_deg`, `rpm`, `amps`, `pitch_deg`, `cock`, `wraps`, `line_m`, `tension_n` (load cell only),
  `sw` (closed contacts by letter: `a b c` drum code, `l r` dogs, `n` N20, `H` carriage home, `G` gear gap, `L` rail
  low, `S` seated, `W` wrap arm, `I` index), `fault`, `vbat`. Events `{"evt": "NAME", ...}`: `HELLO` (restart),
  `BOOT`, `MODE`, `AIMED`, `COCKED`, `FIRED`, `RESET`, `WRAPPED`, `TIDIED`, `UNWRAPPED`, `SEATED`, `LIMIT`, `STALL`,
  `FAULT`, `ABORTED`.
- **Commands the Jetson uses**: `ping`, `status`, `stop`, `estop`, `clear`, `mode`, `aim`, `cock`, `arm`, `fire`,
  `decock`, `wrap`, `unwrap`, `tidy`, `reel`, `retrieve`, `jog`, `cal`, `set`, `get`.
- **Client behaviour**: reconnects by itself; a `HELLO` fails every waiting command (`BASE_RESET`); `wait_event`
  raises on `FAULT`, `ABORTED` and events with `ok: false`; the port is opened exclusively (a second program gets
  "port busy") and without resetting the board.
- **Safety in the firmware, not in the Jetson**: current trips, stall, interlocks, the fire token, the host watchdog.
  The Jetson adds prompts and sequencing on top; it never relies on itself for a trip.

### 7.2 Dart: contract C2 (comms/dart.py)

Full contract: [`firmware/dart/API.md`](../../firmware/dart/API.md) (firmware `kedge-dart-v4.3`, dart v34).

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
  righting leg out/fold, `3`/`#` drills in/out (`4`/`$` refused on v34).
- **IMU axes**: the flight log is in the BNO085's own axes; `remap_flightlog(fl, imu_axes)` turns it into dart body
  axes (x nose, y left, z up) with the `imu_axes` setting from the bench test.
- **WiFi gaps**: waits give up only after 10 s with no answer at all; the dart's own sequences keep running.

### 7.3 Ballistics table: contract C3

`base/out/ballistics.json` from the base physics model: `pitch_min`, `pitch_max`, `drag_n` (columns, N), `table`
rows of `pitch_deg`, `v_muzzle`, `range_m[]`, `t_flight_s[]`, `apex_m[]` (one value per drag column). Without it
`grappstar/data/ballistics_placeholder.json` (marked `placeholder`: the page warns). `GRAPPSTAR_BALLISTICS=<file>` or
`serve --ballistics <file>` picks another.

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
| `jetson/settings.json` | you (copy of `settings.example.json`) | `cli.py serve` | defaults for every `serve` option (JETSON_SETUP.md section 6.4) |
| `calib/intrinsics.json` | `calibrate intrinsics` | `calibrate mount`, campose | rover camera focal length, centre, distortion |
| `calib/rovercam.json` | `calibrate mount` | campose (App) | rover camera height, pitch, roll (+ intrinsics) |
| `calib/dartcam.json` | `vision.calibrate dart` | lens (App, learn) | dart fisheye model |
| `calib/flight_tuning.json` | `learn flight` | flight.py, ballistics.py | `table_scale`, video timing constants |
| `calib/terrain_prototypes.json` | `learn terrain` | terrain.py | re-learned classifier constants |
| `base/out/ballistics.json` | base physics | ballistics.py, sim | C3 range table |
| `base/spec/params.py` | base design | campose.py (camera position), mission.py (default `k_n_per_a`) | design numbers |
| `setup/99-grappstar.rules` | you (USB IDs), install.sh (base serial) | udev | fixed device names |
| `setup/grappstar.service` | install.sh `--service` | systemd | start at boot |
| `pytest.ini` | | pytest | `testpaths = tests`, `-m "not slow"` by default |

Defaults live in three places, which agree: `AppConfig` (app.py), `MissionConfig` (mission.py) and the `serve`
options (cli.py). Main values: base `/dev/grappstar-base`, dart `192.168.4.1`, port 8080, tow limit 40 N (1 to 55),
drag 0.25 N, check pull 15 N, retrieve limit 30 N, deck height 0.15 m, dart video latency 0.06 s, dart field of view
135 degrees (uncalibrated), imu axes `x,y,z`.

Environment variables: `GRAPPSTAR_BALLISTICS` (table file), `GRAPPSTAR_FLIGHT_TUNING` (tuning file),
`GRAPPSTAR_TEST_TIMEOUT` (seconds per test, default 180). `GRAPPSTAR_BUILD=D51` changes what `base/spec/params.py`
exports (section 12); the Jetson code was not written for it.

## 10. Tests

### 10.1 How to run

```bash
cd jetson
python3 -m pytest                  # fast suite (pytest.ini adds -m "not slow")
python3 -m pytest -m slow          # slow suite: the real base firmware logic (tools/basesim, built by the
                                   # tests) and the real dart firmware simulator; needs g++ and make
(cd ../firmware/dart/sim && make)  # build the dart simulator first, else its slow tests are skipped
bash check_all.sh                  # both
python3 -m pytest tests/test_mission.py -x -q    # one file, stop at the first failure
python3 -m pytest -n 4             # in parallel, if pytest-xdist is installed (optional)
```

On a PC use a virtual environment with `numpy<2`, `opencv-python-headless`, `pyserial`, `pytest` (as
`scripts/check_all.sh` says). Each test has a time limit (180 s, slow tests 600 s) from `tests/conftest.py`.

### 10.2 What they cover

| Area | Files | What is checked |
|---|---|---|
| Base client | `test_comms_base.py`, `test_comms_serial.py`, `test_base_realsim.py` (slow) | C1 against the mock base, the same probes against the real firmware logic, port open without resetting the board |
| Dart client | `test_comms_dart.py`, `test_dart_v31.py`, `test_dart_v4_round11.py`, `test_dart_realsim.py` (slow) | C2 rules (409, 5 Hz, WiFi gaps, hold contract, flight log, righting, NOT_UPRIGHT) against the mock and the real dart firmware simulator |
| Mission | `test_mission.py`, `test_mission_realsim.py` (slow), `mission_harness.py` | whole missions with a scripted operator: nominal, NO GO reshoot, failed anchor, faults at each step, STOP and ESTOP, recovery |
| App and page | `test_app_unit.py`, `test_app_sim.py`, `test_ui.py`, `test_ui_page.py`, `test_cli.py` | actions, the simulator end to end, the server's token and origin checks, the page's field names against the App |
| Video | `test_video_*.py` | capture with a mocked OpenCV, camera thread and hold, quality scores, deinterlace, record and replay, discovery parsing |
| Vision | `test_flight.py`, `test_sim_flight.py`, `test_realistic_flight.py`, `test_terrain.py`, `test_terrain_flight.py`, `test_textures.py`, `test_mosaic.py`, `test_lens.py`, `test_target.py`, `test_targeting_realistic.py`, `test_campose.py`, `test_ballistics.py`, `test_learn.py` | accuracy on synthetic and realistic flights, verdicts per class, lens calibration, targeting, ballistics, re-learning |
| Review rounds | `test_review_round1.py` to `test_review5_findings.py`, `test_xcheck_findings.py` | regression tests for every bug found by the independent reviews |
| Evaluations (not tests) | `eval_realistic.py`, `eval_terrain_flight.py` | print the accuracy tables (minutes to hours) |

### 10.3 Result on 8 Dec 2026

Run on a Linux PC (4 cores) with Python 3.13.18, numpy 1.26.4, opencv-python-headless 4.11.0, pyserial 3.5,
pytest 9.2.0 and pytest-xdist, in a fresh virtual environment. To keep other work in progress out of the result, the
suites ran on a clean export of commit `06056c6` (`git archive` of `jetson/`, `firmware/`, `base/out/`, `base/spec/`;
the Jetson code is the same as at `543b10b`):

- Fast suite (`python3 -m pytest -o addopts= -m "not slow" -n 4`): **465 passed**, exit code 0, 4 min 48 s with
  4 workers. (An earlier run in the shared checkout at `ccae4c8` gave the same.)
- Slow suite (`python3 -m pytest -o addopts= -m slow`, the dart simulator built with `make` in
  `firmware/dart/sim` and passed as `GRAPPSTAR_DART_SIM`): **31 passed**, exit code
  0, 5 min 38 s (without the dart simulator built, 26 pass and its 5 tests are skipped).
- `python3 -m grappstar selftest`: **ALL PASS** (8 checks; ballistics reach 2.64 to 4.8 m from
  `base/out/ballistics.json`).
- `python3 -m grappstar serve --sim`: starts, serves the page and `/api/status` with the simulated base and dart.
- Not run: anything on a real Jetson or with hardware attached.

## 11. The simulator

`python3 -m grappstar serve --sim` builds a `SimWorld` (sim/world.py) instead of the hardware links:

- **Base**: a `MockBase` connected through an in-process pipe, with the drum, aim, launcher, capstan and take-up
  timing of the firmware, in real time (`sim_time_scale` 1.0).
- **Dart**: a `MockDart` HTTP server on `127.0.0.1` (random port), the v4.3 API.
- **World**: a shared model of the dart (seated, flying, free, anchored) and the line. When the base fires, the dart
  launches, lands after the simulated flight time, and the line pays out to the range; after landing the dart lies
  free, or anchored after `/auto`, and the line goes taut under a tow.
- **Dart video**: a flight pre-rendered at start (`render_flight`, landing class from `--sim-landing`, seed from
  `--sim-seed`): the rail view before the shot, the flight in real time after the fire, then the landed view. The
  `--sim` world uses the pinhole profile, so the App loads a 100 degree pinhole lens and zero capture delay.
- **Rover video**: flat textured ground with an orange marker at 3.6 m, 5 degrees right, seen through the default Kiyo
  X model, so a tap or Auto target gives a real range and bearing.

Other simulators:

- `python3 -m grappstar mockbase --pty` prints a `/dev/pts/N` path that the real client opens like the USB port
  (`base --port /dev/pts/N ping`). `python3 -m grappstar mockdart --port 8780` serves the dart API locally (type
  `launch`, `land`).
- `tools/basesim`: compiles the real firmware logic `firmware/base/grappstar_base/base_logic.h` with the firmware's
  physics model `firmware/base/test/sim.h` and speaks C1 on stdin/stdout or a pty (`make`, then
  `./basesim --pty --speed 5`). The slow tests build and use it.
- `firmware/dart/sim` (`kedge_sim`): the real dart firmware sketch on a PC behind the HTTP API; the slow dart tests
  build and use it.

## 12. D51 MVP base: the new sequence and what changes here

`base/spec/D51.md` (v1.1, 8 Dec 2026) replaces the D50 base with a fire-and-reel MVP: **one wiper motor, and its
direction picks the job**. FORWARD cocks and fires through sprag #1 (the D50 launch drive); BACKWARD reels with a
spincast reel geared straight to the main shaft; sprag #2 becomes a backstop on the big gear so a backward (reel) run
never de-cocks the spring. The rail is fixed at **34 degrees** (best range about 3.5 m). There is no selector drum,
no aim train, no capstan unit, no AS5600 (the angle comes from a 6-bump index cam, SW_INDEX) and no load cell.

![D51 firmware sequence and the Jetson's part](img/d51_flow.png)

The base protocol for D51 (D51.md section 6): commands `cock` (cock plus the take-up of the slack the cock makes),
`arm`, `fire`, `reel` {max_n, or until stop}, `stop`, `retrieve` (slow approach until seated), `set line_m`, `cal`.
**Gone: `mode`, `aim`, `wrap`, `tidy`, `unwrap`, `decock`.** No decock exists: a cocked launcher is emptied only by
firing it with the tether attached; a fault during the cock is finished with `cock` then `fire`. The tow limit is
40 N by default with a **50 N cap** at the dart (D50: 55 N). The D51 spec does not change how the base is connected,
so it is still the ESP32-S3 DevKitC-1 on USB serial unless the new PROTOCOL.md says otherwise.

What this means for the Jetson code (none of it is changed yet on `dart-v1` at `543b10b`; the base firmware is being
rewritten in the same working tree right now):

| Module | Change needed for D51 |
|---|---|
| `mission.py` | drop LAUNCH_MODE, AIM, RAIL_LOW, BASE_NEUTRAL, WRAP, TIDY, FLY_IN, UNWRAP, LAUNCH_READY and every decock path ("Decock and re-aim", the LAUNCHER LOADED decock advice). The sequence becomes PREFLIGHT, COCK (with take-up), ARM, FIRE, FLIGHT, LANDING_ZONE, ANCHOR, CHECK, TOW, RELEASE, RETRIEVE (reel in to about 1.5 m), FINAL_APPROACH (`retrieve`). A NO GO reel-in needs no wrap. `params_default_k` reads `tow_tension_model` from params.py; the D51 constant is `D51.tension.k_n_per_a` (14.0) |
| `app.py`, `ui/static/` | remove mode, neutral, unwrap, decock, aim and drum jog; tow limit range 1 to 50 N; the launcher banner can no longer offer Decock (fire is the only way to unload) |
| `ballistics.py`, targeting | no pitch to solve: one range (about 3.5 m at 34 degrees); the page should tell the operator to move the rover until the target is in reach rather than give a pitch |
| `comms/base.py`, `comms/mock_base.py` | new command set, states (D51.md section 6: BOOT, IDLE, COCK, TAKE_UP, READY, FIRE, TOW, REEL_IN, APPROACH ...), telemetry and switch letters per the new PROTOCOL.md; a new mock base and a basesim build for the new firmware |
| `cli.py` | `base mode`, `aim`, `wrap`, `unwrap` subcommands go; `--tow-limit` cap 50 |
| tests | every mission and base test that uses the drum, aim or wraps |

The vision, the dart client, the cameras, the logs and the web server do not depend on the base mechanism and stay as
they are. This section is to be updated when the D51 PROTOCOL.md and the Jetson changes land.

## 13. Things that look broken or out of date

Found while writing this guide (8 Dec 2026). None of them breaks the fast test suite.

1. **D51 not implemented on the Jetson** (section 12): the mission, page, CLI, mock base and caps (55 N vs D51's 50 N)
   all still follow D50. Running today's code against a D51 base would fail at LAUNCH_MODE (`mode` is gone).
2. **The base tests will break when the D51 firmware is committed.** `tests/basesim_transport.py` builds
   `tools/basesim` from `firmware/base/grappstar_base/base_logic.h` (with `make`, whenever the headers change). Some
   fast tests (`test_comms_base.py`, `test_xcheck_findings.py`) and the slow base and mission tests drive that
   binary with D50 commands. The D51 firmware was being rewritten in the shared working tree while this guide was
   written, so the results in section 10.3 come from a clean export of the committed tree. Once the D51 firmware is
   committed those tests fail (or are skipped if basesim no longer builds) until the Jetson side follows.
3. `jetson/INTERFACES.md` says the default drag is "the LIGHT clutch 0.5 N (D24)". The code uses 0.25 N (D49, D50:
   `ballistics.LIGHT_DRAG_N`, `mission.DEFAULT_DRAG_N`, the CLI). The same file also shows `drag_n=0.25` in
   `analyze_flight`.
4. The page's Manual section heading says "keys 1 ! 2 @ 3 # 4 $" (`ui/static/index.html`), and `dart key --help` in
   cli.py lists `4 $` too, but the v34 dart refuses `4` and `$` ("no foot on v34"). The buttons themselves (app.js
   `DART_KEYS`) are right.
5. `comms/base.py` `SW_KEYS` (the letter to contact name map) still has the older set (`D` SW_DOG, no `l`, `r`, `n`,
   `G`, `I`). The mission does not use it (it reads the letters directly), but `tel_contact()` callers would miss
   those contacts.
6. `vision/terrain.py` module docstring describes the anchor as "a kick leg plants a foot auger" (dart v31); the v34
   dart has a righting leg and no foot. Text only.
7. `sim/flight_video.py` docstring says the dart camera is simulated as a pinhole "for simplicity"; profile `caddx`
   now models the fisheye. Text only.
8. `jetson/CONTRACT_REQUESTS.md` item 3 points to `jetson/docs/C1_AS_IMPLEMENTED.md`, which does not exist (the
   notes are `jetson/docs/C1_NOTES.md`).
9. `jetson/REPORT.md` "Open items" still lists items done since (the Caddx fisheye "not modelled", the fw-dart
   41e0d19 items, passing the dart lens into `run_post_flight`), and its "Verified" counts (397 and 465 tests) are
   from earlier rounds.
10. `jetson/README.md` section 1 says `git checkout main` (or `base-v1`); the current Jetson code is on `dart-v1`.
    `main` holds an older copy.
11. `analysis.REST_POSES_DEG` keeps -60 degrees (nose buried) as an expected pose; the dart physics says the v34 dart
    lies or leans, and REPORT.md flags it as open. To check on real landings (README section 12 step 4).
12. Small: `cli.py` `base --max-n` has no `type=float` (works, because the value is converted later); the hotspot's
    default password is the same `grappstar` as the dart's access point.

## 14. Words used in the code

| Word | Meaning |
|---|---|
| C1, C2, C3 | the three contracts: base serial protocol, dart HTTP API, ballistics table |
| D22, D29, D45, D51 ... | numbered design decisions in `base/spec/DECISIONS.md` |
| drum, collar, dogs | D50 selector drum that shifts the wiper between launcher and reel (gone in D51) |
| LAUNCH, NEUTRAL, WRAPPED, REEL | D50 drum parks |
| wraps, capstan, take-up | D50 reel: the line is wrapped 7 times on the capstan for the tow; the take-up winds slack onto the storage spool |
| cock, fire, RESET, phase | launcher: spring drawn, released, back at rest; `phase` REST, COCKING, COCKED, FIRING, RESETTING, UNKNOWN |
| fire token | 6-digit number from `arm`, valid 3 s, needed by `fire` |
| SW_SEATED (S), SW_HOME (H) | dart on the pusher; carriage on its front stop |
| line_m | the base's estimate of line out |
| tension_cal, k_n_per_a, free_a | the base's tension estimate from the wiper current and its calibration |
| verdict | GO, UNSURE, NO_GO for the landing ground |
| hold (camera) | frames pinned in the dart video ring from 2 s before the shot until the analysis has them |
| run folder | `runs/<YYYYMMDD-HHMMSS>/`, one per mission |
