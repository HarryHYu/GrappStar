# KEDGE v37: launch interface (dart side)

20 Dec 2026. Generator `kedge_v37.py`, output `out37/`. Dart frame: nose tip x 0, +x to the tail, +y left, z up, hull axis z 0,
belly z -21 lying flat. Everything here is the same as v36 (`V36_LAUNCH_INTERFACE.md`) except what is listed. Nothing in base/ was
edited.

## 0. Round 6 (22 Dec, night): what changed for the base

- The pods' axle is 1.5 HIGHER: pivot x 50, z 11.0 (was 9.5); deploy angle 49.75 deg (was 46.75). Folded, the drill hubs' band is z 1.65 to
  20.35 (|y| to 32.4), the lobes' tops z about 17.8. Nothing is wider, nothing reaches lower, length and tail face unchanged.
- "+y left" = the side on your left when the nose points at you (from behind it is the other way round).
- Round 7 (22 Dec, evening): nothing changed on the outside of the dart, nothing for the base. Inside only: wire ways, coupler funnels, motor pockets.
- Mass and CG (final): 254.7 g; folded (82.41, 0.08, 1.33), pods down (80.25, 0.08, -3.28), leg out (80.5, 0.08, 1.22); out37/mass_props.json (totals).

## 1. What is the same as v36

- Folded outer shape and envelope: x 0 to 160, y -32.4 to 32.4 (64.7 wide), z -21.0 to 22.0 (v36 21.9: the leg worm box's
  blister roof is 0.1 thicker so it is 1.2 after the skin trim). Pods, lobes, caps, horns and the tail ring are unchanged.
- Running surface: the PETG belly cover x 20.15 to 155.85 as v36; the tail cover's belly x 156 to 160 rolls up into the r 6 edge.
- Stop-spring zone: nothing outboard of |y| 25 below z -0.6 (check37 "stop_spring_zone": none). Cradle belly rule: nothing in the
  base cradle's half pipe (r 21.4 to 23.4 below z -5): none.
- Length 160, so base still needs the v36 change: the carriage pusher, the yoke post and the seat pushrod 8 mm aft (or the dart
  datum 8 mm forward). launcher_fit.py is run with DART_DX -8 (see section 4).

## 2. Tail pusher face (the tail cover, was the tail plate)

The tail cover's aft face, x 160, flat PPA-CF (edges r 2.5 top, r 6 bottom, as v36). It is a plain cover held by two M3 x 8
screws into inserts in the frame's tail blocks (round 3, 21 Dec: y +-14.85, z +3.4, heads in Ø6.2 counterbores: a cap head 0.1 under the face, a countersunk one deeper,
outside the pusher's |y| <= 11; v37 round 1: countersunk at y +-9.0, z -3.4; v36 y +-3.0, z -14). Base's pusher bears on |y| <= 11:
every feature in that area is flush or recessed:

