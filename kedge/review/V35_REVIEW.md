# KEDGE v35: independent design review and v36 proposals

8 Dec 2026. Analysis only: no CAD was changed. Read: kedge/CLAUDE.md, V35_PROGRESS.md, out35 (parts.json, audit,
mass_props, review renders), sim_righting/v35_check, phys35/flight35.json, docs/report/GrappStar_Report.md,
firmware/dart (WIRING, BENCH_TEST, FAILURE_MODES, API), base/spec/D51.md and base/cad/parts/launch.py,
launch_muzzle.py, base/physics/d51.py, kedge/DART_PULLTEST.md.

New numbers in this review come from re-running the v35 righting and tow sim (run35_shared.mjs and index.html
simCore, unchanged) with a probe that records each drill tip's soil force at the moment the dart moves, and a tow
ramp extended past 55 N so designs that hold 55 N show where they actually slip. The unmodified harness reproduces
the published v35 results exactly (loam 80/80 righted, 7.0 / 17.1 s, holding median 48.9 N, worm impact max 2.1 N m),
so the variants below are comparable. Figures: `review/v35/fig1_lever_and_slot.png`, `review/v35/fig2_holding_variants.png`.

## 0. Ranked list (short)

| # | Problem | Why it ranks here | Cheapest useful action |
|---|---|---|---|
| 1 | Anchoring geometry: the tow pries the dart up about its tail heel and pulls the drills back into the slot they milled | the mission depends on it; sim holding is 16 % below v34 and very sensitive to heel friction; the real soil effect (milled slot) is invisible to the sim and works against v35 | one afternoon jig A/B test in real soil before printing more; v34 pod layout is the ready fallback |
| 2 | Tow load path: about 250 N on each 8.5 mm deploy stop, the pod overhung on the coupler, part of it into the deploy N20 output stub | new in v35, unverified, can wreck the deploy gearbox under a normal tow | bench load a deployed pod to 2.1 N m; inboard coupler journals in the tray |
| 3 | Landing torque through both locked worms (deploy 2.1 to 2.5 N m, leg 1.4 to 1.8 N m) against a 0.21 N m stall, strength unknown | every landing, both v34 and v35, decides fixes 1 and 8 | B2 static test on a spare N20 (BENCH_TEST 3b figure, 2.1 N m) |
| 4 | Cell contact opens on landings (front spring has about 2 mm of free travel) | XIAO reboots at impact: no auto-anchor, flight log lost | move the existing capacitor to the XIAO side of the Schottky; drop test |
| 5 | Tail tie: the line loop bears on a 1.8 mm PLA web loaded across the print layers (about 11 MPa at the 50 N cap) | a failure here loses the dart | wider web (3.2 mm) and rounded inner edges, hull_bottom only; pull a coupon to 100 N |
| 6 | Retrieve: two sharp gimlet points and their flights lead when reeled tail first; a rolled dart puts a pod into the rail lips | regression from v34 (blunt pod heads led) | blunt auger ends; lower tail edge r 6; self-right before the approach |
| 7 | USB-C covered and pods glued on | OTA is the only way in; a bad image or a dead drill motor means breaking a CA joint | do not glue the arm heads (sim: 1 deg play changes nothing in v35) |
| 8 | 14.6 g nose putty no longer does anything for flight | 5.8 % of the mass | remove it if B2 shows margin (impact peaks rise about 10 %) |
| 9 | Sealing and smaller assembly items | open USB window and charge socket, exposed drill leads, PLA near its glass point under 250 N | plugs and procedure, no reprint |
| 10 | Documents that steer decisions are wrong or stale | report 5.2 drill load claim; DART_PULLTEST is v31 | correct before the pull test |

Recommended v36 (section 2): run four bench tests first (B2, the anchor jig, the tie coupon, a drop test), then
either keep v35 with six small fixes (no layout change) or, if the jig confirms item 1, go back to the v34 pod layout
(files exist and are audited) with the same small fixes.

---------------------------------------------------------------------------------------------------

## 1. Problems, evidence and fixes

