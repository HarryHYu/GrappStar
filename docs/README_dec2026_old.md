# GrappStar

> **Old front page, kept for history (launchers D50 to D52, dart v35). Do not build from it.** The present one: [README.md](../README.md).

A rover fires an anchor dart (KEDGE) on a Dyneema tether. The dart films its flight and landing from a nose camera,
screws itself into the ground, and the rover winches itself out against it. Then the dart lets go and is reeled home.
Current base: D51 MVP (8 Dec 2026), D52 winch drum (11 Dec 2026). One 12 V wiper motor; its direction picks the job:
FORWARD cocks and fires, BACKWARD reels with a self-clutching winch drum behind the rail (the line leaves the top of
the drum straight to the dart, no pulley; D52). The rail is fixed at 34 deg; three springs, about 6.8 m. The D50 base (selector drum, aim, capstan reel unit) is
archived on branch archive/d50-final and stays below for reference.

Online: base station site https://claude.ai/artifact/5DbSKfyVkJ5iwBb2X2DQ4j (mission sim, assembly steps, measure
list, datasheet). Dart viewer https://claude.ai/artifact/Sqt8tF67veTYfxQjUFTZ5f.

## Start here

0. **`docs/build/START_HERE.md`**: what to print first, what to test, what to send back (also as START_HERE.pdf).
1. **`docs/build/MEASURE_LIST.md`**: the few numbers nobody could know yet (the wiper motor, a hang test of both
   springs). Put them in `base/spec/params.py`, then rerun the base pipeline and the physics (the commands are at
   the end of the list): the motor adapter, coupler and spring anchors regenerate, and so does the ballistics table
   the Jetson aims with.
2. **`docs/build/GrappStar_Build_Guide.pdf`**: the one guide, in order: safety, parts, printing, base assembly, dart
   build, wiring, flashing, Jetson setup, calibration, bench tests, first mission, troubleshooting.
3. **`docs/build/TEST_PLAN.md`**: staged first tests, bench to field, with pass criteria. Never fire without the
   tether attached.
4. **`docs/build/SYSTEM_ELECTRICAL.md`**: the whole rover electrical system and the first power-on sequence.
5. **Try the whole mission on any PC first**: `cd jetson && python3 -m grappstar serve --sim`, then open
   http://localhost:8080: the operator page runs every step against the simulated base, dart and cameras.

## D51 MVP (8 Dec 2026, D52 winch drum 11 Dec 2026): fire and reel, one motor, direction picks the job

