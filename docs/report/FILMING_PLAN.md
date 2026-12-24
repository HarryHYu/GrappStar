# OLD: filming plan for the launcher of 8 December

**OLD. Do not use the distances and safety rules below.** They belong to a launcher and a dart that are not built any more. On a test day only `docs/safety/TEST_DAY_CARD_HAND.md` and `docs/safety/TEST_DAY_CARD_MOTOR.md` counts: free zone 20 m long and 10 m wide, everybody else 3 m behind. The ideas for the camera can still help.

**Outdated, see [FILMING_PLAN_2.md](FILMING_PLAN_2.md).**

What to film, from where and with which settings, so the footage shows the system working and gives the numbers
the project report still needs (`docs/report/GrappStar_Report.md` sections 7 and 9). The test stages are the ones in
`docs/build/TEST_PLAN.md` and the report's section 7: bench (dart, then base), then the field. Version 8 Dec 2026, for
the KEDGE v35 dart and the D51 MVP base (fixed 34 deg rail, spincast reel).

@@toc

## 1. OLD rules (do not follow, see the top)

- **Never fire without the tether attached** (decision D11). This includes dry shots with a dummy dart.
- **Keep clear of the line.** Stand beside the line, never in line with it, never step over a taut line. Nobody and no
  camera operator in front of the rail. Free zone 20 m long and 10 m wide.
- **Safety glasses** for everybody there, from the first spring on.
- **Everybody 3 m behind the rail while it is cocked, only one person at the crank, behind a board.** D51 has no spring guard and no de-cock: a cocked
  launcher is emptied only by firing it with the tether attached.
- Battery unplugged before any wire moves. `estop`, then lead #2's XT60, then the battery, before walking up to the
  base or the dart (build guide section 2). Cutting power does not release a drawn spring or a taut line.
- Cameras are set up and started **before** the base is cocked. Nobody walks out to adjust a camera during a mission:
  reach a downrange tripod only after the approach checklist, with the line slack.
- Drone (if used): pilot's local rules, line of sight, at least 10 m up, never over people or across the line below
  5 m, landed before anyone walks out.
