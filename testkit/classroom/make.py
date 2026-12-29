"""The GrappStar classroom set: a hand-winch rover and four anchors for a lunch box of sand. Draws, checks and writes the print files.
    python make.py          (needs: manifold3d trimesh numpy scipy lxml networkx; the fourth anchor also needs openscad)
Units mm. Model frame: +x = forward (where the line goes), z up from the table, y across. No spring, no screw, no glue, and no loose piece
fits through a 32 mm ring."""
import os, sys, math, json, shutil, subprocess
import numpy as np, trimesh
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "desk_model"))
from make import M, box, cylx, cyly, cylz, hull, union, poly, xz, helix, tm, pack          # the desk model's drawing helpers

# ------------------------------------------------------------------ rover
IN, OUT = 16.0, 20.0                        # the two side plates: |y| from, to
DZ = 3.5                                    # the body stands this much over the old height: the wheels are bigger than the ring
WR, AXR = 17.5, 4.5                         # wheel radius (35 mm), axle radius (9 mm)
XR, XF = -40.0, 44.0                        # rear and front axle
WX, WZ = 0.0, 31.0 + DZ                     # winch shaft
J_WHEEL, J_PAWL = 5.5, 4.0                  # the winch's two ends differ, so it cannot be put in the wrong way round
LOW, HIGH = (53.0, 20.0), (48.0, 90.0)      # the two line guides (before DZ)
PIV = (34.0, 46.0 + DZ)                     # pawl pivot
BAR, PIVR = 3.5, 3.2                        # radius of the bars (7 mm) and of the pawl's bar (6.4 mm)
PEG, RIDGE, HOLE, GROOVE = 2.6, 2.85, 2.65, 2.95        # the click: peg, its ridge, the hole, its groove (radii)
POSTS = [(LOW, BAR), (HIGH, BAR), ((-55.0, 22.0), BAR), ((17.0, 19.0), BAR)]
RIN, ROUT, TEETH = 9.6, 12.6, 14
HW = 18.0                                   # hand wheel radius (36 mm)
LINE_Y = 5.0                                # where the thread sits on the drum
RING = 32.0                                 # the ring nothing loose may pass

def profile():
    """the side plate, seen from the side (before DZ)"""
    body = hull([cylz(6, 0, 1, x, z) for x, z in ((-54, 16), (54, 16), (-54, 30), (30, 34), (54, 30))])
    out = body.project()
    mast = poly([(28, 30), (60, 30), (57, 90), (50, 98), (40, 93), (41, 70)], 1).project()
    tab = poly([(22, 30), (44, 30), (40, 52), (28, 52)], 1).project()
    return out + mast + tab

def slot_down(x, z, r, half, y0, y1, to): return cyly(r, y0, y1, x, z) + box(x - half, x + half, y0, y1, *sorted((z, to)))

def side(s):
    """s = -1 the hand wheel's side (it carries the bars), +1 the other"""
    y0, y1 = sorted((s * IN, s * OUT))
    p = M.extrude(profile(), y1 - y0).rotate((90, 0, 0)).translate((0, y1, DZ))
    for x in (XR, XF):                                           # the wheel sets snap in from below
        p -= slot_down(x, WR, AXR + 0.25, AXR - 0.25, y0 - 1, y1 + 1, 4.0)
    j = J_WHEEL if s < 0 else J_PAWL
    p -= slot_down(WX, WZ, j + 0.25, j - 0.25, y0 - 1, y1 + 1, 75.0)        # the winch drops in from above
    p -= xz([(-30, 25), (-14, 25), (-21, 32)], y0 - 1, y1 + 1).translate((0, 0, DZ)) + xz([(46, 46), (50, 46), (49, 74), (47, 74)], y0 - 1, y1 + 1).translate((0, 0, DZ))
    p -= hull([cyly(5.0, y0 - 1, y1 + 1, x, z) for x, z in ((-24, 19.5), (2, 19.5), (-8, 24))]) + hull([cyly(5.0, y0 - 1, y1 + 1, x, z) for x, z in ((27, 22), (31, 22), (30, 30))])
    for (x, z), r in [((x, z + DZ), r) for (x, z), r in POSTS] + [(PIV, PIVR)]:      # round bars join the plates; all on one plate, so both print flat
        if s < 0:
            p += cyly(r, -IN - 0.1, IN, x, z)
            p += cyly(PEG, IN - 0.1, IN + 3.6, x, z) + cyly(PEG, IN + 1.0, IN + 1.8, x, z, r2=RIDGE) + cyly(RIDGE, IN + 1.8, IN + 2.6, x, z, r2=PEG)
        else:
            p -= cyly(HOLE, IN - 0.1, OUT + 1, x, z) + cyly(GROOVE, IN + 0.9, IN + 2.8, x, z)
    return p

