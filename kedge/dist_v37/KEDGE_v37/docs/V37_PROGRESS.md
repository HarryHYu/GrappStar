# KEDGE v37: progress and decisions (running handover)

20 Dec 2026, from Harry's v36 PLA fit test (V36_TEST_NOTES.md, findings 1 to 13 and the v37 plan). Generator kedge_v37.py (from
kedge_v36.py with the sharp drills; v36 and its outputs are untouched). Outputs out37, pack_v37, pub37, dist_v37. Pipeline
`./run_all37.sh`, zips `./make_dist37.sh`. Layout kept: front-hinged pods raked back, sharp drills, one deploy N20 on a two-sided
axle with hard stops, righting leg, PPA-CF frame, PETG covers, TPU nose, 160 long, slim body.

## Decisions (Harry said "don't ask me anything": each one made here, with the reason)

FITS. One fit table in the generator (FIT): slide 0.30 a side, run 0.40, key 0.20, press 0.05, pocket 0.30, box 0.20 (the leg worm
box in the knuckle), stop 0.15, snap 0.45. Every joint takes its clearance from it; KOV_FIT='{"run": 0.5}' changes one at a time.
The fit coupon (coupon37.py, plate 0, about 1 h PLA, plus three small TPU rings) tries each at three sizes; the run sheet's step 0.

LEG MOTOR HOLDER (finding 1). The front block is filled solid round a snug well (0.3 a side); the holder's top edge is chamfered
0.8 (the lead-in) and its pocket rim 0.3. One M3 x 8 cap screw goes up through the holder's front foot into an insert in the front
block (head in a U-seat open to the nose face: the nose face is 0.3 in front of the foot, the insert has 1.2 of wall both sides, a
2.4 chin block in the nose seat gives it that). Walls 1.2: the v36 1.0 front wall and the 0.6 floor under the can are gone (the
lead slot now opens into the pocket). Prints upright on its flat bottom.

FRONT (DEPLOY) MOTOR (finding 13). Asked for: a part that screws on. Not possible without moving the layout: the lid's front corners
sit under the leg's cheeks and the frame round the cradle has no material within reach of an insert (couplers, worm box, cheek
pockets, cradle, rails all in the way; checked: an M3 head would collide with the leg or the rails). What holds it instead: its own
output shaft is pressed into both couplers, which run in the rail journals and the caps (so it cannot lift or turn); the lid's hump
now sits 0.05 over the worm box (v36 0.25); the lid has two 2.05 x 1.6 front tongues under the front block's roof (v36 1.75 x 1.2
tabs that snapped when the supports came off; now printed flat on the bed with no supports) and its two rear tabs under the top
cover. The lid's thin front corners (0.4 under the cheeks) are cut back and the frame fills under them.

TRAYS (finding 2). Deck 2: rides on 1.2 ledges with 1.2 lips over it on both rails (0.1 under, 0.3 over, 0.3 a side; no grooves in the
2.0 rails), and a wedge seat at the front: over x 58 to 64 the slot closes from 1.6 to 1.1 and 0.05 a side, so the deck (1.2,
front edges chamfered) jams wherever its real thickness fits, firm in every direction; two tail tongues go into pockets in the tail
cover. Deck 1: its edges run under lips on the rails over x 58.7 to 129.2 (the VTX and INA219 leave the deck edges free there), the
front tongue in the bulkhead slot (0.3 a side, the stop), two tail tongues into the tail cover. No ribs, no rear hook, no click.

CELLS (finding 2). Two printed TPU clamps (one per cell: right of cell 1, the BMS is on its left; left of cell 2): a 1.8 x 20 blade
hangs beside the cell, its rounded foot 0.45 into the cell's upper flank, so the blade bends out about 0.5 and pushes the cell down
and across into its saddle: about 7 N (TPU 95A, E 26 MPa; twice that if the TPU is stiffer), the v36 ribs gave about 0.2 N. The
clamp sits between two stops and a wall on the rail face (under deck 1, above the wires); its reaction goes up into the rail lip
right above it, so deck 1 does not bow (the VTX has only 0.29 under deck 2). Fitted after the cells, before deck 1. The BMS moved
3.4 aft (the pod sweep thins the rail's outside at x 63 to 65.6) with the rail at 1.2 behind its pocket.

PPA-CF SIMPLER (findings 3, 10, 11). Gone: the tail plate's T-slots, plugs and tongues, the JST bracket and its lip, the deck ribs and
hook, the lid's small tabs. The empty front block is solid. Every PPA-CF part has a flat bed face (pack37 orientation table).

TAKING IT APART, NO GLUE (finding 5). Tail cover 2 screws; decks slide out; clamps lift out; holder 1 screw; lid slides back; nose
pulls off; leg plugs pull out with an M3 screw in their Ø2.5 hole; couplers are press fits kept in by the caps and plugs; battery
contacts drop into U rims on the bulkheads; JST headers press into pockets; capacitor presses into a cup. Threadlocker on the drill
shafts is optional (nut A and the self-cut thread key the auger).

THE LINE (finding 6). Tied round the FRAME: a 6.5 x 4.5 PPA-CF tie bar across the tail bay between the rails (x 149.5 to 156, z -5.5
to -1.0, front edges r 2). The line goes in the tail cover's upper hole, over the bar, round its front, under it, out of the lower
hole, and the ends are knotted behind the cover (in the pusher's Ø14 hole). The tail cover is a plain 4 mm plate held by two M3 x 8
countersunk into inserts in the bar's end bosses: it carries no tow. Bar at 75 N: 13 MPa simply supported (SF 6; 6.6 with fixed
ends), line bearing 15.6 MPa on the r 2 front. Line exit moved: V37_LAUNCH_INTERFACE.md.

NOSE (finding 7). A bead inside the TPU nose (r 0.7) snaps into a groove round the frame's seat at x 18.9 (0.45 deep; the seat is
thickened inside to keep 1.5 under the groove). It stretches the nose 0.45 going on and comes off with a firm pull. No screw: the
nose is a 1.2 TPU shell; the snap is tested on the coupon (row F) first.

EMPTY SPACE, WIRING (findings 8, 9). Filled: the lower front block (x 21 to 44 up to z 0.5) and the space between the leg's knuckle
and the deploy cradle (up to the lid). Found and fixed: in v36 the worm motors' leads left their holder / cradle at z -15 beside
the BELLY COVER'S HOOKS (the cover's hook stem would have pinched them as it slid on). v37: both leads go into a passage up behind
the holder (|y| < 2) and across into the right channel above the hooks (channel |y| 9.0 to 11.15, 1.2 over the hooks, 1.2 wall to
the holder well). Deck 2's wire windows at |y| 8.7 (inside the ledges). Drill leads leave the rails at z 12 (v36 15: the hole's top
ran out 0.5 under the skin) with a 40 mm service loop each.

THIN SPOTS (finding 11 + the brief). Keel 1.2 (cells and decks up 0.2). Leg plug: v36 ran out to a feather under the skin; v37 the
plug no longer carries a bearing (the Ø6 coupler ends at its inner face and is carried by the knuckle wall bore and the stub; the
plug only keeps it in), so it is a Ø6.4 D disc with a flat top at z 16.78 (1.2 thick there) and the frame is open over its flat;
the coupler's D flat is at 2.23 (it passes under the plug flat; wall over the stub socket 1.2). Smaller plug also clears the cap's
insert by 1.2 (v36's plug bore broke into that insert's hole). Horn band 5.35 (v36 5.55) so the front block's skin over its sweep
is 1.2. Many small slivers found by the new wall check and removed (see Checks).

DRILL MOTORS (finding 13). A Ø2 post on the arm's end wall (between the terminals, off the lead hole) stops the can 0.15 short of the
v36 seat: the 1.2 mm of back play is gone. FOUND (not fixed in v37, needs Harry's test and a v38 change): nothing holds the drill
unit (motor + auger) against being pulled OUT along its axis. The arm's shoulder only stops the auger being pushed in and the end
wall only stops the motor moving back; the auger is fixed to the motor by the shaft, the motor sits in the tube by friction. When
the auger screws itself into soil ("once the tip bites the drill pulls us in") or the tow pulls a drill outward (the sim: about
4 N), the unit can slide out of the arm (about 17 mm before the can leaves the tube). Harry's plate U test had no soil, so it could
not show this. A positive keeper needs room the pods do not have (the hub is 0.65 from the hull when folded and its wall is 1.2):
for v38, a re-laid pod (drill axis 1.5 further out) with a keeper ring on the hub. v37 run sheet: pull on each auger after fitting;
if it slides, one turn of tape round the can; the fit coupon's row D tries the can in tubes 0.10 / 0.15 / 0.25 a side.

## Checks

The numbers are in "Results" at the end (final run of run_all37.sh, 20 Dec 22:05).

## Second pass (the checks found these; all fixed in the generator, 20 Dec evening)

- JST headers: their pockets had 0.68 of wall to the belly cover's hook channel and 0.76 of floor over the belly cover (the wall
  check flagged 36 mm3 there). Both headers moved 0.6 in and 0.3 up (wall 1.2, floor 1.3). To keep the 3-pin opening clear of the
  line's lower hole, both line holes moved to y 1.5 (the knot too); V37_LAUNCH_INTERFACE.md updated.
- Tail cover: the JST openings' floors ran out into the r 6 bottom roll as 0.4 knife edges: the openings are now open at the bottom.
- Top cover: the step from the shell down into the leg pad's floor hung on a 0.45 neck (x 152.9..153.35): the floor now starts at
  x 152.15 (1.2), the frame's pocket under it 0.8 further forward; the frame's 45 deg wedge beside the pad floor got a flat.