- Do not fire at concrete, rock or packed gravel (the dart's couplers have no margin there).

## 2. Equipment

| Item | Why |
|---|---|
| Two or three phones with slow motion (60, 120 and 240 fps), one action camera if available | side slow-mo, wide, close-up, downrange |
| Three tripods (one low, under 0.5 m) and phone clamps | locked-off shots; every measurement shot is on a tripod |
| Drone or a high view (ladder or a phone on a painter's pole) | flight path, landing point on the tape grid, rover movement in the tow |
| 30 m tape measure, 10 pegs or small cones, chalk or flour | range grid: a marker every 0.5 m from 2 to 6 m downrange on the line of fire |
| 1 m scale stick with 10 cm black and white bands | muzzle speed and size reference in the slow-motion view |
| Luggage scale (0 to 50 kg), kitchen scale, hanging weights 10 to 100 g, a bag | pull test, bench tow, peel force, dart mass |
| Protractor card (printed, 0 to 90 deg) | pod deploy angle and leg angle in bench close-ups |
| Stopwatch or a phone showing a clock with tenths of a second | slate and timing |
| Laptop on the rover network (operator page, base console), spare USB data cable | logs and telemetry on screen |
| Power banks, spare phone storage (slow motion fills it fast: plan about 0.5 GB a minute at 240 fps) | |
| Shot log sheet (section 7) and a pen | |
| Safety glasses for everyone, gloves for line handling | |

## 3. Camera positions

Coordinates are metres from the ground point under the rail pivot: x downrange along the line of fire, y to the left
looking downrange (negative = right side), h = lens height. The dart is predicted to land 3.5 to 4.5 m downrange
(report section 5.6); keep every camera outside a 1.5 m band either side of the line of fire beyond the muzzle.

```
                                   high view: drone or pole straight down over x 2.5, about 12 m up

y +2  A  CAM A wide

y  0                      [BASE]> . . . . . . . . . . . .  [dart]  . . . . line of fire
                                                         landing zone 3.5 to 4.5
y -1                          C  CAM C close-up

y -2.5                          S  CAM S slow motion          D  CAM D low

y -4                                          B  CAM B side-on (tow)

     x -3    x -2    x -1    x 0     x 1     x 2     x 3     x 4     x 5     x 6
```

| Camera | Position (x, y, h) | Frames | Settings | Shows |
|---|---|---|---|---|
| CAM A wide | (-3, +2, 1.5), looking downrange past the base | base and the whole landing zone, like the render's cam:A (figure 1) | 60 fps, 4K or 1080p | cock, fire, flight, landing, righting, anchoring start; the overview for the highlight cut |
| CAM S side slow motion | (0.3, -2.5, 0.5), square to the rail plane, aimed at the muzzle | muzzle to about 1.5 m downrange, scale stick on the ground under the line of fire | 240 fps 1080p, exposure and focus locked, shutter 1/2000 s or faster if the app allows | launch, muzzle speed, the dart leaving nose first, line payout |
| CAM C close-up | 0.7 m from the base on the side away from the line, at mechanism height | big gear, carriage, spincast rotor and pin, or the seat (one per take) | 60 fps for cock and reel, 120 or 240 fps for the release and the pin | mechanism working; contact edges; the seat at the end of the approach |
| CAM D downrange low | (4, -2.5, 0.3), looking across the landing zone | x 3 to 5.5 on the line of fire | 120 fps 1080p for the whole run (one clip: impact, righting, drilling) | landing attitude, bounce, righting, pods and drills going in, the release |
| CAM B side-on | (2, -4, 1.2), looking at the line from the side | base, line and dart in one frame, like the render's cam:B | 60 fps | line going taut, tow, the rover moving, release, reel home |
| High view | drone over (2.5, 0) at about 12 m, camera straight down; or a pole camera 3 m behind the base | base to x 6 with the tape grid | 60 fps 4K | flight path, landing point on the grid, the line lay, rover travel in the tow |
| Dart camera | in the nose (Caddx Ant, 5.8 GHz) | what the dart sees | recorded by the Jetson app for every mission | flight, landing zone, the landing verdict |

![Figure 1. The render storyboard (render/out/shots_sheet.png): cam:A wide for launch to drills, then one cut to cam:B side-on for the line going taut and the tow. Framing the real CAM A and CAM B the same way lets the real footage and the render be shown side by side.](fig/fig10_storyboard.jpg)

### 3.1 Settings for every phone

- Landscape, on a tripod, stabilisation off, zoom at 1x (the main lens; digital zoom spoils measurements).
- Lock exposure and focus (long press on the subject) and lock white balance if the app allows; HDR off for slow
  motion.
- Light: sun behind or beside the camera, never into it. Overcast is fine for 60 fps; 240 fps needs bright daylight
  or the shutter gets slow and the dart smears (at 7 m/s a 1/1000 s shutter smears 7 mm, 1/250 s smears 28 mm).
- Do not disturb on; enough storage for the day; power bank connected for long takes.
- Measurement cameras (CAM S, CAM D, high view) are never moved between the shots of a series. Mark the tripod feet
  with chalk.

### 3.2 Sync and slate

1. Start every camera, the Jetson recording and the base console log.
2. Slate in front of each camera in turn: the shot ID written on a card, and a phone showing the clock.
3. One loud clap in view of CAM A and CAM S (a sharp audio spike to line the clips up).
4. Write the Jetson clock time of the clap in the shot log (the operator page shows it). The dart's own times
   (`t_ms`) are lined up from `/status` by the Jetson.

## 4. Shot list per test stage

ID scheme: BD = bench, dart; BB = bench, base; FD = field. Each row says what the footage proves and what to log at
the same time. "Telemetry" means the base console or operator page recording (`amps`, wiper angle, `vbat`, events);
"dart status" means `/status` from the dart (phase, `seq`, `current_mA`, `tilt_deg`, warnings) and its `/flightlog`.

### 4.1 Bench, dart (firmware/dart/BENCH_TEST.md, kedge/DART_PULLTEST.md part A)

| ID | What to show | Camera | fps | Log alongside | Report use |
|---|---|---|---|---|---|
| BD1 | Power-on: plug in, status page shows IDLE, INA219 ok, BNO085 ok | phone on the screen plus a close-up of the tail sockets | 30 | dart status | 7.5 |
| BD2 | Motor directions, loose motors: pods down, leg over the nose, drills screwing in (left clockwise, right anticlockwise seen from the pivot end) | close-up, top view | 60 | `current_mA` free and stall per motor | 7.5 |
| BD3 | Pods deploy and fold, assembled, with the protractor card behind the pivot | tripod, side view at pivot height | 60 and 120 | time, current, angle at the stop (46.75 deg designed) | 5.1, 7.5 |
| BD4 | Drills counter-rotating | close-up from the tip end | 120 | drill pair current | 5.2 |
| BD5 | Righting from the back on a towel, 5 tries | tripod side view, second phone from above | 60 | dart status `seq` and `tilt_deg`, stopwatch in frame | 5.3, 7.5 |
| BD6 | Righting from each flank, 5 tries each | as BD5 | 60 | as BD5 | 5.3, 7.5 |
| BD7 | Full `/auto` in a tray of damp soil at least 10 cm deep | low close-up across the tray | 60 | dart status every second, warnings, `soil_mA`, total time | 5.2, 7.5 |
| BD8 | `/release` in the tray: drills out, pods up | as BD7 | 60 | release time, any stall | 7.5 |
| BD9 | Stall and holding tests B1 to B3: lever on the output, luggage scale at 90 deg | close-up on the lever and the scale display | 60 | scale reading, lever length | 5.2, 5.3 (worm back-drive) |

### 4.2 Bench, base (docs/build/TEST_PLAN.md stages 0 to 5, 7, 7b, D51 version)

| ID | What to show | Camera | fps | Log alongside | Report use |
|---|---|---|---|---|---|
| BB1 | Coupon checks that pass (stills are enough) | phone stills | | coupon sheet | 7.2 |
| BB2 | Wiper alone: a forward jog turns the cock direction; free current on screen | close-up with the telemetry screen in frame | 60 | `amps`, `vbat`, wiper angle | 7.2 |
| BB3 | Contacts: press SW_HOME, SW_SEATED; turn the coupler past the 6 SW_INDEX bumps | close-up with telemetry in frame | 30 | `sw` changes | 7.2 |
| BB4 | Dry cock and fire with rubber bands instead of springs: cock, take-up (the backstop holds), release, reset | CAM C on the big gear and rack; second phone on the carriage | 60, and 240 for the release | telemetry, wiper angle at release (432.7 designed) | 5.5, 7.2 |
| BB5 | Spincast pickup pin: OUT on a backward run, IN within the first 20 to 34 deg forward | macro close-up on the rotor | 240 | wiper angle when the pin is in | 5.7, 7.2 |
| BB6 | Springs on, no dart, 6 shots: carriage hits the flexure stop | CAM S on the carriage and stop; CAM C on the big gear | 240 and 60 | cock current peak (about 4.4 A predicted, trip 6.5 A) | 5.5, 7.2 |
| BB7 | Spincast peel force: add hanging weights to the line until it peels | close-up on the weights and the spool front | 60 | the weight that starts the peel (0.8 N assumed = 82 g) | 5.7, 7.2 |
| BB8 | Reel-in and final approach with the dummy on a slack line: over the muzzle roller, tail first into the carriage, SW_SEATED | CAM C on the muzzle and seat, wide phone | 60 | telemetry, approach time, tension estimate | 7.4 |
| BB9 | Bench tow: luggage scale on a post at least 5 m away, 30 N then 40 N | close-up on the scale display; CAM B side-on | 60 | tension estimate against the scale (photo of the display at LIMIT), `amps`, line out | 5.8, 7.4 |

### 4.3 Field (stages 6, 8 and 9)

Run the field in three steps: dummy dart shots (stage 6), the anchor and pull test (stage 8), then full missions
(stage 9). Use every camera on every shot of stages 6 and 9.

| ID | What to show | Camera | fps | Log alongside | Report use |
|---|---|---|---|---|---|
| FD1 | Launch: carriage release, the dart leaving the muzzle nose first, line peeling off the spool | CAM S (main), CAM C on the spincast, CAM A | 240, 120, 60 | shot ID, cock current, peel setting | 5.5, 7.3 |
| FD2 | Flight: the whole arc and the line trailing | CAM A, high view, dart camera | 60 | dart flight log (50 Hz IMU) | 5.4 |
| FD3 | Landing: attitude at impact, bounce or skid, where it stops | CAM D, high view, dart camera | 120 | `peak_g`, impact time; tape the first contact mark and the rest position after the shot | 5.4, 7.3 |
| FD4 | Range: the dart on the tape grid | high view (straight down); after the approach checklist, a phone photo of the tape at the first contact mark | stills | range from the pivot ground point to the first contact and to the rest position | 5.6, 7.3 |
| FD5 | Righting (real dart) | CAM D | 120 | dart status `seq`, `tilt_deg`, righting time | 5.3 |
| FD6 | Anchoring: pods swing down, drills screw in, ANCHORED | CAM D (an action camera 1.5 m to the side of the expected landing spot, low, if one is free) | 120 | dart status, anchor time, warnings | 5.2, 7.6 |
| FD7 | Pull test by hand (stage 8): luggage scale on the tail line, 5 N steps, peg at the tail | close-up on the scale display and the tail peg; side view of the dart pitch | 60 | force at each step, tape reading of the tail movement, dart pitch (the pull script logs it) | 5.2, 7.6 |
| FD8 | Tow with the rover: line taut, rover moving toward the dart, the base stopping at its limit | CAM B, high view, CAM A | 60 | tension estimate, `amps`, `moving` from the dart, rover travel (tape marks beside the wheels) | 5.8, 7.7 |
| FD9 | Release and reel home: drills out, pods up, the dart dragged home, seated | CAM D at the release, CAM B, CAM C on the seat | 60 | release time, reel-in time, approach time, SW_SEATED | 7.4, 7.7 |

### 4.4 Measuring from the footage

- **Muzzle speed (CAM S).** Count the frames the dart nose takes to cross 1.0 m of the scale stick on the ground under
  the line of fire. Horizontal speed = 1.0 m / (frames / 240). The rail is at 34 deg, so the speed along the path is
  the horizontal speed / cos 34 deg (divide by 0.829). Predicted about 7.1 m/s, so about 5.9 m/s horizontally: 1.0 m takes about 41 frames.
  One frame of counting error is about 2.5 percent; average 3 shots. A free frame-by-frame tracker (for example Tracker
  video analysis) gives the same from two points.
- **Range.** Tape from the ground point under the rail pivot (mark it with a peg before the first shot) to the first
  contact mark, and to where the dart stops. Report both; the ballistics table is the first contact.
- **Flight attitude.** In the CAM S and CAM A clips, the nose should stay pointing along the path (nose first). Note any
  wobble or tumble.
- **Righting and anchor times.** From the impact frame to the dart going still upright, and to ANCHORED (dart status).
- **Tow.** The rover's travel from the tape marks beside its wheels in the high view; the line tension from the base
  log (estimate) and, in the bench tow, from the scale display.

## 5. Data to log with every take

| Data | From | How |
|---|---|---|
| Shot ID, date, time, take, which cameras ran | shot log sheet (section 7) | by hand |
| Base telemetry and events | base console or operator page | the Jetson keeps `mission.jsonl` and the recordings per run; keep the base console log for bench work |
| Dart status and flight log | the dart over WiFi | the Jetson app fetches `/flightlog` after each flight; save `/status` lines during bench tests |
| Motor currents | base `amps` (BTS7960 sense), dart `current_mA` (INA219) | in the logs above; note the peak by hand too |
| Battery voltages before and after | base `vbat`, dart `batt_V` | by hand at the start and end of each session |
| Range (first contact and rest) | tape | by hand, every shot |
| Peel force, tow limit and tension constants in use | base settings | by hand, every change |
| Luggage scale readings | the scale | photo or video of the display at each step |
| Soil and weather | squeeze test (dry crumbles, moist holds, wet smears), soil type, grass length, wind, temperature | by hand, per session |
| Shots on the springs so far, shear pin state, hook check | inspection | by hand, per session |
| Video file names | the cameras | rename at the end of the day (section 8) |

## 6. Checklists per filming day

### 6.1 Bench day, dart

Day before:
- [ ] Charge the 18350 cells (XTAR MC2), phones, power banks. Free phone storage.
- [ ] Firmware version noted (`/status` `fw`); bench test sheet printed; tray of damp soil ready.
- [ ] Protractor card, stopwatch, luggage scale, lever arm for B1 to B3.

On the day:
- [ ] Battery unplugged while setting up. Antenna on the VTX before any power.
- [ ] Tripod and lights; exposure and focus locked; protractor card behind the pivot.
- [ ] Slate and clap at the start of each test; shot ID on the card.
- [ ] BD1 to BD9 in order; write each result in the report's table 7.5.
- [ ] Pods and leg driven to their fold stops before each power-on (the firmware counts travel from there).

After:
- [ ] Back up the footage to two places; rename files; copy the status logs.
- [ ] Fill the measured columns in report section 7.5; note any surprises.

### 6.2 Bench day, base

Day before:
- [ ] Charge the 3S LiPo; check both fuses (20 A and 10 A).
- [ ] Three spare shear pins broken on the torque arm first time only (MEASURE_LIST G14, D44).
- [ ] Rubber bands for the dry cycles; hanging weights for the peel test; luggage scale and a post 5 m away for the
      bench tow.

On the day:
- [ ] Safety glasses on from the moment the springs go on. Everybody 3 m behind the rail while cocked, only one person at the crank.
- [ ] Tether tied to the dummy for every shot with springs.
- [ ] CAM C close-up and CAM S slow motion locked off before cocking; telemetry screen recording.
- [ ] BB1 to BB9 in order; note the cock current peak, the peel weight and the scale reading at LIMIT.
- [ ] Rover chocked for the bench tow; everyone beside the line.

After:
- [ ] Back up the footage; save the telemetry logs; fill tables 7.2 and 7.4.
- [ ] Inspect the flexure stop, the rack teeth, the big gear's last tooth and both spring hooks; note the shot count.

### 6.3 Field day

Day before:
- [ ] Charge everything: 3S LiPo, dart cells, phones, power banks, drone batteries.
- [ ] Check the weather (bright for 240 fps, low wind). Pick soft, open ground: moist loam is the target; no
      concrete, rock or gravel.
- [ ] Pack: tripods, tape, pegs, scale stick, luggage scale, glasses, gloves, shot log sheets, spare line, spare shear
      pins, tools.

On site, before the first shot:
- [ ] Mark the ground point under the rail pivot with a peg. Lay the tape along the line of fire; pegs every 0.5 m
      from 2 to 6 m; scale stick under the line at the muzzle.
- [ ] Place CAM A, CAM S, CAM D, CAM B and the high view as in section 3. Chalk the tripod feet.
- [ ] Lock exposure and focus on each phone; test-record 10 s from each and play it back.
- [ ] Clear the area: 20 m long and 10 m wide, nobody in it, everybody 3 m behind the rail.
- [ ] Preflight on the operator page; `require_seated` true; tow limit set by the stage 8 rule (never over 40 N for
      the first field tows).

Each shot:
- [ ] Shot ID on the log sheet. Tether tied and checked.
- [ ] Start every camera and the recording; slate and clap.
- [ ] Call "clear", check the area, then cock, take-up, arm and fire from the operator page.
- [ ] Keep every camera running until the dart is still (stage 6) or until the dart is seated again (stage 9).
- [ ] Approach checklist before anyone walks out. Tape the range (first contact and rest). Photo of the tape.
- [ ] Stop the cameras; note the file numbers on the log sheet.

After:
- [ ] Back up all footage and the Jetson run folders to two places before leaving.
- [ ] Rename files (section 8). Fill the report tables 7.3, 7.6 and 7.7 the same evening.
- [ ] Run `calib.py range` with the measured ranges after two or three good shots (TEST_PLAN stage 6 step 5).

## 7. Shot log sheet

| # | Shot ID | Date and time | Stage | Dart (dummy or real) | Peel N | Range first contact m | Range rest m | Muzzle m/s (video) | Result and notes | Files |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | | |
| 2 | | | | | | | | | | |
| 3 | | | | | | | | | | |
| 4 | | | | | | | | | | |
| 5 | | | | | | | | | | |
| 6 | | | | | | | | | | |
| 7 | | | | | | | | | | |
| 8 | | | | | | | | | | |

## 8. After filming

- File names: `YYYYMMDD_<shot ID>_<take>_<camera>.mp4`, for example `20261212_FD1_03_S.mp4`. Keep the original files;
  edit copies.
- Folder per day with the shot log (photo of the sheet), the Jetson run folders and the base console logs.
- For the report: a still strip of the launch (every 4th frame of CAM S), a landing and righting strip from CAM D, a
  drill close-up, the scale display at the tow limit, the range of every shot on a plot, and the pull test force
  against movement (the pull script draws it). Put the pictures in `docs/report/fig/` and replace the predicted
  values in the report with the measured ones.
- A 60 to 90 s highlight cut: CAM A wide launch, CAM S slow motion of the muzzle, the dart camera view of the
  landing, CAM D righting and drilling, CAM B tow, the dart seated again.
