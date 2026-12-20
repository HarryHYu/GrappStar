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

- Drill unit pull-out (above): needs a re-laid pod; v37 has the pull test and tape.
- Deploy N20: held by its shaft in the couplers and the lid, not by a screwed part (no frame in reach of an insert).
- Ø6 leg couplers at a hard landing: about 24 MPa shear across the layers, over what PPA-CF takes between layers; the worms would
  likely let go first (bench test B2).
- 90 deg corners stay unrounded on the outside (above): rounding every edge of the frame in the CAD kernel is not reliable, and
  printed corners round off a little anyway. Every knife edge longer than 2.4 mm on a PPA-CF or PETG part is gone.
- The nose's snap is tested on a full ring on the coupon, but the real nose is open at the top over its last 5 mm (the leg's flute),
  so it grips less: the run sheet says to go one step tighter if it pulls off easily.
- Sharp drill points: they may snag when the dart is reeled home tail first (Harry's call, 20 Dec).
- The frame still needs tree supports from the build plate (belly lips, lobes, nose seat, camera tube); everything inside bridges.
- The righting sim uses the v36-style collision model with v37 masses (hull CG x 83.1 in the job, the CAD now 82.6).