Effort: S = hours (run sheet, wiring, firmware, a parameter); M = a generator change plus the full pipeline and audit
(about a day); L = an interior or layout change.

### 1. Anchoring geometry: the dart is a lever on its tail heel, and the drills bear on their own cuttings

**Evidence**

- Geometry (out35 P): pivot (50, 9.5), drill tip 101.3 from the pivot at 46.75 deg, so the tips sit at x 119.4,
  43.3 below the ground. The tail heel (bottom edge of the tail, x about 149.5, z -21) is only about 30 mm behind
  them: from the heel the tips lie 55 deg below horizontal. v34: tips at x 62.6, 87 mm ahead of the heel, 26 deg.
  Fig. 1.
- What the tow does (moments about the tips, section 4a): the line pulls 62 mm above the tips, so the dart rotates
  nose up about the heel; the heel normal force is N = 1.10 T in v35 against 0.55 T in v34, and the drills must pull
  the dart DOWN by N - W. At 49 N the drills are mostly holding the dart down, not resisting the pull.
- Probe at the moment of slip (20 loam runs, medians, per drill): v35 23 N on each tip, of which 18.7 N downward and
  13.5 N horizontal; 11.6 N along the drill axis (pull-out) and 20.1 N across it; pitch 12.7 deg nose up, tips lifted
  from 43.3 to 36 mm deep. v34 (same harness, tail tie): 24.2 N along the axis, 6.1 N across, pitch 3.1 deg.
  The report's "95 percent sideways, about 4 N along the axis" does not hold at slip.
- Holding (fig. 2, tow ramped to 90 N): v35 moves at a median 48.9 N (worst 46.9); v34 pods with the same tail tie
  58.4 N (worst 57.9), i.e. v35 is 16 % lower. The published "v34 held 55" was the ramp's ceiling, not v34's limit.
- Heel friction carries a large share in v35. Same 10 runs with the sim's ground friction changed: v35 42.2 / 48.9 /
  57.2 N at mu 0.4 / 0.6 / 0.9 (minus 14 %, plus 17 %); v34 53.8 / 58.4 / 64.8 (minus 8 %, plus 11 %). On dry, hard or
  wet-slick ground v35 drops to about the base's 40 N default tow limit.
- The milled slot (the sim cannot see this). The drill axis passes through the hinge axis, so the auger can never
  feed along its axis: it gets into the soil only by milling sideways as the pod swings (the firmware's milling
  deploy, 90 to 150 s, with about 1 N of side push per tip from the 0.21 N m worm, section 4g). In v35 the tip enters
  the soil at x 146.6 and mills forward and down to x 119: the slot it leaves lies aft of and above the drill, toward
  the tether. Under tow each tip pushes the soil 30 deg off that slot direction (probe median), so the drill bears on
  its own cuttings. In v34 the tip pushes 104 deg off its slot, into intact soil. So the tent-peg analogy fails twice:
  the line pulls on the hull's tail, not on the peg head, and the peg was swung in from the tether side.
- Loam vs sand in the sim: sand holds 17 N in both (friction-limited); the difference is in loam.

**What v35 gains in exchange**: the deploy worm carries 0.00 N m in tow (v34 tail tie 0.91 N m median, every run
over the 0.21 N m stall). That is real, but the same worm must already survive 2.1 to 2.5 N m at every landing
(item 3): if it does, 0.9 N m in tow is within it; if it does not, v35 has a landing problem anyway.

**Fixes**