| Feature | Where (y, z) | v36 |
|---|---|---|
| XIAO USB-C window 9.6 x 3.9, edges chamfered 0.5 | y +-4.8, z about 9.8 to 13.7 | same |
| line WINDOW 11.0 wide x 3.2 tall, a horizontal stadium (round 4: the line goes in at one mouth of the frame's U tunnel and out at the other), edges rounded r 0.4 outside / r 1.0 inside, 1.0 wider for the cover's inner 2.4 (threader room, not on the face); its farthest point from the axis is r 6.81 at the face (with the round), inside the pusher's Ø14 hole | y -5.5 to 5.5, z -4.6 to -1.4 | two Ø2.0 holes at y 0, z +0.2 and -5.0 |
| two M3 x 8 heads in Ø6.2 counterbores, a cap head 0.1 under the face (round 3; 0.2 proud met base's seat-switch rod and the yoke in launcher_fit) | y +-14.85, z +3.4 (outside |y| 11; base's seat-switch rod tip at |y| 15, z +1 lands partly on the cover's face below the counterbore) | y +-3.0, z -14 |
| deck 2's two tongue slots, through (round 3: deck 2's seat varies with the print) | y +-8.55 to +-11.15, z 7.7 to 9.3 | pockets |
| JST plug opening (round 8: ONE opening for both plugs, no web), open at the bottom into the r 6 roll; the plug's back 0.2 inside the face (x 159.8), its wire loop up to 6 behind the face at y 3.7 to 5.2, z -15.5 to -11.5 | y -7.05 to 7.05; z up to -9.4 on the left (2-pin), -6.9 on the right (3-pin) | beside the tie, higher |
| round 11: the opening goes on to y 11.5 on the ON side (z under -12.65): the slot for the finger of the ON plug's KEY. The key (kedge/round11/shapes.py `key`) stays in while the dart is on: behind the face it fills x 160 to 165, y -6.6 to 9.2, z -15.9 to -12.95, the plug's wire loop to x 167.2 | inside the pusher's pocket: least air 0.29 (key), 0.2 (plug, as before) in all 767 launcher positions, dart at its TRUE place (DART_DX 0) | plug and loop only |

## 3. Tether exit (MOVED: the line is tied to the frame now)

The line is not tied to the cover. Round 4 (22 Dec): it runs round a vertical Ø5.8 POST printed in the frame's tie block, through a
horizontal U tunnel (bore Ø3.0, centreline r 4.4 round the post's axis at x 156, y 0, z -3.0) whose two mouths are in the frame's aft face
at y +-4.4, z -3.0 (bell-mouthed r 1.2), threaded from outside through the tail cover's window with a printed curved threader (proved
on the meshes: threader37.py, no contact over the whole turn, 0.20 clearance), and tied with a bowline round the standing part about 3.5
behind the tail face. (Round 3's bar could not be threaded; its first fix, a steel M3 x 30 line screw, was dropped: Harry has no M3 x
30 and does not want a screw for the rope.) The loop runs free round the post, so the knot sits where the line pulls it: about (163.5,
1.5, -3.0), inside the pusher's Ø14 hole (v36 knot (162.2, 0, -2.4)). The two strands cross the tail face inside r 4.48 (with the
line's radius). Tow line of action: y 1.5, z -3.0 (as round 3), about 77 mm behind the CG. Kept at y 1.5: centred (y 0) the rope
model met base's carriage yoke (3.3 mm3 at launch_sweep, the v36 failure); at 1.5 it runs into the yoke's line bore.

What base must do: nothing new. Its pusher hole (Ø14, centred on the dart's axis in launch.py) holds the window (r 6.81 at most), the
strands and the knot (r about 2). If base models the line's exit point for its line path, it is (160, 1.5, -3.0) in dart coordinates
(round 3 the same).

## 4. Launcher fit

launcher_fit.py against the current base (GRAPPSTAR_BUILD=D51, DART_DX -8, out37/launcher_fit_dx-8.json, 21 Dec, round 3 final): FITS.
- No dart part meets any launcher part in any base state (overlaps_new empty), with the pod caps' screw heads modelled as cap heads
  1.75 proud (the worst case) and the tail cover's heads 0.1 under the face (0.2 proud, they met the seat-switch rod and the yoke).
- At HOME the dart rests on the cradle: 0.0 mm3 overlap, 132 mm3 if lowered 0.5 mm (it sits on it).
- The rope (knot and 25 mm straight back from the tail face) clears base's carriage yoke with the line at y 1.5; centred at y 0 it met
  the yoke (3.3 mm3, the v36 case), so the tie stays 1.5 left of the centre line.
- The only overlap left is the rope with base's own line model (launch_line_p, 8.0 mm3): the same line modelled twice.
- launcher_fit.py leaves out the dart's own line part (tow_line): it is the rope, and the rope is checked as the rope.
Base has made the v36 change (D54: the 160 long dart's tail face lies on the pusher). **Since round 11 launcher_fit.py runs with DART_DX=0**; rounds 9 and 10 were checked with -8, that is with 8 mm of air at the pusher.
