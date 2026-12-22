# GrappStar base station spec

Status: v1.2 (3 Nov 2026, 12:30 Sydney; text synced to params 1.3.8 after the final cross-check). Everything here is binding, together with base/spec/DECISIONS.md (D1 onward)
and base/spec/params.py (the numbers). `params.py` holds every shared number;
this file explains them. Workers never edit either file: write change requests in your REPORT.md or NOTES.md.

## 1. Concept (baseline, binding)

One 12 V wiper motor (self-locking worm) drives the whole base. A main shaft runs coaxial with the wiper output and is
also the rail pivot axis (as in Harry's v10 launcher). A sliding dog collar keyed to the main shaft couples it to
either the LAUNCH output gear or the REEL output gear (both turn free on the shaft), or to nothing (NEUTRAL).

An N20 selector drum (right-angle self-locking worm N20) moves the collar and sequences everything else. The order is
physical, along one drum angle: LAUNCH, NEUTRAL, WRAP, REEL (D16). In the WRAP sector the collar stays in NEUTRAL
while a segment gear drives the wrap cup round the capstan (7 turns); REEL engages only with the wraps on. Turning
back unwraps first (collar in NEUTRAL, take-up running), then shifts. The N20 worm holds any drum angle unpowered.

- LAUNCH mode, wiper FORWARD: drive gear through sprag #1 turns the big gear on the rail, which draws the carriage
  rack back against the two springs, releases at the relieved last tooth (fire), and re-engages (reset). One big gear
  turn per shot.
- LAUNCH mode, wiper BACKWARD: sprag #1 freewheels; a pawl-free printed one-way element (swing-arm direction splitter)
  drives a printed self-locking worm stage, which turns the v10 crank-rocker: rail pitch oscillates between its limits.
  The worm holds the pitch while cocking.
- REEL mode, wiper FORWARD: the reel train turns the capstan (wind-in). Sprag #2 is the capstan backstop to the
  frame: the capstan never turns out, so the tow load holds in every drum state.
- TAKE-UP BUS (D15): every FORWARD wiper turn, in any mode, overdrives the storage reel through its slip clutch via a
  bus gear upstream of the dog and a forward-only swing idler: it winds the slack while cocking, tidies the line in
  NEUTRAL, takes up behind the capstan in REEL and during the unwrap. A drag brake parks the bus on backward turns.
- Payout at launch: the line bypasses the capstan and pays straight off the storage reel, which spins free on 2 x 608
  against the slip clutch set LIGHT (0.5 N at the line, D7) by the drum's brake track, reacting against the parked bus.
- Fault: wiper off, drum to NEUTRAL. Manual lever on the drum shaft end as the hand fallback.

## 2. World frame (binding)

Right-handed, millimetres. Origin: on the wiper output shaft axis, in the plane of the motor adapter plate face.
+X forward (launch azimuth, horizontal), +Y left looking forward, +Z up. The main shaft axis is the Y axis through
the origin unless v1.0 says otherwise (the wiper output shaft points along +Y or -Y: TBD by the layout).
Angles: rail pitch is measured up from +X. Drum angle 0 = LAUNCH. Wiper angle positive = FORWARD (the cock direction).

## 3. Ownership (binding): every part has exactly one owner

| Worker | Owns (geometry, kinematics, print orientation, assembly steps) |
|---|---|
| cad-drum | main shaft; wiper shaft coupler; dog collar; LAUNCH output gear and REEL output gear (with their dog faces and bushings or bearings on the main shaft); shift fork and its guide; selector drum barrel with all tracks (fork groove, brake track, segment gear and locking arc, code bumps); N20 mount and the N20-to-drum gears; wrap drive idler(s) up to the mesh with the wrap ring gear; drum position contacts; manual lever; AS5600 magnet holder on the main shaft end |
| cad-launch | everything driven from the LAUNCH output gear onward: launch input gear(s), sprag #1 hub and drive gear, big gear and its pin, rail (split for printing), cradle and barrel for the dart, carriage and rack, springs, spring anchors and any pulleys, front stop bumpers, dart pusher and tether exit at the tail, the aim train (swing-arm splitter, worm and wheel, crank, conrod, lug), rail pivot bushings or bearings on the main shaft, launcher contacts (dart seated, carriage home, rail low) |
| cad-reel | everything driven from the REEL output gear onward: reel input gear(s), capstan, capstan shaft, sprag #2 backstop hub (bolts to a frame block), storage reel and its 608s and axle, slip clutch with preload lever (the drum's brake track pushes this lever: reel owns the lever, drum owns the track), centrifugal shoes if used, wrap cup or arm with its ring gear and bearing, all line guides and eyes, the exit eye, reel contacts if any |
| cad-frame | base deck and rover mount, cheeks and bearing blocks for every shaft at the layout positions, wiper motor adapter plate (parametric), electronics bay (ESP32-S3 DevKitC-1, BTS7960, DRV8833, MP1584, optional HX711, fuse), AS5600 board bracket, guards and covers, cable routes, all joints between frame pieces (keys, M3 heat-set inserts) |
| physics | numbers only (stroke, ratios, clutch torques, wraps, ballistics table); no geometry |
| coordinator | params.py, this spec, the assembly timeline, integration |

Interface rules:
- A gear mesh across two owners: the owner of the driving side states the module, tooth count, face width and profile
  shift in its NOTES; the centre distance comes from params.py LAYOUT; the audit checks the mesh at 1 degree steps.
- Bearing seats in frame blocks: the shaft owner states the bearing (608, CSK20PP outer key, bushing) and the axial
  stack; the frame owner builds the seat from the shared library.
- Levers and cams across owners (brake lever, fork): the cam owner states the follower path; the lever owner states
  the lever geometry and preload; both use the same params.
- Contacts: the mechanism owner builds the printed contact (M3 screw head touching an M3 nut) in its parts; cad-frame
  routes the wires; fw-base owns the GPIO table.

## 4. Sensors and contacts (binding; positions are owned by the mechanism owner, GPIOs by fw-base)

Printed contacts: an M3 screw head touching an M3 nut, ESP32 internal pull-up, closed = LOW, firmware debounce 20 ms.
The full list with suggested GPIOs is params.SWITCHES.

| Name | Owner | Closes when |
|---|---|---|
| `SW_DRUM_A`, `SW_DRUM_B`, `SW_DRUM_C` | cad-drum | Gray code of the drum zone (params.DRUM.codes); 000 = broken wire fault |
| `SW_DOG_L`, `SW_DOG_R` | cad-drum | collar engaged with the LAUNCH dog ring / the REEL gear (checked during every drum move) |
| `SW_N20` | cad-drum | N20 in mesh (open = hand lever latched out) |
| `SW_INDEX` | cad-drum | 6-bump index cam on the main shaft (D12 fallback when the AS5600 has no magnet) |
| `SW_HOME` | cad-launch | carriage on its front stop (uncocked) |
| `SW_GAP` | cad-launch | big gear in its toothless gap (rest) |
| `SW_RAIL_LOW` | cad-launch | rail at its minimum pitch (crank low dead point) |
| `SW_SEATED` | cad-launch | dart tail against the pusher |
| `SW_ARM` | cad-reel | wrap cup ring at home (one pulse per cup turn) |
| `AS5600` | cad-drum (magnet cap), cad-launch (bracket on the aim housing) | wiper angle, multi-turn (magnet: any small disc edge-on, D12) |
| `HX711` (optional) | cad-reel (mount), cad-frame (board) | line tension |
| BTS7960 IS | cad-frame, fw-base | wiper current |

## 5. Layout (binding; numbers in params.LAYOUT)

- Main axis = world Y, 165 above the deck top (deck_top_z -165). The wiper motor sits on the -y side of the adapter
  plate with its gearbox and can ABOVE the axis (WIPER.orient_deg 90), so the body stays clear of the wrap cup.
- Main axis stack (world y): coupler with the printed shear-pin torque limiter 0.5..46 (D26); take-up bus gear
  m1.5 50T 40..48 (D25); REEL output gear m2 50T 50.5..62.5 (dogs to 69.5); dog collar 72..98 at NEUTRAL (stroke 7
  each way); LAUNCH dog ring 100.5..111 bolted to the launch sleeve flange; launch sleeve 111..193 (rail cheeks,
  two-layer big gear mesh, drive gear 26T m2.5 on sprag #1 at 142.5..158.5, splitter sun 170..182) with its outboard
  bushing and thrust face in cad-launch's aim housing at 187..193 (D23); d12 spigot through the sleeve to about 200;
  magnet cap 195..203; AS5600 bracket on the aim housing at about 205. Owners may move a part inside its band and
  must report the final numbers.
- Rail mid plane (drive gear, big gear) at y 140; the rail body spans about y 95..185 and stays above w 35 near the
  pivot so it clears the collar and dog ring at every pitch.
- Capstan axis 72.1 from the main axis at 255 deg (x -18.66, z -69.64): REEL gear 50T meshes the capstan gear 22T
  (capstan 2.27 x wiper). cad-reel's frame R sits with its origin at (x -18.66, y 33.5, z -69.64), R +X = world +X,
  R +Y = world +Z, R +Z = world -Y: the capstan gear plane (R Z -29..-17) lands on world y 50.5..62.5.
- Selector drum axis at (x 60, z -112), y 1..142, parallel to the main axis: front-below, clear of the big gear sweep
  (lowest z about -44) and of the reel gear zone (x up to about +8). The fork reaches up to the collar groove (y 82..88).
  The wrap idler (segment gear pinion plus a 42T m1.5 output gear) sits between the drum and the capstan (89 mm apart)
  and its output gear runs in the cup gear plane (cad-reel R Z -43..-35 = world y 68.5..76.5).
- Aim pedestal: crank centre at about (x 58, y 195, z -100.5), about 55 outboard of the rail plane (cad-launch).
- Electronics bay on the deck in front of the drum (x 110..240, y -70..60). Kiyo X camera mount and RC832 holder on
  the frame (D18), camera pose in params.FRAMEWORK.camera.
- Keep-out zones (params.LAYOUT.keep_out): the rail sweep, the wiper body, the line path.

## 6. Cross-owner interfaces (binding)

| Interface | Driving side | Driven side | Numbers |
|---|---|---|---|
| LAUNCH dog ring to sleeve flange | cad-drum ring | cad-launch sleeve | flange face y 111, OD 64, 3 x M3 at r 28 + 3 lugs; the ring's joint follows the sleeve |
| REEL output gear to the capstan drive | cad-drum m2 50T | cad-reel REEL idler m2 41T, then the C gear m2 22T on countershaft C (D50) | plane y 50.5..62.5; capstan still 50/22 x wiper through bevel 20:20, lane C and the rear train 20T / 58T / 20T |
| Take-up bus | cad-drum bus gear m1.5 50T on the outer coupler, plane y 40..48 | cad-reel c1 m1.5 46T on the stationary A0 sleeve, swing idler 30T, reel gear 20T, clutch hub 28T, T2 28T, lane T, spool 1:1 (D50) | centre 72.1, clutch disk 2.5 x wiper, no drag brake (D25) |
| Wrap train | cad-drum segment gear, pinion (4 turns), idler output 42T m1.5 in plane y 68.5..76.5 | cad-reel cup gear 24T m1.5, then the 1:1 riser to K2, bevel 18:18, lane K and the rear train 20T / 76T / 20T to the cup (D50) | centre 49.6; 7 cup turns across drum 62..302, ring at home (bottom) at both ends; locking arc holds the cup outside the sector |
| Brake track to clutch | cad-drum track 2 | cad-reel bar, crank and rocker at the clutch hub (fail-safe LIGHT) | LIGHT 0.25 N (fixed anti-overrun drag) / FIRM 5.0 N at the line, design pack r 27, per drum zone (params.DRUM.zones) |
| Fork to collar | cad-drum | cad-drum | groove y 82..88 at NEUTRAL |
| Launch sleeve far end | cad-launch sleeve journal | cad-launch aim housing bushing (housing on the deck, frame drills 4 x M3) | y 187..193, thrust face (LAUNCH engage pushes outboard) (D23) |
| Tether at the rail (D50) | cad-reel capstan eyelet on the low-aim line (params REEL_UNIT) | cad-launch's ONE 693ZZ pulley at the rail rear, the line runs under it | launch.line_entry: the tangent point; straight at the 6 deg tow pitch |
| Every bearing seat | shaft owner states bearing and stack | cad-frame builds the seat | shared library seats |
| Deck extension (D50) | cad-reel reel unit, lane posts, wall foot behind x -164 | cad-frame bolt-on extension tile (dovetails, inserts, M3 to the rover) | params REEL_UNIT deck_extension |

## 7. Drum zones (binding; params.DRUM = cad-drum drum_NOTES v4)

LAUNCH (-4..8, collar LAUNCH, clutch LIGHT, cup locked) / L_TO_N (8..32) / NEUTRAL (32..50, clutch FIRM) /
WRAP_PREP (50..62, clutch to LIGHT, cup lock releases at 60) / WRAP (62..302, collar NEUTRAL, clutch LIGHT, 7 cup
turns = 4 pinion turns x 42/24) / N_TO_R (302..340: cup locked, clutch LIGHT to FIRM 302..312, collar NEUTRAL until
318 then ramps to REEL) / REEL (340..352, collar REEL, clutch FIRM). Park targets (never on a code edge): LAUNCH 0,
NEUTRAL 41, WRAP_PREP 56, WRAPPED 314, REEL 347. End stops -4 and 352 (a 4 deg gap keeps the code ramps from
aliasing). Gray code (A B C): LAUNCH 100, L_TO_N 110, NEUTRAL 010, WRAP_PREP 011, WRAP 001, N_TO_R 101, REEL 111;
000 = broken common wire. SW_DOG_L / SW_DOG_R are checked during every move (the wrap window is never entered with
either closed). Unload jog before any shift out: 8 deg. A fault from REEL or N_TO_R goes to WRAPPED (314), never
NEUTRAL; a boot inside WRAP stops and reports; REEL jogs forward only.

## 8. Launcher and aim (binding; params.LAUNCH, params.AIM)

Coaxial launch sleeve with an integral key rib (D13), flange lugs and M3 screws to the dog ring (D37). Drive gear 26T
m2.5 face 11 on sprag #1 (keyed to the outer race); big gear 40T m2.5 in two layers (a 27-tooth sector layer with the
v10 relieved last tooth meshing the rack, a full 40T layer meshing the drive gear, D23) on the rail at 82.6 from the
pivot: 553.8 wiper deg per shot (release at 432.7). Two Century C-243 springs 1:1 (D30, D38): stroke 240.9, preload
23.8, 265 mm at full cock; fallback hole set F 8.5 mm rearward (256.5 mm). Carriage 85.8 g as built (target 70 g,
D36); stop is a printed PLA flexure, about 19 mm travel, peak about 295 N (D26). D50: one 693ZZ pulley on a fork at the
rail rear end; the line runs under it along the dart axis (the D36 guide; the path still only lengthens in the stroke). Aim: swing-arm splitter on backward turns (printed drag pad and clips, PPA-CF gears, D40),
self-locking worm, crank-rocker 6 to 47 deg, 10 wiper turns per crank cycle, aim only at HOME; every backward run in
LAUNCH trips at 3 A. Rail down to 6 deg before the wrap (D45). Retrieval funnel and lip roller at the muzzle; never
fire without the tether (D11).

## 9. Reel (binding; params.REEL, params.REEL_UNIT, D50)

Front gears on the reel wall under the main axis (frame R): the bus gear c1 with the forward-only swing idler drives the
clutch hub through the switched face slip clutch (LIGHT 0.25 N fixed anti-overrun drag / FIRM 5.0 N, set by the drum's
brake track through the bar, crank and rocker, fail-safe LIGHT; D15, D25, D49); the cup gear meshes the drum's wrap
idler (SW_ARM on its track). Three take-offs turn the drives into shafts along world X on the deck (lanes C, K, T, each
through one bevel pair 1:1): countershaft C (22T m2, from the REEL gear through a 41T idler), K2 (1:1 riser from the cup
shaft) and T2 (28T on the 28T clutch hub).

Reel unit on a bolt-on deck extension tile directly behind the launcher, in the rail plane y 140, no sideways turn of
the line. From the back: the free storage spool (d 40 core, d 62 flanges, 20 wide, axis along world Y, keyed on its
shaft in two 608s, driven 1:1 by lane T through a bevel and 16T / 34T idler / 16T), the capstan (axis along +X: P1 with
sprag #2 as the backstop, wind-in only; Harry's v7 drum; the v7 wrap cup in front with its ring hole turned AXIAL at
radius 26, ring at the bottom at home; capstan 50/22 x wiper through the rear train 20T / 58T / 20T; cup 7 turns through
20T / 76T / 20T), and the line from the pack top straight through the eyelet. The eyelet sits on the low-aim line (the
rail's dart axis at 6.01 deg extended back): the floor segment to the rail-rear pulley is straight at the tow pitch.
Above it the pulley drops with the rail and the line wraps round it (about 92 deg at 20 deg, 114 at 34, 125 at 47) and
leaves the eyelet mouth downward (params REEL_UNIT bends). Tow limit default 50 N (dart side, cap 55 N).

## 10. Firmware behaviour (binding; details in firmware/base/PROTOCOL.md)

Sequence (D16, D17, D22): boot and rebuild state -> aim (backward, only at HOME) -> arm and fire (forward one shot; the
take-up winds the slack) -> flight -> LANDED (landing-zone verdict from the Jetson) -> unload jog, drum to NEUTRAL ->
WRAP at once while the line is slack (drum 62..302, wiper off) -> WRAPPED park (314) -> wait ANCHORED -> TIDY (forward by
time: the FIRM take-up pulls the slack through the free capstan) -> REEL fly-in (wiper creeping forward while the
drum enters REEL, then SW_DOG open) -> TOW (tow current limit) -> dart release -> reel in on the capstan until about
1.5 m remain -> unload jog -> drum back to the WRAPPED park 314 (collar to NEUTRAL) -> UNWRAP (drum
302..62 while the wiper turns forward at about 40 percent (the firmware cap), take-up only) -> NEUTRAL final approach on the FIRM
take-up until SW_SEATED (fault DART_STUCK after max_s, 10.1 step 17) -> LAUNCH. A no-go landing retrieves the unanchored dart on
the take-up (or after a wrap, on the capstan).
De-cock: from a partial cock run backward until SW_HOME and SW_GAP close. Refusals: no fire unless LAUNCH, SW_HOME,
SW_GAP, SW_SEATED and a valid token; aim only at HOME; no drum move unless the wiper is stopped; no leaving LAUNCH
unless SW_HOME; wiper backward refused outside LAUNCH except the 6 deg unload jog (params DRUM). Current trips (D8): ignore 50 ms
after a start; 3 A for 30 ms on every backward run in LAUNCH (D40), 5 A in capstan reel-in, 6.5 A while cocking;
tow limited by the dart-side tension estimate (D43, D46: at most 55 N), with the hard trip above it at the 50 N equivalent
averaged over 200 ms. Any fault: wiper off, drum to NEUTRAL, except when wraps are on, the spring is drawn, or the drum itself faulted:
then the drum HOLDS (D27).

### 10.1 C1 command sequence (binding, D35)

One sequence for the firmware, PROTOCOL.md, the Jetson mission, the mock base and the system test. Each line: what the
Jetson sends, what ends the wait. Everything else in C1 stays as PROTOCOL.md documents it.

| Step | Jetson sends | Wait for | Notes |
|---|---|---|---|
| 1 | `mode` LAUNCH | `MODE` ok | after every shift into LAUNCH the aim is forgotten |
| 2 | `aim` deg | `AIMED` | homes on SW_RAIL_LOW first |
| 3 | `cock` (optional) | `COCKED` | |
| 4 | `arm` | reply with `token` | valid 3 s |
| 5 | `fire` token | `FIRED`, then `RESET` | |
| 6 | dart LANDED: `set` line_m | reply | from the landing distance |
| 7 | (Jetson landing-zone verdict) | | NO_GO before the wrap: `mode` NEUTRAL (step 8), then straight to step 17 (take-up retrieve). NO_GO after a wrap: steps 12 and 15 to 17 (fly-in, capstan reel-in, unwrap, retrieve) |
| 7b | `aim` pitch_min (6 deg) | `AIMED` | D45: rail down before the wrap when the pitch is above 15 deg, so tow tension over the lip roller cannot push the carriage back (the line stays slack meanwhile) |
| 8 | `mode` NEUTRAL | `MODE` ok | may be skipped: `wrap` also starts from LAUNCH |
| 9 | `wrap` | `WRAPPED` | the drum parks at WRAPPED 314: cup locked, collar NEUTRAL, clutch FIRM. No `MODE` REEL here. Allow 90 s (about 42 s from LAUNCH at 8.1 deg/s) |
| 10 | dart `/auto` | dart phase ANCHORED | |
| 11 | `tidy` {ms, duty} | `TIDIED` | take-up only, by time (default 3000 ms, duty 0.3). `reel` until `slip` stays as an alternative |
| 12 | `mode` REEL | `MODE` ok (REEL) | the REEL fly-in from the park; the creep stops at the dog bite and any wind-in after it is tension limited (D41) |
| 13 | `reel` {duty 1, max_n, until `tension`} | `LIMIT` holding | the tow; max_n is the DART-side tension, at most 55 N (D39, D43, D46) |
| 14 | `stop`, then dart `/release` | `ABORTED`, then dart phase RELEASING and out of ANCHORED | the worm holds the line while the dart lets go |
| 15 | `reel` {until `stop`}, then `stop` at line_m about 1.5 | `ABORTED` | capstan reel-in |
| 16 | `unwrap` | `UNWRAPPED`, then `MODE` NEUTRAL | skipped when never wrapped |
| 17 | `retrieve` {duty 0.3, max_s} | `SEATED` | take-up final approach in NEUTRAL only (FAULT `DART_STUCK` after max_s: default the longer of 20 s and 10 s + 1.5 x line_m / v, v = 0.29 x duty - 0.03 m/s (about 0.057 at duty 0.3, physics retrieve.json), 30 s with line_m unknown, at most 600 s). Never seat on the capstan |
| 18 | `mode` LAUNCH | `MODE` ok | back to 2 |

Recovery: a fault or stop while cocking leaves the phase UNKNOWN: `decock` (same as `cal decock`), wait `RESET`, then
`aim` again (the decock turns the aim train). A fault in the tow or the check pull offers "Release the dart" (step 14
on), and a retry never restarts a pull that is already over the limit. A fault with the wraps on (REEL, N_TO_R, the
WRAP sector or the park) HOLDS the drum where it is (D27): the Jetson reads the `MODE` event (`DRUM_HELD` with the reason) and offers unwrap or retry.

## 11. Physics summary (owner: physics; base/physics/FINDINGS.md)

Physics on params 1.3.x (D36 rear line guide, carriage 80.5 g as built, two springs): 12.1 J stored, 6.85 m/s at the
muzzle, best range from the ground point under the rail pivot 4.19 / 3.76 / 3.39 m at 34 deg for a 0.5 / 0.75 / 1.0 N
payout brake, about 2.7 m at 6 deg; flight about 0.8 s, apex about 1.1 m. The carriage stop takes about 2.7 J, about
285 N peak on the 19 mm PLA flexure (D26 limit 300 N). The cock gears at face 11: safety factor 1.55 / 1.74 at the
5 N m shear pin. Tow sensing (D42, D43, D46, D50): line N = 17.0 x (I - I_free) - 3.0 at the capstan; with the D50
line (straight at the 6 deg tow pitch, the cup ring a plain eye, path gain 1.18) the DART side is 14.4 x (I - I_free) - 2.5,
and the tow limit means the dart side. A 50 N pull at the dart is about 5.5 A; the train can pull about 55 N at the
dart before 0.8 x the shear pin, so the cap is 55 N. The take-up final approach (FIRM 5 N, seating path gain about 1.17) gives the dart about 4.3 N against 2.1 to 2.6 N needed: margin about 1.7 or more. Every backward run in LAUNCH trips at 3 A (D40) and the aim gears
print in PPA-CF. The second spring pair is not supported in v1 (D38). The ballistics table for the Jetson is
base/out/ballistics.json (contract C3); the first test shots calibrate it (calib.py range, then ballistics.py
--v-scale).

## 12. Changing this spec

Owners move parts inside their bands freely and report the final numbers in their NOTES. Anything that moves an axis,
an interface or a zone edge goes to the coordinator first (REPORT.md or a message); the coordinator updates params.py,
this file and DECISIONS.md and tells everyone.

## 13. Decisions log

- See base/spec/DECISIONS.md (D1 to D19 and later). 3 Nov 10:45: baseline concept above (agreed plan + coordinator calls on the drum mechanism, sprag #2 as backstop,
  swing-arm aim splitter, main shaft = rail pivot). Harry was away and answered no questions; assumptions below.

## 14. Assumptions Harry must confirm (goes into the final MEASURE_LIST.md)

- Wiper motor: shaft diameter, flats or spline, end thread, mount hole pattern, housing size, torque and speed.
- Springs: rate and initial tension (hang a 1 L bottle on one spring, measure length before and after).
- Hardware box: M8 bolts or 8 mm rod for 608 axles (printed PPA-CF axles otherwise), a spare MP1584 for the drum N20,
  the 100 kg load cell + HX711.
- Rover: deck size and mounting holes; whether the Jetson should drive it.
- Dart build: v30 assumed.

## 15. D51 MVP base (binding from params 1.7.0, 11 Dec 2026; D51.md v3.0, DECISIONS D51 to D52)

D51 replaces sections 1 to 11 for the MVP build; the sections above stay as the D50 reference (branch
archive/d50-final). The D51 pipeline is `bash base/run_all.sh d51` (params overlay with GRAPPSTAR_BUILD=D51; modules
frame, drum, launch, winch; outputs in base/out/d51).

- Concept: ONE wiper motor, nothing shifts. FORWARD: sprag #1 in the drive gear drives the D50 launch train (cock to
  411 drive deg, full draw 424.8, release 432.7, rest 553.8; the sleeve's hex ring has 36 deg of play on the shaft).
  BACKWARD: the D52 winch drum winds (1.5 x the main shaft since D57); sprag #1 freewheels and sprag #2, a backstop in the big gear hub
  on a fixed stub, keeps a cocked carriage cocked. Stopped: the self-locking worm holds the cock and the tow.
- Winch drum (D52): behind the rail's rear end, its shaft along world y, centre at rail (u -236, w 57.7), 24.5 under
  the line axis (rail y -3.5, w 82.2: parallel to the dart axis through the v35 tail knot), so the line leaves the TOP
  of the drum tangentially on the line axis. Drum core r 20, groove 10, 12 m of 1 mm line to about r 29, flanges
  r 31.5. Clutch: a screw collar on a 2-start right-hand screw (lead 45 since D57, 45 deg flanks, d24) on the PPA-CF drum
  shaft, 6 dog teeth 5 tall; a light finger makes it lag: BACKWARD it screws into the drum's teeth, FORWARD out; a
  light drag pad on the far flange rim. The winch frame bolts to the mount block on the rail rear (4 x M3 x 20).
- Winch drive (spur gears only): coupler bus gear 30T m2.5 -> three equal 26T gears in a row on the gear stand's posts -> drum
  gear 20T (D57; one 76T idler and a 16T gear before).
- Rail: fixed at 34 deg by the end block. Three springs (D51i). Range 6.80 m at 34 deg with the 1.5 N drag pad and
  KEDGE v35; peak line tension in the stroke 8.3 N (the drum spinning up); physics base/out/d51/physics.
- Line: from the top of the drum STRAIGHT through the yoke post hole and the pusher hole to the v35 tail tie. No
  pulley, no bend; the lip roller on the carriage front takes the line down to a dart on the ground. Reload: tail first
  into the carriage until SW_SEATED. Line check per phase: base/out/d51/tether_check.json (at most 4.0 deg at the drum).
- Contacts: SW_HOME (GPIO 21), SW_SEATED (41), SW_INDEX (40, 6 lands of 24 deg on the coupler cam; GPIO 35 is octal PSRAM on some modules); BTS7960 RPWM 4 =
  FORWARD, LPWM 5 = BACKWARD, R_EN 6, L_EN 7, IS 1; VBAT 2. No AS5600, SW_GAP, SW_RAIL_LOW, drum codes, SW_ARM, HX711.
- Firmware sequence (D51.md section 6): COCK interleaved with TAKE_UP (24 steps: forward through the play and 17.1
  drive deg, then backward 29.3 deg to screw the collar in and wind that step's 9.7 mm or until 3 N; SW_HOME opening
  re-zeroes the count) -> FIRE in three stages (forward to the plateau 428.5, a take-up at full draw, forward through
  the play to the release and the rest: no slack at the shot) -> flight -> anchor -> TOW (backward, tension limit
  40 N, cap 50 N at the dart) -> release -> REEL_IN -> APPROACH (slow, until SW_SEATED; 20 N stop). No de-cock. Trips:
  cock and fire 8 A, take-up 3 A, tow 6.5 A (200 ms), reel-in 5 A, approach 3 A, 50 ms blanking. Tension: T_dart =
  14.8 x (29 / r_pack) x (I - I_free) - 1.5 (drive 0.90, path gain 1.02).
- Layout: one bolted unit (launcher, winch, motor, electronics) on two deck tiles; the Jetson Orin Nano on the deck
  front with its ports at the edge.
- Parts: 59 printed (D52), all bought parts in hand, nothing to buy (2 x CSK20PP, 1 x 693ZZ, 3 springs, 8 mm rod,
  wiper, ESP32-S3, BTS7960, the Jetson). No spring guard (D51c).
