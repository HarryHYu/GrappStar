"""The GrappStar classroom set: a hand-winch rover and three anchors for a lunch box of sand. Draws, checks and writes the print files.
    python make.py          (needs: manifold3d trimesh numpy scipy lxml networkx)
Units mm. Model frame: +x = forward (where the line goes), z up from the table, y across. Nothing has a spring, a screw or a loose part under 45 mm."""
import os, sys, math, json
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "desk_model"))
from make import M, box, cylx, cyly, cylz, hull, union, rbox, poly, xz, helix, tm, pack          # the desk model's drawing helpers

# ------------------------------------------------------------------ rover
C = 0.25
IN, OUT = 16.0, 20.5                        # the two side plates: |y| from, to
WR, AXR = 14.0, 3.5                         # wheel radius, axle radius
XR, XF = -40.0, 36.0                        # rear and front axle
WX, WZ, SHR = 0.0, 31.0, 4.0                # winch shaft
LOW, HIGH = (53.0, 20.0), (48.0, 90.0)      # the two line guides: the line leaves 2 cm or 9 cm over the table
PIV = (34.0, 46.0)                          # pawl pivot
PY0, PY1 = 11.0, 15.0                       # the pawl's place across
POSTS = [(LOW, 3.0), (HIGH, 3.0), ((-55.0, 22.0), 3.0), ((17.0, 19.0), 3.0)]
RIN, ROUT, TEETH = 9.6, 12.6, 14

def profile():
    """the side plate, seen from the side"""
    body = hull([cylz(6, 0, 1, x, z) for x, z in ((-54, 16), (54, 16), (-54, 30), (30, 34), (54, 30))])
    out = body.project()
    mast = poly([(30, 30), (57, 30), (54, 90), (49, 96), (43, 92), (44, 70)], 1).project()
    tab = poly([(24, 30), (44, 30), (38, 51), (29, 51)], 1).project()
    return out + mast + tab

def side(s):
    """s = -1 the hand wheel's side, +1 the pawl's side"""
    y0, y1 = sorted((s * IN, s * OUT))
    p = M.extrude(profile(), y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))
    for x in (XR, XF):                                           # the wheel sets snap in from below
        p -= cyly(AXR + 0.25, y0 - 1, y1 + 1, x, 14.0) + box(x - 3.25, x + 3.25, y0 - 1, y1 + 1, 5, 14.0)
    p -= cyly(SHR + 0.25, y0 - 1, y1 + 1, WX, WZ) + box(WX - 3.75, WX + 3.75, y0 - 1, y1 + 1, WZ, 60)      # the winch drops in from above
    p -= xz([(-34, 24), (-14, 24), (-24, 33)], y0 - 1, y1 + 1) + xz([(46, 44), (50, 44), (49, 74), (47, 74)], y0 - 1, y1 + 1)        # less plastic
    for (x, z), r in POSTS + [(PIV, 2.5)]:      # the plates are joined by round bars (line guides, and the pawl's pivot); all on one plate, so both print flat
        if s < 0:
            p += cyly(r, -IN - 0.1, IN, x, z)
            p += cyly(2.0, IN - 0.1, IN + 3.6, x, z) + cyly(2.0, IN + 1.0, IN + 1.8, x, z, r2=2.25) + cyly(2.25, IN + 1.8, IN + 2.6, x, z, r2=2.0)
            if (x, z) == PIV: p += cyly(4.2, -IN - 0.1, PY0 - 0.3, x, z)                  # collar: keeps the pawl under the ratchet's teeth
        else:
            p -= cyly(2.05, IN - 0.1, IN + 3.8, x, z) + cyly(2.3, IN + 0.9, IN + 2.8, x, z)
    return p

WY = 27.0                                   # half length of a wheel set from the middle to a wheel's inner face
def wheelset():
    """two wheels on one axle, standing for printing: the upper wheel opens as a 45 degree cone, so no support"""
    def w(y_in, y_out):                                          # cone from the axle to the rim, then the tread
        d = 1 if y_out > y_in else -1
        a = cyly(AXR + 0.5, *sorted((y_in, y_in + d * (WR - AXR - 0.5))), r2=None)
        r0, r1 = AXR + 0.5, WR
        cone = M.cylinder(r1 - r0, r0, r1, 72).rotate((-90 if d > 0 else 90, 0, 0)).translate((0, y_in, 0))
        rim = cyly(WR, *sorted((y_in + d * (r1 - r0), y_in + d * (r1 - r0 + 4.0))))
        t = cone + rim
        yo = y_in + d * (r1 - r0 + 4.0)
        for i in range(10):
            a = 2 * math.pi * i / 10
            t -= cyly(1.6, *sorted((yo - d * 3.0, yo + d * 1.0)), 9.0 * math.cos(a), 9.0 * math.sin(a))
        return t
    g = OUT + 0.6
    return cyly(AXR, -g - 0.2, g + 0.2) + w(-g, -g - 20) + w(g, g + 20)

