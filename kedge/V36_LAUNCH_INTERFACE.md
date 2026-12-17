# KEDGE v36: launch interface (dart side)

Concept stage, 16 Dec 2026. Generator `kedge_v36.py`, output `out36/`. Dart frame: nose tip x 0, +x to the tail, +y left, z up,
hull axis z 0, belly z -21 lying flat. Figures: `out36/review_fig/f3_launch_interface.png` (five folded sections with the base
cradle and the stop-spring zone), `f4_width_compare.png` (v35 and v36 front views).

## 1. Folded outer shape

| Station (x) | What the launcher sees | Material |
|---|---|---|
| 0 to 20 | TPU nose, cone R 11 to R 21, Ø22 blunt tip with the Ø9.8 camera window | TPU |
| 20 to 44 | front block: Ø42 above the split (knuckle blister to z 21.9 under the folded leg, aft shoulder edge r 2); below, the belly cover | PPA-CF / PETG |
| 31 to 55 | lobes and pod caps on each flank, |y| 13.2 to 29.0, z 4 to 16 (lobes down to z -8.6 only inside |y| 19.8) | PPA-CF |
| 44 to 152 | the waist: a stadium 26.3 wide (flat flanks at |y| 13.15, z -16.4 to 16.4; R 21 crown and R 21 belly arcs) | PPA-CF rails, PETG covers |
| 50 to 151.3 | the folded pods beside the waist: axis |y| 23, z 9.5; hub Ø18.7 (x 58.7 to 86.5), flights Ø16, blunt tips at x 151.3; outer |y| 32.35, lowest z +0.15 | PLA augers, PPA-CF arms |
| 50 to 59 | the two stop horns under the arm heads, |y| 13.45 to 19.0, down to z -8.7 (inside r 21) | PPA-CF |
| 152 to 160 | tail ring: Ø42, top edge r 2.5, lower edge r 6 (reeled home tail first over the muzzle roller) | PPA-CF |

Folded envelope: x 0 to 160, y -32.4 to 32.4 (64.7 wide; v35 81.0), z -21.0 to 21.9 (the leg worm box's blister, 1.2 thick; v35 21.3). The righting leg lies flush in the top.

## 2. Running surface

One part: the PETG belly cover (1.2), x 20.15 to 155.85, the R 21 arc for |y| <= 13.15 (38.8 deg either side of the bottom), continuous
and smooth; the TPU nose ahead of it and the tail plate's belly x 156 to 160 (rolling up into the r 6 edge) behind it. Joints are butt
joints with 0.15 mm gaps, and the part behind each joint never stands proud of the one ahead (the dart slides forward in the cradle):
the cover's leading edge has a 0.4 chamfer and runs flush with the nose (r 20.99 vs 20.99), the tail plate's leading edge has a
0.7 chamfer and stays 0.38 under the cover's trailing edge (r 20.32 vs 20.70; steps36.py, exact meshes; still under it with the
cover pushed 0.2 up onto the keel). Nothing else of the dart is inside the base cradle's half
pipe (r 21.4 to 23.4 below z -5): checked on exact meshes (check36.py "cradle_belly_rule": none).

## 3. Tail pusher face

The tail plate's aft face, x 160, flat Ø42 PPA-CF disc (edges r 2.5 top, r 6 bottom). Base's pusher bears on |y| <= 11. In that
area every feature is flush or recessed: the XIAO USB-C window (y +-4.8, z 9.6 to 13.5), the tie holes, the two JST plug openings
(plugs 0.5 below the face), two countersunk M3 heads (y +-3.0, z -14). The SW_SEATED pushrod (y 15 in the rail frame, z 1.4) lands
on the plate's plain rim.

## 4. Tether exit

The line goes in one Ø2 hole and out the other (y 0, z +0.2 and -5.0: one above the other, web 3.2 mm with rounded edges) and is tied
to itself; the knot sits behind the face at about (162.2, 0, -2.4), inside the pusher's Ø14 hole. Tow line of action: z -2.4,
77 mm behind the CG (v35 76.4).