| Fix | Parts | Mass | Reprint | Risk to other functions | Effort | Sim effect |
|---|---|---|---|---|---|---|
| 1a. Anchor jig A/B test in real loam (and sand), before printing anything new: one pod (arm, auger, drill motor, coupler) on a bolt through a 150 mm board at 30.5 mm above the soil, a stop at 46.75 deg; swing the running drill in by hand with a light push; tie point 18 mm above the soil at the board's tail; pull with the luggage scale. Run it raked back (tail 30 mm behind the tip) and tips forward (pod reversed, tail 87 mm behind the tip). Three pulls each, fresh ground. | none (one spare pod print, scrap wood) | 0 | none | none | S | decides between 1b and keeping v35 |
| 1b. Go back to the v34 pod layout (pivots x 132, tips forward) with the tail tie | v34 hull_top, hull_bottom, tray, righting_leg (pack_v34, audited); arms, augers, couplers are the same STLs | 248.1 g (minus 1.5) | 4 parts | worm carries 0.9 N m in tow (needs B2 at least 2.1 N m, which the landing needs anyway); CG x 83.1 (flight worst AoA 33 deg vs 28, nose first at every rail); firmware deploy sign back | S (files exist) | 58.4 N, pitch 3 deg, drills bear on intact soil |
| 1c. Within v35: deploy deeper (stops at 55 deg) | none | 0 | hull_top (stops), firmware angle | the hub rim must sink about 2 to 3 mm more; the worm pushes it with only about 6 N, so in firm soil it stalls short ("depth limited") | M | 52.2 N (plus 7 %), tips 9 mm deeper |
| 1d. Within v35: pivot to x 35 | none | 0 | hull halves, tray, leg | needs the leg and deploy cradles swapped or the leg hinge moved: a new interior | L | 55.2 N (plus 13 %) |
| 1e. Tie 2 mm lower (z -4.4, still inside the pusher's d14 hole) | none | 0 | hull_bottom | none | S, with fix 5a | 49.9 N (plus 2 %): not worth doing alone |

My reading: inside the v35 layout nothing cheap moves holding by more than a few percent, and the slot effect could
make the real deficit larger than the sim's 16 %. Do 1a. If tips-forward holds clearly more (I expect it will), 1b is
the cheapest real improvement in the whole review.

### 2. Tow load path: 250 N on each deploy stop, overhung on the coupler

**Evidence**

- Sim: the deploy stops carry 4.24 N m for both pods in loam tow (2.1 N m a pod); CLAUDE.md puts the stop face
  8.5 mm from the pivot, so each stop face sees about 250 N and the coupler bore an equal and opposite reaction
  (section 4b). In v34 the same tow went into the worm as 0.45 N m a pod of torque, with a pivot reaction of only the
  drill force (about 25 N). v35 multiplied the pivot load about ten times.
- The reason is the drill's lateral load: 20 N across a 101 mm lever about the pivot, reacted at 8.5 mm.
- Where it goes (kedge_v35.py, coupler() and the hull's tear_y(CPL_D + 0.4) bore): the Ø7 PPA-CF coupler runs in a
  Ø7.4 hull bore (0.2 mm radial clearance) only at |y| 17 to 21.6, the arm head sits outboard on it (|y| 21.6 to
  34), and inboard the coupler is pressed and glued on the deploy N20's Ø3 output stub. So the arm head load is
  overhung beyond the hull bore, and the N20 output is the second support. Taking up 0.2 mm of bore clearance alone
  needs on the order of 100 to 180 N bending the stub-coupler beam (section 4b). An N20 worm gearbox is not built for
  radial loads like that: its output runs in small plain bushings.
- The leg is built right: its Ø6 couplers run in the knuckle wall AND in the skin plug's blind bore, so the leg N20
  stub only sees torque. The pods have no outer bearing (the arm head is outboard).
- The pivot blocks are PLA in hull_top: 250 N sustained in the sun approaches PLA's creep range (section 9).

**Fixes**

| Fix | Parts | Mass | Reprint | Risk | Effort |
|---|---|---|---|---|---|
| 2a. Bench check: dart assembled, pods deployed on their stops, 2.1 kg hung at a drill tip (101 mm, 2.1 N m) for 60 s, then 3 kg briefly; watch the coupler and the deploy N20 for tilt, clicks or a changed sound when driven afterwards | none | 0 | none | may damage the deploy N20 if it is weak (do it before field tows, not after) | S |
| 2b. Inboard journals: a Ø7.2 bore for each coupler in the tray next to the worm box (|y| about 6 to 9), so the coupler is held by two printed bores and the stub only twists | none | +0.3 g | tray | space next to the worm box and under the leg bridge channel is tight: check the DRV8833s and the bridge channel; the coupler must pass both bores when pressed on from outside | M |
| 2c. Move the stop contact out to about 20 mm from the pivot (halves or thirds the force) | none | +1 g | hull_top, both arms | the stop lug must stay clear of the launcher springs (z -1.1 for |y| over 25) and the belly rule | L |
| 1b above | removes the problem (v34 pivot load is about 25 N) | | | | |

### 3. Landing torque through both locked worms

**Evidence**: published v35 sim, landing phase: deploy worm max 2.10 N m (median 0.88), 76 of 80 loam runs over the
0.21 N m stall; fixed arrival paths max 2.37; named poses 2.27. Leg worm: 1.40 N m loam, 1.66 poses (not in the
brief's list, same issue). Hand check (section 4c): both pods together put 0.21 N m on the worm at only 14 g of belly
deceleration and 2.1 N m at about 145 g, which matches the 120 g soft-soil bound in DART_PHYSICS32. Belly and flank
slaps push the pods toward deploy, where only the worm holds them; back landings go into the fold stop. No geometry
fix exists without a latch or spring (both rejected). Two inconsistencies: DART_PULLTEST B2 says stop at 1 N m;
BENCH_TEST step 3b sets the pass at 2.1 N m (the right figure), and it runs on the assembled dart.

**Fixes**

| Fix | Parts | Mass | Reprint | Risk | Effort |
|---|---|---|---|---|---|
| 3a. B2 on a SPARE N20 (the former foot motor) before assembly: 2.1 N m for 10 s each way, and 1.0 N m for 60 s (the v34 tow case); do the leg N20's type too | none | 0 | none | consumes a spare motor | S |
| 3b. If B2 fails below 2.1 N m: keep the putty (item 8 raises peaks), fire only at soft ground, and consider a deliberately weaker, slipping fit between the arm head and the coupler (no CA, see 7a) that slips above about 0.5 N m and is re-homed by driving to the fold stall | none | 0 | none | a slipped pod must be re-homed before righting; righting pushes reach 0.86 to 0.99 N m and would slip too | S to M |

### 4. Cell contact opens on landings

**Evidence**: kedge_v35.py: the cells sit between the B- spring on disc 1b (3.6 mm spring space, CONTACT) and the
rigid B+ plate on the rear disc (0.1 mm gap). Launch pushes the cells aft onto the plate (good: about 12 to 15 g for 50
to 65 ms, D51 7.56 m/s over a 0.2 to 0.24 m stroke). Landing pushes them forward: 44 g of cells at a deceleration a gives 0.43 N per
g, so a 3 to 6 N battery spring preload is overcome at 7 to 14 g, and the cells can travel about 2 mm, opening the rear
contact. Soft-soil landings are tens of g. FAILURE_MODES P6/P7 and API.md already describe the result (reboot,
`reset` brownout or poweron, no auto, no log; recover with `/auto`), but list the cause as ASSUMED.

**Fixes**

| Fix | Parts | Mass | Reprint | Risk | Effort |
|---|---|---|---|---|---|
| 4a. Move the existing electrolytic from the MP1584 output to the XIAO side of the Schottky (between the diode cathode and GND): the XIAO then rides through short breaks (1000 uF at about 0.15 A over 1.3 V gives about 9 ms; 470 uF about 4 ms) while the VTX, camera and motors drop | none | 0 | none | the MP1584 keeps its own ceramics; check the VTX picture is still clean on the bench | S |
| 4b. Drop test: dart (or tray with cells and contacts wired) dropped nose first from 1 m onto grass 5 times, read `reset` and `t_ms` in /status | none | 0 | none | none | S |
| 4c. If 4b still reboots: a stiffer front spring or a printed shoulder that stops the cells after 0.3 mm | none | 0 | tray | must keep the cell length tolerance | M |

Do not swap the spring to the rear: launch is the long-duration load and it is right as it is.

### 5. Tail tie strength

**Evidence**: P.TIE: two Ø2.0 holes 3.8 mm apart (y 1.6 and 5.4, z -2.4) in the 2.5 mm hull_bottom end wall; the line
goes in one, behind the web, out the other, tied to itself: the web carries 2T. Web 1.8 mm wide by 2.5 thick, sheared
on two horizontal planes, which are layer boundaries (hull_bottom prints split face down): 2 x 50 N / (2 x 1.8 x
2.5 mm2) = 11 MPa at the D51 tow cap, against roughly 10 to 20 MPa for PLA between layers. Dyneema under load also
saws printed edges. A failure loses the dart in the field.

**Fixes**

| Fix | Parts | Mass | Reprint | Risk | Effort |
|---|---|---|---|---|---|
| 5a. Holes at y plus and minus 2.6 (web 3.2 mm, 1.8 times the shear area), inner hole edges rounded r 0.5, knot still inside the pusher's d14 hole (line about 4 mm off the axis, 2 mm clear) | none | 0 | hull_bottom | launcher line check (tether_check) to re-run | S |
| 5b. Pull test the tie on a printed end-wall coupon to 100 N (2 x cap) before the first field tow | none | 0 | coupon | none | S |

### 6. Retrieve (reeled home tail first, up the muzzle roller into the cradle)

**Evidence**
- Folded, the gimlet points sit at x 151.3, 0.7 mm short of the tail face, 31 mm off the axis (renders
  out35/review/02, 15, 16): the two sharpest features are the leading corners. Their flights (OD 16, buttress) lie
  along the flanks and comb grass as the dart is dragged. v34 led with the round arm heads and hubs.
- The retrieval funnel (launch_muzzle.py) only guides the belly (two rails 20 to 48 deg either side of the bottom, cut
  at w 80, |y| up to 21.5). It does not roll the dart. Upright, the pods pass above it; a dart dragged in rolled by
  about 30 to 40 deg drops one pod into the rail lips and the launcher stop springs (z -1.1 at |y| over 25):
  `DART_STUCK`. Same in v34, but a gimlet point catches where a round head slides.
- The ON plug's pull loop (left flank, x about 146, z -1.2) is next to the leading corner.
- Since the drill axis passes through the hinge, the point never cuts axially (item 1): it is not needed for
  installation, only the flights mill.

**Fixes**

| Fix | Parts | Mass | Reprint | Risk | Effort |
|---|---|---|---|---|---|
| 6a. Blunt auger ends: replace the 14 mm point (D_TIP_R 0.3) by a short dome r 2.5 to 3 (done in v36, then OVERRULED by Harry 20 Dec 2026: sharp point again, thread to the tip, because getting into the dirt matters more; watch for snagging on retrieve) | none | -0.1 g | 2 augers (8 g each) | about 2 mm less depth; check the spine stays 0.8 mm inside | S |
| 6b. Lower tail edge r 2.5 to r 6 on hull_bottom only (the pusher contacts only |y| up to 11, launch.py pusher; the leg pad on the top half keeps r 2.5) so the tail climbs the roller and the 2 mm cradle lead-in | none | -0.2 g | hull_bottom (with 5a) | launcher_fit to re-run | S |
| 6c. Firmware (base and dart): stop the reel about 0.5 m out, let the dart right itself with the pods (it already can), then approach | none | 0 | none | needs line length on the base (`set line_m`) | S to M |
| 6d. Hoods over the auger points (open below for the deploy) on hull_top | none | +2 to 3 g | hull_top | launcher_fit and pod swing audit | M; only if 6a is not enough |
| 1b above | v34 leads with blunt heads | | | | |

### 7. USB-C covered; pods glued

**Evidence**: CLAUDE.md v35: the right pod covers the USB-C window folded and deployed; flash before the pods, OTA
after. The arm heads are press fits WITH CA on the couplers (dart-cad5), so the pods cannot come off: a bad OTA image,
a USB-only debug need (the BNO085 blank-serial bug), or a dead drill motor means breaking a glued joint. The CA was
added in v34 because play let the tow load one pod and wind up the shared worm. In v35 the tow goes into the stops,
not the worm. Sim (coupled axle 25 N m/rad, 40 loam runs): with 1 deg play per pod the tow worm stays 0.00 N m,
landing worm median 0.59 / max 1.92 N m vs 0.64 / 1.85 with no play, righting 40/40, holding 48.9 vs 48.6 N.

**Fixes**

| Fix | Parts | Mass | Reprint | Risk | Effort |
|---|---|---|---|---|---|
| 7a. No CA on the arm heads; the pod cap and its M3 x 8 already hold each arm axially. Keep the CA on the N20 stub sockets. For USB: undo the right pod cap, slide the arm off and let it hang on its leads | none | 0 | none | the PLA D bore may loosen with many removals: check play after drops, re-print the arm if over about 1 deg | S |
| 7b. Firmware: mark a new OTA image valid only after WiFi and the OTA server are up (esp_ota_mark_app_valid_cancel_rollback, if the core's bootloader has rollback enabled; check), and test one deliberately broken image on the bench before the pods go on | none | 0 | none | none | S |
| 7c. Move the XIAO so its USB faces a free spot (right flank below z about -3 and aft of x 90 is clear folded and deployed) | none | 0 | tray, hull halves | full board re-layout | L; not worth it with 7a |

### 8. Nose putty no longer needed for flight

**Evidence**: flight35.json already contains the no-putty case: 235.0 g, CG x 79.6, worst AoA 27.9 deg (with putty
28.3), nose first at every rail pitch and disturbance, neutral speed 10.9 m/s against a 6.8 m/s flight (11.7 with
putty). Re-run of the full v35 righting set without the putty (hull 177.5 g, CG x 80.2, z -2.36): righted 170 of 170;
loam median / max 7.4 / 17.5 s (with putty 7.0 / 17.1), sand 5.8 / 14.6, fixed paths 6.7 / 17.1; holding 48.6 N
(48.9). Range (base/physics/d51.py, 34 deg, 0.8 N peel): 4.31 m to 4.40 m. Cost: impact peaks on the worms rise about
10 % (deploy max 2.39 loam / 2.54 poses vs 2.10 / 2.27; leg 1.79 vs 1.66), because the lighter hull stops harder.

**Fix 8a**: remove the putty (minus 1 part, minus 14.6 g, nose unchanged: the hollow stays) if B2 passes with margin
(2.5 N m or more); otherwise keep it. Effort S. Other mass: the tray (20.5 g) could lose 1 to 2 g of deck where no
board sits; not worth a reprint on its own.

### 9. Sealing and smaller assembly items

- Open USB-C window on the right flank (a hole straight to the receptacle) and the open 3-pin charge socket: dust and
  water at the pins. A short PLA plug or tape in the window once the pods are on; an empty JST-XH 3-pin housing (or
  tape) as a cap on the charge socket. No reprint.
- Drill motor leads run outside between the Ø3 hull holes (x 60.5, z 16.5) and the arm necks: an exposed loop each
  side that grass and the line can catch. Keep the loops short and tack them to the arm with silicone. No reprint.
- PLA (glass point about 60 deg C) carries about 250 N at each deploy stop for minutes in tow (item 2). A dark dart in
  sun can pass 50 deg C. Keep it light coloured and shaded between runs; do one tow test in full sun before trusting
  the stops. Material stays PLA.
- Screw count (8 radial M3 x 8 plus 2 pod caps) is reasonable; I would not cut it (2 g saved, joint risk added).
- Assembly order on the run sheet makes sense; the only order problem is the glued pods (item 7).

### 10. Documents that steer decisions

- docs/report/GrappStar_Report.md 5.2: "each drill is loaded about 95 percent sideways and only about 4 N along its
  axis" and "the hull pushes each drill sideways": at slip the drills mainly hold the dart down (18.7 N down vs 13.5
  N horizontal per drill), with 11.6 N along the axis. Also say the augers cannot screw in (axis through the hinge);
  they mill in.
- kedge/DART_PULLTEST.md is still v31: foot and kick worm, B2 stopped at 1 N m, "tow cap 55 N" (D51: 50 N), and it
  stops a pull at 5 deg of pitch, while v35 pitches about 13 deg before it slides in the sim. For v35: log pitch to 15
  deg, report the force at 5 deg pitch AND at 5 mm of tail movement, add the jig (1a) and the stop load check (2a).

---------------------------------------------------------------------------------------------------

## 2. Recommended v36 package

**Step 0, bench and field, one afternoon, no reprint** (this is the part that gives most for least):

| Test | Decides |
|---|---|
| B2 on a spare N20 (3a): 2.1 N m 10 s each way, 1.0 N m 60 s | items 1b, 3, 8 |
| Anchor jig A/B in loam (1a), 3 pulls per orientation | v35 rake vs v34 tips forward |
| Tie coupon to 100 N (5b) | item 5 |
| Drop test, read `reset` (4b) after moving the capacitor (4a) | item 4 |
| If keeping v35: deployed pod on its stop, 2.1 N m for 60 s (2a) | item 2 |

**Then one of two packages**

Package A, keep v35 (the jig shows the raked-back pod holds at least as well):

| Change | Parts | Mass | Reprint | Effort |
|---|---|---|---|---|
| 7a no CA on the arm heads (USB and service) | 0 | 0 | none | S |
| 4a capacitor on the XIAO side of the Schottky | 0 | 0 | none | S |
| 5a tie web 3.2 mm, rounded inner edges; 6b lower tail edge r 6 | 0 | -0.2 g | hull_bottom | S |
| 6a blunt auger ends | 0 | -0.2 g | 2 augers | S |
| 2b inboard coupler journals (skip only if 2a shows nothing moving) | 0 | +0.3 g | tray | M |
| 8a remove the putty if B2 is 2.5 N m or more | -1 | -14.6 g | none | S |
| 6c self-right before the approach; 7b OTA rollback; docs (item 10) | 0 | 0 | none | S |

Result: about 235 g, range about 4.4 m, holding unchanged (sim 49 N), safer tow path, USB back, cleaner retrieve.
Reprint: hull_bottom, tray, 2 augers.

Package B, back to the v34 pod layout (the jig shows tips forward holds clearly more, and B2 passes 2.1 N m):

| Change | Parts | Mass | Reprint | Effort |
|---|---|---|---|---|
| v34 hull_top, hull_bottom, tray, righting_leg from pack_v34 (audited; arms, augers, couplers unchanged); firmware deploy sign back to v34 | 0 | -1.5 g | 4 parts | S |
| 7a, 4a, 5a (in kedge_v34.py), 6b, 7b, docs | 0 | about 0 | hull_bottom changes go into the same reprint | S to M |
| putty: re-run flight34 without it first (v34 CG would move to about x 87.7) | | up to -14.6 g | none | S |

Result: sim holding 58 N with 3 deg pitch and drills bearing on intact soil, pivot loads about 25 N instead of 250 N,
blunt pod heads lead the retrieve; the worm carries 0.9 N m in tow, which is below what B2 must show for landings.
If B2 lands between 1 and 2.1 N m, both designs are marginal at landing; v34 then also wants the arm-head eye bridle
it had before the tail tie (worm 0.13 N m in tow, sim held 55 in 80 of 80), at the cost of stowage grooves for the
bridle legs.

## 3. What I would not change

- The righting: leg plus pod rolls, 170 of 170 in the sim (also without the putty), median 4 to 7 s. Four motors is
  the minimum for righting from the back plus two counter-rotating drills.
- One deploy worm on a rigid press-fitted axle (one motor less; the play result in 7 shows it is tolerant in v35).
- The tail tie concept (only its web, item 5) and its position on the axis: it gives the 72 to 76 mm tow arm that
  keeps the dart nose first.
- Pivot height z 9.5 (the launcher stop springs), the clamshell plus tray with the seam-backing deck, 8 radial screws,
  the in-line cells on the belly, the flank JST seats.
- The gimlet auger body (OD 16, pitch 12) until Harry's T12/T16/T20 bench results are in; only its point (6a).
- PLA for the structure; just shade it (item 9).

## 4. Sanity calculations

a) Holding lever (moments about the drill tips, line horizontal, heel friction mu, isotropic tip cap):
N = [T H - W (x_t - x_cg)] / [(x_heel - x_t) + mu d], with H = 61.9 (tie z -2.4 to tips z -64.3), d = 43.3, x_heel 149.5,
W = 2.45 N, mu 0.6. v35 (x_t 119.4, x_cg 75): N = 1.10 T - 1.9. v34 (x_t 62.6, x_cg 83): N = 0.55 T + 0.4.
Drill force on the dart: horizontal mu N - T, vertical W - N. v35 at 46.5 N: 17 N horizontal, 49 N down in total,
25.6 N a drill = the 25 N cap (sim 48.9 N with the 12.7 deg pitch). v34 at 58 N: 39 N horizontal, 30 N down, 24.6 N a
drill (sim 58.4). In this model the best any geometry can do is |D| = T / sqrt(1 + mu^2) = 0.86 T, at N = 0.44 T:
v34 (0.55 T) is near it, v35 (1.10 T) is far from it.

b) Stop and pivot load: 2.1 N m a pod / 8.5 mm = 247 N at the stop face, about 250 N at the coupler. Coupler overhang
(arm head centre |y| about 28, hull bore |y| 17 to 21.6, N20 box face |y| 5): treating stub plus coupler as a
cantilever from the box (EI about 1.0 to 1.5 N m2), closing 0.2 mm at the bore takes F = 6 EI delta / [x^2 (3a - x)]
with x 14.5, a 22 mm: 120 to 180 N, carried by the stub until the bore touches. Bushing play in the N20 changes the
share; only the bench (2a) settles it.

c) Landing torque on the deploy worm: both pods 2 x 26 g, CG 28.4 mm from the pivot (motor 11 g at 23.8, auger 8.2 g
at 49.5, arm 4.4 g at 8.9): M = 2 m r a = 1.48e-3 a. 0.21 N m at 14 g; 2.1 N m at 145 g.

