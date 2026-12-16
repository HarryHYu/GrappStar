# KEDGE dart v36: running handover

Read this first if you are a fresh worker. Generator `kedge_v36.py` (new build; reuses the v35 leg, arm, auger and helper code).
Outputs: out36 (concept), phys36 (calc36.json, flight36.json), renders out36/review (r01 to r20, `node review36.js out36 views36_final.json review`),
figures out36/review_fig (`fig36.py out36`). Never touch kedge/reports/ or base/. Commit own files, `git -c push.negotiate=true push origin dart-v1`.

## Stage: CONCEPT (16 Dec 2026), waiting for Harry's go or changes. Nothing below is final; the DETAIL stage follows his answer.

### Brief (Harry, via the coordinator)
A very strong PPA-CF frame carries every load (line, axle, stops, leg hinge, motors, cells, boards); the case (translucent PETG) only
covers and slides together on hooks, locked by a screw into a brass heat-set insert; TPU nose; slimmer and slightly longer; pods partly
inside the body for launch; one smooth running surface for the launcher. Earlier v36 items still apply (stop load well below 250 N,
journals both sides of the deploy N20, tail tie web 3.2, lower tail edge r 6, blunt augers, arm heads not glued, capacitor on the XIAO
side of the Schottky, camera/VTX/antenna fit but do not wire, putty optional, yard pull test doc, stale report claim). Layout kept: pods
hinged at the front (pivot x 50, z 9.5), tips raked back.

### Concept
- FRAME (PPA-CF, one print, belly down on its keel flat, layers x-y, 35 g): two flat side rails |y| 11.65..13.15 = the flanks between
  the pods, a keel, four cell saddles, two contact bulkheads, the front block (leg knuckle, side pockets, coupler bores, far-rest flute,
  camera tube, conical seat for the nose), two LOBES (deploy stop faces, fold stops, cap seats), the deploy N20 cradle with U-slot journals,
  tail blocks with T-slots, hook lips for the covers. Bolt-on PPA-CF parts, each split for assembly or service: tail plate (pusher face,
  tether tie, USB-C window, JST openings; slides UP into the T-slots, 2 x M3 x 8 into inserts), deck (boards; slides in from the tail,
  front tongue + rear hook, no screws), leg carrier (leg N20 from below, held by the belly cover), 2 caps (outer axle bearing; 1 x M3 x 8
  each + two shear bosses).
- STOPS: a keel HORN on each arm head (PPA-CF arm, printed on its side) bears on a 53 deg face in the lobe: contact r 11 to 18,
  effective lever 14.4 mm. Fold lug on the head's top bears on the lobe (60 deg face, prints without support).
- AXLE: Ø8 PPA-CF coupler (v35 Ø7), press fit + CA on the deploy N20 stub (stubs NOT trimmed: they drop down U-slots through the journal
  ring and the rail), runs in the rail journal + U-ring (|y| 6.25..13.15) and in the cap's blind bore (|y| 26.3..28.1); the arm head sits
  between them (no glue, keyed by the D flat, retained by the rail face and the cap). The N20 floats in its cradle: its stub only drives.
- CASE: top cover x 62..156 and belly cover x 21..156 (PETG, 1 mm, slide on from the tail on hook stems + toes under the rails' lips,
  stopped by the front block / rail step, locked by the tail plate); deploy lid (PETG) between the rails under the leg's bridge; TPU nose.
- SLIM: pods at |y| 23 (v35 31.15): folded 64.7 wide (v35 81.0), 42.3 tall, 160 long (+8: a Ø42 tail ring behind the auger tips for the
  tail plate, the leg pad and the sockets).
- ELECTRONICS: deck 1 VTX, BNO085 (flat, as v35: no firmware change), INA219; deck 2 MP1584, 2 x DRV8833 flat, XIAO with USB-C at the
  tail plate (reachable with the pods on); BMS on edge in the left corridor; capacitor in the tail bay on the XIAO side of the Schottky;
  JST sockets recessed in the tail face; antennas under the PETG top cover (carbon fibre attenuates 2.4/5.8 GHz).