def wheelset():
    """two wheels on one axle; both ends are the same, so there is no wrong way round"""
    def w(y_in, y_out):                                          # a 45 degree cone from the axle to the rim, then the tread
        d = 1 if y_out > y_in else -1
        r0 = AXR + 0.5
        cone = M.cylinder(WR - r0, r0, WR, 72).rotate((-90 if d > 0 else 90, 0, 0)).translate((0, y_in, 0))
        t = cone + cyly(WR, *sorted((y_in + d * (WR - r0), y_in + d * (WR - r0 + 2.5))))
        yo = y_in + d * (WR - r0 + 2.5); deep = 10.5             # a 45 degree hollow from the outer face: less plastic, shorter print
        t -= M.cylinder(deep + 0.1, WR - 2.0 - deep - 0.1, WR - 2.0, 72).rotate((-90 if d > 0 else 90, 0, 0)).translate((0, yo - d * deep, 0))
        return t
    g = OUT + 0.6
    return cyly(AXR, -g - 0.2, g + 0.2 + 0.0) + w(-g, -g - 25) + w(g, g + 25)

def rad(a):
    """the ratchet's radius at the angle a (radians, from +x towards +z)"""
    u = (a % (2 * math.pi / TEETH)) / (2 * math.pi / TEETH)
    return ROUT - (ROUT - RIN) * u

def winch():
    """hand wheel, shaft, ratchet (in the middle), drum: one piece, printed standing on the hand wheel; every step up is 45 degrees"""
    wheel = cyly(HW, -28.0, -23.0)
    for i in range(8):
        a = 2 * math.pi * i / 8
        wheel -= cyly(3.4, -29, -22, (HW + 1.0) * math.cos(a), (HW + 1.0) * math.sin(a))          # grips for the fingers
    wheel -= cyly(2.8, -29, -25.0, 10.0, 0.0)                                                     # a dimple for one finger: the crank
    sh = cyly(J_WHEEL, -23.1, 2.0)
    under = cyly(J_WHEEL, -8.3, -2.7, r2=11.0) + cyly(11.0, -2.75, -2.15)
    teeth = []
    for i in range(TEETH):
        t0 = 2 * math.pi * i / TEETH
        for k in range(0, 7):
            u = k / 6 * 0.999; t = t0 + u * 2 * math.pi / TEETH; r = ROUT - (ROUT - RIN) * u
            teeth.append((r * math.cos(t), r * math.sin(t)))
    ratchet = xz(teeth, -2.2, 2.2)
    drum = cyly(6.0, 2.15, 7.7) + cyly(6.0, 7.6, 11.9, r2=10.0) + cyly(10.0, 11.8, 12.2) + cyly(10.0, 12.1, 14.3, r2=J_PAWL)
    end = cyly(J_PAWL, 14.2, 22.0)
    w = wheel + sh + under + ratchet + drum + end
    w -= cylz(1.2, -20, 20, 0, LINE_Y)                              # hole through the drum for the line
    return w.translate((WX, 0, WZ))