| Area | State |
|---|---|
| Spec | `base/spec/D51.md` v3.0 (mechanism, line path, states, firmware keys, strength), DECISIONS D51 to D52d, BASE_SPEC section 15, params `D51` block 1.7.0 (build with `GRAPPSTAR_BUILD=D51`) |
| Mechanism | FORWARD: D50 launch drive kept (sprag #1, two-layer big gear, rack, flexure stops) with THREE Century C-243 springs (D51i); the sleeve's hex ring has 36 deg of play on the shaft (D52a), so every forward run frees the winch drum first; the cock is interleaved with the take-up (24 steps of 17.1 drive deg, 9.7 mm each), cock stop 411; the FIRE in three stages (to the plateau 428.5, a take-up at full draw, forward through the play to the release 432.7): no slack at the shot. BACKWARD: the D52 WINCH DRUM behind the rail's rear end, its shaft along the wiper shaft: the line leaves the TOP of the drum tangentially on the line axis, straight through the pusher hole to the tail knot. Spur drive 30T / 76T / 16T (drum 1.875 x wiper). Clutch: a screw collar on a 2-start lead 36 screw (45 deg flanks, d24 PPA-CF shaft) with 6 dog teeth 5 tall: BACKWARD screws it into the drum, FORWARD out; a finger makes it lag, a drag pad on the rim. Sprag #2 is the big gear backstop (no de-cock). Rail fixed at 34 deg by the end block. Jetson Orin Nano on the deck front |
| Parts | 59 printed (D50: 197; D51 v2.1: 63), one deck tile long and two wide (248 x 273 mm); envelope 527 x 303 x 430 mm (was 572 x 303 x 430). Bought, all in hand, nothing to buy: wiper, 2 x CSK20PP, 1 x 693ZZ, 3 springs, 8 mm rod, ESP32-S3 DevKitC-1, BTS7960, the Jetson (no steel shafts in the winch: the drum shaft and the idler pin are printed solid PPA-CF) |
| Checks | exact-mesh audit over the whole D51 mission (24 interleaved cock steps, the three-stage fire, flight, tow, reel in, approach, re-cock): CLEAN (110 parts, 42482 states, global refine; the collar 0.3 mm off the mid cheek, the cocked yoke 5 mm from the winch); the winch meshes (30T / 76T / 16T) mesh at every angle with the backlash split evenly; line check CLEAN (367 states): at most 4.0 deg at the drum, a cock step's 9.7 mm of slack hangs at most 32 mm and clears every part by 2.8 mm; launcher_fit: KEDGE v35 FITS |
| Physics | 6.80 m at 34 deg with the 1.5 N drag pad (7.29 m at 1 N), 9.17 m/s, the free drum spinning up with the dart: peak line tension 8.3 N at full draw (24 g of drum and line reflected), 3000 rpm, 0.9 J; 0.57 m of line thrown after the landing; cock 4.6 N m (6.6 A, trip 8 A, shear pin about 7 N m); tension law T = 14.8 x (29 / r_pack) x (I - I_free) - 1.5; strength at 75 N and the pin slip (`base/out/d51/physics`) |
| Print pack | `base/out/d51/pack`: PLA 8 plates, about 2.24 kg, 60 h; PPA-CF 4 plates, about 1.06 kg, 48 h (100 percent infill parts counted solid); `grappstar_d51_print_pack.zip` (STL by material, 3MF plates, print sheet with settings) |
| Pages | `base/out/d51/sim.html` (mission sim), `base/out/d51/assembly.html` (build steps), `base/out/d51/guide.pdf` (build sheet with "how the winch works"), `base/out/d51/BOM.md`, winch close-ups `base/out/d51/shots/inline/`; explainer `base/out/explainer/clutch_drum_cad.html` (the clutch from the CAD), reel, reel drive, chain, parts gallery; system sim `base/out/system/sim.html` |
| Firmware | base-2.0.0 (fw-base) follows D51 (pins, directions); D52 changes the params and the sequence: rotor_ratio 1.875, spool_r 20 / 29, k_n_per_a 14.81, cock stop 411, fire stop 428.5, cock_steps (24 x 17.125, play 36, clutch 29.33, play_duty 0.3); the play, the three-stage fire and the soft play are new firmware work (D51.md section 6) |

Open D51 / D52 items: the drag pad sets the range and the loose line thrown after the landing (bench check G15); the
collar must walk without turning (finger force, G16); the bus gear runs at SF 1.0 against the running allowable at a
shear pin slip (static about 3.3); no spring guard (D51c: operator rules); the drum hangs about 72 mm behind the deck
(no guard over the drum gear); a cocked launcher can only be emptied by firing; the wiper is still unmeasured (A1 to A8).

## D50 update (6 Nov 2026): reel unit on the deck behind the launcher

| Area | State |
|---|---|
| Layout | D50 (supersedes D49): spool and capstan on a bolt-on deck extension tile (x -412..-164) directly behind the launcher, in the rail plane; the launcher did not move. Capstan axis along X, axial cup eyelet on the low-aim line, ONE 693ZZ pulley at the rail rear (the line runs under it): 0 deg at 6 deg, 92 at 20, 114 at 34, 125 at 47 |
| Drives | all on the floor: REEL gear -> 41T idler -> C 22T -> bevel -> lane C -> 20T/58T/20T (capstan still 50/22, sprag #2 in the 58T idler); cup 1:1 riser -> bevel -> lane K -> 20T/76T/20T (7 wraps); take-up bus -> swing idler -> clutch hub 28T -> T2 -> lane T -> 16T/34T/16T to the free spool (LIGHT 0.25 N / FIRM 5 N). One wiper, one N20 |
| Checks | full pipeline audit: only the 2 known tiny collisions (coupler/index lever, aim sun/idler), meshes and clearances pass, whole-assembly tether check clean; CAD module, tools, physics (83), firmware (470), Jetson, systest nominal / ref_nominal / ref_refusals / ref_power_* pass |
| Physics | 4.79 / 4.25 / 3.77 m at 38 deg for 0.25 / 0.5 / 0.75 N (C3 table regenerated); dart-side tow law 14.4 x (I - I_free) - 2.5 |
| Print pack | PLA 115 objects on 15 plates (about 4.6 kg, 124 h), PPA-CF 87 objects on 6 plates (about 1.9 kg, 89 h) |

Open D50 items: the line leaves the cup eyelet mouth 72 to 80 deg downward above 20 deg (bench-check wear on high-pitch shots); the take-up chain (about 9000 g mm2) turns with the spool in payout; bench-check lane wind-up, the axial ring wrap laying and the slack line brushing the rail-rear fork mid-wrap. The section below is the 3 Nov baseline.

## Status (3 Nov 2026, end of the build day)

| Area | State |
|---|---|
| Base CAD | 5 modules (frame, drum, launch, reel, sensors), about 230 parts, every number from `base/spec/params.py`. Exact-mesh collision audit, 235 parts over 44678 poses of the whole mission: nearly clean (2 small overlaps in passing poses, 24.5 and 55.6 mm3); whole-assembly tether check: the line clears every part in every phase |
| Print pack | `base/out/base/pack`: PLA 108 parts on 13 plates (about 3.8 kg, 104 h), PPA-CF 48 parts on 4 plates (about 1.4 kg, 67 h); test coupons first (`base/pack/coupons`, `base/pack/fit_coupon`) |
| Sim and steps | HD mission sim (19 phases, tether drawn) and the assembly steps page, on the site and in `base/out/base` |
| Physics | 12.1 J, 6.85 m/s, about 4.2 m at 34 deg with the 0.5 N brake; ballistics table `base/out/ballistics.json` for the Jetson; 83 tests |
| Base firmware (ESP32-S3) | base-1.3.1: 470 PC checks plus fuzzing (esp32 core 3.3.x, DevKitC-1; 1.3.1 was not compiled for the board in this session, see open items); protocol, wiring, calibration, bench test |
| Dart firmware (XIAO ESP32S3) | host checks, fuzz, simulator, Jetson-client and web-page tests all pass |
| Jetson | mission, vision (landing zone, aerial map, targeting), operator page, setup; 430 tests; `serve --sim` runs a whole mission on any PC |
| System test | the real firmware and the Jetson app together: 49 of 55 scenarios pass, including the nominal mission, the refusals and every power-loss phase; open: F21 (stiff-line tow) and 4 scenarios that never reach their injected fault (`systest/REPORT.md`) |
| Build guide | `docs/build/GrappStar_Build_Guide.pdf` (plain Arial), measure list, test plan, electrical system |
| Final cross-check | every shared number and command checked across firmware, Jetson, docs and CAD, and every mating CAD part checked for real engagement; 36 confirmed defects fixed (SW_GAP and SW_RAIL_LOW angles, SW_SEATED at arm, drum code edges, the coupler hub on the wiper shaft (D48), the tether through the motor plate, aim housing and pulley post screws, the aim splitter stop, index-mode tow) |

Open items (details in each REPORT.md):
- CAD: check these by hand at assembly. The drum coupler brushes the index lever during the fire phase (24.5 mm3); the aim sun gear brushes the aim idler in one sensor test pose (55.6 mm3). Details in `base/out/base/audit.txt`.
- Base firmware 1.3.1 passed every PC check but was not compiled for the ESP32 in this session (no Arduino CLI here): the first compile is on your Mac (Arduino IDE, esp32 core 3.3.x); bring any compile error to a Claude session.
- Tow on a very stiff short line can overshoot a 40 N limit by up to about 10 percent (systest F21); calibrate on the bench first (CALIBRATION.md) and keep the first field tows at or under 40 N (D46: the cup ring is a plain eye in v1).
- Vision thresholds are tuned on synthetic frames; re-learn on real Caddx Ant footage (`jetson/REPORT.md`). Measure the Caddx Ant field of view (fisheye).
- Rover drive is not driven by the Jetson yet (unknown hardware): the tow asks the operator to drive.
- Assembly order: three dependency notes remain (bench sub-assemblies); follow the step order on the steps page.

## What to buy

8 to 10 bearings 608ZZ (search "608ZZ bearing 8x22x7"). Optional: a small neodymium disc magnet for the AS5600 angle
sensor (the Adafruit board ships without one; the base also runs without it on a printed index contact). Everything
else is in hand or printed (Bambu X2D, PLA; PPA-CF for loaded gears and keyed shafts). Range is about 4.2 m at 34 deg
with the two launch springs (physics model: 12.1 J, 6.85 m/s, 0.5 N payout brake; the first test shots calibrate it). The rail has holes for a
second pair of springs, but the drive train is not rated for them in v1 (decision D38).

## Layout

| Path | What |
|---|---|
| `docs/build/` | build guide (PDF and Markdown) and its generator, electrical system, measure list, test plan |
| `base/spec/` | base station spec (`BASE_SPEC.md`), every shared number (`params.py`), decisions log (`DECISIONS.md`), architecture panel (`panel/`, reference) |
| `base/cad/` | base CAD: shared library (`lib/`) and one module per subsystem (`parts/`: drum, launch, reel, frame) |
| `base/tools/` | assembly, kinematics, exact-mesh collision audit, renders, print pack, HD sim, assembly steps, guide |
| `base/physics/` | launch, flight, payout, capstan and motor models; the ballistics table for the Jetson |
| `base/out/`, `base/pack/`, `base/site/` | generated: model data, print pack, web site |
| `firmware/base/` | ESP32-S3 base firmware (Arduino), protocol, wiring, calibration, bench test, PC tests |
| `firmware/dart/` | KEDGE dart firmware (XIAO ESP32S3) with the new pin map, API, wiring, PC tests |
| `jetson/` | rover software: comms, video, vision, ballistics, mission, operator web page, setup, tests |
| `kedge/` | dart project and history; `kedge/dist_v30` is the dart v30 print and build pack |
| `knowledge/` | system plan, work plans, messages, screenshots |
| `originals/` | Harry's source files, untouched |
| `scripts/` | `check_all.sh` (every test suite), `make_site.py` (the site) |

## Rebuild

- Tests: `scripts/check_all.sh` (`--full` also runs the base CAD pipeline).
- D51 base pipeline: `cd base && JOBS=3 AUDIT_ARGS="--global-refine" bash run_all.sh d51` (assembly, audit, renders,
  sim, steps, pack, BOM, print pack zip, tether check, build sheet, STEP); D51 physics: `cd base/physics &&
  GRAPPSTAR_BUILD=D51 ../../kedge/.venv/bin/python d51.py`.
- Base CAD pipeline: `cd base && bash run_all.sh base` (assembly, audit, renders, sim, steps, pack; it stops on a NOT CLEAN audit unless run with `FORCE=1`). The audit lists the CAD open items above, so a rebuild needs `FORCE=1`; then check that `base/out/base/audit.txt` lists nothing new.
- Physics: `sh base/physics/run_all.sh` (every model, the ballistics table `base/out/ballistics.json` for the Jetson, SUMMARY, tests).
- Build guide: `kedge/.venv/bin/python docs/build/make_guide.py` (needs reportlab and pypdf: `kedge/requirements.txt`).
- Site: `python3 scripts/make_site.py`.

## Rules

- Battery unplugged before any wire moves.
- No em dashes in any deliverable. Plain black Arial PDFs, no name on documents.
- Every geometry change goes through the exact-mesh collision audit before it is shown.
- Only parts already in hand, plus 608 bearings.

History: the September README is `docs/README_sep2026.md`; the superseded overnight ground station (3 Nov) is in
`kedge/gs` (site https://claude.ai/artifact/Uof3qNiqzPXed57HCM79jK).
