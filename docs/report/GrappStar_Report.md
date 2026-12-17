# GrappStar project report (draft)

Engineering report draft, 8 December 2026. Repository branch `dart-v1`. Status: designed, simulated and software
tested; **not yet built or field tested**. Every number below comes from a file in the repository (path given) and is
a model or design value unless a section says it was measured. Section 9 lists the real data still missing.

@@toc

## Summary

GrappStar is a small rover self-recovery system. A base station on the rover fires an anchor dart (KEDGE) on a 1 mm
Dyneema tether. The dart flies nose first, lands, rights itself, screws two counter-rotating drills into the soil and
reports that it is anchored. The base then winds the tether and the rover winches itself toward the dart. Finally the
dart unscrews, lets go and is reeled home onto the launcher.

State at the time of writing:

- **Dart KEDGE v35** (11 Nov 2026): CAD final and audited (collision audit CLEAN at 1 degree steps, fits the launcher
  in all 1684 launcher states), 249.6 g, print pack and run sheet done (`kedge/pack_v35`). The drill tips rake back
  toward the tether like a tent peg, so the tow closes each drill pod onto a printed stop instead of loading the
  motor. Self-righting succeeded in 80 of 80 simulated loam landings and 20 of 20 in sand
  (`kedge/sim_righting/v35_check/v35_righting_tow.json`). Flight is nose first at every rail angle from 6 to 47
  degrees with the tether, and tumbles without it (`kedge/phys35/flight35.json`).
- **Base station**: the full D50 design (one wiper motor, selector drum, aim, capstan with a wrap cup, 197 printed
  part types) is archived on branch `archive/d50-final`. It is being simplified to the **D51 MVP**: the same wiper
  motor cocks and fires in one direction and reels in the other through two one-way (sprag) bearings and a
  spincast reel, at a fixed 34 degree rail angle, with about 55 printed part types (`base/spec/D51.md`). D51 CAD,
  physics and firmware are in progress.
- **Software**: base firmware (D50, base-1.3.1) passed 470 logic checks and 500 fuzz seeds on the PC; dart firmware
  v4.2 passed 313 logic checks, 15 simulator tests and 6 x 8000 fuzz episodes; the Jetson app passed 465 tests; the
  end-to-end system test ran the three real code bases together and passed 49 of 55 scenarios.
- **Predicted performance** (D51, model): about 3.5 m range at 34 degrees with the assumed 0.8 N spincast peel force,
  4.1 m at 0.5 N; tow limited to 40 N by default at the dart (cap 50 N); soil holding in the simulation 45 to 49.5 N
  in moist loam and about 17 N in dry sand.

The next step is to build and measure: the spring rate, the wiper motor, the spincast peel force and a soil pull test
decide most of the numbers above. Section 7 is the test plan with blank result tables, and `docs/report/FILMING_PLAN.md`
is the matching shot list.

## 1. Problem and goal

### 1.1 Problem

A small ground rover that bogs down, or has to climb a bank, needs an anchor point ahead of it to winch against.
Carrying an anchor out by hand defeats the purpose of a rover. The rover must place the anchor itself, at a
distance, in soil it has not prepared, and then get the anchor back so it can do it again.

### 1.2 Goal

Build a backyard-scale prototype that shows the whole loop from the rover, with no hand on the dart:

1. Fire an anchor dart on a tether from a base station on the rover.
2. The dart lands, rights itself if it landed on its side or back, and anchors itself in soil.
3. The base winds the tether and pulls the rover toward the dart, with the pull limited to what the anchor holds.
4. The dart releases on command and is reeled home and re-seated in the launcher, ready for the next shot.

The current phase is an **MVP**: fire and reel reliably, then demonstrate one anchor and one tow in moist loam. Aiming,
long range and hard ground are later phases.

## 2. System overview

![Figure 1. System overview: the rover with the D51 base station (left) and the KEDGE v35 dart (right). Solid lines are wires or shafts, dashed lines are radio links and the tether.](fig/fig01_system.png)

The system has three parts (figure 1):

| Part | What it is | Main hardware | Software |
|---|---|---|---|
| Rover and base station | launcher and reel on the rover deck, all driven by one 12 V wiper motor | wiper motor, BTS7960 driver, ESP32-S3 DevKitC-1, 2 x CSK20PP sprag bearings, 2 x Century C-243 springs, spincast reel, 20 m of 1 mm Dyneema; 3S LiPo 5200 mAh | `firmware/base` (ESP32-S3, JSON lines over USB, contract C1) |
| Rover computer | mission control, video, vision and the operator page | Jetson Orin Nano Super, Kiyo X camera, RC832 5.8 GHz receiver with USB capture | `jetson/` (Python package `grappstar`) |
| Dart KEDGE v35 | anchor that flies on the tether, rights itself and drills in | XIAO ESP32S3, 2 x DRV8833, INA219, BNO085, 2 N20 worm motors (deploy, righting leg), 2 drill gearmotors, Caddx Ant camera and Zeus VTX, 2S 18350 pack | `firmware/dart` (v4.3, WiFi access point, HTTP contract C2) |

Mission in short (D51 sequence, `base/spec/D51.md` section 6): cock, take up the cock slack, arm and fire, flight
(the line peels off the spincast spool), landing and the dart's landing-zone video, self-righting and anchoring,
tow with a tension limit, release, reel in, final approach until the dart is seated in the launcher.

![Figure 2. Render of the D50 base station with a KEDGE dart on the rail, on a workshop table (render/out/table_a.png). D51 keeps the D50 launch rail, carriage, springs, cock drive and electronics bay; the selector drum, aim train and capstan reel unit seen here are removed.](fig/fig02_render_base.jpg)

## 3. Requirements

The requirements grew with the project; the table records where each came from and how it is checked now.

| ID | Requirement | Target | Source | Status now |
|---|---|---|---|---|
| R1 | Launch the dart on its tether from the rover | first goal about 12 m (Sep 2026 die-spring launcher); with the two springs in hand the physics gives 4 to 5 m; D51 MVP accepts about 3.5 to 4.5 m at a fixed 34 deg | `docs/README_sep2026.md`, `base/physics/FINDINGS.md` F1, `base/spec/D51.md` 3 | model only |
| R2 | The dart flies nose first | angle of attack under 45 deg for the whole flight | `kedge/flight_sim.py` test, decision D11 | sim: met at 6 to 47 deg with the tether |
| R3 | Never fire without the tether attached | rule in every procedure | D11 (`base/spec/DECISIONS.md`) | procedural |
| R4 | The dart rights itself from any landing attitude | right and anchor without help | v34 brief, `firmware/dart/API.md` v4.3 | sim: 100 percent (loam 80/80, sand 20/20) |
| R5 | The dart anchors in moist loam | holds at least 20 N (test pass); first tows at or under 40 N | `docs/build/TEST_PLAN.md` stage 8, D46, D51 | sim: 45 to 49.5 N; needs a pull test |
| R6 | Tension-limited tow | default 40 N at the dart, cap 50 N (D51; D50 cap 55 N) | `base/spec/D51.md` 8, D43, D46 | firmware logic tested (D50); D51 firmware to write |
| R7 | The dart releases on command and is reeled home and seated without handling | SW_SEATED closes | BASE_SPEC 10.1, D51 6 | firmware and system test (D50) |
| R8 | One actuator for the whole base station | one 12 V wiper motor | design rule, `knowledge/SYSTEM_PLAN_2026-11-03.md` | D51: yes, and no N20 any more |
| R9 | Only parts in hand (608 bearings the one allowed purchase); print in PLA, PPA-CF for loaded gears and shafts; Bambu X2D | | `README.md` rules | design rule |
| R10 | Mechanical and electrical overload protection | printed 5 N m shear pin; current trips 3 to 6.5 A; tow tension estimate | D8, D26, D33 | design; trips tested in firmware sim |
| R11 | Live video from the dart for the landing-zone verdict | 5.8 GHz analog to the Jetson | system plan | Jetson vision tested on synthetic video only |
| R12 | Line strength above any pull the base can make | Dyneema break 667 N; D50 wiper stall at the line 223 N, at the shear pin 79 N | `base/physics/SUMMARY.md` | model |
| R13 | Dart energy for a mission | anchoring and release under 6 percent of the pack; video about 1.85 h | `kedge/DART_PHYSICS32.md` | model |
| R14 | No em dashes, plain black Arial documents, no names on documents | | `README.md` rules | this report |