# ------------------------------------------------------------------ the catch (pawl): a flat cross that works whichever way round it is put on
NOSE_A = math.radians(66.0)
def nose_point():
    r = rad(NOSE_A) + 1.2
    return WX + r * math.cos(NOSE_A), WZ + r * math.sin(NOSE_A)
def pawl_flat():
    """in its own frame: x along the lever (nose at -x), y along the bar, z up; z = -5.5 lies on the print bed. The same left and right."""
    nx, nz = nose_point(); L = math.hypot(PIV[0] - nx, PIV[1] - nz)
    hubw = IN - 0.3
    hub = hull([box(-6, 6, -hubw, hubw, -5.5, 4.0), box(-4.5, 4.5, -hubw, hubw, -5.5, 5.5)])
    def bar(x, z, r): return cyly(r, -2.2, 2.2, x, z)
    arm = hull([bar(-4.0, -2.5, 3.0), bar(-L + 14.0, -2.5, 3.0)]) + hull([bar(-L + 14.0, -2.5, 3.0), bar(-L, -4.2, 1.3)])
    tail = hull([bar(4.0, -2.5, 3.0), bar(9.0, -2.5, 3.0)])
    return hub + arm + tail - cyly(PIVR + 0.25, -hubw - 1, hubw + 1)

def place_pawl(lift, turned=False):
    """on its bar; lift = degrees the nose is raised from the straight line pivot to nose; turned = put on the other way round"""
    nx, nz = nose_point(); th = -math.degrees(math.atan2(PIV[1] - nz, PIV[0] - nx))
    p = pawl_flat()
    if turned: p = p.rotate((180, 0, 0))
    return p.rotate((0, th + lift, 0)).translate((PIV[0], 0, PIV[1]))

def rest_lift(w, turned=False):
    """let the pawl fall: the lowest angle at which it does not yet cut into the winch"""
    last = None
    for k in range(0, 161):
        a = 20.0 - k * 0.25
        if (place_pawl(a, turned) ^ w).volume() > 0.05: return last
        last = a
    return last

SWUNG = 215.0                               # the catch swung over to the front, out of the winch's way
def pawl(): return place_pawl(rest_lift(winch()))

# ------------------------------------------------------------------ anchors: the same knob, the same length below it
LEN, GRIP, KNOB = 75.0, 16.0, 18.0
def marks(a, r):
    for k in range(1, 7):
        z = GRIP + k * 10
        a -= cylz(30, z, z + 0.8) - cylz(r - 0.6, z - 1, z + 2)
    return a
def grip():
    """stands on the bed: a 36 mm knob to push on, under it the hole for the line"""
    return cylz(KNOB, 0, 4.0) + cylz(KNOB, 3.95, 9.0, r2=7.0) + cylz(7.0, 8.9, GRIP + 0.05) - cyly(1.8, -15, 15, 0, 12.0) - cylz(11.0, -0.1, 8.5, r2=2.0)
def point(r, z1): return cylz(r, z1 - 0.05, z1 + 12.0, r2=1.2)
def peg():
    r = 5.0
    a = cylz(r, GRIP - 0.1, GRIP + LEN - 12) + point(r, GRIP + LEN - 12) + cylz(7.0, GRIP, GRIP + 3, r2=r)
    return grip() + marks(a, r)
def screw():
    core = cylz(4.5, GRIP - 0.1, GRIP + LEN - 12) + point(4.5, GRIP + LEN - 12) + cylz(7.0, GRIP, GRIP + 3, r2=4.5)
    return grip() + core + helix(4.5, 8.0, GRIP + 14, GRIP + LEN - 8, 12.0, 8.2, 1.2, 1)
