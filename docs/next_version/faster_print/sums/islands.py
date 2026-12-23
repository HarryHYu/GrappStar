"""Where the two deck tiles stay solid, their screws and their loads. Boxes in the tile's own print frame (as in base/out/d51/pack/stl)."""
# world -> print frame (print_tf of the two parts, corner of the box moved to 0)
WORLD_X0 = -185.375
Y0 = 140.0                                   # middle of the launcher
world_y0 = lambda tile: -82.875 if tile == 1 else 136.125
TOP = 8.0                                    # deck's top face above the bed
ROVER = [(-175.5, -73.0), (-175.5, 186.0), (43.5, -73.0), (-65, 121), (-65, 159), (-27, 121), (-27, 159), (43.5, 159), (43.5, 74), (-175.5, 45), (-100, 67)]
INSERTS = [(-97, 13), (-63, 29), (-146, 28), (-110, 43.4), (40, 183.6), (40, 96.4)]      # motor plate, gear stand, launcher's front
SIZE = {1: (238.75, 226.75), 2: (238.75, 59.75)}
def _side(tile): return -1 if tile == 1 else 1
def _here(tile, p, m=4.0):
    x, y = p[0] - WORLD_X0, p[1] - world_y0(tile)
    return (x, y) if m < x < SIZE[tile][0] - m and m < y < SIZE[tile][1] - m else None
def rover(tile): return [q for q in (_here(tile, p) for p in ROVER) if q]
def inserts(tile): return [q for q in (_here(tile, p) for p in INSERTS) if q]
def _box(tile, x0, x1, a0, a1):
    y = sorted((Y0 + _side(tile) * a0, Y0 + _side(tile) * a1))
    return (x0 - WORLD_X0, x1 - WORLD_X0, y[0] - world_y0(tile), y[1] - world_y0(tile))
def islands(tile):
    """Full height. The bridge that holds the launcher's foot down with everything 8 mm round it (and its two rover screws), the low step
    and the foot's front screw, 18 mm round every other brass insert and rover screw, one field round the four screws of motor plate and gear stand."""
    b = [_box(tile, -72.0, -20.0, 10.0, 56.5), _box(tile, 30.0, 54.0, 24.0, 56.5)]
    if tile == 1: b.append((-186.0 - WORLD_X0, -20.0 - WORLD_X0, -12.0 - world_y0(1), 108.0 - world_y0(1)))      # one solid field under the motor plate and the gear stand, out to the edge and the rover screw there
    return b + [(x - 9, x + 9, y - 9, y + 9) for x, y in inserts(tile) + rover(tile)]
def loads(tile, stop=512.0, pins=1.0):
    """{case: [(x0, x1, y0, y1, z, N up)]}. The stop of the sled lifts each foot with 604 N at 512 N at the rings (physics/holds.py)."""
    up = 604.0 * stop / 512.0
    c = {f"sled's stop, {stop:.0f} N at the rings": [(*_box(tile, -50.0, -39.0, 28.0, 35.0), TOP + 13.5, up)]}
    scr = lambda pts, F: [(q[0] - 4.5, q[0] + 4.5, q[1] - 4.5, q[1] + 4.5, TOP, F) for q in (_here(tile, p) for p in pts) if q]
    c["kick back, front screw 154 N"] = scr(INSERTS[4:], 154.0)
    if tile == 1:
        c["fuse breaks, four screws of motor plate and gear stand 249 N each"] = scr(INSERTS[:4], 249.0)     # a steady 50 N tow is 53 N each: 0.21 of it
    return c
