"""Garden kit for "set the anchor before the crossing": a screw, a handle, an eye for the line, and a slide that holds the spare drill motor.
python kit.py   writes the STL files (every part as it is printed), weights, and checks the fit of every part to its neighbour.
mm. Put together: z = up, ground at z = 0, screw axis at x = y = 0. Only screws M3 x 8 (they cut their own thread into 2.6 mm holes) and 2 brass inserts."""
import numpy as np, trimesh, math, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); RHO = 1.24e-3
# ---- screw ----
DEEP, OUT, CORE, PITCH = 100., 11.5, 8.4, 8.          # length in the ground, thread, core, step per turn
# two points (points.py): where the core has which radius, mm from the point; the thread grows slowly from .. to ..
POINT = dict(short=((0, 14, 48, 100), (.7, 2.5, 4.2, 4.2), (6., 34.)), long=((0, 16, 68, 100), (.7, 2.1, 4.2, 4.2), (6., 46.)))
CREST, ROOT = 1.3, 2.8                                          # thickness of the thread outside and at the core
FLAT = 3.7                                                      # flat side, distance from the axis: it lies on this side in the printer
FL_R, FL_T = 7., 2.5; NECK = 9.; HEX = 2*FLAT; HEX_L = 15.      # rim at the ground line; room for the eye; six sided head
Z_NECK, Z_HEX, Z_TOP = FL_T, FL_T+NECK, FL_T+NECK+HEX_L
# ---- motor (measured: kedge/CLAUDE.md section 2) ----
MB = (12.0, 10.0, 24.27); SHAFT_D, SHAFT_L = 2.84, 56.03
PLAY = .2                                                       # each side, parts that go into each other
# ---- slide ----
WAY = 110.; RX, RW, RD = 51., 7.2, 9.                           # way; rails: distance from the axis, width in x, in y
RAIL_PLAY = .35; TAP, CLEAR, HEAD = 2.6, 3.4, 6.4
FLOOR_T = 4.; C_WEB = 2.; C_R, LOCK_R = 5.2, 8.6
Z_C0 = Z_HEX+.8                                                 # lower end of the coupler when the screw is all the way in
SOCK = Z_TOP-Z_C0+.4                                            # depth of the six sided hole
Z_BORE = Z_C0+SOCK+C_WEB; Z_THRUST = Z_BORE+SHAFT_L-FLOOR_T+1.0 # the floor of the motor box presses here. 1 mm of air under the shaft
Z_FACE = Z_THRUST+FLOOR_T; BOX_H = MB[2]+4.5; TRAY = 2.8; Z_TRAY = Z_FACE+BOX_H; GUIDE = 32.
BASE_T, SOCKET = 2.52, 20.; RAIL_L = Z_TRAY+WAY+TRAY-BASE_T+1.   # the rails still stick 1 mm out of the tray at the top
def M(m): return m
def cyl(r, z0, z1, x=0, y=0, n=64, r2=None):
    if r2 is None: c = trimesh.creation.cylinder(r, z1-z0, sections=n); c.apply_translation((x, y, (z0+z1)/2)); return c
    a = np.linspace(0, 2*np.pi, n, endpoint=False); p = np.concatenate([np.c_[r*np.cos(a), r*np.sin(a), np.full(n, z0)], np.c_[r2*np.cos(a), r2*np.sin(a), np.full(n, z1)]]); c = trimesh.convex.convex_hull(p); c.apply_translation((x, y, 0)); return c