## 4. Design evolution

### 4.1 Dart: v26 to v35

![Figure 3. Six dart versions, deployed, side view, nose on the left and tether on the right (kedge/outNN/img_deployed_side.png). Up to v33 a kick leg plants a foot auger ahead of the nose; v34 replaces it with a righting leg folded flush on the hull top; v35 turns the drill pods round so the tips rake back toward the tether.](fig/fig03_dart_evolution.jpg)

| Version, date | What changed | Why | Result |
|---|---|---|---|
| v26 (1 Nov) | First complete dart: Ø42 x 167 clamshell hull, kick leg swings 200 deg over the nose and plants a foot auger ahead of the dart, two drill legs swing 38 deg down the flanks, Ø14 augers 38 mm deep, raked tailward | the foot stops the nose lifting under the tether pull; the tailward rake points the drills into the pull | both augers had the same thread hand, so one would have unscrewed: rule "L and R opposite hands" (`kedge/HANDOVER_v26_original.md`, `kedge/CLAUDE.md` 5) |
| v27 to v29 (1 to 2 Nov) | new generator `kedge_v27.py`, opposite-hand Ø16 x 70 augers, pods 42.25 deg, foot N20 in the foot housing, firmware v3, 53-wire cut list | first buildable pack | `kedge/pack_v29` |
| v30 (2 to 3 Nov) | Ø17 x 72 augers, pods at y 31 | about 8 percent more holding | the dart the base station was sized for (D10: 279 g) |
| v31 (analysed 7 Nov) | packaging: power switch safe in the launcher cradle, keel wire channel, USB-C reachable, DRV8833 #3 off the dart (firmware v4), radial Ø13 augers on F693ZZ pairs | firmware v4 pin map, assembly and wiring room | physics found the problems that drove v32 to v35 (`kedge/DART_PHYSICS31.md`): the radial augers sweep sideways through soil (deploy needs 2.8 N m in loam against the worm's 0.21 N m stall, so only a milling deploy works), CG 6.8 mm above the axis (rolls onto a flank, no belly-down rest), and it tumbles without the tether |
| v32c (7 Nov) | drill gearmotors inside hollow sleeve augers (Ø22 flights), kick leg on the centreline, tether on a PPA-CF tail boom | owner's anchoring layout: bigger augers, symmetric kick | mass 286.8 g; drill release margin only 0.78 in loam: the sleeve could not unscrew above about 4 kPa cohesion (`kedge/DART_PHYSICS32.md`) |
| v33 (7 Nov) | tapered gimlet drills: motor in a short Ø18.7 hub, core Ø9.6 tapering to Ø6, buttress flight OD 16, pitch 12; steel M3 shaft as a spine; deploy 50 deg | cut the spin torque so the drills can unscrew | spin torque about 0.35 of v32, release margin about 2.2 (estimate); 270.3 g; CG still 7.9 mm high, still no belly-down rest |
| v34 (9 Nov) | the self-righting layout from the righting study: a righting leg replaces the kick leg and foot (one motor fewer), pods move to the tail and fold forward, cells in line on the belly for a low CG, tether tied in the tail face, both pods on one deploy worm with press-fit couplers, 14.6 g nose putty | land in any attitude and still anchor; simpler; lower CG | righting 100 percent in the sim; held 55 N in loam in 79 of 80 runs; but the deployed tips now pointed forward, away from the tether, so the tow pulled the pods open against the self-locking worm: about 0.9 N m at 55 N against a 0.21 N m drive stall (`kedge/sim_righting/v34_check`) |
| v35 (11 Nov) | pods hinge at the front (x 50) and fold aft along the flanks; deployed, the tips go down and back under the line like a tent peg; the hull halves, tray and righting leg reprinted, every other part reused | "the tow must close the pod onto its stop, never open it" | tow worm load 0.00 N m (the printed deploy stops take 4.24 N m for both pods); CG 7.6 mm further forward, so flight is more stable (peak angle of attack 23 deg against v34's 28); simulated loam holding 45 to 49.5 N (below v34, see 5.2) |

The pattern: every version was driven by a simulation or audit finding of the version before. v31 and v32 were
analysed for anchoring and release, v33 fixed release, v34 fixed the landing attitude and simplified the legs, v35
fixed the load path of the tow.

### 4.2 Base station: from the September plan to the D51 MVP

| Stage, date | Concept | Why it changed |
|---|---|---|
| September plan | external die-spring launcher (about 12 m, manual cocking), reel stack: staging spool, windlass with its own motor, capstan on the wiper through a sprag, pinch brake; 400 N tow target | the reel stack needed a second motor and was not planned in detail (`docs/README_sep2026.md`) |
| Overnight ground station (3 Nov) | one wiper motor: forward reels with an end-pull spincast reel, backward runs a launcher program gear (cock, sear, lift, shot, drop); fixed 35 deg fire; 47 parts (`kedge/gs`, figure 4) | rejected the next morning: it replaced the owner's self-wrapping capstan, fixed the angle instead of aiming, had no system swap and needed bought parts (`knowledge/SYSTEM_PLAN_2026-11-03.md`) |
| Full base, D1 to D48 (3 Nov) | one wiper motor plus an N20 selector drum (LAUNCH, NEUTRAL, WRAP, REEL) moving a dog collar; coaxial launch sleeve with sprag #1; crank-rocker aim 6 to 47 deg; capstan with 7 wraps laid by a wrap cup; take-up bus and slip clutch; about 230 parts in 5 CAD modules; audit, sim, print pack, firmware, Jetson app and system test in one day | the agreed system plan: aim, swap systems, keep the capstan |
| D49 (4 to 5 Nov) | reel unit on the tilting rail, so the line runs straight at every pitch | about 0.9 kg on the rail: too heavy for the launcher (`base/spec/proposals/D49_rail_reel_layout.md`) |
| D50 (5 to 6 Nov) | reel unit on a bolt-on deck tile behind the launcher; three bevel pairs and two idler trains; 197 printed part types, PLA 115 objects (about 4.6 kg, 124 h) plus PPA-CF 87 objects (about 1.9 kg, 89 h) | the straight D49 line at the tow pitch without weight on the rail; archived on `archive/d50-final` |
| D51 MVP (8 Dec) | direction selects the job, nothing shifts: forward cocks and fires through sprag #1, backward reels with a spincast reel geared directly to the main shaft; the second sprag becomes the big gear backstop; fixed 34 deg rail; target about 55 printed part types | owner's brief: "we want auto cocking and swapping between cocking and reeling... less parts when possible... this is just MVP, we just want to fire it and reel it" (`base/spec/D51.md`) |

Why simplify. D50 was complete on paper but large: about 200 printed objects and about 213 printer hours before
the first shot, with an N20 selector drum, a wrap cup and a capstan whose interlocks produced most of the design
decisions (D16, D22, D27, D35, D41) and most of the system-test findings (F4 wrap jamming against an anchored line,
F20 fly-in trips on a taut line, F21 tow overshoot on a stiff line). D51 removes the selector drum (24 part types),
the aim train (16), the capstan reel unit (85), the AS5600 encoder, the drum N20, its DRV8833 and its buck converter.
What it keeps is the part of D50 that every shot needs: the launch rail, carriage, springs, sprag cock drive, contacts,
coupler with the shear pin and the electronics bay. It returns to two ideas from the overnight ground station: the
spincast reel geared directly to the main shaft (so every forward run retracts the pickup pin before the shot) and a
backstop on the launch gear.

The price is: no aiming (the Jetson can only choose a target at the fixed range by driving the rover), no de-cock
(a cocked launcher can only be emptied by firing it with the tether on), and a range that depends on the spincast
peel force, which nobody has measured yet.

![Figure 4. The overnight ground station of 3 Nov (kedge/pack_gs/renders/01_overview.png): one wiper, spincast reel and program gear, fixed fire angle. D51 brings back its spincast reel and backstop on the D50 launch rail.](fig/fig06_gs_overnight.jpg)

## 5. Detailed design

### 5.1 Dart mechanics (KEDGE v35)

Source: `kedge/CLAUDE.md` section 5 (v35 block), generator `kedge/kedge_v35.py`, outputs `kedge/out35`, pack
`kedge/pack_v35` (run sheet and engineering report PDFs).

![Figure 5. KEDGE v35 deployed (kedge/out35/review/03_deployed_34_front.png): the pods hinge near the nose and the drill tips go down and back toward the tether (yellow), under the line.](fig/fig04_dart_v35.jpg)

| Item | v35 value |
|---|---|
| Hull | Ø42 clamshell split on the horizontal centreline, folded envelope x 0 to 152, y ±40.5, z -21 to 21.3 mm; flat tail face for the launcher pusher |
| Mass and CG | 249.6 g including 14.6 g nose putty; CG folded x 75.57, z +0.39 mm; anchored z -3.83 |
| Printed | 81.22 cm3: hull top and bottom, nose, tray, righting leg (PLA); couplers (PPA-CF); plates A, B PLA and C PPA-CF |
| Drill pods | pivot x 50, z 9.5, drill axis |y| 31.15; deploy 46.75 deg to a carved hard stop; one deploy N20 worm drives both pods through press-fit couplers |
| Drills | gimlets: flight OD 16, pitch 12, core Ø9.6 to Ø6, 43.5 mm deep; motor in the hub, M3 shaft as a steel spine; left and right opposite hands, counter-rotating so the dart does not twist |
| Righting leg | hinge x 33, z 14.5 on the top centreline, swings 0 to 178 deg; pad on the tail top 113 mm from the hinge, about 37 wide; folds flush in a dorsal groove |
| Tether | through two Ø2 holes in the tail face, tied to itself (bowline and stopper); the line pulls on the hull, on the axis |
| Interior, nose to tail | camera and nose putty, leg cradle, disc 1, deploy cradle with DRV8833 #1 and #2, disc 1b, two 18350 cells in line on the belly, rear disc, JST sockets, capacitor |

Assembly: tray populated in the open, tray into the bottom half, drill leads in, top half lowered over the motor
stubs, 8 radial M3 x 8 screws, pods, leg and skin plugs (`kedge/pack_v35/KEDGE_v35_run_sheet.pdf`). The right pod
covers the USB-C window, so the XIAO is flashed over USB before the pods go on and over WiFi (OTA) after.

### 5.2 Anchoring physics and the tent-peg rake

How the anchor holds. Each drill is a short pile loaded both down (holding the dart down as it pitches up about its
heel) and across its axis, with a smaller pull-out along it (see item 2 below; the v31 model treated it as a purely
lateral pile, so its numbers are an upper bound on the lateral part only). The soil resists with a passive pressure
that grows with depth and cohesion (Broms' lateral pile model in `kedge/dart_anchor.py`). In v31 the predicted
holding at 3 m from the rover was 8.3 N in dry sand, 45.5 N in moist loam with 5 kPa cohesion and about 290 N in firm
clay if the drills could install there, which they cannot (`kedge/DART_PHYSICS31.md`). Holding scales mostly with
cohesion: 23 N at 2 kPa, 45.5 N at 5 kPa, 83 N at 10 kPa (v31). The pull test sets this number.

The tent-peg rake (v35). A tent peg is driven with its head leaning away from the tent, so its tip points under the
load; a pull on the guy line then levers the peg against undisturbed soil instead of drawing it out. In v35 the pods
hinge forward and the deployed tips point down and back toward the tether, that is toward the rover that pulls.
Two things follow:

1. The tow moment on each pod tries to swing it further down, which drives it onto its printed deploy stop. The
   stop, not the worm gearbox, carries the load. In the simulation the deploy worm sees 0.00 N m in the tow; in v34
   (tips forward, line on the hull) it saw about 0.9 N m against a 0.21 N m drive stall.
2. At the moment the dart starts to slide (simulation, moist loam, median per drill) each tip carries about 23 N: 18.7 N
   downward and 13.5 N horizontal, that is 11.6 N along the drill axis (pulling it out) and 20.1 N across it. The line pulls
   62 mm above the tips, so the dart pitches nose up about its heel (about 13 deg before it slides) and the drills
   mostly hold the dart down rather than resist the pull directly. The augers cannot screw themselves in (their axis
   passes through the hinge); they mill their way in. The yard pull test (kedge/DART_PULLTEST.md) measures what the
   simulation cannot.

| Tow result (simulation, rover 3 m) | v34 (tips forward) | v35 (tips back) |
|---|---|---|
| Deploy worm torque in the tow | about 0.9 N m (tail tie) | 0.00 N m |
| Deploy stops (both pods) | | 4.24 N m, about 280 N on each stop face 8.5 mm from the pivot |
| Moist loam | held 55 N in 79 of 80 runs | moved at 45 to 49.5 N (median 49.0) |
| Dry sand | slid at 18.3 N | slid at 17.2 N |

Why v35 holds less in the simulation. The anchors are near the tail, so the pull pitches the nose up about the tail
edge (12 deg at 45 N), weight comes off the hull and both drills reach the simulation's 25 N isotropic soil cap. The
soil model does not credit a drill loaded sideways more than one loaded along its axis, which is exactly what the
rake changes. A soil pull test decides; the CAD was not changed for it (`kedge/V35_PROGRESS.md`).

![Figure 6. The tow with the front-hinged pod layout of v35 in the righting and tow study (kedge/reports/fig/sim_tow_front_layout.png): 49 N on the rope, 12 deg nose-up pitch, no load through either worm motor, about 2.4 N m on each printed stop.](fig/fig05_tow_sim.jpg)

Installing and releasing. The augers sweep sideways through the soil as the pods swing down, so the 0.21 N m deploy
worm cannot push them in by itself: the firmware runs a milling deploy (drills spinning, worm pushing and pausing,
up to 150 s, then a 60 s rest for motor heat). It stops when the drill pair reads over 67 percent of its stall (the
depth guard) and reports `depth_limited`. Release is the reverse: drills unscrew alone for 3 s, then the pods lift
while the drills keep unscrewing. The gimlet drills of v33 to v35 were sized so the 100 rpm drill motors can unscrew
them in loam (release margin about 2.2, estimate; `kedge/CLAUDE.md` v33 block). Firm clay is out of reach for these
motors: the documents say "loam and softer".

### 5.3 Self-righting

The v31 analysis showed that a folded dart does not come to rest belly down (CG above the axis): it leans about 36 to
42 deg on a flank, lies on its side or ends upside down (`kedge/DART_PHYSICS32.md`). v34 and v35 lower the CG to the
axis and add a righting leg. Policy (`firmware/dart/API.md`, `/auto`):

- tilt under 15 deg: anchor directly;
- tilt over 110 deg (on its back): the leg swings out over the nose and pushes the dart over end to end, then folds;
- on a flank: both pods swing down with the drills off until the low pod rolls it onto its belly;
- every 4th flank move is a leg flip; after 6 moves still not upright: fault `NOT_UPRIGHT`, reel in and fire again.

The policy was developed in a rigid-body simulation (Rapier physics, `kedge/sim_righting/index.html` simCore) and
checked on the v35 masses, pivots and stops (`kedge/sim_righting/v35_check`, one deploy worm on a rigid axle, line
tied in the tail face).

| Case | Runs | Righted and anchored | Righting time median / max |
|---|---|---|---|
| Loam, random landings | 80 | 80 | 7.0 / 17.1 s |
| Sand, random landings | 20 | 20 | 4.7 / 17.1 s |
| Loam, 5 named poses (belly, back, flanks, nose down) | 20 | 20 | 4.0 / 13.9 s |
| Sand, named poses | 10 | 10 | 4.0 / 13.9 s |
| Loam, fixed arrival paths 25, 35, 45, 57 deg | 40 | 40 | 5.9 / 14.5 s |

![Figure 7. Time to right itself against the roll at landing, 100 random v35 landings in the simulation. Belly-down landings need no righting; landings on the back take a leg flip (about 8 to 14 s).](fig/fig09_righting.png)

One load in the same runs needs attention: at the landing impact the simulation puts up to 2.1 N m (median 0.88 N m)
through the locked deploy worm, above its 0.21 N m drive stall, in 76 of 80 loam runs. A self-locking worm holds more
than it can drive, but its back-drive strength is not measured (the anchoring model assumed 0.6 N m). Bench test B2 in
`kedge/DART_PULLTEST.md` measures it; see the risk list.

### 5.4 Flight stability

The folded dart is aerodynamically unstable on its own: its aerodynamic centre (about x 40 mm at 10 deg) is well ahead
of the CG (x 75.6 mm), a static margin of about -0.9 calibre. Ballast cannot fix this at these speeds. What keeps it
nose first is the tether: the light payout drag pulls the tail back along the flight path and makes a restoring
moment. With the line tied in the tail face the tow arm is 76.4 mm (v34 68.9 mm), and the "neutral speed", above which
the airframe's unstable moment would win, is 11.7 m/s, well above the 6.8 to 7.1 m/s flight. This is why decision
D11 says never fire without the tether.

![Figure 8. Peak angle of attack in flight against the rail pitch, launch tip-off disturbance 0.4 rad/s nose up (kedge/phys35/flight35.json). With the tether both v34 and v35 stay under 45 deg; without it v35 tumbles at every pitch.](fig/fig08_flight.png)

| Rail pitch | Range (m) | Flight time (s) | Impact speed (m/s) | Path at impact (deg down) | Peak AoA with tether (deg) |
|---|---|---|---|---|---|
| 6 | 2.43 | 0.37 | 6.9 | 24 | 15.3 |
| 20 | 3.71 | 0.62 | 6.7 | 32 | 15.8 |
| 34 | 4.48 | 0.87 | 6.6 | 45 | 22.7 |
| 47 | 4.39 | 1.07 | 6.5 | 57 | 20.9 |

(v35, 6.8 m/s, 0.25 N line drag, tip-off 0.4 rad/s nose up; with a harsher 5 deg plus 1 rad/s disturbance the peak is
22 to 28 deg, still nose first. These ranges use the dart flight model, not the D51 spincast peel.)

Impact. The v32 analysis gives rigid-body upper bounds of about 120 g on soft soil, 450 g on gravel and 950 g on hard
ground at 34 deg; the BNO085 clips at 8 g in every case, and the PPA-CF couplers have a margin of only about 0.4 on
hard ground: do not fire at concrete, rock or packed gravel (`kedge/DART_PHYSICS32.md` item 9).

### 5.5 Base launcher and spring energy

Source: `base/spec/BASE_SPEC.md` section 8, `base/physics/SUMMARY.md`, `base/spec/D51.md` sections 1 and 4.

![Figure 9. KEDGE on the launch rail (render/out/table_dart.png): carriage and pusher behind the dart tail, the wiper motor and coupler in front.](fig/fig12_dart_on_rail.jpg)

Two Century C-243 extension springs (1.37 mm wire, catalogue 38.4 N maximum safe load, 302 mm maximum deflection)
pull a printed carriage along the rail; the carriage pushes the dart's tail face.

| Item | Value | Source |
|---|---|---|
| Spring rate and initial tension (assumed until the hang test) | 0.125 N/mm, 7.0 N | `base/spec/params.py` SPRING |
| Stroke, extension at full cock | 241 mm, 265 mm (D30; fallback hole set 256.5 mm) | D30 |
| Force per spring at full cock | about 40 N (4 percent over the catalogue rating, which is a 100,000 cycle figure) | `base/physics/FINDINGS.md` |
| Stored energy, two springs | 12.1 J | SUMMARY |
| Muzzle speed | 6.87 m/s with the 279 g D50 reference dart; about 7.14 m/s with v35 (249.6 g) | SUMMARY, D51.md 3 |
| Launch | peak 18 g, stroke 59 ms, efficiency (dart KE / stored) 55 percent | SUMMARY |
| Carriage stop | carriage 1.90 J plus spring 0.83 J at the stop; printed PLA flexure, 19 mm travel, peak about 287 N (limit 300 N, D6, D26) | SUMMARY |
| Cock torque and current | 2.93 N m, 4.7 A at the wiper (D50); about 2.6 N m, 4.4 A (D51) | SUMMARY, D51.md 8 |
| Cock trip | 6.5 A for 30 ms after a 50 ms blank | D33 |

Drive (D51). The wiper output turns a coupler with a printed PLA shear pin (about 5 N m, D26), then the main shaft. In
the forward direction sprag #1 (a CSK20PP in the 26T m2.5 drive gear) locks and turns the 40T big gear on the rail,
whose sector layer draws the carriage rack back and releases it at its relieved last tooth: 553.8 forward wiper degrees
per shot from rest, release at 432.7 (D50 kinematics, unchanged). New in D51: sprag #2 sits in the big gear hub on a
fixed stub as a backstop, so a backward (reel) run can never let the spring back-drive the gear. That makes it possible
to wind in the 0.24 m of slack the cock creates before the shot, and it is also why D51 has no de-cock.

### 5.6 Range model

Source: `base/physics/flight.py`, `base/physics/payout.py`, `base/out/ballistics.json` (contract C3).

The base flight model is a point-mass dart with drag, launched from the rail exit, trailing a bead-chain tether
(line weight, cross-flow and skin drag, ground contact) that pays out against a brake or a coupled reel model. Range
is measured from the ground point under the rail pivot (D29). Each review recomputed it independently; a blind
cross-check with no access to the code got the same muzzle speed (7.77 against 7.78 m/s on the same inputs).

| D50 numbers (two springs, 279 g dart) | Value |
|---|---|
| Range at 38 deg, payout drag 0.25 / 0.5 / 0.75 N | 4.79 / 4.25 / 3.77 m |
| Same shot without a tether | 5.16 m |
| Flight time and apex at 0.5 N | 0.91 s, 1.32 m |
| Impact at 0.5 N | 6.2 m/s, 55 deg down |
| Sensitivity | every 10 mm less spring extension costs about 0.15 m |

![Figure 10. Range against rail pitch: the D50 ballistics table for three payout drags (lines) and the D51 predictions at the fixed 34 deg rail for three spincast peel forces (markers).](fig/fig07_range.png)

D51 (`base/spec/D51.md` section 3, v35 dart at 7.14 m/s with the spincast end-pull peel): best range about 3.55 m at
30 deg and 3.52 m at 34 deg with the assumed 0.8 N peel; 4.12 m at 33 to 34 deg if the real peel is 0.5 N; about
0.3 N would be needed for 4.5 m. 34 deg was chosen because it is within 1 percent of the best at 0.8 N, it is the best
at 0.5 N, it keeps the tow push on the carriage under the spring preload (5.8) and the rail-rear fork about 75 mm above
the deck. The detailed D51 physics output (`base/out/d51/physics`) is still to come.

### 5.7 Spincast payout

Source: `base/spec/D51.md` sections 1, 2 and 5; `base/spec/params.py` D51 block; heritage `kedge/gs/gs_gen.py` and
`kedge/gs/physics_gs.py`.

A spincast reel has a stationary spool. In flight the line peels off the front of the spool over the rotor rim, so
the spool does not have to spin up (no overrun, no bird's nest), and the only drag is the peel friction. To reel in, a
rotor turns round the spool, a pickup pin pops out, catches the line and wraps it back onto the spool.

| Item | D51 value |
|---|---|
| Spool | stationary, 20 m of 1 mm Dyneema, core 36, flanges 58, 26 wide, 4 deg back taper; line pack radius 18 mm empty to 25.5 mm full |
| Rotor | PPA-CF, skirt and radial pin guide; geared directly to the coupler's 50T bus gear in both directions (D51.md: 34T reel gear, 1.47 x wiper; params.py 1.6.0 at the time of writing: 40T, 1.25 x wiper; the CAD run sets the final value) |
| Pickup pin | moved by a friction drag disc with a spiral slot: OUT when the rotor winds (wiper backward), IN when it unwinds (wiper forward) within the first 20 to 34 wiper deg |
| Peel force | 0.8 N assumed (the overnight ground station model); not measured |
| Line path | spool, axial eye in the cover, 693ZZ turn pulley under the pivot, under the rail floor, bottom and top pulleys at the rail rear (D36 positions), forward on the dart axis through the pusher hole to the tail tie |

Why the rotor has no one-way bearing of its own: the pin must be IN at the shot. A rotor on a one-way would sit still
at the shot with the pin still OUT from the last reel-in, and the first peeling loop would catch the pin. Gearing it
directly means every forward (cock or fire) run turns the rotor backward and retracts the pin; the cock stops short of
the release so the fire run retracts the pin before the carriage lets go.

### 5.8 Tow tension limit

There is no load cell in the MVP. The tow force is estimated from the wiper current measured by the BTS7960 current
sense: torque is roughly proportional to current above the free-running current, and the line force follows through
the reel radius and the path friction.

| Build | Estimate (dart side) | Limit | Hard trip |
|---|---|---|---|
| D50 (capstan, path gain 1.18) | T = 14.4 x (I - I_free) - 2.5 N | default 50 N, cap 55 N; first field tows at or under 40 N (D46) | 6.5 A averaged over 200 ms |
| D51 (spincast) | T = k_T x (I - I_free) - T0, with k_T depending on the spool fill (line radius 18 to 25.5 mm) | default 40 N, cap 50 N | 6.5 A averaged over 200 ms |

The D51 cap also keeps the push of the line over the muzzle roller on the carriage, T (1 - cos a), at most about 15 N
against the 19.9 N spring preload at 34 deg (D51.md section 8), so the tow cannot push the carriage off its home
contact. The estimate must be calibrated with a luggage scale at the line end (MEASURE_LIST G9, CALIBRATION.md); the
system test showed that with factory constants a simulated tow reached 61 N against a 40 N limit, and that even when
calibrated a short, stiff line overshoots (F21: 46.2 N in the mission run and 50.4 N at full duty for a
40 N limit, section 6). The worm gear holds the line
unpowered when the motor stops, so the base holds the tension it reached.

Other trips (D51): take-up 3 N target with a 3 A trip; reel-in 5 A; final approach limited to 20 N (D41) with a 3 A
trip; 50 ms blank after every start (D8).

### 5.9 Electronics

Source: `docs/build/SYSTEM_ELECTRICAL.md`, `firmware/base/WIRING.md`, `firmware/dart/WIRING.md`, `base/spec/D51.md` 7.

Rover and base. A 3S LiPo (5200 mAh, 9.9 to 12.6 V) feeds an XT60 Y harness: lead #2 with a 20 A fuse to the BTS7960
and the wiper motor (10 A blew on inrush in early bench work), lead #1 with a 10 A fuse to the Jetson barrel jack and a
1 A tap for the RC832. The ESP32-S3 DevKitC is powered only from the Jetson's USB. D51 removes the drum branch (MP1584
#2, DRV8833 #3, N20), the AS5600 and the HX711; the base senses with three printed contacts (an M3 screw head touching
an M3 nut, internal pull-up, 20 ms debounce): SW_HOME (GPIO 21), SW_SEATED (41) and SW_INDEX (35, six bumps per wiper
turn, the wiper angle), plus the BTS7960 current sense (GPIO 1) and a battery divider (GPIO 2).

Dart. Two 18350 cells in series (6.0 to 8.4 V) through an OTOTEC 2S BMS and a JST shorting plug (the ON switch). The
motors run directly from the pack through 2 x DRV8833 (#1: deploy and righting leg, #2: both drills in parallel with
one pair of leads swapped so they counter-rotate). An INA219 measures the motor current (the buck taps before the
shunt). An MP1584 buck at 5.04 V feeds the XIAO (through a Schottky diode), the camera and the VTX. The BNO085 gives
attitude and the impact. Bench currents measured at 8 V: worm N20 20 to 27 mA free, about 180 mA stall; drill pair 60
to 70 mA free, about 700 mA stall (`kedge/CLAUDE.md` section 2). These are the only measured electrical numbers so far.

### 5.10 Firmware state machines

Base, D51 (to be written; specified in `base/spec/D51.md` section 6). The firmware is a sequence of states driven by
the Jetson's commands (`cock`, `arm`, `fire`, `reel`, `stop`, `retrieve`, `set line_m`, `cal`):

| State | Wiper | Ends when |
|---|---|---|
| BOOT | off | switches read; SW_HOME open at boot is treated as cocked |
| IDLE | off | command; a shot needs SW_SEATED and SW_HOME |
| COCK | forward, full duty, slow over the last 60 deg | index count reaches the cock stop (about 400 deg, re-zeroed on the SW_HOME opening edge) |
| TAKE_UP | backward about 30 percent | tension estimate about 3 N or 2.5 wiper turns |
| READY | off | `arm`, then `fire` with the token (valid 3 s) |
| FIRE | forward, full duty | index count reaches the rest (553.8 deg); SW_HOME ignored 0.5 s after the release, then must be closed |
| FLIGHT, ANCHOR | off | dart reports landed, then ANCHORED |
| TOW | backward | tension estimate reaches max_n; the worm holds |
| RELEASE | off | dart reports released |
| REEL_IN | backward, full duty | line estimate about 1.5 m |
| APPROACH | backward about 30 percent | SW_SEATED closes; DART_STUCK on timeout or over 20 N |

Base, D50 (written and tested: `firmware/base`, base-1.3.1). All logic is plain C++ in headers so it runs on a PC
against a plant model (`firmware/base/test/sim.h`): drum mover, aim, cock, fire, decock, wrap, tidy, tow, retrieve,
power-loss recovery from NVS records, current trips, a 5 ms tick task with a watchdog. D51 reuses this structure,
the C1 protocol, the trips and the power-loss handling, and drops the drum, aim and wrap states.

Dart (`firmware/dart`, kedge-dart-v4.3). Phases IDLE, ARMED, FLIGHT, LANDED, ANCHORING, ANCHORED, RELEASING, FAULT.
When armed it detects the launch (free fall or push-over) and the impact (over 3.5 g at least 250 ms after launch,
D28), then starts `/auto` by itself: righting (5.3), milling deploy with the drills spinning, drills finishing,
ANCHORED, then reports `moving` if the anchor creeps under the tow. `/release` reverses it. Safety and all I2C run in
a FreeRTOS task every 5 ms; total motor current trip 2000 mA for 10 ms; WiFi deadman 350 ms on held keys; brownout or watchdog resets
boot into FAULT with the motors off; a 50 Hz flight log keeps 12 s around each flight for the Jetson.

### 5.11 Jetson vision and mission

Source: `jetson/README.md`, `jetson/REPORT.md`, `jetson/REPORT_VISION.md`.

| Module | What it does | Checked on |
|---|---|---|
| Comms | C1 base client (USB serial, id-matched replies, events, reconnect) and C2 dart client (HTTP, 409 refusals, clock sync) | the real firmware logic (basesim) and the real dart firmware in a host simulator |
| Flight analysis | flight phases from motion energy fused with the IMU, horizon pitch track, range estimate | synthetic flights with a realistic analog Caddx model: range median error 1.2 percent with the dart flight log, 4.4 percent video only |
| Landing zone | ground region under a levelled horizon, classical features plus LDA prototypes, score 0 to 100 with reasons | re-learned on 216 realistic synthetic flights; verdict as expected 90 percent, no GO on sand, rock or water |
| Aerial map | ORB features, RANSAC homography chain, landing marker | synthetic; marker median 0.07 m |
| Targeting | click or orange marker on the Kiyo view, flat-ground range and bearing from the pivot | calibration routines; synthetic |
| Mission | state machine with operator prompts before each dangerous step, JSONL log, recording and replay; `serve --sim` runs a whole mission on any PC | tests and the system test |

The mission and the mock base follow the D50 command sequence (aim, wrap, tidy, fly-in, unwrap). They must be cut down
to the D51 sequence; with a fixed rail the targeting becomes "is the target at the fixed range, and if not, how far
should the rover drive". The rover drive itself is not driven by the Jetson yet (unknown hardware): the tow asks the
operator to drive.

## 6. Verification done so far

Everything in this section is analysis, simulation or software test. **No part of the system has been built or run
on hardware**, apart from early bench runs of single motors on a breadboard (section 5.9).

| Area | Method | Result | Source |
|---|---|---|---|
| Dart geometry v35 | exact-mesh collision sweep at 1 deg steps (leg 179 steps, pods 48 steps), hard stops, insertion sweeps, screw bite, one shell per printed part | CLEAN; hard stop overlaps only past the stops (deploy +2.5 deg 5.24 mm3); insertion sweeps zero; screw bite 10.1 mm3 each | `kedge/out35/audit.json`, `kedge/CLAUDE.md` 5 |
| Dart in the launcher | v35 posed against the real launcher in every base state | FITS over 1684 states | `kedge/launcher_fit.py`, out35 |
| Dart STEP and wiring | STEP reimport; wire room in the keel and top passages | all STEP valid; wire room OK | pack_v35 `step_check.json`, out35 |
| Base geometry D50 | exact-mesh audit of the whole assembly over the mission | 272 parts over 47,622 states: two known small overlaps in passing poses (24.5 and 55.6 mm3, check by hand at assembly); 16 gear meshes pass | `base/out/base/audit.txt` |
| Righting and tow (v35) | rigid-body sim, 170 landings in total | 100 percent righted and anchored; tow worm 0 N m; loam 45 to 49.5 N, sand 17.2 N | `kedge/sim_righting/v35_check` |
| Flight (v35) | planar rigid-body sim with strip aerodynamics, 9 pitches x 4 disturbances, mass spreads | nose first in every tethered case; tumbles without the tether | `kedge/phys35/flight35.json` |
| Base physics | launch, flight, payout, capstan, drivetrain, printed gears, recoil, mission models; 83 tests; 14 review rounds including a blind cross-check | numbers in 5.5 to 5.8 | `base/physics/REPORT.md` |
| Base firmware D50 | PC logic tests against a plant model, fuzz | 470 of 470 checks; fuzz 300 seeds (27.9 h simulated, 928 shots) and 200 seeds with faults (19.5 h, 227 shots), no invariant violated; base-1.3.0 compiled (31 percent of flash) | `firmware/base/REPORT.md` |
| Dart firmware | logic tests with a motor plant, fuzz, the real sketch in a host simulator, web page in headless Chromium | v4.2: 313 checks, 15 simulator tests, fuzz 6 seeds x 8000 episodes; compiles on esp32 core 3.3.12 and 2.0.17; 14 review rounds | `firmware/dart/REPORT.md` |
| Jetson | pytest | 465 passed plus 6 slow real-firmware tests (7 Nov) | `jetson/REPORT.md` |
| Whole system | the three real code bases talking over a pseudo-terminal and HTTP, with a plant and fault injection (power loss, USB unplug, serial garbage, jams) | 49 of 55 scenarios pass, including the nominal mission, the refusals and every power-loss phase | `systest/REPORT.md` |

System test failures still open (D50 firmware): F21, the tow on a stiff 3 m line overshoots the limit plus 15 percent
bound (46.2 N in the mission run and 50.4 N at full duty, against a 46.0 N bound for a 40 N limit); four scenarios
whose injected fault is never reached (the tow leaves too little line for the capstan reel-in step).

![Figure 11. v35 audit sheet: 24 views folded, deployed and in motion (kedge/out35/audit_sheet.png).](fig/fig11_audit_v35.jpg)

### 6.1 Honest limits

- Nothing is built. Every performance number is a model with assumed inputs: the spring rate and initial tension, the
  wiper motor (dimensions, free speed, stall), the spincast peel force, the dart's bought-part masses, the soil
  cohesion, the worm back-drive strength and the rover (4 kg, 0.30 m wheelbase, 0.15 m deck assumed).
- The anchoring and righting results come from one simplified soil model (an isotropic 25 N cap per drill in the
  righting sim; Broms lateral piles in the anchoring model). The real holding can be higher or lower.
- The firmware and system tests run against plant models written by the same project; they prove the logic, not the
  physics. Motor and gear friction, clutch feel and camera optics are not modelled.
- D51 is a specification. Its CAD, its physics run, its firmware and the Jetson changes are not done, so none of the
  software results above apply to D51 as such. The launch train, contacts and trips it keeps were verified in D50.
- The vision was tuned on synthetic frames and must be re-learned on real Caddx Ant footage.

## 7. Test plan for the physical prototype

The staged plan is `docs/build/TEST_PLAN.md` (written for D50). For D51 the stages stay in the same order, minus the
aim, the drum and the wrap: stage 4 tests cock, take-up, fire and reel; stage 7 is reel-in and approach. The dart has
its own bench test (`firmware/dart/BENCH_TEST.md`, written for v34: the v35 deploy turns the other way) and the soil
pull test (`kedge/DART_PULLTEST.md`). Never fire without the tether attached. Film each stage as in
`docs/report/FILMING_PLAN.md` and give each result its video ID.

Fill the blank columns during the tests. "Predicted" is the repository value the result is compared with.

### 7.1 Measurements before printing (MEASURE_LIST A, B)

| Item | Assumed now | Measured .................... | Date | Note or photo |
|---|---|---|---|---|
| Wiper shaft diameter, flats, thread, length (A1 to A3) | 10 mm, 8 mm flats, M8, 20 mm | | | |
| Wiper mount holes, housing (A4, A5) | typical car wiper | | | |
| Spring free length L0 (B1) | 165.1 mm | | | |
| Spring rate k, both springs (B2) | 0.125 N/mm | | | |
| Spring initial tension F0, both springs (B2) | 7.0 N | | | |
| Force at full cock 265 mm, stronger spring (B4) | about 40 N (use hole set F if over 38.4 N) | | | |
| Dart mass, finished, with putty and knot (F2) | 249.6 g (v35 CAD) | | | |

### 7.2 Base bench stages (D51)

| Stage | Test | Predicted or pass criterion | Measured .................... | Pass | Date | Video |
|---|---|---|---|---|---|---|
| 0 | Fit and risk coupons | every check on the coupon sheets passes | | | | |
| 1 | Power-on | no short; ESP32 replies; vbat within 0.3 V of the meter | | | | |
| 2 | Wiper alone: direction and free current | forward jog = cock direction; free current about 1 to 2 A at jog power | | | | |
| 2 | Current sense calibration (G1) | two-point fit | | | | |
| 3 | Contacts SW_HOME, SW_SEATED, SW_INDEX | each changes and returns; 6 index bumps per wiper turn | | | | |
| 4 | Dry cock and fire with rubber bands, 10 cycles | carriage travels, releases, re-engages; backstop holds during backward runs | | | | |
| 4 | Spincast pin in and out | pin OUT on backward, IN within the first 20 to 34 deg forward | | | | |
| 4 | estop in each kind of move | wiper stops at once | | | | |
| 5 | Springs on, no dart, 6 shots | carriage stops on the flexure; nothing cracks | | | | |
| 5 | Cock current peak | about 4.4 A (D51); trip 6.5 A | | | | |
| 6 | Spincast peel force (hanging weights on the line) | 0.8 N assumed; 0.3 to 0.8 N plausible | | | | |

### 7.3 Shots with a dummy dart (stage 6) at the fixed 34 deg rail

Dummy: spare dart shells taped shut with sand or nuts to the real mass (about 250 g with the nose putty), nose painted
bright, tether tied in the tail face.

| Shot | Peel force N | Muzzle speed (video) m/s | Range from the pivot ground point m | Nose first (yes or no) | Payout clean | Video |
|---|---|---|---|---|---|---|
| Predicted | 0.8 | about 7.1 | 3.52 (4.12 at 0.5 N) | yes | yes | |
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |
| Mean | | | | | | |

Pass: nose first, clean payout, range within 30 percent of the prediction. After two or three shots run
`calib.py range` to fit the muzzle speed factor (TEST_PLAN stage 6 step 5).

### 7.4 Reel and tow (stages 7 and 7b)

| Test | Predicted or pass criterion | Measured .................... | Pass | Date | Video |
|---|---|---|---|---|---|
| Reel-in to about 1.5 m, 5 cycles | line lays on the spool, no loops | | | | |
| Approach until SW_SEATED, 5 cycles | dummy seats tail first, under 20 N | | | | |
| Next shot after a reel cycle | clean payout, pin IN | | | | |
| Bench tow at 30 N then 40 N (scale on a post at least 5 m away) | base holds at 35 to 45 N on the scale | | | | |
| Tension law k_T at a full spool | starting constants in params D51 | | | | |
| Tension law k_T at a part-empty spool | k_T changes with the line radius | | | | |

### 7.5 Dart bench (firmware/dart/BENCH_TEST.md) and pull test bench (kedge/DART_PULLTEST.md part A)

| Test | Predicted | Measured .................... | Pass | Date | Video |
|---|---|---|---|---|---|
| Directions: pods down, leg over the nose, drills screw in (left clockwise, right anticlockwise from the pivot end) | as BENCH_TEST step 0 | | | | |
| Deploy worm stall current at 2S | about 180 mA at 8 V | | | | |
| Drill pair stall current at 2S | about 700 mA at 8 V | | | | |
| B1 worm stall torque | about 0.21 N m | | | | |
| B2 worm back-drive strength (unpowered, stop at 1 N m) | 0.6 N m assumed; sim landing loads up to 2.1 N m | | | | |
| B3 drill motor stall torque | about 0.18 N m | | | | |
| Righting from the back on a towel, 5 tries | leg flip, upright | | | | |
| Righting from each flank, 5 tries | pods roll it upright | | | | |
| Full `/auto` in a tray of damp soil | ANCHORED; note time and warnings | | | | |
| `/release` | drills out, pods up, free | | | | |

### 7.6 Anchor in soil (stage 8) and pull test (DART_PULLTEST part B)

Three pulls per soil, each in fresh ground at least 30 cm from the last holes; stop at 50 N. Holding = the force at 5
mm of tail movement.

| Soil, pull | Anchor time s | Warnings | Force at 5 mm N | Force at first slip N | Dart pitch at slip deg | Release ok | Video |
|---|---|---|---|---|---|---|---|
| Predicted, moist loam | under 150 | none | about 45 (sim) | 45 to 49.5 (sim) | about 12 | yes | |
| Moist loam 1 | | | | | | | |
| Moist loam 2 | | | | | | | |
| Moist loam 3 | | | | | | | |
| Predicted, dry sand | under 30 | | | about 17 (sim) | | yes | |
| Dry sand 1 | | | | | | | |
| Dry sand 2 | | | | | | | |
| Dry sand 3 | | | | | | | |

Tow limit rule: the hand result minus 10 N, never above 40 N for the first field tows.

### 7.7 Full mission (stage 9)

| Run | Target distance m | Landed m from target | Righting needed | Anchored | Tow limit N | Rover moved m | Released and seated | Faults | Video |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |
| 2 | | | | | | | | | |
| 3 | | | | | | | | | |

Pass: the whole sequence runs with only the expected operator confirmations, the dart anchors, the rover is pulled
toward it, the dart releases and is reeled home.

## 8. Risks and next steps

### 8.1 Risks

| Risk | Effect | Mitigation now | Retired by |
|---|---|---|---|
| Real soil holding lower than the sim (v35 sim 45 to 49.5 N in loam, 17 N in sand) | the rover cannot tow itself, or the dart drags | tow limit from the hand pull minus 10 N; tow stops on the dart's `moving` report | pull test (7.6) |
| Spincast peel force higher than 0.8 N | range under 3.5 m | fixed rail at the 0.5 N optimum; peel friction can be tuned | peel test and dummy shots (7.2, 7.3) |
| Springs 4 percent over the catalogue rating, no spring guard in D51 | a hook or coil fails, parts fly | safety glasses, nobody within 1 m beside the rail while cocked, check both hooks each session; the D50 guard bolts on | hang test and 6 dry shots (7.1, stage 5) |
| No de-cock in D51 | a cocked launcher after a fault can only be emptied by firing | cock is refused without SW_SEATED; operator finishes with `cock` then `fire`, tether on | procedure |
| Landing impact loads on the locked deploy worm (sim up to 2.1 N m) | stripped worm gear, pods no longer hold position | press-fit couplers with no play; nose putty | B2 back-drive test, dummy-dart drop onto soil |
| Tow overshoot on a short stiff line (F21: 46 to 50 N for a 40 N limit in the system test) | anchor pulled out or parts overloaded | first tows at or under 40 N; line at least 5 m; calibrate the law | bench tow (7.4) |
| Tension estimate wrong without calibration (61 N against 40 N in the sim) | over-pull | firmware refuses a tow without calibration (F28 guard) | G9 calibration |
| Printed shear pin slips early or late (layer lines on the shear plane slip at 2.5 to 3.3 N m) | cock fails or no protection | print lying down; break 3 spares on a torque arm first (D44) | G14 |
| Wiper motor dimensions and torque unknown | coupler and motor plate do not fit | parametric motor plate and coupler; measure before printing | MEASURE_LIST A |
| Hard ground impact (PPA-CF coupler margin about 0.4 on hard ground) | broken pods | never fire at concrete, rock or packed gravel | field choice |
| Vision tuned only on synthetic frames | wrong landing verdicts | operator confirms every verdict | re-learn on real footage |
| D51 not yet in CAD, physics or firmware | numbers move | D51 spec fixes directions, switches and sequence; the CAD run sets the gear and angle values | D51 pipeline run |

### 8.2 Next steps

1. Finish D51: CAD run and audit (`base/run_all.sh d51`), physics (`base/out/d51/physics`), print pack, firmware
   state machine and PROTOCOL.md, mock base and mission in the Jetson app, system test on the D51 sequence.
2. Update `docs/build/TEST_PLAN.md` and `firmware/dart/BENCH_TEST.md` for D51 and v35.
3. Measure before printing: wiper (A1 to A5, A8), spring hang test (B1 to B4). Put the numbers in
   `base/spec/params.py` and rerun the pipelines.
4. Print the coupons, then the dart (pack_v35) and the D51 base.
5. Bench stages 0 to 5, dart bench test, pull test bench part A.
6. Dummy shots, reel cycles, bench tow; calibrate the range factor and the tension law.
7. Soil pull test, then the first anchored tow, then the full mission. Film each stage.
8. Feed every measured number back into the models and this report; replace each "predicted" with "measured".

## 9. Data this report still needs

| Gap | Section | How to get it |
|---|---|---|
| Spring rate, initial tension and force at full cock (both springs) | 5.5, 7.1 | hang test, `calib.py spring` |
| Wiper motor dimensions, free speed, free current | 5.5, 7.1 | MEASURE_LIST A, telemetry |
| Muzzle speed | 5.5, 7.3 | 240 fps side video with a scale |
| Spincast peel force | 5.6, 5.7 | hanging weights on the line |
| Range at 34 deg (several shots) | 5.6, 7.3 | tape from the pivot ground point |
| Cock current peak | 5.5, 7.2 | telemetry `amps` |
| Tension law k_T and T0 (at two spool fills) and I_free | 5.8, 7.4 | luggage scale at the line end |
| Dart finished mass and CG, bought part masses | 5.1 | kitchen scale, balance on an edge |
| Dart motor stall currents and torques, worm back-drive strength | 5.2, 5.3, 7.5 | BENCH_TEST, DART_PULLTEST part A |
| Real righting success and times | 5.3, 7.5 | bench and field tries |
| Soil holding force, anchor time, release in loam and sand | 5.2, 7.6 | DART_PULLTEST part B |
| Real impact level (`peak_g`) and flight attitude | 5.4 | dart flight log, video |
| Tow with the rover: force, distance moved | 7.7 | field run |
| Rover mass, wheelbase, deck height | 6.1 | MEASURE_LIST E |
| Real camera footage for the vision re-learning | 5.11 | `learn` commands on recorded flights |
| D51 CAD part count, print mass and hours, final gear ratio and angles | 4.2, 5.7 | D51 pipeline (base/out/d51) |
| D51 physics (tension constants, range with the CAD masses) | 5.6, 5.8 | base/out/d51/physics |
| D51 firmware test counts and system test results | 6 | firmware and systest on D51 |

## 10. References

Project files (repository paths):

- Project overview and history: `README.md`, `docs/LOG.md`, `docs/README_sep2026.md`, `knowledge/SYSTEM_PLAN_2026-11-03.md`
- Base station spec and decisions: `base/spec/BASE_SPEC.md`, `base/spec/DECISIONS.md` (D1 to D50), `base/spec/D51.md`, `base/spec/params.py`, `base/spec/proposals/D49_rail_reel_layout.md`
- Base physics: `base/physics/SUMMARY.md`, `base/physics/REPORT.md`, `base/physics/FINDINGS.md`, `base/out/ballistics.json`
- Base CAD audit: `base/out/base/audit.txt`; D50 archive: branch `archive/d50-final`
- Overnight ground station: `kedge/gs/`, `kedge/pack_gs/`
- Dart history and geometry: `kedge/CLAUDE.md` (sections 5 and 7), `kedge/HANDOVER_v26_original.md`, `kedge/V34_PROGRESS.md`, `kedge/V35_PROGRESS.md`, `kedge/DART_V31_NOTES.md`
- Dart physics: `kedge/DART_PHYSICS31.md`, `kedge/DART_PHYSICS32.md`, `kedge/DART_PHYSICS34.md`, `kedge/phys35/flight35.json`, `kedge/DART_PULLTEST.md`
- Righting and tow simulation: `kedge/sim_righting/` (study), `kedge/sim_righting/v35_check/v35_righting_tow.json`
- Dart pack: `kedge/pack_v35/KEDGE_v35_engineering_report.pdf` (generator `kedge/report35.py`), `kedge/pack_v35/KEDGE_v35_run_sheet.pdf`
- Firmware: `firmware/base/REPORT.md`, `firmware/base/PROTOCOL.md`, `firmware/base/CALIBRATION.md`, `firmware/dart/REPORT.md`, `firmware/dart/API.md`, `firmware/dart/BENCH_TEST.md`, `firmware/dart/FAILURE_MODES.md`
- Jetson: `jetson/README.md`, `jetson/REPORT.md`, `jetson/REPORT_VISION.md`, `jetson/INTERFACES.md`
- System test: `systest/REPORT.md`, `systest/FINDINGS.md`
- Build and test: `docs/build/GrappStar_Build_Guide.pdf`, `docs/build/TEST_PLAN.md`, `docs/build/MEASURE_LIST.md`, `docs/build/MEASURE_RESULTS.md`, `docs/build/SYSTEM_ELECTRICAL.md`
- Renders: `render/SPEC.md`, `render/BUILD.md`, `render/out/`
- Filming plan for the tests: `docs/report/FILMING_PLAN.md`

Background:

- B. B. Broms, "Lateral resistance of piles in cohesive soils" and "... in cohesionless soils", Journal of the Soil
  Mechanics and Foundations Division, ASCE, 1964 (lateral pile model used for the drills).
- Euler-Eytelwein capstan equation (D50 capstan wraps).
- J. E. Shigley, Mechanical Engineering Design (extension spring hook and body limits used in the spring model).

Figure sources: every figure is generated by `docs/report/make_report.py` from the repository files named in its
caption; rebuild with `kedge/.venv/bin/python docs/report/make_report.py`.