### Numbers (concept)
- Mass 235.4 g without putty (printed 102.7: PPA-CF 62.6 at 100 %, 1.20 g/cm3 assumed; PETG 13.4; TPU 4.7; PLA 22.1 at the house
  rule; bought + wiring 132.7). CG folded x 83.3, z +1.1 (v35 75.6 with putty, 79.6 without).
- Flight (flight36.py = flight35 model): nose first in every rail and disturbance case without putty, worst AoA 28.6 deg (v35 with putty
  28.3), tow arm 76.8 mm, neutral speed 10.8 m/s (flight 6.8). The nose pocket holds only about 4 g of putty: not needed.
- Stop (calc36.py, exact meshes, elastic stop): v35 effective lever 4.0 mm (the quoted 8.5 was the corner radius), 527 N a pod at a 55 N
  tow on PLA (mean 12.9 MPa); v36 14.4 mm, 148 N at 55 N, 201 N at 75 N, mean 3.1 / 4.2 MPa, peak 4.0 / 5.5 MPa on PPA-CF.
- PPA-CF stresses at 75 N (allowables 80 in the layers, 30 across): horn root 27 MPa (SF 2.9), lobe root 2.5 (SF 32), coupler 10 (SF 8;
  v35's overhung Ø7 coupler would see about 138 MPa by the same calc), cap bore 7.6 (SF 10), tie web 5.9 (SF 7.5), rails 0.8.
  Landing 2.5 N m through the deploy worm: coupler torsion 12.4 MPa (SF 1.4 on a conservative 18 MPa interlaminar), arm D bore 17 MPa;
  the worm and the Ø6 leg couplers (21 MPa, unchanged) stay the weak links: bench test B2.
- check36.py: static, pod swing at 1 deg, leg swing, hard stops (deploy +1 deg 13.4 mm3, +2.5 deg 45.9; fold -3 deg 13.7; leg rest +2 deg
  22.7; leg fold -2 deg 641), all assembly slides, stop-spring zone, cradle belly rule: CLEAN.
- launcher_fit (D51 base, 585 states): as is the extra 8 mm of tail hits the carriage pusher, yoke and seat pushrod; shifted 8 mm
  forward (= base moves its pusher aft) the dart fits every state; base's line axis must move to the centreline. V36_LAUNCH_INTERFACE.md.

### Open choices for Harry (concept report)
1. Length: 160 with a Ø42 tail ring (recommended; base moves its pusher 8 mm) or 152 with a narrow 26 mm tail (base unchanged; leg pad 26
   wide instead of 37).
2. Case material: translucent PETG (recommended) or PLA.
3. Putty: none (recommended; flight is nose first without it) or the small nose pocket (about 4 g).

### Deferred to DETAIL
Run sheet, wire list (capacitor move), DART_PULLTEST rewrite, report claim fix, STEP export and check, pack (STL, 3MF, PDFs), righting /
tow sim with a v36 collision model (the slim waist changes how the dart lies on its side: v35's capsule model does not apply), print time
per plate, smoothing the TPU nose's flute steps and the front block's aft edges, pub36.

## Polish round (16 Dec 2026, concept stage, coordinator's list)

### What changed
- Far-rest flute (TPU nose + front block to x 25.5): one smooth channel from the leg's swept envelope (sampled over 90 to 179.5 deg:
  floor = the leg's crown + 0.3, walls at the swept half width + 0.35 with a cosine flare 4.6 to 11.55), lips r 1.5 (nose: lofted cutter
  that follows the cone; front block: prism), the floor's front edge 45 deg x 1.2. The exact sweeps only behind x 25.5 (tine pockets kept).
- Front block aft shoulder: outer edge r 2 outside the rails, r 2 inside fillets where the rails meet the front block and the tail blocks;
  rail tops between front block and top cover r 1. Lobe-to-skin inside corners: OCC cannot fillet those intersection curves (tried r 2,
  1.5, 1): not done (lobe root 2.5 MPa, SF 33, so a Kt of 3 still leaves SF 10).
- Covers 1.2 PETG (long outer edges r 1, front ends 0.4 chamfer, top cover tail end 0.4); belly cover runs to the TPU nose (x 20.15) and
  stays 1.2 through the tail roll. Hooks: every stem, toe and lip 1.2, toe under the lip 1.5 (top and belly; the belly toe's inner corner
  chamfered 0.6 to clear the cells). Rails 2.0 above z -10 (1.5 below: the cells leave no room for the belly hooks; 1.5 pockets at the
  BNO085, which moved to the tail end of deck 1 so its pocket runs out the tail, and at the BMS).
- Keel z -19.6 with a cradle top (1.0 on the centre line under the cells, 1.6 at its edges); frame inside r 19.7.
- Coupler Ø9 D (torque: stub socket, journals, arm head), Ø8 end 1.6 into the cap; U-ring journals r 6.0; arm head wall 1.9; leg bridge
  relieved 0.45 over the couplers and the deploy lid stepped there (1.2 throughout); leg channel 2.7 deep (lid hump 1.2).
- Deck split in two plates (no posts): deck 1 (1.2) with four ribs on the cell tops (0.1 interference: the cells cannot lift or rattle,
  sideways the saddles, along x the B- spring), deck 2 (1.2, 23.5 wide) slides in grooves in the rails (rail 1.2 behind the groove).
- Tail plate: T-slot exits hidden: a plain rounded plug fills each slot's exit flush with the skin (no T on the outside); T-heads 1.3;
  leading edges 0.7 chamfer; screws moved to y +-3 (clear of the belly hooks' path); the righting pad shortened to x 153.6..157.95 (no
  feather lip at the tail end) and the top cover now floors the pad recess over the rails (no hole beside it).
- Knuckle blister 1.2 (v35 0.6), camera tube walls 1.2, cap circle r 5.4 (bore wall 1.3, outer face chamfered 0.8 on the bed, inner
  face r 0.8), cap floor behind the coupler 1.2, leg plugs Ø8.7 (bore wall 1.2), arm lead path 1.5 in from the head's face, deck tongue 1.2,
  deploy cradle walls 1.2 (the worm box rests on them again).

### Numbers (polish)
- Mass 242.6 g without putty (printed 109.9: PPA-CF 67.2, PETG 15.8, TPU 5.0, PLA 21.8; bought + wiring 132.7). CG folded x 83.4,
  z +1.1; deployed x 81.5, z -3.4. Width 64.7 (y +-32.4), 160 long, z -21.0 to 21.9.
- check36 (exact meshes, pods at 1 deg, leg at 2 deg, all assembly slides incl. deck 2, stop-spring zone, cradle belly rule): CLEAN.
  Stops: deploy +1 deg 12.6 mm3, +2.5 deg 43.3; fold -3 deg 10.3; leg rest +2 deg 77.8; leg fold -2 deg 596.
- Belly strip steps (steps36.py): nose -> belly cover: cover leading edge 0.35 under the nose, flush (r 20.99) 0.4 behind it;
  belly cover -> tail plate: plate leading edge 0.38 under the cover. No forward-facing step anywhere.
- Walls (walls36.py, inward rays to the first opposing face, 5th percentile; the min values are ray artefacts at edges): frame 1.2
  (keel centre line 1.0 by design), tail plate 1.3, covers 1.15 to 1.2, lid 1.2, nose 1.25, caps 1.2, carrier 1.0 (front wall: can and
  flute end leave no more), deck 1.2, deck 2 1.2, arms 1.7, couplers 2.9, augers 1.2 (0.8 PLA round the shaft end, by design).
- Stresses at 75 N (calc36): stop 199 N a pod, peak 5.7 MPa; horn root 27.5 MPa (SF 2.9); coupler bending 6.1 MPa (SF 13); cap bore
  8.0 MPa (SF 10); landing torsion Ø9 8.7 MPa: SF 2.1 on the 18 MPa interlaminar value, 3.4 on 30 (Ø8 was 12.4, SF 1.4).
- Flight (flight36.py, D51 launch: 9.42 m/s, 34 deg rail, base tip-off 11.9 deg as attitude, as 1.38 rad/s, and with 1 rad/s, plus the
  old disturbances, rails 10 / 20 / 34 / 47): nose first in every case with 1.5 N and with 0.25 N, no putty. Worst AoA 17.8 deg (1.5 N),
  28.6 (0.25 N); sideslip 11.7 / 19.0. Neutral speed 26.2 m/s (1.5 N) and 10.7 (0.25 N) against 9.42 at launch and 8.5 at impact.