PW, PT = 34.0, 5.0                          # the flat plate: width, thickness
def plate_anchor():
    """flat on the bed"""
    head = hull([cylz(4.0, 0, 8.0, x, y) for x in (-14, 14) for y in (3, GRIP - 3.9)]) - cylz(1.8, -1, 12, 0, GRIP - 4.0)
    blade = poly([(-PW / 2, GRIP), (PW / 2, GRIP), (PW / 2, GRIP + LEN - 18), (3, GRIP + LEN), (-3, GRIP + LEN), (-PW / 2, GRIP + LEN - 18)], PT)
    ramp = hull([box(-PW / 2, PW / 2, GRIP - 0.1, GRIP + 0.1, 0, 8.0), box(-PW / 2, PW / 2, GRIP + 3.0, GRIP + 3.1, 0, PT)])
    a = head + blade + ramp
    for k in range(1, 7): a -= box(-PW / 2 - 1, -PW / 2 + 3, GRIP + k * 10, GRIP + k * 10 + 0.8, PT - 0.8, 9) + box(PW / 2 - 3, PW / 2 + 1, GRIP + k * 10, GRIP + k * 10 + 0.8, PT - 0.8, 9)
    return a

# ------------------------------------------------------------------ the ring: does a part fit through it, from any side?
def enclosing(pts):
    """radius of the smallest circle round 2D points (Welzl, without recursion)"""
    pts = pts[ConvexHull(pts).vertices]; pts = pts[np.random.RandomState(1).permutation(len(pts))]
    def two(a, b): c = (a + b) / 2; return c, np.linalg.norm(a - c)
    def three(a, b, c):
        d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
        if abs(d) < 1e-9: return max((two(a, b), two(a, c), two(b, c)), key=lambda q: q[1])
        ux = ((a @ a) * (b[1] - c[1]) + (b @ b) * (c[1] - a[1]) + (c @ c) * (a[1] - b[1])) / d
        uy = ((a @ a) * (c[0] - b[0]) + (b @ b) * (a[0] - c[0]) + (c @ c) * (b[0] - a[0])) / d
        o = np.array([ux, uy]); return o, np.linalg.norm(a - o)
    c, r = pts[0], 0.0
    for i, p in enumerate(pts):
        if np.linalg.norm(p - c) <= r + 1e-7: continue
        c, r = p, 0.0
        for j, q in enumerate(pts[:i]):
            if np.linalg.norm(q - c) <= r + 1e-7: continue
            c, r = two(p, q)
            for s in pts[:j]:
                if np.linalg.norm(s - c) > r + 1e-7: c, r = three(p, q, s)
    return r

def smallest_ring(t):
    """the smallest ring (diameter) the part passes, straight through, tried from 1500 directions and then refined"""
    v = t.vertices[ConvexHull(t.vertices).vertices]
    def d(n):
        n = n / np.linalg.norm(n); a = np.cross(n, [0.3, 0.5, 0.81]); a /= np.linalg.norm(a); b = np.cross(n, a)
        return 2 * enclosing(np.stack([v @ a, v @ b], 1))
    i = np.arange(1500) + 0.5; z = i / 1500; ph = i * 2.399963
    dirs = list(np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1)) + list(np.eye(3))
    best = min(((d(n), k, n) for k, n in enumerate(dirs)), key=lambda q: q[0])
    val, n = best[0], best[2]; step = 0.05; rs = np.random.RandomState(2)
    for _ in range(80):
        m = n + rs.normal(size=3) * step
        x = d(m)
        if x < val: val, n = x, m / np.linalg.norm(m)
        else: step *= 0.93
    return float(val)

# ------------------------------------------------------------------ the fourth anchor: the OpenSCAD template's own example
def yours():
    src = os.path.join(HERE, "draw_your_own.scad"); out = os.path.join(HERE, "stl", "anchor_yours_example.stl")
    if shutil.which("openscad"):
        r = subprocess.run(["openscad", "-o", out, src], capture_output=True, text=True, timeout=900)
        if r.returncode: raise SystemExit(r.stderr[-2000:])
    return trimesh.load(out) if os.path.exists(out) else None