def rad(a):
    """the ratchet's radius at the angle a (radians, from +x towards +z)"""
    u = (a % (2 * math.pi / TEETH)) / (2 * math.pi / TEETH)
    return ROUT - (ROUT - RIN) * u

def winch():
    """hand wheel, shaft, drum, ratchet: one piece, printed standing on the hand wheel; every step up is 45 degrees"""
    wheel = cyly(16.0, -30.0, -23.0)
    for i in range(8):
        a = 2 * math.pi * i / 8
        wheel -= cyly(3.6, -31, -22, 17.0 * math.cos(a), 17.0 * math.sin(a))          # grips for the fingers
    wheel -= cyly(2.6, -31, -26.5, 9.0, 0.0)                                           # a dimple for one finger: the crank
    sh = cyly(SHR, -23.1, 22.0)
    fl = cyly(SHR, -15.8, -8.8, r2=11.0) + cyly(11.0, -8.8, -7.8) + cyly(11.0, -7.8, -2.8, r2=6.0)
    drum = cyly(6.0, -3.0, 6.2) + cyly(6.0, 6.0, PY0, r2=11.0)
    teeth = []
    for i in range(TEETH):
        t0 = 2 * math.pi * i / TEETH
        for k in range(0, 7):
            u = k / 6 * 0.999; t = t0 + u * 2 * math.pi / TEETH; r = ROUT - (ROUT - RIN) * u
            teeth.append((r * math.cos(t), r * math.sin(t)))
    ratchet = xz(teeth, PY0 - 0.05, PY1 + 0.4)
    w = wheel + sh + fl + drum + ratchet
    w -= cylz(1.2, -20, 20, 0, 1.5)                              # hole through the drum for the line
    return w.translate((WX, 0, WZ))

def pawl():
    """a flat lever between the side plates that lies on the ratchet by its own weight"""
    px, pz = PIV
    a = math.radians(66.0); r = rad(a) + 1.15; nose = (WX + r * math.cos(a), WZ + r * math.sin(a))
    body = hull([cyly(4.8, PY0, PY1, px, pz), cyly(1.0, PY0, PY1, nose[0] + 0.8, nose[1] + 1.6)]) + hull([cyly(1.0, PY0, PY1, *nose), cyly(1.0, PY0, PY1, nose[0] + 3.0, nose[1] + 3.6), cyly(1.0, PY0, PY1, nose[0] + 4.5, nose[1] + 2.5)])
    tail = hull([cyly(3.4, PY0, PY1, px, pz), cyly(3.4, PY0, PY1, px + 13.0, pz + 1.0)])
    return body + tail - cyly(2.75, PY0 - 1, PY1 + 1, px, pz)

# ------------------------------------------------------------------ anchors: the same length below the grip
LEN, GRIP = 75.0, 12.0
def marks(a, r):
    for k in range(1, 7):
        z = GRIP + k * 10
        a -= cylz(20, z, z + 0.8) - cylz(r - 0.6, z - 1, z + 2)
    return a
def grip():
    """stands on the bed: a round knob to push on, under it the hole for the line"""
    return cylz(11.0, 0, 5.0) + cylz(11.0, 5.0, 8.0, r2=6.0) + cylz(6.0, 7.9, GRIP) - cyly(1.8, -12, 12, 0, 9.0)
def peg():
    r = 4.5
    a = cylz(r, GRIP - 0.1, GRIP + LEN - 12) + cylz(r, GRIP + LEN - 12.1, GRIP + LEN, r2=1.0)
    return grip() + marks(a, r)
def screw():
    core = cylz(3.5, GRIP - 0.1, GRIP + LEN - 12) + cylz(3.5, GRIP + LEN - 12.1, GRIP + LEN, r2=1.0)
    return grip() + core + helix(3.5, 7.0, GRIP + 14, GRIP + LEN - 8, 12.0, 8.2, 1.2, 1)