d) Cell contact: 2 x 22 g cells, 0.43 N per g against an assumed 3 to 6 N spring preload: opens from 7 to 14 g.
Hold-up on the XIAO side: t = C dV / I = 1000 uF x 1.3 V / 0.15 A = 8.7 ms.

e) Tie web shear: 2T / (2 x 1.8 x 2.5) = 11.1 MPa at T = 50 N; 6.3 MPa with the 3.2 mm web.

f) Range without putty: d51.py shot(34 deg, 0.8 N peel): 249.6 g 7.56 m/s 4.31 m; 235.0 g 7.74 m/s 4.40 m.

g) Side push while milling in: 0.21 N m shared by two pods at about 0.1 m: about 1 N per tip. Axial feed is zero
(the drill axis meets the hinge axis), so the auger point does no cutting.

## 5. How the new numbers were made

- Harness: kedge/sim_righting/v35_check/run35_shared.mjs with the v35 job (F_rigid_tie.job), @dimforge/rapier3d-compat
  0.14.0. Changes, all in a copy: (1) a probe in SimV34.step() records, every 20 ms of the tow until the dart moves,
  each tip's soil force split along and across the pod axis, its vertical and horizontal parts, the tip depth, and
  the angle between the tip's push on the soil and the reverse of its deploy motion (the milled path); the record at
  the highest tension before the move is kept. (2) The tow schedule ceiling 55 N raised to 90 N by patching the
  extracted simCore text (same 5 N steps). (3) Optional ground friction (MU) patch. Nothing else changed; the plain
  job reproduces v35_righting_tow.json.
- Variants (20 loam seeds 1000 to 1019 unless stated): v35; tieY -4.4; stopDeg 55 and 65; pivotX 35; v34 (layout
  tail, pivotX 132, hull 190.5 g CG x 83.3, cgUp -2.6, as v34_tail_tie_worm); MU 0.4 and 0.9 (10 seeds); coupled axle
  kC 25 with blA 0 and 1 deg (40 seeds); no putty on the full v35 job set (170 runs, hull 177.5 g, CG x 80.2,
  cgUp -2.36).
- In the sim the soil is an isotropic 25 N cap per drill tip in loam: it cannot reward or punish a lateral vs axial load,
  disturbed soil, or a heel that digs in. Use these numbers to compare geometries, not as holding forces.