- Holder insert hole 5.8 deep (was 6.2): it left 0.8 under the camera's lead hole, now 1.2.
- Cell saddles: their outer tips (a 30 deg wedge at |y| 7.5) end in a 1.27 flat at z -16.3.
- NOSE OPEN TO THE OUTSIDE (found by the new edge scan, also in v36): the leg's far-rest flute cut the frame's nose seat ring open at the
  top over x 15 to 20, so with the leg folded the inside of the nose round the camera was open (about 22 x 5 mm): dirt and water in.
  A 1.2 floor under the flute, inside the seat, now closes it (the nose's own floor under the flute ends at x 15).
- Leg N20 holder: its bottom followed the belly circle (r 19.7), so it stood on a 4 mm strip. It now has a flat bottom at z -18.2
  (the box's sides), 77 mm2 more on the bed; the screw head stands 1.4 below it, 0.2 over the belly cover as before.
- Drill arms printed on their round shoulder (2 mm2 on the bed, the head on supports, as in v36): now on the head's flat inner face
  (148 mm2; supports only under the bushing). Same layer direction (the swing plane).
- Lower lobe: the skin under its aft corner ended in a 59 deg edge: the end is radial now.
- The edge scan now counts only corners of the dart's outer shape (the assembly with its 0.15..0.3 joint gaps closed): a part's
  90 deg edge that runs flush into the next part is a joint line, listed but not counted. Knife = the faces turn 120 deg or more.
- pack: shots.js no longer needs the v36 socket parameter; launcher_fit.py leaves out the dart's own line model (it is the rope,
  checked as the rope).

## Results (final run, out37 / pack_v37, 20 Dec 2026)

- check37 at 1 deg: CLEAN. Nothing touches folded; pods 0 to 46.75 and leg 0 to 179.5 clear of every fixed part; hard stops: deploy
  +1 deg 11.9 mm3, +2.5 deg 40.6, fold -3 deg 9.2, leg rest +2 deg 98.1 (the new flute floor), leg fold -2 deg 598; every assembly slide
  clear (covers, lid, decks, tail cover, both cell clamps out and up, holder, deploy N20, leg couplers, leg plugs, caps, arms); nothing
  in the stop-spring zone or the cradle half pipe; cell clamps 6.5 mm3 into the cells (the preload). Folded x 0 to 160 (164.2 with the
  knot), y +-32.4, z -21.0 to 22.0.
- Mass 252.5 g at 100 % infill (printed 119.5: PPA-CF 75.7, PETG 15.8, TPU 5.7, PLA 22.3; bought and wiring 133.0). CG folded x 82.6,
  y 0.08, z +0.97 (v36 x 83.5, z +1.1); deployed x 80.7, z -3.4.
- Walls (ball D 1.2, pitch 0.08): every PPA-CF part except the frame 0.000; frame 2.4 mm3 in 14 slivers of 0.07 to 0.34 mm3 (the seat
  floor's front corners at x 15, the cap boss pocket's aft rim at x 42.6, short corners at x 20, 48, 52, 154); covers 0; nose 1.0 (TPU,
  the flute lips); augers 1.0 each (the steel spine's end wall 0.8 and the sharp point, both on purpose).
- Edges (corners of the folded dart's outer shape a 4 mm ball can touch; joint lines excluded, 1127 mm of them): knife edges (60 deg
  or sharper) frame 4.8 mm in 9 bits (the longest 2.4), nose 8.8 (TPU: the flute's front end 6.9 and the rear rim), leg 0.5, augers 0.7
  each (the points). 90 deg corners left unrounded on the outside: frame 455 mm, tail cover 134 (the openings and rims), arms 54 each,
  nose 50, top cover 66 (the leg groove's lips, 75 deg), lid 35, leg 30; the augers' 219 mm are the thread crests (sharp on purpose).
- Stresses at 75 N tow + landing (calc37.py, by hand): stop 199 N a pod, contact 6.1 MPa peak (SF 13); horn root 28.8 MPa (SF 2.8);
  coupler bending 6.1 MPa (SF 13); cap bore bearing 8.0 MPa (SF 10); lobe root 2.4 MPa (SF 33); tie bar 13.2 MPa simply supported (SF
  6.1; 6.6 with fixed ends), its ends into the rails 1.3 MPa shear, line bearing on its r 2 front 15.6 MPa; rails 0.6 MPa; holder screw
  19 N at a 150 g landing (insert about 400 N); decks 21 to 24 N on their stops (2.1 to 2.5 MPa); TPU clamp 11.8 N/mm, 7.4 N on each
  cell; leg coupler cantilever 2.2 MPa; Ø9 coupler landing torsion 8.7 MPa (SF 2.1 on interlaminar); Ø6 leg couplers at landing
  24 MPa shear (open since v36: bench test B2 decides).
- Belly: no forward-facing step (nose -> belly cover -0.33, belly cover -> tail cover -0.39 to -0.40).
- STEP: all valid. Wire room OK (48 wires, min free / need 3.57).
- Launcher (base D51, dart 8 mm forward): FITS. No dart part meets any launcher part in any state; the dart rests on the cradle (0.0
  overlap, 143 mm3 if lowered 0.5). Only the tow rope meets base's own line model (they are the same line). The v36 rope / carriage
  yoke overlap is gone (the line now leaves at y 1.5).
- Flight (flight37.py, D51: 9.42 m/s, tip-off 11.9 deg, rails 10 to 47 deg): nose first in every case, 1.5 N and 0.25 N line drag;
  worst angle of attack 18.9 / 30.1 deg (v36 17.8 / 29.0), neutral speed 26.6 / 10.9 m/s, range at 34 deg 5.17 / 7.95 m (v36 5.05 / 7.92).
  Bought parts moved aft or up: still nose first (worst 31.4 deg).
- Righting and tow (sim_righting/v37_check, the v36 collision model, hull 198 g, tie z -3.25): righted loam 80/80, sand 20/20, named
  poses 30/30, fixed arrival paths 40/40; tow: the deploy worm carries 0.00 N m (the stops take it, median 4.7 N m in loam); it slides
  at about 45 to 52 N in loam (the sim's soil cap) and 17 N in sand, as v36.
- Pack: plates A frame 48.0 g ~3.4 h, B PPA-CF parts 27.7 g ~2.5 h, C PETG case 15.9 g ~1.9 h, D TPU nose + clamps 5.6 g ~0.8 h,
  E PLA augers + leg 22.2 g ~1.7 h: 119.4 g, about 10.3 h. Fit coupon first: plate 0 PLA 26.6 g ~0.9 h, plate 0b TPU rings 3.3 g ~0.5 h.
  PLA fit-test plates: T (frame and its parts, case, nose) about 86 g, U (moving parts) about 35 g.

## Not perfect (and why)

- Drill unit pull-out: FIXED in round 2 (the lock wire, below).
- Deploy N20: held by its shaft in the couplers and the lid, not by a screwed part (no frame in reach of an insert).
- Ø6 leg couplers at a hard landing: about 24 MPa shear across the layers, over what PPA-CF takes between layers; the worms would
  likely let go first (bench test B2).
- Outer corners: round 2 chamfers 58 % of them (below); the rest are listed with the reason.
- The nose's snap is tested on a full ring on the coupon, but the real nose is open at the top over its last 5 mm (the leg's flute),
  so it grips less: the run sheet says to go one step tighter if it pulls off easily.
- Sharp drill points: they may snag when the dart is reeled home tail first (Harry's call, 20 Dec).
- The frame still needs tree supports from the build plate (belly lips, lobes, nose seat, camera tube); everything inside bridges.
- The righting sim uses the v36-style collision model with v37 masses (round 3 job: hull 199.2 g, CG x 82.9).
- Round 3: the line runs on printed PPA-CF (Harry's call), which is rougher than steel: polish the bar once (run sheet step 12) and
  look at the line after the first pulls.
- Round 3: drilling OUT the jam insert holds the nut by its preload only (0.23 N m against the motor's 0.13); a hand-tight insert holds
  less: tighten it firmly with pliers.
- Round 3: with only cap-head M3 x 8, the pod caps' heads stand 1.75 proud (checked: clear in check37 and the launcher fit);
  countersunk heads sit under the face.
- Round 3: one 1.1 wall in each drill arm (the lead hole's bend near the shoulder's rim) and the tail cover's 0.9 floor under its
  screw heads (clamped flat on the tail block: compression only) are under the 1.2 wall rule.

## Round 2 (coordinator review, 20 to 21 Dec): drill lock wire, outer edges

DRILL UNIT RETENTION (was the open gap). Chosen: a LOCK WIRE, the wire version of a quick-connect hairpin. A U-pin's bend would stand
outside the hub's Ø18.7, which may not grow (0.5 from the rail), and two straight pins walk out along their own axis (the groove's
friction runs along them). Retention on the motor (fingers on the gearbox face) was rejected: the pull would then go through the N20's
output shaft into its gearbox, which takes only a few N along its axis.
- A ring channel round the arm's bushing: a groove in the bushing (0.45 deep, x 10.05 to 11.25 from the pivot, round the motor's terminal
  space: 1.25 of wall left at the can's round sides) and a groove in the hub's bore (0.5 deep, x 9.925 to 11.375: 1.225 of hub behind
  it, 0.7 of hub wall over it). A Ø1.0 steel wire (a straightened paperclip) is pushed in through a tangential Ø1.2 teardrop chord hole
  in the hub (through both sides) and on round the channel (about 300 deg); its tail is bent into the hole's mouth, inside the hub's
  outline. Play 0.1 a side radially (FIT "wire"), the hub moves 0.25 along the axis before the wire takes the pull.
- The hub still turns freely (the wire turns with it in the bushing's groove). It comes apart: lift the tail, pull the wire with pliers
  (or push it out from the other side of the chord).
- Load path: auger -> hub groove -> wire -> bushing groove -> arm; the motor, its shaft and the gearbox carry none of the pull.
- Design pull 100 N a drill (calc37): the auger's thread can pull at most about 34 N at the motor's stall (2 pi T eta / p, T 0.13 N m,
  eta 0.5, pitch 12), the tow about 4 N; 100 N is the coordinator's 50 N x 2 and SF 3 on the motor. At 100 N: hub groove flank 7.7 MPa
  (SF 6.5 on PLA), hub ring behind the groove 1.8 MPa, hub wall over it 2.5 MPa across the layers (SF 5.9), bushing flank 5.5 MPa (SF 14),
  bushing section 1.6 MPa, wire 2.4 MPa. Pull-out about 500 N. Friction while it pulls 100 N: 0.16 N m (0.05 at 34 N).
- Printing: the hub's groove is a 0.5 internal step near the bed (the auger prints standing on its base); the chord hole is a horizontal
  Ø1.2 teardrop. Known small flaw: where the chord leaves the hub's outside its edge is a 30 deg feather (about 4.4 mm of edge per
  auger, PLA): the wire's bent tail lies in it.
- Fit coupon row G: two bushing stubs (play 0.10 / 0.20) and two hub rings with the hole; run sheet: the wire step in the pods step and
  "paperclips" in the parts list.

OUTER EDGES. Target: no exposed outer edge of the folded dart sharper than a 0.6 chamfer. Tried first in the CAD kernel (chamfer the
edges the scan lists, in groups, check each result): it chamfered 6 of 99 edges on the tail cover, 4 of 44 on the top cover, about half
on the frame and broke the frame's tessellation once. Most of these edges sit on faceted surfaces (arcs made of 0.25 to 0.6 mm polygon
facets from the 2D profile tools: shapely buffers, polygon revolves), where a kernel chamfer has no room. So the chamfers are cut into
the print meshes with exact mesh booleans (edgefix37.py): for every listed edge a 45 deg wedge 0.6 back along both faces (0.4 or 0.25
where a side face is narrower), run on along its sharp line to the next corner; checked closed and one body, else the part keeps its
mesh. The edge list is edges_fix37.json (merge_edges37.py adds a scan's exposed edges; 3 scans merged). The STL / 3MF / npz carry
the chamfers (every check uses them); the STEP files are the CAD solids without them (run sheet says so). The edge scan now judges a
corner over 0.3 mm (so the 0.02 mm facet steps a mesh boolean leaves along a chamfer do not count).

Round 2 results (final run, 21 Dec 01:00):
- check37 at 1 deg CLEAN, the lock wires included (0.1 clear of both grooves, 0.1 in the hole); stops deploy +1 deg 10.7 mm3, +2.5 deg
  38.0, fold -3 deg 9.2, leg rest +2 deg 93.5, leg fold -2 deg 598 (the chamfers take a little off the stop corners: contact area 41.5 mm2,
  stop 198 N a pod, peak 6.2 MPa); every slide clear. The hub and the wire stay inside Ø18.7: the hub sweep is unchanged (0.5 to the rail).
- Belly steps: nose -> belly cover -0.16, belly cover -> tail cover -0.43 (all backward): the belly cover's lead-in went to 0.8, under the
  nose's chamfered rim (with 0.4 it was a 0.24 forward step).
- Mass 252.5 g, CG folded x 82.6, y 0.08, z +1.0 (chamfers -0.4 g, wires +0.6 g); flight and righting as before (same mass): nose first in
  every case, worst AoA 18.9 / 30.0 deg; launcher fit FITS, no dart overlap.
- Walls: PPA-CF parts 0 except the frame 1.9 mm3 (slivers <= 0.34) and the arms 0.02; augers 4.2 each (the 0.7 hub wall over the wire
  groove and the hole's mouths, see above).
- Outer edges, exposed sharp length before -> after: frame 455 -> 160 mm, tail cover 134 -> 68, top cover 66 -> 20, lid 35 -> 5, drill arms
  55 -> 13 each, righting leg 30 -> 39, leg plugs 0 -> 2, nose 50 -> 50 (TPU), belly cover 0 -> 0; all parts 879 -> 371 (the augers' thread
  crests and points are sharp on purpose and not counted). Knife edges (60 deg or sharper): frame 8.2 mm in short bits, arms 2.8, nose 7.3.
- Also changed for it: the lead hole's rim on each arm head has a 0.7 countersink; past the leg plug the plug's insertion bore through the
  lobe is a slot with 0.6 x 45 deg edges (it broke out of the lobe top as two 69 deg cusps).
- What is left and why: the frame's remaining 160 mm are mostly edges on faceted surfaces where a 0.25 chamfer does not fit between facets
  (the rail's outer face where the pod sweep cuts it, x 58 to 67; the lower lobes' aft corners; the plug slot's front cusp), short bits
  where a chamfer meets a curved face, and 48 mm in pieces under 1 mm. The tail cover keeps 36 mm on the leg pad recess's back edge (it
  runs into the faceted r 2.5 top roll). The leg's grew where the frame's and covers' edges next to it were chamfered and its own edge now
  stands proud. The nose is TPU (soft). Getting the rest to zero needs the faceted profiles rebuilt from true arcs (v38).

## Round 3 (coordinator review of out37, 21 Dec): every item, what was done, checked on the meshes

BLOCKING
- B1 leg plugs (confirmed: the puller hole was cut at |y| 18 to 22, the plug ends at 17.6 at most: the plugs could not come out, so the
  leg, its couplers and its N20 were trapped, and the folded leg's pad blocks the top cover's slide). Fixed: the leg couplers are a KEY
  fit on the stubs (they slide off by hand; the D flat drives), their sockets blind (stubs trimmed to 9.5, was 10.8: at 10.0 the cheek's stub slot left a 0.8 web, walls37) with a Ø2.5 pull hole
  in the outer end; the plugs are TPU (FIT grip 0.15 over the bore) with a Ø2.5 hole on the same axis. An M3 x 8 threaded through the plug
  into the coupler's pull hole pulls both out (pliers). Then the leg turns free on its stubs by hand: raise it and slide the top cover off
  (check37 slide "cover_top_leg_at_90" clear). To take the leg off completely: belly cover off, holder screw out, the holder and the leg
  N20 drop out downward (a 3.5 slot in each leg cheek, from the bore down as deep as the stub, lets the stubs out: slide "leg_n20_down"
  clear), the leg lifts off (slide "leg_up" clear). Powered: key 2 raises the leg. Run sheet section 5. A jack screw against the coupler
  (the review's suggestion) was not used: the coupler's end was the open socket, and the jack force would have gone through the N20's
  output shaft into its gearbox.
- B2 drill lead exit (confirmed: at the z 12 holes the folded arm was 0.53 from the rail and the hub 0.77 to 0.99). Fixed: a stadium SLOT
  through each rail, x 60.6 to 63.2, z 14.0 to 15.4, both mouths flared, 11.5+ from the pivot (the arm's near-rail parts reach 10.64), 1.66
  to 2.6 from the folded hub; a gap in the lid ledge and a notch in the lid's edge (3.5 longer: the lid drops in 3.5 back) let the leads up
  from deck 2. In the arm, the leads now go up a Ø2.8 hole from the terminal space to the shoulder's top (S5), bent once inside the thrust shoulder
  (straight, it came 0.4 to 0.7 from the bushing's outside where the hub runs; now 1.7). The leads are parts:
  drill_lead_L/R (in the bay: deck 2, a SERVICE LOOP of about 35 mm aft beside the boards, up past the lid notch, out of the slot),
  drill_leg_L/R_lead (inside the arm) and drill_lead_L/R_span (the free span outside, flagged flex). check37 checks the span as laid
  (static) and over the deploy swing as a path slot -> 1.3 out -> 1.5 above the arm's hole -> the hole: clear of the arm, auger, frame, lid,
  cover and cap by 0.71 at every degree; its length changes by 4.6 over the swing (it slides through the slot). The service loop is inside
  the bay, not outside: outside it would hang next to the turning auger. Launcher fit includes all of them.
- B3 drill drive (confirmed). Fixed: ONE M3 nut on the motor's shaft drives a hex pocket 5.0 long (x 40.54 to 45.54: the nut plus 1.2
  float each way); an M3 x 4 x 5 brass insert screwed on COLD against it is its jam nut (Harry, 21 Dec: no buying; he has 2 nuts and 40
  inserts; the first fix used two jammed nuts, 4 in all). The insert (Ø4.2 over the knurl) never touches the hex's flats (5.85) and goes
  on the side drilling pushes the nut into: the right-hand auger's shaft turns clockwise seen from the back, the soil holds the auger,
  so its nut is urged toward the gearbox on the right-hand thread: its insert sits on the gearbox side (x 36.84 to 41.84, 1.37 from the
  gearbox face, in the roof cone); the left drill's on the tip side (x 44.24 to 49.24, in a Ø5.0 bore to 50.54 with the same float, 45
  deg cones at both ends: no flat ceilings point up). Drilling out relies on the jam's preload (calc37). The spine bore is a Ø3.1
  clearance bore; the taper start follows it, so the point is 1.3 further out (POD_TIP 102.6). The hub floats between the shoulder
  (push, 0.2 away) and the lock wire (pull, 0.33 away); the motor sits 0.4 off its post. The nut gauge (coupon plate) sets the nut 6.4
  from the gearbox face; its slot (4.6) passes an insert, and it has the auger's hex and the insert's bore to try them in.
- B4 run sheet: the decks are wired and TESTED before any coupler, pod or the leg goes on: first power-up (or a bench supply on the power
  loop socket), the direction test with bare stubs and the drill motors on the bench, then the stub flats set with the worms themselves
  (deploy and leg stubs' D flats UP, which is how the couplers' flats sit with the pods and the leg folded), power off, then couplers, pods,
  leg, plugs, nose.
- B5 line (confirmed). First fix: a steel M3 x 30 line screw across the tail bay. Harry (21 Dec): "no buying anything", "why do we
  need a screw for the rope... printing ppacf is much stronger", "design it elegantly, like a tapered, smooth way so the force doesn't go
  into a sharp corner". Final: the line ties round a Ø4 PPA-CF BAR printed across a 2.4 slot in the frame's TIE BLOCK at the tail (bar
  centre x 153.6, y 1.5, z -3.0: 1.5 left of the centre line as in rounds 1-2, where base's yoke has its line bore; at y 0 the rope
  model met the yoke, 3.3 mm3, the v36 case). Threaded from OUTSIDE at any time, nothing opened: through a 3.2 x 6.4 window in the tail
  cover (a stadium, y -0.1..3.1, z -6.2..0.2, inside the pusher's Ø14 hole), in over the bar, round its front (a 1.6
  channel guides a paperclip leader round), out under it; bowline 3.5 behind the tail face. The bar's roots in the slot walls are r 0.4,
  the slot's mouth at the block's aft face r 1.5; the block stands flush with the JST block's front and aft faces (no notch where its
  bending stress peaks), r 3 fillets at its sides into the JST block's top, which is the bay floor from rail to rail on the keel, with
  r 3 fillets at its front corners into the rails: bar -> block -> floor -> rails and keel, no sharp re-entrant corner on the way. The
  line is 0.05 off the bar in the model, 1.78 from the cover (which carries no tow) and 0.15 under deck 1 (check37 "line_tie"). The
  tail cover's screws are in the tail blocks (y +-14.85, z 3.4, Ø6.2 counterbores take a cap or a countersunk head); the tail blocks
  run forward to x 146 round those inserts, their bottom rising 45 deg (no support). The tie bar of rounds 1-2 sat under the decks and
  could not be threaded; this one is in reach through the window.
- S1 deck 1: its rail lips are FIT slide (0.3) over its top; the TPU clamps are built for the deck pushed up 0.3 against them (the deck
  rides over them going in, 15 mm3 of designed squeeze each, like the clamps' 6.5 mm3 on the cells); front tongue slot 0.4 under and 0.2
  over the deck pushed up; the clamp seats stop 0.1 under the deck. With deck 1 up 0.3 the VTX would touch deck 2: deck 2 sits 0.1
  higher (z 9.2; a 0.35 relief in it and a 0.8 ledge over the BNO085, the first fix, were thin walls), the BNO pocket goes to z 7.05;
  check37 "deck1_pushed_up_overlaps": none.
- S2 deck 2: the wedge seat is 2 mm long (was 6): the seat moves 4 mm per mm of deck thickness (was 12), still self-locking (7 deg a face);
  deck 2 ends 1.6 short of the tail cover and its tongues run THROUGH the cover (open-ended), so the cover can never push it. M6: tongues 2.0.
- S3 fit coupon: every feature lies as in its real part: the axle journals, the leg coupler bore (teardrop), the leg cheek's D bore and
  three insert holes horizontal; the arm head's D bore and three insert holes vertical; the drill can's D tube lying down with its bridged
  flat top; the lock-wire stub lying down on a keel, the ring standing; NEW row H press (the deploy coupler's horizontal D socket on the
  real stub, the capacitor cup, a JST-XH pocket; 0.00 / 0.05 / 0.10) and row I grip (three TPU leg plugs in three horizontal D bores);
  the nut gauge. 27 pieces, all closed.
- S4 lock wire: one mouth per hub, the chord made per hand so the wire goes in AGAINST the drilling rotation (right-hand auger turns + about
  its axis drilling, its wire runs -), a tangential tail slot 25 deg long at the mouth takes the bent tail under the hub's outside; the
  hub runs on the bushing with FIT run (0.2 a side, bushing Ø15.9) and the wire channel's radial play is FIT wire 0.15 a side (0.3 in all):
  a side load lands on the bushing before the groove can pinch the wire (calc37 reports it). Run sheet: pre-curve on a Ø15 rod, round the
  tip, standard clip 0.9 to 1.0 (jumbo 1.2 to 1.3 does not fit).
- S5 arm lead path: see B2; 3.4+ from the coupler's D bore (was breaking into it over 4.5 mm).
- S6 nose: seat cone clearance 0.12 a side (was 0.37 to 0.45); the bead is a 45 deg V revolved profile fused into the wall.
- S7 pad recess: 45 deg end walls in the top cover and the tail cover (they print standing on x); the frame keeps vertical walls (it prints
  belly down; a 45 deg front there cut the tail block's front into a 45 deg wedge).
- S8 JST headers: the tail cover's openings stop 0.5 below the headers' top rims (latch side down): the cover holds them in.
- S9 frame printing: 8 mm brim (pack and run sheet); the camera pocket's roof is a row of 45 deg ridges along x (no bridge) and the frame's
  camera tube starts at the seat (x 15), the TPU nose's sleeve holds the camera in front; 45 deg webs under the lid ledges, under the deck-2
  lips' roots and ledges (except over the BNO085) and under the cell clamp seats; the closed void between the camera tube and the holder's
  well is filled (its 22 wide roof was an internal bridge). The pack now splits every part's down-facing area into plate-reachable,
  bridged inside and unreachable (the run sheet prints that, no hand-written "none").
- S11 stale notes: all fixed (couplers Ø9, no CA, no T-slots, cap bore Ø8.4, holder screw, clamps, deck, rails 11.15..13.15, the
  inserts, arms on the inner face, cell clamps on their inner face, the supports column; the tail cover's note still said "countersunk
  into the tie bar's bosses": fixed; the run sheet's step numbers 4.15 / 4.17 / 15 were off by one: fixed). New check retired37.py (in
  run_all37.sh): fails the pipeline if a retired word or number is in the notes, the print report, the wire list or the run sheet PDF,
  and (Harry's hardware rule) if any fastener other than M3 x 8 screws, M3 x 4 x 5 inserts, 2 M3 nuts and paperclips appears, or the run
  sheet's counts differ from the CAD's (P.HARDWARE, pack_v37/hardware.json).
MINOR
- M1 caps: the 1.6 counterbore left a cap head 1.4 proud and a 3.0 deep one does not fit the 3 mm cap. First fix: a flush countersink.
  Final (Harry has "M3 x 8 screws", head type not known): every seat takes either head: a Ø6.2 counterbore with a 0.5 x 45 deg chamfer
  at the hole (and at the rim). In the caps it is 1.25 deep: a countersunk head sits 0.45 under the face, a cap head 1.75 proud (modelled
  so, the worst case for check37 and the launcher fit); the tail cover's and the holder's take a cap head fully. Hardware in all (Harry: nothing to buy): 5 M3 x 8, 7 inserts (5 heat-set, 2 cold as jam nuts), 2 M3 nuts, paperclips.
- M2 lid: the top cover's hooks start 0.15 behind the lid's rear tabs: the lid cannot slide back (it could 3.3 with the leg up).
- M3: gone with the old tie bar's bosses. M4: the nose is solid above the camera up to the flute (no flute walls hanging over the hollow; 45 deg bead).
- M5: see B3. M6: see S2. M7: both covers' hook ends 45 deg x 0.8 on the toe's tip and its face toward the lip.
- M8 simpler frame: no screw or bosses at the tail (one printed tie block), the camera tube 5.5 shorter, one void filled instead of a
  ceiling.
EDGES and WALLS: see the results below.

### Round 3 results (out37, 21 Dec, final)

- check37 CLEAN at 1 deg with every assembly slide: static none, swing none, stops deploy +1 deg 10.7 mm3, +2.5 deg 38.0, fold -3 deg
  9.2, leg rest +2 deg 93.5, leg fold -2 deg 585; drill leads 1.06 clear at every degree, 7.8 to 12.5 long (4.7 slides through the slot);
  deck 1 pushed up: no overlap; LINE TIE (new zone check): the line 0.05 off the bar (as modelled), 1.78 from the tail cover, 0.15 under
  deck 1; at the pusher face the strands reach r 4.84 and the window r 6.81, inside the pusher's Ø14 hole (r 7).
- Mass 254.5 g at 100 % (printed 120.9: PPA-CF 76.2, PETG 15.8, TPU 7.2, PLA 21.8), CG folded x 82.33, z +1.02 (round 2: 256.3 g,
  x 82.92: the steel line screw and its bosses are gone).
- calc37 at 75 N: tie bar 3.6 MPa nominal, 6.1 peak at its r 0.4 roots (Kt 1.71), in the layers, SF 13; root shear 4.0 MPa (SF 7.5);
  the line on the bar 15.6 MPa, D/d 3.3; tie block root on the bay floor 3.7 MPa nominal, 4.6 at the r 3 side fillets (Kt 1.22), across
  the layers: SF 4.4 on 20; bay floor to the rails 2.1 MPa peak (Kt 1.17 at its r 3 corners); rails 0.6 MPa. Kt from Peterson's shoulder
  fillet chart (fit 0.90 (r/d)^-0.28). Drill drive: 18 N a flat on the hex at the 0.13 N m stall (7.9 MPa, SF 7.6 on PLA); the jam insert
  pliers-tight (about 0.3 N m, 500 N preload) holds the nut to 0.23 N m the loosening way (drilling out), more than the motor can give;
  drilling in pushes the nut into its insert. Deploy stop 199 N a pod (6.2 MPa peak).
- WALLS (walls37, ball 1.2): frame 2.3 mm3 (round 2: 1.9; slivers at the nose seat, the lead slot's flare and the pad floor's edge
  flat, 0.34 mm3 at most), tail cover 12.7 (its 0.9 floor under the two screw heads, clamped flat on the tail block and the
  insert: compression only; a 1.2 floor stood the cap heads 0.2 proud, and in launcher_fit they met base's seat-switch rod and yoke),
  deck 2 0, leg 0.02, leg couplers 0, holder 0.02, top cover 0.37 (the hooks' 45 deg end
  chamfers taper the 1.2 toes: the chamfer itself), drill arms 0.47 (one spot 1.1 thick between the lead hole's bend and the
  shoulder's rim), augers 9.5 (by design: the hub wall 0.6 over the lock wire groove, the 0.8 wall round the spine bore's end, the
  Ø0.6 point). The round's own fixes had made thin walls that this check found: the lobe skin 0.7 (horn band), the deck-2 ledge 0.8
  over the BNO085 and a 0.35 relief over the VTX in deck 2 (now deck 2 is 0.1 higher), the tail cover's floor under the screw heads,
  the leg cheek's web past its stub slot 0.8 (stubs 9.5 now), the leg coupler 1.10 over its socket's flat (its flat now 2.28) and the
  arm's straight lead hole 0.4 from the bushing's outside (now bent inside the shoulder). All fixed at the source.
- EDGES (edges37): exposed sharp edge length frame 173.5 mm (round 2 160), tail cover 59.3, top cover 20.5, lid 9.1, nose 46.1 (TPU),
  leg 41.8, plugs 7.6 / 8.0 (TPU), arms 5.4 each (round 2 11); all parts but the auger threads 376.6 (round 2 371; the round added the
  tie block, the window, the lead slots and the lobe fix; final scan 377.8 with the tail cover's recessed heads). Knife edges: frame 6.4 mm, nose 7.0 (TPU), plugs 2.3 (TPU). What is left, by
  cluster (probed on the mesh: the widest chamfer both side faces take; the generator's smallest is 0.25):
  - frame, lobe tops x 36, |y| 13 to 16 (23.6 mm): the plug bore's "open over" slot meets the lobe top in 0.1 to 0.15 lands;
  - frame, the rail's outer face x 48 to 67 (16.4 mm): the 0.15 step where the arm's 0.15 clearance is carved into the rail (a 0.15
    land; under a layer's height; a 45 deg ramp there was tried and read the same);
  - frame, the front block's aft end x 42, |y| 21, z 0.3 to 0.5 (14.4 mm): where the horn's path now cuts through the skin (the round's
    lobe fix), lands 0 to 0.4 against the skin's aft round;
  - frame, the nose seat x 19.6, |y| 8 (10.4 mm, under the TPU nose), the tail block extension's 45 deg underside meeting the skin
    x 147 to 153 (14 mm, lands 0.05 to 0.2), the pad floor's edge flat x 152.6 (7.6), the lower lobe's aft corner x 40 to 41 (10.1),
    the flute lips x 25 (10.9), the rail lips x 60 to 67 (7.4): lands 0.05 to 0.3, or curved faces the chamfer cannot follow;
  - tail cover (59.3): 32 mm are 61 to 63 deg turns where the pad recess's side walls meet the r 2.5 roll (faces wide, just over the
    scan's 60 deg judged over 0.3 mm on the faceted roll: no single facet edge over 60 deg for the chamfer to follow; not a knife), the
    rest the JST openings' bottoms running into the r 6 roll (lands 0 to 0.1);
  - top cover (20.5): the groove lips' 0.3 land (x 63 to 88) read as 90 deg, and the hook end at x 151; leg (41.8): the blade top's 77
    deg edge at x 25 (14.2) and the channel lips (lands 0 to 0.25); nose and plugs: TPU.
- ALL STEP VALID; wire room OK (min free / need 3.56).
- LAUNCHER (base D51, DART_DX -8): FITS: no dart part meets any launcher part in any state (with the pod caps' heads modelled 1.75
  proud); the rope clear of the yoke (line at y 1.5); only the rope against base's own line model (8.0 mm3, the same line twice); at
  HOME the dart rests on the cradle (0.0 mm3, 132 if lowered 0.5).
- Flight (D51): nose first in every case; worst AoA 18.6 / 30.0 deg at 1.5 / 0.25 N line drag (31.3 with the bought parts aft), range
  at 34 deg 5.2 / 8.0 m.
- Righting / tow sim (hull 199.2 g, CG x 82.9, z -1.54, line at z -3.0): righted loam 80/80, sand 20/20, poses 30/30, fixed paths
  40/40; deploy worm 0.00 N m, the stops take the tow (4.6 N m median in loam).
- Pack: pack_v37, fit coupon plates 0 (PLA, 52.9 g, about 1.6 h; with the nut gauge) and 0b (TPU rings), then A to E 120.8 g, about
  10.5 h; run sheet KEDGE_v37_run_sheet.pdf (parts list with the exact hardware, the tie threading step, the nut + jam insert per drill). retired37: no retired words; hardware: 5 M3 x 8, 7 inserts (5 heat-set + 2 jam), 2 nuts, 2 paperclips,
  the run sheet's counts match the CAD.
- Renders: out37/review c01 (tie block), c02 (section through the line, y 1.5), c24 (section z -3), c30 (the window from behind), c31
  (section x 152: the block's r 3 fillets into the bay floor), c27 / c27b (left / right drill: nut, jam insert, pocket).

## Round 4 (coordinator review of round 3, 21 to 22 Dec): every item, what was done, checked on the meshes

BLOCKING
- N1 line threading (confirmed: round 3's line had to go 1.4 mm over the bar under deck 1, so it could not be threaded). Now the line runs
  round a HORIZONTAL U TUNNEL round a VERTICAL POST printed in the frame's tie block (PPA-CF, no pin, no screw): tunnel centreline r 4.4,
  bore Ø3.0, post Ø5.8, axis at (156, 0, -3.0); the two mouths are in the frame's aft face at y +-4.4, bell-mouthed r 1.2; the block is
  x 148.4 to 156, |y| <= 8.0 (0.9 of wall outside the bells), z -7.6 to 0.1 (0.3 under deck 1), r 1.0 on its top and front edges and r 3
  root fillets into the JST block (the bay floor, which runs into the rails and keel). The post meets the tunnel's floor and roof in the
  bore's own r 1.5 round (roots r >= 1 everywhere on the load path). The tail cover's window is a horizontal stadium 11.0 x 3.2 (z -4.6
  to -1.4), r 0.4 outside / r 1.0 inside, 1.0 wider for the cover's inner 2.4 (room for the threader's tail; the outer 1.6 keeps 11.0, r
  6.81 at most at the face, inside the pusher's Ø14 hole). Through it you see both mouths. The bowline sits about 3.5 behind the tail
  face; the loop runs free round the post, so the knot goes where the line pulls it (y 1.5, into base's yoke line bore, as rounds 1 to 3).
  THREADING PROVED on the meshes (threader37.py, in run_all37.sh, fails the pipeline on any contact): the printed threader (fit coupon,
  two of them: a 1.4 x 1.4 needle for 125 deg with a rounded tip, then a 0.8 x 1.4 tail strip for 55 deg, the line's end taped along its
  outside; modelled as the strip + line + tape envelope, 2.07 x 1.5 with square corners) turned 0 to 360 deg round the post's axis in 2 deg
  steps, with the tail cover ON, against the frame, tail cover, decks, BNO085, JST headers, capacitor, covers, inserts and screws: no
  contact anywhere, least clearance 0.20 mm (to the frame at 160 deg). Render out37/review/c32_line_threader.png (sections at 0, 90, 180,
  200 deg). The first sweep found the tail 0.03 from the window's ends where it leaves a mouth: the window was widened inside the cover
  (above), and the bore went 2.8 -> 3.0. Coupon: the two threaders and a paperclip FORMER (a post that bends a standard paperclip into the
  same half ring; no straight ends: a straight end cannot follow the turn). Run sheet step 4.13 (a) to (f): what you see, tape the line on,
  tip into the left mouth, push it round with tweezers or a small screwdriver on its outer edge, take the tip at the right mouth, pull
  through; no tension needed at any point, the dart lies on its belly.
  POLISH: the first time, a strip of fine sandpaper (2 mm, grit out) taped to the threader is pulled through the same way and sawn with
  both ends held together where the knot will sit: that is exactly where the line bears (the post side of the tunnel and the inner lip of
  each mouth); the line bears nowhere else (check37 line_tie: 1.11 from the tail cover, 2.8 from deck 1).
  STRENGTH (calc37, 75 N): the post as a half disc built in above and below, M = F h / 8: 6.0 MPa nominal, 7.9 MPa at its roots (Kt
  1.31), ACROSS the layers: SF 2.5 on 20; shear at its two roots 4.3 MPa (SF 3.5 on 15 across the layers); the line on the post 10.8 MPa,
  D/d 4.8 (Dyneema keeps about 70 %); the block's root on the bay floor 3.0 MPa peak (SF 6.6), the floor 2.1, the rails 0.6.
  LAUNCHER: see the results below.
SHOULD FIX
- N2 leg backlash: the leg couplers' stub sockets are SNUG: round Ø3.10 (stub + 0.10), flat 1.03 from the axis (the stub's 1.00 + 0.03,
  FIT snug); they still come off with the M3 x 8 pull (slide fit along the stub). Coupon row J: three D holes (flat gap 0.02 / 0.03 /
  0.05) for the real leg N20 stub. The right coupler's pull hole is now the left's mirror (it was cut from the wrong end: a 0.1 skin over
  the socket). Run sheet section 5: when the M3 stops (its tip on the stub's end, the head about 2.3 out from the skin), stop turning and
  pull; turning on would jack against the N20.
- N3 drill leads: the rail's lead slot is a vertical stadium 1.0 x 2.4 (x 60.65 to 61.65, z 13.1 to 15.5; ends at x 61.65 <= 61.8,
  1.2+ of rail over it), the two Ø1.1 leads one above the other: 1.0 wide, it GRIPS them, so the outside span keeps the length it is
  set to. That length is set once at step 4.9, before the covers (marked 20 mm from each solder joint, pulled back to the slot's outer
  edge); the service loop is laid flat along deck 2's edge at the same step. The span is modelled at its FIXED length (a cubic from the
  slot, leaving out and up, to the arm's hole along its axis, its handles solved for the length at every angle): 9.6 / 10.0 mm, an easy
  curve folded (the longest reach, chord 7.8), bowing up and out as the pod deploys (chord 4.2 at 25 deg). check37: 0.44 clear of the
  arm, auger, frame, lid, covers and cap at every degree. (First version: the length was set at the deployed angle, which is the short
  reach; folded it would have pulled tight through the arm: found by check37, -0.42.) The lid's lead notch is 0.9 longer aft and the
  leads rise at x 61.6 inside it (check37 found 0.48 mm3 of lead in the lid's rear tab). Step 4.17: the motor slides into its tube and the
  arm slides along its leads; nothing is pushed through the slot blind.
- N4: the drill motor sits 0.15 off its post again (POST_GAP); the hub's bore roof has a FLAT ring (r 7.0 to 8.15) square to the axis in
  front of the gearbox, so the gearbox's corners (r 7.8) bear on a flat face, not on the 45 deg roof.
- N5: take-apart order (run sheet section 5): power plug out, line, tail cover (it locks the covers), belly cover, leg couplers (M3
  pull), lift the leg by hand (it turns free on the bare stubs), top cover off under it, leg down, holder screw out, the holder and
  N20 drop out, leg off; then pods, decks.
- N6 stale notes, all fixed: deck 2 (on the ledges, its tongues run through the cover), the lid (step 4.10, its lead notches), the cap
  (either head), the top cover (its hooks stop behind the lid's rear tabs, the tail cover locks it), the belly cover (locked by the tail
  cover), the frame's tie description, the tail cover's window; hardware.json: paperclips 4 (2 lock wires, 1 coupon row G, 1 spare
  threader). retired37.py has patterns for each.
- N7 the right drill's insert (gearbox side) sat 1.37 to 6.37 from the gearbox face: now 2.50 to 7.50 (the right auger's hex pocket
  1.13 further out; nut gauge R, two notches, 7.50 thick, its slot passes the insert); the left drill is unchanged (gauge L, 6.37). Run
  sheet step 4.17: run an insert down each shaft by hand first: the thread must reach within 2.5 of the face; a collar up to 3.2: the nut
  1.5 turns further out (0.75, inside the pocket's 1.2 float). Coupon: the INSERT WRENCH (a block with a split Ø4.1 hole, squeezed with
  pliers on the knurl).
- N8 acute outer edges: the CAD chamfer failed on all five spots (faceted solid) and edgefix37's mesh chamfer cannot reach them (a side
  face under 0.25 wide). New roundoff37.py: a local morphological OPENING of the print mesh with a ball r 0.5 in a 4.4 mm box round each
  spot (erode by 0.5, dilate by 0.5 with exact distance transforms on a 0.05 grid; the cutter is everything more than 0.075 outside the
  opened solid, so untouched faces stay exactly as they were): every convex edge there becomes r 0.5, fins under 1.0 go; it meets the
  old faces at about 30 deg. 22 spots on the frame (the review's five, both sides, plus three the scan found next), 5.1 mm3 off. The
  edge scan was also wrong at such spots: it judged a turn from the faces whose CENTRES lie within 0.3 mm, so beside a long facet a
  0.001 mm2 sliver decided; now any face within 0.3 mm counts (weight its area up to the 0.3 ball's section) and a side with less than
  0.015 mm2 (a step under 0.05) is a boolean's micro step, not a corner (edges37.py). Results below.
MINOR
- The nose putty model is trimmed to the nose's hollow (it overlapped the TPU by 8 mm3).
- The 3-pin JST header: its top (z -7.3) is under the tie block's base (z -7.6) over its whole length now (y -6.8 to -1.8): the block is
  its roof.
- Leg cheek C (the stub exit slot over 2.1 of the cheek's 3.4): calc37, conservative (the round's reaction all on the closed 1.3 past
  the slot, its 2.5 bridge sheared on two planes across the layers): driving at the motor's 0.21 N m stall SF 1.2; the sim's held
  righting peak (0.61 N m, the worm holding) SF 0.4 (the same model gives v36's unslotted cheek 1.1); a hard landing far over (the same
  D flat in every version since v34: that item stays open). Bench check added (run sheet section 9): 0.5 kg hung on the leg pad,
  motor off, the slots must not open; if they do, print the leg in PPA-CF (same file).
- The righting / tow sim now takes its job from the final CAD (simjob37.py, in run_all37.sh before the sim): hull = the folded dart
  minus the pods and the leg (round 3 ran hull 199.2 g, CG x 82.9 from an earlier mass state; the final round 3 hull was 199.7 g, x 82.73).
- Also found: poly_tube (the leads' and wires' meshes) re-merged float32 vertices and broke short tubes (not a volume): fixed.

### Round 4 results (out37, 22 Dec, final)

- check37 CLEAN at 1 deg with every slide: static none, swing none; stops deploy +1 deg 10.7 mm3, +2.5 deg 37.9, fold -3 deg 9.2, leg
  rest +2 deg 93.5, leg fold -2 deg 585 (they catch); drill leads at their fixed length 0.44 clear at every degree (9.6 / 10.0 long,
  chord 7.8 folded to 4.2); LINE TIE: the line 1.11 from the tail cover and 2.8 from deck 1, the strands inside r 4.48 and the window
  r 6.81 at the pusher face (its hole r 7).
- threader37: the threader turned 0 to 360 deg in 2 deg steps with the tail cover on: no contact, least clearance 0.20 (frame, 160 deg).
- Mass 254.9 g at 100 % (printed 121.3: PPA-CF 76.5, PETG 15.8, TPU 7.2, PLA 21.9), CG folded x 82.41, z +1.02 (round 3: 254.5 g, x 82.33).
- calc37 at 75 N: post 6.0 MPa nominal, 7.9 peak across the layers (SF 2.5 on 20), shear 4.3 (SF 3.5 on 15); line on the post 10.8 MPa,
  D/d 4.8; block root 3.0 MPa peak (SF 6.6); bay floor 2.1; rails 0.6; deploy stop 200 N a pod (6.2 MPa peak); drill drive unchanged
  (18 N a flat at the stall, the jam insert holds 0.23 N m against the 0.13 stall); leg cheek: see N2 / minor.
- WALLS (walls37, ball 1.2): frame 1.97 mm3 (round 3 2.3; the same slivers: nose seat x 15, pad floor edge x 152 to 156; nothing at the
  tie block or the round-offs), tail cover 12.7 (its 0.9 floor under the screw heads, by design), top cover 0.37, arms 0.47, augers
  9.5 (by design), leg 0.02, everything else 0 to 0.06.
- EDGES (edges37, corrected selection, see N8): frame 81.3 mm exposed (knife 1.1); the review's five spots, both sides, 10.2 mm left
  (the same scan on the round 4 geometry before the round-offs: 48.8 mm; the frame 123.3), the sharpest of what is left there a 101 deg
  turn (79 deg inside, at the front block's aft end); all parts but the auger threads 239.1 mm (before the round-offs 280.6). Left on
  the frame: mostly 90 deg corners (the rail's 0.15 arm-clearance step x 48 to 67, the nose seat x 19 under the TPU nose), one 1.7 mm
  135 deg spot at (25.1, 11.6, 15.4); tail cover 48.6 (the pad recess walls into the r 2.5 roll, 61 to 63 deg, as round 3).
- ALL STEP VALID (the frame's STEP is the CAD solid without the mesh chamfers and round-offs: 0.02 % off the STL).
- Wire room OK (min free / need 3.56).
- LAUNCHER (base D51, DART_DX -8): FITS: no dart part meets any launcher part in any of 585 states; the rope clear of the yoke (line at y
  1.5); only the rope against base's own line model (8.0 mm3, the same line twice); at HOME the dart rests on the cradle (0.0 mm3, 128 if
  lowered 0.5).
- Flight (D51): nose first in every case; worst AoA 18.6 / 30.2 deg at 1.5 / 0.25 N line drag (31.5 with the bought parts aft); range at
  34 deg 5.2 / 8.0 m.
- Righting / tow sim, job from the final CAD (hull 199.9 g, CG x 82.82, z -1.49, pods 24.9 g, leg 5.2 g, line at z -3.0): righted loam
  80/80, sand 20/20, poses 30/30, fixed paths 40/40; deploy worm 0.00 N m, the stops take the tow (4.6 N m median in loam).
- Pack: fit coupon plate 0 (PLA, 59.4 g, about 1.8 h, 27 pieces: + row J, gauge R, the insert wrench, two threaders, the former) and
  0b (TPU rings), then plates A to E 121.4 g, about 10.5 h; run sheet KEDGE_v37_run_sheet.pdf (8 pages: the line threading step 4.13,
  the lead length step 4.9, the nut gauges and the collar check, take-apart order, the leg cheek check). retired37: no retired words;
  hardware 5 M3 x 8, 7 inserts (5 heat-set + 2 jam), 2 nuts, 4 paperclips, the run sheet's counts match the CAD.
- Renders: out37/review c01 (tie block and mouths), c02 (section y 0 through the post), c24 (section z -3: the U round the post), c30
  (the window from behind), c31 (section x 154: both legs of the U, the block's r 3 fillets), c32 (the threader's turn), c25 / c26 (the
  leads folded / deployed), c27b (right drill: insert 2.5 off the gearbox face).

## Round 4b (coordinator, 22 Dec): the leg's drive at the righting peak, and the reviewer's last items

THE LEG CHEEK (the round 4 calc gave SF 0.42 at the sim's held righting peak, 0.61 N m with the worm holding). A voxel finite-element
model of one cheek driven by its coupler through the bore's contact (legfe37.py: the cheek's profile from the generator extruded over its
3.4, the stub exit slot, penalty contact with the fit's clearance, no friction, 0.3 grid, both senses; results in phys37/legfe37.json)
showed what really loads it: the single D flat pushes the cheek's bore UP at the flat and the coupler's round pushes it DOWN on the other
side, a diametral pair that bends the 2.5 ring: 37 MPa across the layers (99.5th percentile) at 0.305 N m a cheek, with or without the
stub slot (the slot was not the problem: the unslotted ring gave 36.5). Fix: the leg coupler has SIX FLATS at 2.80 round its Ø6 (plus the D
flat on top at 2.28 that the frame's plug bore needs; LEG_CPL_NF / HF / ROT), the cheek's bore the same, SNUG (flats 0.03 over, round
+0.10: no backlash; the key fit gave +-2.9 deg, about 6 mm at the pad). Six flats share the torque as a ring of contacts with no net push,
so the ring only sees a small, even load: 9.9 MPa tension and 11.4 MPa shear across the layers (rotation 0.04 rad instead of 0.21). Tried
and dropped: the slot pointing forward (the leg standing for removal), worse (19.7); a flat instead of a corner at the bottom, worse
(14.4). The coupler's arcs between the flats still run in the knuckle wall's round bore and the whole coupler still passes the plug bore;
its walls over the stub socket are 1.25. The LEG is now PPA-CF (allowables 80 in the layers / 30 across): in PLA the ring would be SF 1.3.
It still prints crown down, tree supports under the pad arch's ends only (2 mm there: snap them off sideways). The leg moved to plate A
with the frame; plate E is the two augers.
The chain at the held peak, per cheek (equal share 0.305 N m; 70 % on one cheek 0.427), calc37 "leg drive chain":
  1 the coupler's D socket on the N20's steel stub (Ø3, flat 0.5 deep, 4.18 engaged): 87.6 MPa mean bearing (no friction): SF 0.91
    (0.65 at 70 %); with friction (mu 0.25, the flat yielded) it holds 0.44 N m: SF 1.45 (1.04). THIS IS THE LIMIT: the stub is what it
    is and Harry cuts it to 9.5; the socket is already PPA-CF. Not fixed, stated.
  2 the coupler in torsion (six-flat Ø6, d_eq 5.81, the socket inside): 8.6 MPa against 18 interlaminar: SF 2.09 (1.49).
  3 the cheek's six-flat bore in bearing (PPA-CF): 21.5 MPa mean: SF 3.72 (2.66).
  4 the cheek's ring (FE): 9.9 / 11.4 MPa across the layers: SF 2.63 (1.88); 21.1 in the layers: SF 3.8.
  HARD LANDING (1.9 N m, 0.95 a side): the coupler's socket on the steel stub gives first (about 0.44 N m a side with friction, 0.21
  without): it rounds out and the leg turns on its stub; the coupler is a 0.1 g PPA-CF part on plate B. The stub, the gearbox and the
  cheek see no more than that (the cheek 14 MPa of 30, the coupler 12 MPa of 18). The run sheet's leg check (0.5 kg on the pad, motor
  off) says to reprint the couplers if the leg turns under it.
THE REVIEWER'S ITEMS (on 31d3701: N1 to N5, N7, N8 fixed, "PLA test print: READY"):
  1 the line tunnel's Ø3.0 bore is a TEARDROP now (45 deg roof, its peak cut flat 1.2 under the block's top): the frame prints belly down
    and the 180 deg crown printed unsupported. The line bears on the post side only, which stays round.
  2 the post: 6.0 MPa built in at both ends, 12.1 if the thin tunnel roof lets the top act pinned (calc37 quotes both: SF 3.3 / 1.65 on
    20 across the layers). No free way to stiffen it (a lower tunnel moves the line, a higher block meets deck 1, a thicker post moves the
    mouths and the window), so the run sheet has a luggage scale pull test: 40 N at most on a PLA test frame, 150 N on PPA-CF.
  3 threading for a beginner: the first time with the tail cover OFF, a finger on each mouth; the main tool is a standard paperclip bent
    round the coupon's former into a half ring 0.6 inside the tunnel's centreline, the line's end taped along its OUTSIDE with 2 to 3
    turns, so the pair rides in the middle of the bore; both strands go out through the cover's window, the cover goes on, the bowline is
    tied outside. The printed threader is the spare. The cover-on way stays as the field method. threader37 now sweeps BOTH tools with
    the cover on: no contact; least clearance paperclip 0.25, printed threader 0.07 (it is the spare).
  4 coupon row K: the drill leads' grip slot at 0.9 / 1.0 / 1.1 wide, an upright 2.0 wall as the rail prints, both mouths flared.
  5 the cheek on the snug fit too (above), the coupler's note says so.
  6 the putty model sits 0.15 inside the nose's hollow (it overlapped 2.06 mm3 as meshes), one lump (the inset left a 12 mm3 sliver on its
    own, dropped). Not done: the 3.2 mm of 124 deg edge on each arm's shoulder front at (56.1, +-31.3, 9.5): it is
    the ring round the arm's motor bore and shoulder, where the auger's hub bears, and a local round-off there would touch those faces.
PLA TEST PRINT (Harry prints in PLA first): the run sheet now starts with the order and the checks: plate 0 (coupon) and 0b first, then
plate T (frame and case), then plate U (moving parts), each with what to check before the next; both fit plates are checked to fit a 256
bed with 10 mm to spare (pack37_fit.py asserts it) and use the real parts' orientations and supports.

### Round 4b results (out37, 22 Dec, final)

- check37 CLEAN at 1 deg with every slide (incl. the six-flat leg couplers through the plug bores, the leg N20 and holder dropping out
  through the cheeks' slots, the leg lifting off, the top cover past the raised leg): static and swing none, stops deploy +2.5 deg 37.9
  mm3, fold -3 deg 9.2, leg rest +2 deg 93.5, leg fold -2 deg 585; drill leads 0.44 clear; line tie as round 4.
- threader37 (cover on): no contact; least clearance paperclip half ring 0.25, printed threader 0.07.
- legfe37 (six flats, snug, the slot): 9.9 / 11.4 MPa across the layers, 21.1 in the layers, rotation 0.042 rad at 0.305 N m (the
  single D flat: 36.7 / 19.5 MPa, 0.218 rad). calc37 "leg drive chain" as listed above.
- Mass 254.8 g (printed 121.2: PPA-CF 81.3, PETG 15.8, TPU 7.2, PLA 17.0), CG folded x 82.41, z +1.01.
- Walls: frame 1.97 mm3 (the same slivers), leg 0.02, leg couplers 0, tail cover 12.7 (by design), arms 0.47, augers 9.5 (by design).
- Edges: frame 83.1 mm (the teardrop's mouths add 1.8), all parts but the auger threads 241.1; the leg couplers 0.
- ALL STEP VALID; wire room OK (3.56); launcher_fit FITS (no dart overlap; rope clear; rest 0.0 / 128 lowered 0.5).
- Flight nose first in every case (worst AoA 18.6 / 30.1 deg; range at 34 deg 5.2 / 8.0 m). Righting / tow sim (hull 200.0 g, x 82.83,
  leg 5.1 g): loam 80/80, sand 20/20, poses 30/30, paths 40/40, deploy worm 0.00 N m.
- Pack: coupon plate 0 60.0 g (about 1.8 h, with row K), 0b; A (PPA-CF frame and leg) 54.0 g 3.9 h, B 27.3 g, C 15.9 g, D 7.1 g, E (PLA
  augers) 17.0 g: 121.3 g, about 10.7 h. PLA fit plates T 210 x 132 mm (about 88 g) and U 215 x 67 mm (about 35 g). retired37 clean,
  hardware 5 M3 x 8, 7 inserts, 2 nuts, 4 paperclips. Run sheet: the PLA test print order (section 0a), the line threading with the
  cover off and the field method (4.12, 4.13), the six-flat couplers (4.18), the line pull test and the leg check (section 9).
- Renders: out37/review/c33_leg_cheek_six_flats.png (sections across the cheek on its coupler), c31 (the teardrop tunnel), c32 (the
  paperclip half ring's turn).


## Round 5 (22 Dec 2026, evening): independent review of round 4b, drill entry, small fixes

Harry prints in PLA first; everything below is in the plates T, U and D he gets.

LEG DRIVE (review S1 to S4). Measured on the frame's mesh: the plug bore is round (r 3.172) and open at its top, so a full Ø6 coupler
passes it at any angle: the D flat on the coupler was a leftover. It was also harmful: 0.03 of play over its wide flat closed first, so
with any print error it drove alone (the push the six flats were meant to end). Now:
- the leg coupler is an even six-flat bar (flats at 2.75, at 30, 90, .. 330 deg), no D; both couplers are the same part; plates B and U
  carry two spares.
- the cheek's bore has only FOUR drive flats (30, 150, 210, 330): two opposite pairs, so pure couples whatever the print does; its top and
  bottom are round (the bottom is where the stub's slot is).
- assembly angle: the coupler fits the cheek in any of six turns, the leg is rocked until the socket meets the stub's flat; the stub's
  flat only has to be about up (it needed +-4 deg by eye before).
- legfe37 now takes a print error (dgap: extra gap per flat). At 0.305 N m a cheek, across the layers / shear, MPa:
  nominal: D + six flats 9.9 / 11.4, new 11.8 / 11.8 (2.75), 10.8 / 10.8 (2.70); with the side flats 0.08 late (D first): 17.9 / 14.3; new with
  one flat 0.08 early: 13.1 / 13.1. So the new drive is about the same when printed perfectly and clearly better when not.
- the way in: the lobe ends the plug bore at |y| 24 (now 1 longer), so nothing goes in or out straight from the side: coupler and plug go
  6 mm out, then UP through the bore's open top (straight walls 6.15 apart, was 4.3 with chamfers). check37 now sweeps exactly that, with
  caps and pods on. The run sheet said "straight in" and "straight out": rewritten (4.18, 5.5).
- the socket on the N20's stub stays the part that gives first (SF 0.91 frictionless / 1.45 with friction at the held righting peak, 2.7
  against what the motor itself can push). The bench check now hangs 0.25 kg, not 0.5 (0.5 kg was right at the fuse).

DRILL ENTRY (new, entry37.py, phys37/entry37.json; hand statics). The pods swing about a fixed hinge, so nothing pushes a drill along its
axis but the dart's weight: 0.2 N per drill. The righting sim never modelled entry (its augers are simply "in"). The tips rake toward the
rover, so a gentle line pull makes them dig like an anchor: 2 N gives 1.3 N a drill, 3 N 1.8 N; above about 5 N they start to skate. When
the screws feed, the dart creeps about 107 mm toward the rover while the pods swing. So: the mission winds in slowly while the dart drills
(base firmware and Jetson, separate job), and the yard test starts with entry (DART_PULLTEST.md test 1; run sheet section 9: one drill in the
hand). If the drills do not bite at 150 g in a garden bed, the tip is changed before anything else is printed.

SMALL FIXES
- Lid: a sealed 0.15 mm slit inside it (found by slicing) is filled.
- Coupon: 9 mm between pieces (the lock wire stubs' supports touched in the slicer); the cover's hook piece now stands on its L profile, as the
  covers print, with a grip (it printed with a 2.8 overhang); row B's holes and the pin follow the new leg drive; row K is in the run sheet.
- The TPU nose, clamps and plugs are tried in TPU (plate D), not in PLA: a PLA nose can crack at its snap.
- Run sheet: brims named, print order says when to wait for Claude, leg steps, coupon rows J and K, putty note (the pocket holds about 3.6 g).
- Viewer: the canvas was drawn at twice its size on high-resolution screens (a quarter visible); fits a phone now.
- run_all37.sh waits for free memory before its two big steps; GRAPPSTAR_BASE_DIR points launcher_fit and flight37 at a frozen copy of base/
  (this run: base at f9c0cde) while base/ is being redesigned.

## Round 6 (22 Dec 2026, night): the worm motors' true shape, every wire threaded, higher pods

FOUND: THE WORM MOTORS WOULD NOT HAVE FITTED (since v36). Measuring the photos in measurements.pdf again: the round can is flattened on the
two sides ALONG the output shaft, and the shaft sits 4.0 from the end of an 18 long gear box, not in the middle of a 12 mm one. The CAD had
the can turned 90 deg and the shaft 2 mm off. Harry's v36 PLA prints could not have held either motor (he had not tried them). True model:
n20_vertical() in the generator, with the bump behind the can, the two solder tabs (cut to 2 mm, folded flat) and the shoulders at the shaft.
- Deploy motor: pocket 12.6 x 10.5, rear wall = the contact bulkhead; it hangs on the couplers, two floor ledges carry it until then; the
  frame's floor is open under its back end (its leads are laid in from below, the belly cover closes it).
- Leg motor: the knuckle's own walls hold the gear box over 17 mm (they take the leg's torque); the holder (15 wide) carries it from below.
- Room for the higher deploy motor: the lid is now a plain 1.2 plate (no hump), the leg's bridge has one 2.0 deep channel over it.
- Pods' axle 1.5 higher (z 9.5 -> 11.0), deploy angle 46.75 -> 49.75 deg: the motor end stays 1.0 over flat ground, the tips go 46.5 deep.
- Drill motors: the same bump: it is now the motor's stop, on a pad; 2.1 of room round it for the folded tabs.
- COUPON ROW L, the motor gauge: the frame's pocket as a small tower. Do this one first: motor in, shaft up, no rocking.
- Pod caps: insert hole at (38.5, 9.3), second peg at (34.1, 9.5): 2.3 of wall to the leg plug's groove (it broke into it with the higher axle).

EVERY WIRE NOW HAS A PROVEN WAY (wirepath37.py). Before, the wire check only compared areas. The new tool threads all 47 wires through the CAD
at their real thickness, all at once, and moves them until none overlaps. It showed that the wire windows in deck 1 sat under the boards. Now:
one pair of long windows straight through both decks, a second pair in deck 2 behind DRV#2, wider bulkhead windows, a slot for the B+ wire.
The cut list's lengths are measured along these ways (x 1.1 + 25 mm at least). The four worm motor leads are 28 AWG.

ASSEMBLY OF THE ELECTRONICS: both decks are wired on the bench as one piece and slide in together; the last eight joints (8, 12, 39 to 42, 47,
48) and the drill leads are on top of deck 2. Taking the decks out = undoing those.

DRV8833 PADS: the wire list had an assumed pad order. Now the maker's (Pololu 2130, the photos show that board): firmware/dart/WIRING.md "v37".
boards37.py draws both decks from above with every wire's number at its pad (in the run sheet).

LEFT AND RIGHT: +y, called LEFT everywhere, is the side on your left when the NOSE POINTS AT YOU. No sheet said so; now they all do.

SMALL: drill leads' slot 0.4 higher and 0.2 forward with a low hump of rail over it, and the leads leave it steeper (they brushed the folded
auger's hub); the print mesh writer no longer opens a seam when it drops needle triangles; a 1 mm void behind the leg's bridge roof filled.
Last pass (22 Dec, afternoon UTC): a feather edge between the leg's cheek pocket and the coupler bore taken off (it ran out to nothing at z 16);
the lobe's front wall beside the open leg coupler groove cut down to the groove's floor (knife edge); the arm's axle hole is plain round with its flat (the
teardrop roof was a leftover from printing it standing; its point came out through the thrust shoulder); edges_fix37.json built again from an empty list for the frame, top cover, lid and leg (it still held
the positions from before the axle moved and cut little notches); merge_edges37.py has SKIP_ZONES (spots the chamfers only chew up), roundoff37.py
rounds those instead, with a local fill for steps under 1.2 mm; its level set lookup is written out (9 min -> 1 min a build). check37 now gives
the drill leads' clearance to each part and fails under 0.2 mm to the turning auger (0.34; they may lie on the slot's mouth).

Results (out37, 22 Dec, final): check37 CLEAN at 1 deg with every slide (stops deploy +2.5 deg 38.0 mm3, fold -3 deg 9.2, leg rest +2 deg 93.5, leg fold -2 deg
588); threader37 clear (paperclip 0.25, printed 0.07); wirepath37 all 47 wires at once OK, wire room OK (3.0); drill leads 0.34 from the turning auger;
mass 254.7 g, CG folded x 82.41, z +1.33 (deployed x 80.25, z -3.28); calc37 at 75 N as round 5 (line post SF 2.5 built in / 1.65 pinned; the leg
couplers' socket on the N20 stub stays the part that gives first: 0.85 frictionless / 1.35 with friction at the held righting peak); walls: frame 31.9 mm3, all but
slivers the two floor ledges of the deploy motor (1.0 by design), tail cover 12.7 (by design), arms 0.42; edges: frame 99.5 mm exposed (motor windows added), tail
cover 48.6, top cover 9.0; ALL STEP VALID; launcher_fit FITS, no dart overlap (base frozen at f9c0cde); flight nose first in every case (worst AoA 19.6 / 31.9
deg); righting / tow sim: loam 80/80, sand 20/20, poses 30/30, paths 40/40, deploy worm 0.00 N m; hardware 5 M3 x 8, 7 inserts, 2 nuts, 4 paperclips.
Plates sliced for real (sliceall37.py: tree supports, build plate only, 100 %): 0 3.5 h, 0b 0.3, A 4.7, B 1.7, C 1.7, D 0.6, E 1.3 (A to E 139 g with supports,
10.1 h), T 6.7 h, U 2.4 h; parts now 9 to 20 mm apart (brims and supports of neighbours touched at 6). NEW fitsheet37.py: KEDGE_v37_fit_test_sheet.pdf, the
fit test with pictures and a table for the answers (read this one first, the run sheet's section 0 is the short form).

## Round 7 (22 Dec 2026, evening): what an independent review found, fixed

An independent reader checked round 6 (parts, order, wires, sheets). What was wrong and what was done:
- CAPACITOR WIRES 47, 48 could not be laid: they ran between the decks, which slide in already wired. Now: soldered to the capacitor's legs before it goes
  into its cup, out to the RIGHT past the rope block, hanging out of the tail, and after the decks are in up behind both decks to the XIAO. For that the BNO085
  sits 1.3 further forward (deck 1's boards 0.75 apart, were 1.2), deck 1's right rear corner is cut away, its right tail tongue is 1.2 narrower.
- wirepath37.py let some wires take ways no hand can reach. Each wire now has its "way" in the order of the build (wires37.py WAY: low, front, tail, drill,
  bench, cam) and the search is new: the wires are laid one after the other along the walls (as a hand does); one that finds no way goes first in the next round.
  What it showed and what changed: the deploy pocket's side ribs 1.6 higher over the bulkhead; the lead tunnel behind the leg motor 1.4 taller; the MP1584 0.5 to the
  left; six wires do not fit on one side of it, so the leg motor's two (41, 42) go along its LEFT edge; the motor supply (9, 10, 11, 13, 14) in 26 AWG
  (all motors together under 2 A); 13 from OUT- (the board's two minus pads are joined: meter check); grid 0.25.
- WORM MOTORS, makers' sheets found (Bambu LA009, CHIHAI GW12T-N20VA; the same motor): box 12 x 10 x 18 +-0.1, shaft 3.96 +-0.1 / 4.0 from the box's end, box and motor
  33.1 +-0.2 without the bump on the back, collars 4 x 0.5, shaft 3 (0 / -0.05), flat 2.5, stubs 10 +-0.3. The CAD's shape is right (33.04 is without the bump). For the
  spread: a 0.2 pocket in the lid over the box (0.25 free), the pocket's floor ledges 0.3 under the can, the leg holder's floor 0.2, the leg pocket's roof 0.3.
- COUPLERS: every socket got a funnel at its mouth (deploy 0.5 x 45 deg, leg 0.4 over 0.3), so it finds the shaft.
- NEW ORDER: first power, direction test, stub flats and the deploy couplers come BEFORE the lid, covers, line and tail cover. All is open and seen while it is
  tested, USB goes straight in, the couplers go on in plain sight. check37's slides follow it (lid, covers and tail cover past the couplers).
- FIT TEST: row L holds the motor as the dart does (it hangs on its shaft's two collars, a strip of paper passes under it), so it proves the shaft's place too; row C
  3.8 / 4.0 / 4.5 and asks for the insert's width and length (his "M3 x 4 x 5" may be 5 wide and 4 long); new tool 6, two TRAY RACKS that hold both decks at
  their distance while you solder.
- TEXT: tabs and wires at most 1.5 off the motor's back, the wire leaving toward the bump; the deploy leads' way step by step; deck 1's ends soldered first;
  taking apart now has the lid, the couplers and the deploy motor; how to cut the leg motor's shaft; the slicer's real grams for plates T and U.
- calc37: the leg couplers' socket counted 0.3 shorter (the funnel). launcher_fit.py: the rest check looks at the half pipe again (it moved to its own part in base D54).
Left as it is: the auger's 0.6 wall at the lock wire's groove (PLA, 6 times the pull), the covers need their brim, soil doubts (garden test).

RESULTS (out37, 22 Dec 2026, evening, final): check37 CLEAN at 1 deg with every slide in the new order (stops deploy +2.5 deg 38.0 mm3, fold -3 deg 9.2, leg rest +2 deg 93.5,
leg fold -2 deg 588); threader37 clear (paperclip 0.25, printed 0.07); wirepath37 all 47 wires at once OK, wire room OK (3.77); drill leads 0.34 from the turning auger;
mass 254.4 g, CG folded x 82.42, z +1.32 (deployed x 80.26, z -3.29); calc37 at 75 N as round 6; the leg couplers' socket on the N20 stub, the part that gives first, now
0.78 frictionless / 1.24 with friction at the held righting peak (was 0.85 / 1.35: the funnel at its mouth costs 0.3 of its 3.9 length); walls: frame 29.7 mm3 (the two
motor ledges by design, slivers), tail cover 12.7 (by design), arms 0.42; edges as round 6 (frame 99.5 mm); ALL STEP VALID; launcher_fit on the present base (D56) FITS: the
only touch is the wanted one, the left pod on the seated lever's nub (3.3 of 6.0 mm3 allowed); it lies on the half pipe (0.0, lowered by 0.5: 934 mm3).
FLIGHT (flight37 now flies the present base's 4.24 / 6.83 / 8.16 m/s with 1 / 2 / 3 springs and the old 9.42, tip-off up to 11.9 deg and 2 rad/s): at the base's 34 deg rail
nose first in every case at every speed; worst angle to the path 44 deg (1 spring, 0.25 N line drag), 31 deg (3 springs). Only with ONE spring on a rover tilted
13 deg nose up (rail 47 deg) it can come down sideways (2 m shot). Righting / tow sim: loam 80/80, sand 20/20, poses 30/30, paths 40/40, deploy worm 0.00 N m, slides at
43 to 52 N in loam, 17 N in sand. Hardware 5 M3 x 8, 7 inserts, 2 nuts, 4 paperclips. Slices: 0 3 h 35, 0b 0.3 h, A 4.7, B 1.75, C 1.7, D 0.65, E 1.3, T 6.7, U 2.45 h.
PLATE FILES (22 Dec, late): the frame, tail cover, leg, top cover and lid gave a non-manifold warning in the slicer (slivers under a micrometre from the cut chamfers, corners merged on
the way through STL); cleanmesh.py now writes every plate with one closed mesh a part, the slicer counts 0 open edges on all nine plates, same grams and hours.
NEW buildsheet37.py: KEDGE_v37_build_in_pictures.pdf, every building step as a picture (same step numbers as the run sheet), marked test / real.

GUESSES in v37 (nothing here was measured on the real part; each is checked by the step named):
- worm motors: shape read from the photos in measurements.pdf (box 11.93 x 9.94 x 18, shaft 4.0 from the box end, can flats along the shaft, bump, tabs), two makers' sheets agree: fit test L.
- brass inserts: 4 wide, 5 long (holes 4.0 x 6): fit test C.
- N20 stub's D flat 0.5 deep on Ø3 (the usual one): fit test J and H.
- drill motors: the shaft's thread reaches to within 2.5 mm of the gearbox face (up to 3.2 is allowed for): run sheet 4.19; the bump on the back end as on the worm motors.
- battery board OTOTEC 40.8 x 8 x 2.1 (the shop's page): lay it in its corridor before the cells go in.
- JST-XH sockets 2 and 3 pin, capacitor Ø8 x 12: data sheet sizes; fit test H.
- MP1584 plus / minus corners: the picture is a guess, the labels on the board win. DRV8833: Pololu 2130 pad order, the board's own labels win.
- wires: silicone Ø1.1 (28 AWG), Ø1.3 (26), Ø1.6 (24), Ø1.7 (22): fit test K for the drill leads.
- part weights of the bought parts from data sheets: put the finished dart on a kitchen scale (254.7 g expected; 10 g more = 2 % less distance).
- PPA-CF as printed: 60 / 30 MPa along / across the layers for one strong pull; a line pull test at 150 N proves the post and the frame.
- soil: the drill tip bites at 150 g; holding is not measured. The old 49 N in loam and 17 N in dry sand were numbers put INTO the simulation. By a separate sum (soil/SOIL_CHECK.md): settled garden soil 38 N (20 to 60), dug bed 17 N (10 to 28), dry sand 6 N (3 to 14). DART_PULLTEST.md tests 1 and 2 decide.
- tip-off at launch (11.9 deg a second plus) from the launcher's simulation, not filmed yet.

HARD LANDING, the pods' drive (22 Dec, by hand; was not written down before): nose down at 36 deg and 8.2 m/s the nose impact leaves the
folded pods nearly unloaded (pivot and hull turn together, 6 rad/s apart), the TAIL SLAP after it (tail about 6.5 m/s) stops the hull's turn
by about 63 rad/s while the pods want to keep swinging down: 0.16 J and 5 mN m s a pod, about 1.0 N m a pod over 5 ms (hard ground), 0.3 to
0.5 over 10 to 15 ms (lawn); fits the old simulation's 0.88 N m median / 2.1 N m worst for both. The Ø9 couplers' D sockets on the deploy
N20's stubs (9.3 mm engaged, flat 0.5 deep) hold 0.47 N m a side without friction, 0.98 with: a median landing holds, the hardest can turn a
socket on its stub by up to 16 deg, where the drill tips meet the ground. It wears only the socket's FOLDING edge, the deploying edge stays, so the
dart still anchors; new couplers are 0.1 g on plate B. No latch (the rule since v34) and no soft element in the axle (the tow goes through it).
Bench step 3b now asks 0.45 N m a pod, never the old 2.1 N m on one pod (it would have broken the coupler).

## Round 8 (22 Dec 2026, night): a second independent review, fixed

- SOCKETS AT THE TAIL (the two JST-XH headers): JST's own drawing says 5.75 thick x 7.4 / 9.9 wide x 7.0 tall; the CAD had 5.0 thick and 5.75 deep, they would not have gone in.
  Now a hand fit (0.2 on the size, FIT jst) with a lead-in, 6.0 deep in the frame, the side with the two slots toward the middle. ONE opening in the tail cover for both plugs
  (no web between them to snap), with a 45 deg lip over each header's top rim; the plug's back 0.2 inside the pusher face. The two points beside the opening's foot are cut blunt.
- DEPLOY COUPLERS: left and right are ONE part now (swapped, the old ones would have rubbed on the lid).
- LEG COUPLERS: the M3 x 8 that serves as their handle has a head that hit the lobe's rim and the pod cap: a groove runs out through the lobe's face, the cap has one that is open at the top.
- CAP BOSSES: the second one Ø4.0 and lower, 1.2 of wall round its pocket.
- DRILLS: one dimple = LEFT, two = RIGHT in the hub's outside (the old printed ones are the same otherwise: mark them with a pen).
- DECKS: a mark at each corner of each board, 0.3 deep (its place across the deck matters to 0.25).
- BUILD ORDER: contacts and tabs first, motors before the cells, the sockets with the capacitor, first power and direction test before the lid, the drills and their wires before the lid goes on.
  Run sheet, picture sheet, WIRING.md, BENCH_TEST.md, the electronics guide and the test plan follow it.
- check37 has slides for the sockets, the plug and the handle screw; the plug is a part of the model (it stays in for the shot).
- FILE NAMES (Harry: "i have no idea what plate this plate that"): every print file has a plain name with its print order in front (platenames37.py: 1_dart_fit_test_PLA,
  2_dart_drills_PLA, 3_dart_test_body_PLA, 3_dart_test_moving_parts_PLA, 3_dart_soft_parts_TPU, 4_dart_real_small_parts_PPA-CF, 5_dart_real_frame_and_leg_PPA-CF,
  6_dart_real_covers_PETG). The scripts keep the old short keys (T, U, A...) in slices.json and print_report.json. NEW filepics37.py: a labelled picture of each file
  (pack_v37/pictures) and KEDGE_v37_what_is_in_each_file.pdf. No letters in anything Harry reads.
- RESULTS (out37, 23 Dec Sydney, final): check37 CLEAN at 1 deg with every slide (stops deploy +2.5 deg 38.0 mm3, fold -3 deg 9.15, leg rest +2 deg 93.5, leg fold -2 deg 588.2);
  threader37 clear (paperclip 0.246, printed 0.069); wirepath37 all 47 wires at once OK, wire room OK (3.97); drill leads 0.34 from the turning auger; mass 254.3 g, CG folded
  x 82.46, z +1.31 (deployed x 80.3, z -3.3); belly steps all backward; ALL STEP VALID; walls: frame 59.5 mm3 (29.7 before; the new part is the two 1.1 walls outside the plug
  sockets, held above and below, no load), tail cover 12.7 (by design), arms 0.42; edges: frame 95.2 mm, tail cover 45.5, top cover 9.0; calc37 as round 7; launcher_fit on the
  base D57 row FITS (only the wanted touch, the seated lever 3.3 mm3); flight as round 7 (nose first at 34 deg at every speed; with ONE spring only on a rover tilted 13 deg nose up it can
  come down sideways); righting / tow sim 170/170, deploy worm 0.00 N m, slides at 45 to 51 N in loam, 17 N in sand; hardware 5 M3 x 8, 7 inserts, 2 nuts, 4 paperclips.
  Slices: fit test 3.6 h, its soft pieces 0.3, socket piece 0.1, drills 1.3, test body 6.6, test moving parts 2.45, soft parts 0.65, real small parts 1.75, frame and leg 4.7, covers 1.65 h.

## 23 December 2026: one plate (Harry: "fit everything onto one plate ... very much preferred (bambu x2d)")

- `3_dart_test_build_PLA`: the whole PLA test dart, the drills and the assembly tools (nut gauges, insert wrench, paperclip post, needles, tray racks, motor gauge) on one 256 x 256 plate.
  It replaces the two old PLA files. Layout: `one_plate37.json` (x, y of each part's front left corner), checked and written by `pack37_one.py` (6 mm from the edge brims counted, 3 mm between
  brims, 7 mm between parts without; front left corner free). Six parts get the same 8 mm brim. Sliced: 9.6 h, 149 g (all parts with a brim), no paths of two parts touch.
- `4_dart_real_black_parts_PPA-CF`: the frame, the leg and the small PPA-CF parts on one plate, the same places (6.6 h, 98 g). `5_dart_real_covers_PETG` was 6.
- The soft parts stay a file of their own: the X2D's second nozzle cannot print TPU (press reports), and TPU and PLA want different beds.

## Round 9, 23 December 2026 (Harry on the soft plugs: "looks like it's just gonna fall out ... u can't expect perfect fit and perfect print"; "i can also just heatsink and screw stuff into place")

He had printed nothing yet, so every file may change. Every part that stayed in by a tight fit alone was looked at again:

- LEG COUPLERS: the TPU leg plugs (0.08 a side of squeeze: gone with any normal print error) are DELETED. A solid finger (6 x 4.7, 14 long) on each pod cap lies in the
  front block's groove and ends 0.30 outside the coupler: the cap's own M3 x 8 in its insert keeps the coupler in. No new screw, two parts fewer. The groove is a plain U, 6.59 wide, open at
  the top, so the coupler goes straight in from the side (or from above) and nothing has to snap. 0.3 of air all round the finger. The caps go on with the pods (their fingers in the still empty
  grooves); at the leg step one cap at a time comes off, the coupler goes in, the cap goes back on (tape round the pods would have stopped the covers). Taking the leg off = the same. Cap outline 2.3 longer toward the nose; prints outer face down, finger up, no supports.
- CELL CLAMPS (TPU): the cells were never held by them alone (deck 1 lies 0.07 over the cells, the clamps are boxed in by two stops, the rail and deck 1); they stop the rattle. Blade now 0.80
  into the cell (was 0.45) and 1.5 thick (was 1.8): by hand (cantilever 3.8 long, TPU 26 MPa) 7 N/mm x 0.9 = about 6 N, 3 N left with 0.4 of print error (before: 11.5 N/mm x 0.5 = 6 N, about 1 N left).
- NOSE: bead and groove 0.60 deep (was 0.45); fit test row F now tries 0.45 / 0.60 / 0.75. Row I of the fit test (soft plugs) is gone.
- check37 follows the new order: leg couplers out sideways and upward with the caps off and the pods on, the caps slid on last with everything in.

Results of round 9 (out37, final): check37 CLEAN at 1 deg with every slide; threader 0.246 / 0.069; all 47 wires at once OK, wire room 3.99; mass 255.1 g, CG folded x 82.29, z +1.36; ALL STEP VALID; walls: caps, clamps,
nose 0, frame 59.5 mm3 as round 8; edges: frame 93.4 mm (was 95.2), caps 0 (was 2.1 / 1.4), nose 37.8 (was 35.2, TPU), left leg coupler 0.9 (behind the cap's finger); calc37 as round 8; launcher_fit only the wanted
touch (3.3 mm3 on the seated lever's nub); flight nose first at the 34 deg rail at every speed; righting / tow 170/170, deploy worm 0.00 N m; hardware unchanged (5 M3 x 8, 7 inserts, 2 nuts, 4 paperclips).
check37.py --jobs N: the angles and slides shared out over N processes; compared on the first round 9 build: every section of the report the same as with one process.

23 December 2026: Harry skips the fit test and prints the big PLA plate (3_dart_test_build_PLA) straight away. So the gaps on it are the middle sizes, not proven on his printer: what is too tight or too loose comes
from that build (the motor pockets in the frame first). The soft parts come later. Do not ask him for fit test results.