def plate_anchor():
    """flat on the bed, 28 wide"""
    head = rbox(-11, 11, -1, GRIP + 0.2, 0, 8.0, 4.0) - cylz(1.8, -1, 12, 0, GRIP - 4.0)
    blade = poly([(-14, GRIP), (14, GRIP), (14, GRIP + LEN - 16), (0, GRIP + LEN), (-14, GRIP + LEN - 16)], 3.6)
    ramp = hull([box(-11, 11, GRIP - 0.1, GRIP + 0.1, 0, 8.0), box(-11, 11, GRIP + 4.4, GRIP + 4.5, 0, 3.6)])
    a = head + blade + ramp
    for k in range(1, 7): a -= box(-14.5, -10.5, GRIP + k * 10, GRIP + k * 10 + 0.8, 3.0, 9) + box(10.5, 14.5, GRIP + k * 10, GRIP + k * 10 + 0.8, 3.0, 9)
    return a

# ------------------------------------------------------------------ assembly and print
def rover():
    R = {"side_wheel_side": side(-1), "side_pawl_side": side(1), "winch": winch(), "pawl": pawl()}
    R["wheels_rear"] = wheelset().translate((XR, 0, 14.0)); R["wheels_front"] = wheelset().translate((XF, 0, 14.0))
    return R
ANCHORS = dict(anchor_peg=peg, anchor_screw=screw, anchor_plate=plate_anchor)
def printing(name):
    if name == "side_wheel_side": m = side(-1).rotate((90, 0, 0))          # flat outer face on the bed
    elif name == "side_pawl_side": m = side(1).rotate((-90, 0, 0))          # flat outer face on the bed
    elif name.startswith("wheels"): m = wheelset().rotate((90, 0, 0))
    elif name == "winch": m = winch().translate((-WX, 0, -WZ)).rotate((90, 0, 0))
    elif name == "pawl": m = pawl().rotate((90, 0, 0))
    else: m = ANCHORS[name]()
    b = m.bounding_box()
    return m.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
NAMES = ["side_wheel_side", "side_pawl_side", "wheels_rear", "wheels_front", "winch", "pawl", "anchor_peg", "anchor_screw", "anchor_plate"]
PLATES = dict(plate_1_rover=NAMES[:6], plate_2_anchors=NAMES[6:])

def main():
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    R = rover(); rep = dict(parts={}, overlaps={})
    for n in NAMES:
        p = printing(n); t = tm(p); b = p.bounding_box(); size = [round(b[i + 3] - b[i], 1) for i in range(3)]
        down = (t.face_normals[:, 2] < -0.72) & (t.triangles_center[:, 2] > 0.4)
        rep["parts"][n] = dict(closed=bool(t.is_watertight), bodies=len(p.decompose()), size_mm=size, longest_mm=max(size), overhang_mm2=round(float(t.area_faces[down].sum()), 1))
        t.export(os.path.join(HERE, "stl", f"{n}.stl"))
    names = list(R)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = (R[a] ^ R[b]).volume()
            if v > 0.05: rep["overlaps"][f"{a}+{b}"] = round(v, 2)
    for turn in (9, 18, 27):                                     # the winch turns free with the pawl lifted
        w = R["winch"].translate((-WX, 0, -WZ)).rotate((0, turn, 0)).translate((WX, 0, WZ))
        for b in names:
            if b in ("winch", "pawl"): continue
            v = (w ^ R[b]).volume()
            if v > 0.05: rep["overlaps"][f"winch_turned_{turn}+{b}"] = round(v, 2)
    rep["all_loose_parts_over_45mm"] = all(q["longest_mm"] > 45 for q in rep["parts"].values())
    pm = tm(R["pawl"]).center_mass
    rep["pawl_weight_on_the_nose_side_mm"] = round(float(PIV[0] - pm[0]), 1)      # must be positive: it falls onto the ratchet by itself
    cm = sum(np.array(tm(m).center_mass) * m.volume() for m in R.values()) / sum(m.volume() for m in R.values())
    rep["centre_of_mass"] = [round(float(v), 1) for v in cm]
    json.dump(rep, open(os.path.join(HERE, "check.json"), "w"), indent=1); plates()
    print(json.dumps(rep, indent=1))

def plates():
    for name, names in PLATES.items():
        sc = trimesh.Scene()
        for n, t, x, y in pack([(n, tm(printing(n))) for n in names]):
            T = np.eye(4); T[0, 3], T[1, 3] = x, y; sc.add_geometry(t, node_name=n, geom_name=n, transform=T)
        sc.export(os.path.join(HERE, f"{name}.3mf"))

def dump(path):
    out = {}
    for n, m in rover().items(): t = tm(m); out[f"{n}|v"] = t.vertices; out[f"{n}|f"] = t.faces
    for n in NAMES: t = tm(printing(n)); out[f"print:{n}|v"] = t.vertices; out[f"print:{n}|f"] = t.faces
    np.savez(path, **out)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--dump": dump(sys.argv[2])
    else: main()