def box(x0, x1, y0, y1, z0, z1): b = trimesh.creation.box((x1-x0, y1-y0, z1-z0)); b.apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); return b
def six(af, z0, z1, turn=0): h = trimesh.creation.cylinder(af/2/math.cos(math.pi/6), z1-z0, sections=6); h.apply_transform(trimesh.transformations.rotation_matrix(math.pi/6+turn, [0, 0, 1])); h.apply_translation((0, 0, (z0+z1)/2)); return h
def hole(r, a, b, n=32):
    """round hole from a to b, any direction"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); c = trimesh.creation.cylinder(r, L, sections=n); c.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], (b-a)/L)); c.apply_translation((a+b)/2); return c
def drop(r, a, b):
    """hole that lies level in the printer (z up): round with a 45 degree roof, so it needs no support"""
    a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d); d /= L; s = np.cross([0, 0, 1], d); t = np.linspace(-math.pi/4*5, math.pi/4, 28); P = [s*r*math.cos(q)+np.array([0, 0, 1])*r*math.sin(q) for q in t]+[np.array([0, 0, r*1.25])+s*r*.17, np.array([0, 0, r*1.25])-s*r*.17]
    return trimesh.convex.convex_hull(np.array([a+p for p in P]+[b+p for p in P]))
add = lambda *m: trimesh.boolean.union(list(m), engine="manifold"); cut = lambda a, *m: trimesh.boolean.difference([a, *m], engine="manifold"); both = lambda a, b: abs(trimesh.boolean.intersection([a, b], engine="manifold").volume)
def core_r(s, point='short'): return np.interp(s, POINT[point][0], POINT[point][1])
def screw(point='short'):
    """point at z = -100, upright. Right hand thread"""
    n = 96; s = np.arange(0, DEEP+.2, .25); f = np.arange(n)*2*np.pi/n; S, F = np.meshgrid(s, f, indexing="ij"); u = np.abs((S-PITCH*F/(2*np.pi)+PITCH/2) % PITCH-PITCH/2)
    GROW = POINT[point][2]; c = core_r(S, point); o = c+(OUT/2-c)*np.clip((S-GROW[0])/(GROW[1]-GROW[0]), 0, 1); w = np.clip((ROOT/2-u)/(ROOT/2-CREST/2), 0, 1); r = c+(o-c)*w
    V = np.c_[(r*np.cos(F)).ravel(), (r*np.sin(F)).ravel(), (S-DEEP).ravel()]; k = len(s); i = np.arange((k-1)*n).reshape(k-1, n); j = np.roll(i, -1, 1); q = [np.c_[i.ravel(), j.ravel(), (j+n).ravel()], np.c_[i.ravel(), (j+n).ravel(), (i+n).ravel()]]
    a, b = len(V), len(V)+1; V = np.vstack([V, [0, 0, -DEEP], [0, 0, s[-1]-DEEP]]); e = np.arange(n); g = np.roll(e, -1); q += [np.c_[g, e, np.full(n, a)], np.c_[e+(k-1)*n, g+(k-1)*n, np.full(n, b)]]
    t = trimesh.Trimesh(V, np.vstack(q)); t.fix_normals()
    h = add(t, cyl(FL_R, -1.2, FL_T), cyl(CORE/2, FL_T-.5, Z_HEX), six(HEX, Z_HEX-.01, Z_TOP, math.pi/6))      # one of the six sides lies on the flat side (y = -FLAT)
    h = cut(h, box(-50, 50, -50, -FLAT, -DEEP-5, Z_TOP+5)); return cut(h, hole(TAP/2, (0, 6, Z_HEX+7.5), (0, -1.6, Z_HEX+7.5)))
def screw_print(point='short'):
    m = screw(point); n = 13 if point == 'short' else 20; e = 3*n-1.3; m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0])); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1])); m.apply_translation([0, 0, -m.bounds[0][2]])      # lies along y or x
    m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2, [0, 0, 1])) if m.extents[1] > m.extents[0] else None
    # stand under the thin end: walls 0.5 mm thin, grown on to the screw. They snap off
    x0 = m.bounds[0][0]; tip_low = np.abs(m.section(plane_origin=[x0+3, 0, 0], plane_normal=[1, 0, 0]).vertices[:, 1]).max() if m.section(plane_origin=[x0+3, 0, 0], plane_normal=[1, 0, 0]) else 0
    if tip_low > 3: m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 0, 1])); x0 = m.bounds[0][0]
    W = [box(x0+1.2+3*i, x0+1.7+3*i, -2.2, 2.2, 0, FLAT) for i in range(n)]+[box(x0+1.2, x0+e, -.6, .6, 0, .6), box(x0+1.2, x0+e, -3, 3, 0, .28)]
    parts = [p for p in cut(add(*W), m).split(only_watertight=False) if p.bounds[0][2] < .01]; st = trimesh.util.concatenate(parts); m = add(m, st); m = max(m.split(only_watertight=False), key=lambda q: abs(q.volume)); return m, None      # without crumbs of the cut
def eye():
    """lies on the rim of the screw, turns freely. Its lower face is z = 2.5"""
    h = NECK-1.; z = Z_NECK+.3; R = HEX/2/math.cos(math.pi/6)+.45; from_ = trimesh.convex.convex_hull(np.vstack([cyl(R+4.2, z, z+h).vertices, cyl(11, z, z+h, 25).vertices])); return cut(from_, cyl(R, z-1, z+h+1), cyl(6.8, z-1, z+h+1, 25))
def handle(z=Z_HEX+.3):
    H = HEX_L-.3; b = trimesh.convex.convex_hull(np.vstack([cyl(5.4, z, z+6, x).vertices for x in (-51, 51)])); g = add(b, cyl(9., z, z+H)); 
    return cut(g, six(HEX+2*PLAY, z-1, z+H+1, math.pi/6), drop(CLEAR/2, (0, 3, Z_HEX+7.5), (0, 20, Z_HEX+7.5)), drop(HEAD/2, (0, 7.4, Z_HEX+7.5), (0, 20, Z_HEX+7.5)), cyl(3.4, z-1, z+20, 51))
def coupler():
    t = Z_THRUST; b = Z_BORE; zl = b+12; m = add(cyl(8., Z_C0, b+3), cyl(8., b+3, zl-5.9, r2=LOCK_R), cyl(C_R, b+2, t-1), cyl(3.6, t-1.1, t), cyl(LOCK_R, zl-6, zl+16.5))
    c = [six(HEX+2*PLAY, Z_C0-1, Z_C0+SOCK, math.pi/6), cyl(SHAFT_D/2+.25, b, t+1), drop(CLEAR/2, (0, 3, Z_HEX+7.5), (0, 20, Z_HEX+7.5)), drop(HEAD/2, (0, 7.4, Z_HEX+7.5), (0, 20, Z_HEX+7.5))]
    for z, s in ((zl, 1), (zl+10.5, -1)): c += [drop(2.0, (0, s*2.6, z), (0, s*12, z)), drop(1.75, (0, 0, z), (0, s*4, z))]          # insert 4 mm, 5 deep; screw presses on the shaft
    return cut(m, *c), zl
def rails(): return [box(s*RX-RW/2, s*RX+RW/2, -RD/2, RD/2, BASE_T, BASE_T+RAIL_L) for s in (-1, 1)]
SCZ = BASE_T+11.                                                              # height of the screws that hold the rails
def rail_cut(m, s): return cut(m, hole(TAP/2, (s*(RX+RW/2+1), 0, SCZ), (s*(RX+RW/2-6.4), 0, SCZ)))
def base():
    w, d = RW/2+PLAY, RD/2+PLAY; o = [box(-RX, RX, -10, 10, 0, BASE_T)]+[box(s*RX-7, s*RX+7, -60, 60, 0, BASE_T) for s in (-1, 1)]+[box(s*RX-w-2.8, s*RX+w+2.8, -d-2.4, d+2.4, 0, BASE_T+SOCKET) for s in (-1, 1)]+[cyl(18, 0, BASE_T)]
    for s in (-1, 1):
        for y in (-1, 1): o.append(trimesh.convex.convex_hull(np.array([(s*RX+k, y*(d+2), z) for k in (-1.3, 1.3) for z in (BASE_T-.5, BASE_T+SOCKET-6)]+[(s*RX+k, y*34, BASE_T-.5) for k in (-1.3, 1.3)])))
    c = [box(s*RX-w, s*RX+w, -d, d, BASE_T, 99) for s in (-1, 1)]+[cyl(12, -1, 9)]+[drop(CLEAR/2, (s*(RX+w-1), 0, SCZ), (s*(RX+w+9), 0, SCZ)) for s in (-1, 1)]+[cyl(2.2, -1, 9, s*RX, y*53) for s in (-1, 1) for y in (-1, 1)]
    return cut(add(*o), *c)
def carriage(dz=0.):
    """tray for the bottle, box for the motor, two guides. Lowest place: dz = 0"""
    z1 = Z_TRAY; g = RW/2+RAIL_PLAY, RD/2+RAIL_PLAY; bx, by = MB[0]/2+PLAY, MB[1]/2+PLAY
    o = [box(-RX-g[0]-2.2, RX+g[0]+2.2, -9, 9, z1, z1+TRAY), cyl(25, z1, z1+TRAY), box(-bx-2, bx+2, -by-2, by+2, Z_FACE, z1+.5)]+[box(s*RX-g[0]-2.2, s*RX+g[0]+2.2, -g[1]-2.2, g[1]+2.2, z1-GUIDE+TRAY, z1+TRAY) for s in (-1, 1)]+[box(s*(bx+5.6)-4, s*(bx+5.6)+4, -4, 4, Z_FACE, z1+.5) for s in (-1, 1)]
    o += [trimesh.convex.convex_hull(np.array([(s*x, y, z) for y in (-1.3, 1.3) for x, z in ((bx+8, z1+.5), (RX-g[0]-1, z1+.5), (bx+8, z1-9), (RX-g[0]-1, z1-22))])) for s in (-1, 1)]
    c = [box(s*RX-g[0], s*RX+g[0], -g[1], g[1], 0, 400) for s in (-1, 1)]+[box(-bx, bx, -by, by, 0, z1-.5)]+[box(-4, 4, 0, 20, Z_FACE+MB[2]-1.5, z1-.5)]+[hole(TAP/2, (s*(bx+5.6), 0, Z_FACE-1), (s*(bx+5.6), 0, Z_FACE+7)) for s in (-1, 1)]+[cyl(2.2, z1-1, z1+9, x, y) for x in (-15, 15) for y in (-13, 13)]
    m = cut(add(*o), *c); m.apply_translation((0, 0, dz)); return m
def floor(dz=0.):
    bx, by = MB[0]/2+PLAY, MB[1]/2+PLAY; m = add(box(-bx-9.6, bx+9.6, -by-2.4, by+2.4, Z_THRUST, Z_FACE)); m = cut(m, cyl(SHAFT_D/2+.5, 0, 200), *[hole(CLEAR/2, (s*(bx+5.6), 0, 0), (s*(bx+5.6), 0, 200)) for s in (-1, 1)]); m.apply_translation((0, 0, dz)); return m
def motor(dz=0.): m = add(box(-6, 6, -5, 5, Z_FACE, Z_FACE+MB[2]), cyl(SHAFT_D/2, Z_FACE-SHAFT_L, Z_FACE+1)); m.apply_translation((0, 0, dz)); return m
def flat(m, up=None):
    m = m.copy(); 
    if up is not None: m.apply_transform(trimesh.geometry.align_vectors(up, [0, 0, 1]))
    m.apply_translation(-m.bounds[0]); return m
def printed():
    s, l = screw_print()[0], screw_print('long')[0]; [q.apply_translation(-q.bounds[0]) for q in (s, l)]; r = rails()[1]; r = rail_cut(r, 1); r = flat(r, [0, -1, 0]); c, _ = coupler()
    return dict(screw=s, screw_long_point=l, eye=flat(eye()), handle=flat(handle()), coupler=flat(c), rail=r, base=flat(base()), carriage=flat(carriage(), [0, 0, -1]), motor_floor=flat(floor()))
COUNT = dict(screw=2, screw_long_point=2, eye=1, handle=1, coupler=1, rail=2, base=1, carriage=1, motor_floor=1)
def check():
    """overlap in mm3 of every pair, along the whole way. Nothing may touch"""
    bad, n = [], 0; S, E, H = screw(), eye(), handle(); C, _ = coupler(); B = base(); R = [rail_cut(r, s) for r, s in zip(rails(), (-1, 1))]
    def t(a, b, x, y): nonlocal n; n += 1; v = both(x, y); bad.append((a, b, round(v, 1))) if v > .5 else None
    L_ = screw("long"); [t(n_, "long screw", q, L_) for n_, q in (("eye", E), ("handle", H), ("coupler", C), ("base", B))]; t("eye", "screw", E, S); t("handle", "screw", H, S); t("handle", "eye", H, E); t("base", "screw", B, S)
    for i, r in enumerate(R): t("rail", "base", r, B)
    for dz in np.linspace(0, WAY, 12):
        c, f, m, co, s = carriage(dz), floor(dz), motor(dz), C.copy(), S.copy(); co.apply_translation((0, 0, dz)); s.apply_translation((0, 0, dz)); k = f"at {dz:.0f}"
        t("coupler", "screw "+k, co, s); t("coupler", "motor "+k, co, m); t("motor", "carriage "+k, m, c); t("motor", "floor "+k, m, f); t("floor", "carriage "+k, f, c); t("coupler", "floor "+k, co, f); t("coupler", "base "+k, co, B); t("screw", "base "+k, s, B); t("carriage", "base "+k, c, B)
        for r in R: t("rail", "carriage "+k, r, c); t("rail", "coupler "+k, r, co)
        bt = cyl(44, Z_TRAY+TRAY+dz+.1, Z_TRAY+TRAY+dz+320); [t("bottle 88 mm", "rail "+k, bt, r) for r in R]
    return bad, n
if __name__ == "__main__":
    P = printed(); tot = 0; info = {}
    for k, m in P.items(): g = m.volume*RHO; tot += g*COUNT[k]; m.export(f"{HERE}/stl/{k}.stl"); info[k] = dict(grams=round(g, 1), how_many=COUNT[k], size=[round(float(v), 1) for v in m.extents]); print(f"{k:12} x{COUNT[k]} {g:5.1f} g  {np.round(m.extents,1)}  closed {m.is_watertight} pieces {len(m.split(only_watertight=False))}")
    print(f"all together {tot:.0f} g; rail {RAIL_L:.0f} mm; thrust at {Z_THRUST:.1f}, tray at {Z_TRAY:.1f}"); b, n = check(); print("pairs tried", n, "overlaps", b); json.dump(dict(parts=info, grams=round(tot, 1), overlaps=b, pairs=n), open(f"{HERE}/kit.json", "w"), indent=1)
