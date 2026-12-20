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

The tail cover's aft face, x 160, flat PPA-CF (edges r 2.5 top, r 6 bottom, as v36). It is now a plain cover held by two M3 x 8
countersunk screws into inserts in the frame (y +-9.0, z -3.4, heads flush; v36 y +-3.0, z -14). Base's pusher bears on |y| <= 11:
every feature in that area is flush or recessed:

| Feature | Where (y, z) | v36 |
|---|---|---|
| XIAO USB-C window 9.6 x 3.9, edges chamfered 0.5 | y +-4.8, z about 9.8 to 13.7 | same |
| line holes Ø2.6, edges rounded 0.6 both faces | y 0, z -0.4 and -6.1 | Ø2.0 at z +0.2 and -5.0 |
| two countersunk M3 heads (flush) | y +-9.0, z -3.4 | y +-3.0, z -14 |
| JST plug openings (recessed headers, plugs about 3 below the face) | 2-pin y 2.2 to 7.6, z -17.7 to -9.9; 3-pin y -7.6 to -2.2, z -17.7 to -7.4 | beside the tie, higher |

## 3. Tether exit (MOVED: the line is tied to the frame now)

The line is no longer tied to the plate. It goes in through the cover's UPPER hole, over the frame's tie bar (a 6.5 x 4.5 PPA-CF
bar across the tail bay, x 149.5 to 156, z -5.5 to -1.0, front edges r 2), round its rounded front, back under it and out of the
LOWER hole; the two ends are knotted to each other behind the cover. The knot sits at about (162.2, 0, -3.25), inside the
pusher's Ø14 hole (v36 knot (162.2, 0, -2.4)). Tow line of action: z -3.25 (0.85 lower than v36), y 0, about 77 mm behind the
CG (CG folded x 82.7, z +0.9).

What base must do: nothing new if its pusher hole (Ø14) is centred on the dart's tail at z -2.4 or anywhere between z -3.8 and
-1.8: the two holes (z -0.4 and -6.1, Ø2.6) and the knot (r about 2) stay inside a Ø14 circle centred there. If base modelled the
line's exit point for the line path or the carriage yoke, move it from (160, 0, -2.4) to (160, 0, -3.25).

## 4. Launcher fit

launcher_fit.py against the current base (GRAPPSTAR_BUILD=D51, DART_DX -8): see out37/launcher_fit_dx-8.json and the result table
in V37_PROGRESS.md (filled in by the pipeline).