# ------------------------------------------------------------------ assembly and print
def rover():
    R = {"side_wheel_side": side(-1), "side_pawl_side": side(1), "winch": winch(), "pawl": pawl()}
    R["wheels_rear"] = wheelset().translate((XR, 0, WR)); R["wheels_front"] = wheelset().translate((XF, 0, WR))
    return R
ANCHORS = dict(anchor_peg=peg, anchor_screw=screw, anchor_plate=plate_anchor)
def printing(name):
    if name == "side_wheel_side": m = side(-1).rotate((90, 0, 0))          # flat outer face on the bed
    elif name == "side_pawl_side": m = side(1).rotate((-90, 0, 0))          # flat outer face on the bed
    elif name.startswith("wheels"): m = wheelset().rotate((90, 0, 0))
    elif name == "winch": m = winch().translate((-WX, 0, -WZ)).rotate((90, 0, 0))
    elif name == "pawl": m = pawl_flat()
    else: m = ANCHORS[name]()
    b = m.bounding_box()
    return m.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
NAMES = ["side_wheel_side", "side_pawl_side", "wheels_rear", "wheels_front", "winch", "pawl", "anchor_peg", "anchor_screw", "anchor_plate"]
PLATES = dict(plate_1_rover=NAMES[:6], plate_2_anchors=NAMES[6:], plate_draft_all=NAMES)

def main():
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    R = rover(); rep = dict(parts={}, overlaps={})
    for n in NAMES:
        p = printing(n); t = tm(p); b = p.bounding_box(); size = [round(b[i + 3] - b[i], 1) for i in range(3)]
        down = (t.face_normals[:, 2] < -0.72) & (t.triangles_center[:, 2] > 0.4)
        rep["parts"][n] = dict(closed=bool(t.is_watertight), bodies=len(p.decompose()), size_mm=size, overhang_mm2=round(float(t.area_faces[down].sum()), 1),
                               smallest_ring_it_passes_mm=round(smallest_ring(t), 1))
        t.export(os.path.join(HERE, "stl", f"{n}.stl"))
    y = yours()
    if y is not None:
        rep["parts"]["anchor_yours_example"] = dict(closed=bool(y.is_watertight), bodies=len(y.split()), size_mm=[round(float(v), 1) for v in y.extents], smallest_ring_it_passes_mm=round(smallest_ring(y), 1))
    rep["no_loose_part_passes_the_32_mm_ring"] = all(q["smallest_ring_it_passes_mm"] > RING for q in rep["parts"].values())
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
    # built wrong on purpose
    back = winch().translate((-WX, 0, 0)).rotate((0, 0, 180)).translate((WX, 0, 0))
    rep["winch_backwards_collides_mm3"] = round(float((back ^ (side(-1) + side(1))).volume()), 1)        # > 0: it does not go in
    up = place_pawl(SWUNG)                                       # the winch goes in from above with the catch swung to the front
    rep["winch_drop_in_with_the_catch_swung_forward_overlaps_it_mm3"] = round(max(float((winch().translate((0, 0, dz)) ^ up).volume()) for dz in range(0, 61, 2)), 1)
    tip = {}                                                     # the catch, on either way round, over one tooth of turning
    for key, turned in (("one_way_round", False), ("the_other_way", True)):
        d = []
        for turn in range(0, 27, 2):
            w = winch().translate((-WX, 0, -WZ)).rotate((0, turn, 0)).translate((WX, 0, WZ))
            v = tm(place_pawl(rest_lift(w, turned), turned)).vertices; q = v[np.abs(v[:, 1]) < 2.3]; d.append(float(np.min(np.hypot(q[:, 0] - WX, q[:, 2] - WZ))))
        tip[key] = [round(min(d), 2), round(max(d), 2)]
    rep["pawl_tip_from_the_axis_mm_lowest_highest"] = dict(tip, teeth_from=RIN, teeth_to=ROUT)
    pm = tm(R["pawl"]).center_mass
    rep["pawl_weight_on_the_nose_side_mm"] = round(float(PIV[0] - pm[0]), 1)      # must be positive: it falls onto the ratchet by itself
    cm = sum(np.array(tm(m).center_mass) * m.volume() for m in R.values()) / sum(m.volume() for m in R.values())
    rep["centre_of_mass"] = [round(float(v), 1) for v in cm]
    rep["thinnest_bar_or_peg_mm"] = round(2 * min(PEG, PIVR, BAR), 1)
    rep["solid_volume_rover_cm3"] = round(sum(m.volume() for m in R.values()) / 1000, 1)
    json.dump(rep, open(os.path.join(HERE, "check.json"), "w"), indent=1); plates()
    print(json.dumps(rep, indent=1))