## 5. Stop springs and launcher fit

Nothing of the dart is outboard of |y| 25 below z -0.6 (stop springs pass at z -1.1): checked on exact meshes. Lowest point
outboard of |y| 25: the pod hubs at z +0.15.

launcher_fit.py against the CURRENT base (GRAPPSTAR_BUILD=D51, params 1.7.0-D51, 585 states: cock sweep, shot, reset, muzzle exit
at 6 and 47 deg, stop, every mission state with the dart on, off or returning to the launcher):

| Run | Result |
|---|---|
| v36 as is (160 long, tail at base's 152 datum + 8) | DOES NOT FIT: the extra 8 mm of tail runs into the carriage pusher (3171 mm3), the yoke post (690) and the seat pushrod (56). Nothing else touches. |
| v36 shifted 8 mm forward (DART_DX -8, i.e. base moves its pusher 8 mm aft) | the dart FITS every state (no overlap with any base part; rests on the carriage: 0 mm3 at rest, contact when lowered 0.5 mm). Only the line model grazes the yoke post (3.2 mm3 in re_take_up) because base's line axis is still at the v35 knot (y +3.5 dart frame); v36's knot is on the centreline |

## 6. What base must change for v36 (a base follow-up after Harry approves the dart; nothing in base/ was edited)

1. Dart length 160 (v35 152): move the carriage pusher face, the yoke post and the seat pushrod 8 mm aft (u_tail_home + 8), or move
   the dart datum 8 mm forward on the cradle. Check the rail travel and the sear/release point still clear the longer dart.
2. Tether line axis: LN_Y from -3.5 (rail frame) to 0 (the v36 knot is on the centreline, z -2.4 unchanged).
3. Dart model for the base audit: regenerate it from out36 (`python cad/parts/launch_dartmesh.py ../../kedge/out36`). Base's
   `dart_solid()` adds a Ø42 hull cylinder over the whole length; that is conservative for v36 (its waist is only 26.3 wide) and can
   stay.
4. Cradle, rails, stop springs, muzzle roller and retrieval funnel: no change needed. The half pipe still carries the dart on the belly
   arc (38.8 deg each side) in the waist and on the full Ø42 at the front block and the tail ring.
5. Physics: mass 242.6 g without putty (v35 249.6 g), CG x 83.4, z +1.1 folded; rerun base/physics/d51.py for the range with the new
   mass. The dart's flight sim with a 1.5 N payout drag gives about 5.1 m at 34 deg (7.9 m at 0.25 N): if 1.5 N is the real drag, the
   system range needs base's check.

## 7. How it was checked

`check36.py out36 --slides` (exact meshes): static overlaps, pod swing 0 to 46.75 deg at 1 deg and leg swing, hard stops, every slide
path of the assembly, the stop-spring zone and the cradle belly rule: CLEAN. `launcher_fit.py` as above (`out36/launcher_fit.json`,
`out36/launcher_fit_dx-8.json`).

## 8. Final state (detail stage, 17 Dec 2026)

Geometry frozen for the first build (out36, pack_v36). launcher_fit with the dart 8 mm forward fits all 585 D51 states; the only failure is
base's line model against the carriage yoke. What base must change, in one list:
1. Move the pusher face 8 mm aft (the dart is 160 long; v35 152), or shorten the seat by the same amount.
2. Move the line axis to the dart's centreline (y 0, z -2.4 at x 160): the line leaves the two tie holes one above the other.
3. Regenerate the base's dart model from out36 (launch_dartmesh.py) and rerun the base audit.
4. Rerun base/physics/d51.py with 242.5 g; the dart's own flight sim gives about 7.9 m at 34 deg with a 0.25 N line drag and about 5.1 m
   with 1.5 N.
Nothing else changes: cradle, rails, stop springs (the dart has nothing below z -1.1 outboard of |y| 25), muzzle roller, funnel.

