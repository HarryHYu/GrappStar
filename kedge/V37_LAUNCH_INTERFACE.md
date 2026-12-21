# KEDGE v37: launch interface (dart side)

20 Dec 2026. Generator `kedge_v37.py`, output `out37/`. Dart frame: nose tip x 0, +x to the tail, +y left, z up, hull axis z 0,
belly z -21 lying flat. Everything here is the same as v36 (`V36_LAUNCH_INTERFACE.md`) except what is listed. Nothing in base/ was
edited.

## 1. What is the same as v36

- Folded outer shape and envelope: x 0 to 160, y -32.4 to 32.4 (64.7 wide), z -21.0 to 22.0 (v36 21.9: the leg worm box's
  blister roof is 0.1 thicker so it is 1.2 after the skin trim). Pods, lobes, caps, horns and the tail ring are unchanged.
- Running surface: the PETG belly cover x 20.15 to 155.85 as v36; the tail cover's belly x 156 to 160 rolls up into the r 6 edge.
- Stop-spring zone: nothing outboard of |y| 25 below z -0.6 (check37 "stop_spring_zone": none). Cradle belly rule: nothing in the
  base cradle's half pipe (r 21.4 to 23.4 below z -5): none.
- Length 160, so base still needs the v36 change: the carriage pusher, the yoke post and the seat pushrod 8 mm aft (or the dart
  datum 8 mm forward). launcher_fit.py is run with DART_DX -8 (see section 4).

## 2. Tail pusher face (the tail cover, was the tail plate)

The tail cover's aft face, x 160, flat PPA-CF (edges r 2.5 top, r 6 bottom, as v36). It is a plain cover held by two M3 x 8 cap
screws into inserts in the frame's tail blocks (round 3, 21 Dec: y +-14.85, z +3.4, heads in Ø6 counterbores 0.1 under the face,
outside the pusher's |y| <= 11; v37 round 1: countersunk at y +-9.0, z -3.4; v36 y +-3.0, z -14). Base's pusher bears on |y| <= 11:
every feature in that area is flush or recessed:

| Feature | Where (y, z) | v36 |
|---|---|---|
| XIAO USB-C window 9.6 x 3.9, edges chamfered 0.5 | y +-4.8, z about 9.8 to 13.7 | same |
| line holes Ø2.6, edges rounded r 1.0 both faces (round 3; was a 0.6 cone) | y 1.5, z -0.4 and -6.1 | Ø2.0 at y 0, z +0.2 and -5.0 |
| two M3 cap heads in Ø6 counterbores, 0.1 under the face (round 3) | y +-14.85, z +3.4 (outside |y| 11) | y +-3.0, z -14 |
| deck 2's two tongue slots, through (round 3: deck 2's seat varies with the print) | y +-8.55 to +-11.15, z 7.7 to 9.3 | pockets |
| JST plug openings (recessed headers, plugs about 3 below the face), open at the bottom into the r 6 roll | 2-pin y 1.6 to 7.0, z up to -9.6; 3-pin y -7.0 to -1.6, z up to -7.1 | beside the tie, higher |

## 3. Tether exit (MOVED: the line is tied to the frame now)

The line is no longer tied to the plate. Round 3 (21 Dec): it goes in through the cover's UPPER hole, round the front of a steel
M3 x 30 LINE SCREW across the tail bay (axis y, x 151.6, z -3.25, carried by the rails, the tail blocks and two bosses 3.6 either side
of the line; it replaced v37's PPA-CF tie bar, which could not be threaded with the decks in), and out of the LOWER hole; the two ends
are knotted to each other behind the cover. The exit point, the line of action and the knot are unchanged by round 3. The knot sits at about (162.2, 1.5, -3.25), inside the
pusher's Ø14 hole (v36 knot (162.2, 0, -2.4)). Tow line of action: z -3.25 (0.85 lower than v36), y 1.5 (the holes sit 1.5 left
of the centre line so the lower one keeps 1.5 of plate from the 3-pin JST opening; 1.5 mm of lever on a 75 N pull is 0.11 N m of
yaw, nothing), about 77 mm behind the CG.

What base must do: nothing new if its pusher hole (Ø14) is centred on the dart's tail at z -2.4 or anywhere between z -3.8 and
-1.8: the two holes (y 1.5, z -0.4 and -6.1, Ø2.6) and the knot (r about 2) stay inside a Ø14 circle centred there. If base
modelled the line's exit point for the line path or the carriage yoke, move it from (160, 0, -2.4) to (160, 1.5, -3.25).

## 4. Launcher fit

launcher_fit.py against the current base (GRAPPSTAR_BUILD=D51, DART_DX -8, out37/launcher_fit_dx-8.json, 20 Dec 22:00): FITS.
- No dart part meets any launcher part in any base state (overlaps_new empty).
- At HOME the dart rests on the cradle: 0.0 mm3 overlap, 143 mm3 if lowered 0.5 mm (it sits on it, as v36).
- The only overlap left is the tow rope with base's own line model (launch_line_p, 7.4 mm3): the same line modelled twice.
- The v36 failure (rope against the carriage yoke at re_take_up, 3.2 mm3) is gone with the line leaving at y 1.5; base still wants
  its line model on the dart's real exit (160, 1.5, -3.25 in dart coordinates).
- launcher_fit.py now leaves out the dart's own line part (tow_line): it is the rope, and the rope is checked as the rope.
Base still needs the v36 change: pusher, yoke post and seat pushrod 8 mm aft (or the dart datum 8 mm forward).