def lighter(f, parts):
    """on the plate with everything, the rover's parts get 3 walls and 20 % (the program's per-object settings); the anchors stay solid.
    A program that ignores this prints the rover solid too: slower, never weaker."""
    import re, zipfile
    with zipfile.ZipFile(f) as z: files = {n: z.read(n) for n in z.namelist()}
    text = files["Metadata/model_settings.config"].decode()
    for n in parts:
        own = "".join(f'\n    <metadata key="{k}" value="{v}"/>' for k, v in (("wall_loops", "3"), ("sparse_infill_density", "20%"), ("sparse_infill_pattern", "gyroid")))
        text, k = re.subn(rf'(<object id="\d+">\s*<metadata key="name" value="{n}"/>)', lambda m: m.group(1) + own, text)
        assert k == 1, n
    files["Metadata/model_settings.config"] = text.encode()
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items(): z.writestr(n, b)

def plates():
    sys.path.insert(0, os.path.join(HERE, "..", "..", "docs", "next_version", "faster_print"))
    from settings_inside import add as settings                 # PLA, layers, walls, infill and brim go into the print file itself
    for name, names in PLATES.items():
        sc = trimesh.Scene()
        for n, t, x, y in pack([(n, tm(printing(n))) for n in names]):
            T = np.eye(4); T[0, 3], T[1, 3] = x, y; sc.add_geometry(t, node_name=n, geom_name=n, transform=T)
        sc.export(os.path.join(HERE, f"{name}.3mf"))
        rover_only, f = name == "plate_1_rover", os.path.join(HERE, f"{name}.3mf")
        settings(f, layer=.28 if "draft" in name else .2, walls=3 if rover_only else 2, infill=20 if rover_only else 100, brim=0 if "draft" in name else 3)
        if "draft" in name: lighter(f, [n for n in names if not n.startswith("anchor")])
        print(name, "size", [round(float(v), 1) for v in sc.extents])
    sys.path.insert(0, os.path.join(HERE, "..", "..", "docs", "next_version", "faster_print")); from settings_inside import add      # last: every setting inside the files
    for name in PLATES:
        f = os.path.join(HERE, f"{name}.3mf")
        if name != "plate_draft_all": add(f, layer=.2, walls=2, infill=15, brim=3); continue
        add(f, layer=.28, walls=2, infill=5, brim=0, top_shell_layers="3", bottom_shell_layers="3", line_width="0.55", outer_wall_line_width="0.5",
            inner_wall_line_width="0.55", sparse_infill_line_width="0.6", internal_solid_infill_line_width="0.55", top_surface_line_width="0.5")

def dump(path):
    out = {}
    for n, m in rover().items(): t = tm(m); out[f"{n}|v"] = t.vertices; out[f"{n}|f"] = t.faces
    t = tm(place_pawl(SWUNG)); out["pawl_swung|v"] = t.vertices; out["pawl_swung|f"] = t.faces
    for n in NAMES: t = tm(printing(n)); out[f"print:{n}|v"] = t.vertices; out[f"print:{n}|f"] = t.faces
    y = yours()
    if y is not None: out["print:anchor_yours_example|v"] = y.vertices; out["print:anchor_yours_example|f"] = y.faces
    np.savez(path, **out)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--dump": dump(sys.argv[2])
    else: main()
