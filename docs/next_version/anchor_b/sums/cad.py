"""Parametric drawing of the fork dart (mm). x from the points to the tail, prongs side by side along y. Writes ../stl/*.stl, mass.json, prints weights and collisions.
Run: python cad.py (seconds)"""
import os, json, math, itertools, numpy as np, trimesh
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); STL = os.path.join(HERE, "../stl"); os.makedirs(STL, exist_ok=True)
P = dict(D=16., core=6., rod=4., spike=12., Lt=95., L=170., gap=30., pitch=12., lift=8., body_x=196., body_len=70., bw=48., bh=17., wall=.8, ring_d=88., ring_c=24.)
RHO = dict(steel=7.85e-3, ppa=1.20e-3, petg=1.27e-3)
def T(m, *v): m = m.copy(); m.apply_translation(v); return m
def cyl(d, x0, x1, y=0, z=0, n=48):
    m = trimesh.creation.cylinder(radius=d / 2, height=x1 - x0, sections=n); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0])); return T(m, (x0 + x1) / 2, y, z)
def ext(poly, x0, x1):
    """polygon given in (y, z), pulled along x"""
    m = trimesh.creation.extrude_polygon(poly, x1 - x0); M = np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); m.apply_transform(M); return m
def bx(x0, x1, y0, y1, z0, z1): return trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
U = lambda *a: trimesh.boolean.union(list(a), engine="manifold")
def D(a, *b): return trimesh.boolean.difference([a, *b], engine="manifold")
def rx(m, deg, y=0, z=0): m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0], [0, y, z])); return m
def cone(r0, r1, x0, x1, n=48):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = [[x, r * math.cos(t), r * math.sin(t)] for x, r in ((x0, r0), (x1, r1)) for t in a] + [[x0, 0, 0], [x1, 0, 0]]; f = []
    for i in range(n): j = (i + 1) % n; f += [[i, i + n, j], [j, i + n, j + n], [2 * n, i, j], [2 * n + 1, j + n, i + n]]
    m = trimesh.Trimesh(v, f); m.fix_normals(); return m
def flight(hand, x0, x1, ri, ro, pitch, t_in=2.4, t_out=1.2, n=36):
    N = int((x1 - x0) / pitch * n); v = []; f = []
    for i in range(N + 1):
        a = 2 * math.pi * i / n * hand; x = x0 + i * pitch / n; e = min(1, i / (n * .9), (N - i) / (n * .3)); r = ri + .3 + (ro - ri - .3) * max(.02, e)      # the outside grows over the first turn
        for r_, h in ((ri - .5, -t_in / 2), (r, -t_out / 2), (r, t_out / 2), (ri - .5, t_in / 2)): v.append([x + h, r_ * math.cos(a), r_ * math.sin(a)])
        if i:
            for k in range(4): p, q = 4 * (i - 1) + k, 4 * (i - 1) + (k + 1) % 4; f += [[p, q, p + 4], [q, q + 4, p + 4]]
    f += [[0, 2, 1], [0, 3, 2]]; b = 4 * N; f += [[b, b + 1, b + 2], [b, b + 2, b + 3]]; m = trimesh.Trimesh(v, f); m.fix_normals()
    if m.volume < 0: m.invert()
    return m
def gear(z=30, m=1., back=.25):
    rp, ro, rr = z * m / 2, z * m / 2 + .9 * m, z * m / 2 - 1.2 * m; pts = []; hw = math.pi * m / 4 - back / 2; t = math.tan(math.radians(20))
    for i in range(z):
        a = 2 * math.pi * i / z
        for r, s in ((rr, -1), (ro, -1), (ro, 1), (rr, 1)): w = hw - (r - rp) * t; pts.append((r * math.cos(a + s * w / r), r * math.sin(a + s * w / r)))
    return Polygon(pts).buffer(0)
def cam(hand, x0, base, lift, ri=4.0, ro=8.5, k=3, n=180):
    a = [2 * math.pi * i / n for i in range(n)]; h = []
    for i in range(n): u = (i * k / n) % 1.; h.append(base + lift * min(1, u / .86) if u < .9 else base)
    v = []; f = []
    for i in range(n):
        for r, x in ((ri, x0), (ro, x0), (ro, x0 + h[i]), (ri, x0 + h[i])): v.append([x, hand * r * math.cos(a[i]), r * math.sin(a[i])])
    for i in range(n):
        j = (i + 1) % n
        for q in range(4): p, s = 4 * i + q, 4 * i + (q + 1) % 4; p2, s2 = 4 * j + q, 4 * j + (q + 1) % 4; f += [[p, s, p2], [s, s2, p2]]
    m = trimesh.Trimesh(v, f); m.fix_normals()
    if m.volume < 0: m.invert()
    return m, h
def save(m, path):
    """STL keeps 32 bit numbers: join points closer than 0.01 mm first, so that the file stays closed; read it back and check"""
    import manifold3d as mf
    q = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))).simplify(.01).to_mesh(); trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts).export(path)
    b = trimesh.load(path); assert b.is_watertight and abs(b.volume / m.volume - 1) < .01, path
def build(p=P):
    g = p["gap"] / 2; parts = {}; xb = p["body_x"]; xe = xb + p["body_len"]
    x_g = p["L"] + 9; x_c = x_g + 3                                             # gear, cam
    for s, nm in ((1, "right"), (-1, "left")):
        y = s * g; hand = s
        rod = U(cone(.4, p["rod"] / 2, 0, 8), cyl(p["rod"], 7.99, xb + 24)); parts[f"rod_{nm}"] = (T(rod, 0, y, 0), "steel", "screw_" + nm)
        sl = U(cone(p["rod"] / 2 + .4, p["core"] / 2, 6, 12), cyl(p["core"], 11.99, p["L"] - .5), flight(hand, p["spike"], p["spike"] + p["Lt"], p["core"] / 2, p["D"] / 2, p["pitch"]))
        sl = D(sl, cyl(p["rod"] + .1, 2, p["L"] + 1)); parts[f"thread_{nm}"] = (T(sl, 0, y, 0), "ppa", "screw_" + nm)
        G = gear(); G = affinity.rotate(G, 0 if s > 0 else 180 / 30, origin=(0, 0)); G = G.difference(unary_union([Point(10.6 * math.cos(q), 10.6 * math.sin(q)).buffer(2.0) for q in np.arange(6) * math.pi / 3]))
        cm, h = cam(hand, x_c - .01, 1.0, p["lift"]); wheel = D(U(ext(G, x_g, x_c), cyl(9.2, x_c - .5, x_c + 9.0), cm), cyl(p["rod"] + .1, x_g - 1, x_c + 20)); parts[f"gear_cam_{nm}"] = (T(wheel, 0, y, 0), "ppa", "screw_" + nm)
        cp = D(cyl(8.4, xb + 6, xb + 33), cyl(p["rod"] + .3, xb + 5, xb + 25), cyl(3.05, xb + 24, xb + 34)); parts[f"coupler_{nm}"] = (T(cp, 0, y, 0), "ppa", "coup_" + nm)
        mot = U(bx(xb + 34, xb + 34 + 9.5, y - 6, y + 6, -5, 5), cyl(10, xb + 43.4, xb + 58.5, y, 0), cyl(3, xb + 25.5, xb + 34.1, y, 0)); parts[f"motor_{nm}"] = (mot, "bought", "body")
    ch = ext(unary_union([Point(g, 0).buffer(6), Point(-g, 0).buffer(6), box(-g, -5, g, 5)]), p["L"], p["L"] + 8)
    ch = D(ch, cyl(p["rod"] + .3, p["L"] - 1, p["L"] + 9, g), cyl(p["rod"] + .3, p["L"] - 1, p["L"] + 9, -g), cyl(9, p["L"] + 2, p["L"] + 9), bx(p["L"] + 4.8, p["L"] + 6.2, -1.2, 1.2, -6, 6))
    ch = U(ch, *[cyl(4, p["L"] + 3, xb, 0, z) for z in (11, -11)], *[bx(p["L"], p["L"] + 8, -3.5, 3.5, min(z, 4 * z / 11), max(z, 4 * z / 11) ) for z in (11, -11)]); parts["cross_plate"] = (ch, "ppa", "plate")
    w, hh, t = p["bw"], p["bh"], p["wall"]; r = 4
    outl = box(-w / 2 + r, -hh / 2 + r, w / 2 - r, hh / 2 - r).buffer(r); shell = D(ext(outl, xb, xe), ext(outl.buffer(-t), xb + 2, xe - t))
    holes = [cyl(9.0, xb - 1, xb + 3, s * g) for s in (1, -1)]; shell = D(shell, *holes)
    ribs = [D(bx(xb + 43.7, xb + 45.2, s * g - 9 if s < 0 else s * g - 8, s * g + 8 if s < 0 else s * g + 9, -hh / 2 + .5, hh / 2 - .5), cyl(10.3, xb + 40, xb + 50, s * g)) for s in (1, -1)]
    fing = []                                                                  # one finger for each cam, standing outside on the ring of the ramp
    for s in (1, -1): f = bx(x_c + 1.3, xb + .5, s * g - 1.0, s * g + 1.0, 5.2, 8.2); fing.append(f)
    ears = [U(cyl(6.5, xb, xb + 5, 0, z), bx(xb, xb + 5, -3.2, 3.2, min(z, 7 * z / 11), max(z, 7 * z / 11))) for z in (11, -11)]      # the blow lands here, on the two posts of the cross plate, not on the fingers
    ears = [D(e, bx(xb + 2, xb + 6, -9, 9, -7.7, 7.7)) for e in ears]
    body = U(shell, *ribs, *fing, *ears); parts["body"] = (body, "petg", "body")
    R1 = p["ring_d"] / 2; ring = ext(Point(0, 0).buffer(R1, 48).difference(Point(0, 0).buffer(R1 - .5, 48)), xe - p["ring_c"] + 10, xe + 10); st = []
    for (y0, z0, y1, z1) in ((w / 2 - .5, 0, R1 - .3, 0), (-w / 2 + .5, 0, -R1 + .3, 0), (0, hh / 2 - .5, 0, R1 - .3), (0, -hh / 2 + .5, 0, -R1 + .3)):
        st.append(bx(xe - 14, xe + 6 if y0 else xe, min(y0, y1) - (.4 if not y0 else 0), max(y0, y1) + (.4 if not y0 else 0), min(z0, z1) - (.4 if y0 else 0), max(z0, z1) + (.4 if y0 else 0)))
    parts["tail_ring"] = (D(U(ring, *st), ext(outl.buffer(.1), xe - 40, xe + .1)), "petg", "body")
    parts["battery"] = (bx(xb + 28, xb + 66, -6.8, 6.8, -7, -.8), "bought", "body"); parts["boards"] = (bx(xb + 27, xb + 49, -6.8, 6.8, .2, 7), "bought", "body")
    return parts, h
BOUGHT = {"motor_right": 10., "motor_left": 10., "battery": 9.0, "boards": 7.5}   # D shop pages for N20 (about 10 g); G for the rest: 1S 300 mAh cell; computer 3, motor board 1.5, tilt chip 1.5, resistor, aerial 1.5
EXTRA = [("wires, solder, switch", 4., 235), ("2 springs, line knot, tape, glue, 4 collars and pins", 5., 180), ("4 small screws", 1.2, 235)]
def masses(parts):
    rows = []; 
    for n, (m, mat, _) in parts.items(): rows.append((n, BOUGHT[n] if mat == "bought" else m.volume * RHO[mat], m.center_mass[0], m))
    M = sum(r[1] for r in rows) + sum(e[1] for e in EXTRA); xc = (sum(r[1] * r[2] for r in rows) + sum(e[1] * e[2] for e in EXTRA)) / M
    I = sum(r[1] * (r[3].moment_inertia[1, 1] / r[3].volume + (r[2] - xc) ** 2) for r in rows) + sum(e[1] * (e[2] - xc) ** 2 for e in EXTRA); return rows, M, xc, I
def lift_at(h, ang, hand):
    """height of the ramp under the finger when the screw has turned ang (degrees, in the drilling sense)"""
    n = len(h); c = round((90 * 1.0 - ang) / 360 * n); return max(h[(c + k) % n] for k in range(-5, 6))
def pose(parts, h, ang, g):
    out = {}; lift = lift_at(h, ang, 1) - 1.0 
    for n, (m, mat, grp) in parts.items():
        if grp == "screw_right": m = rx(m, ang, g)
        elif grp == "screw_left": m = rx(m, -ang, -g)
        elif grp in ("body", "coup_right", "coup_left"): m = T(m, lift, 0, 0)
        out[n] = m
    return out, lift
def collisions(parts, h, g, angs):
    bad = {}; lifts = []
    for a in angs:
        q, l = pose(parts, h, a, g); lifts.append(l)
        for i, j in itertools.combinations(q, 2):
            if (q[i].bounds[0] > q[j].bounds[1] - .001).any() or (q[j].bounds[0] > q[i].bounds[1] - .001).any(): continue
            c = trimesh.boolean.intersection([q[i], q[j]], engine="manifold"); v = abs(c.volume) if len(c.faces) else 0
            if v > .05: bad[i, j] = max(bad.get((i, j), 0), v)
    return bad, lifts
if __name__ == "__main__":
    parts, h = build(); rows, M, xc, I = masses(parts)
    for n, g_, x, m in rows: print(f"{n:16s} {g_:6.1f} g  at {x:5.0f} mm  watertight {m.is_watertight}  size {np.round(m.extents, 1)}")
    for e in EXTRA: print(f"{e[0]:52s} {e[1]:.1f} g")
    ham = sum(r[1] for r in rows if parts[r[0]][2] in ("body",)) + 5; print(f"TOTAL {M:.1f} g, balance point {xc:.0f} mm from the points, I {I/1e9:.2e} kg m2, sliding part (hammer) {ham:.0f} g")
    json.dump(dict(m=M / 1e3, I=I / 1e9, xcg=xc / 1e3, hammer=ham / 1e3, rows=[(r[0], round(r[1], 1)) for r in rows] + [(e[0], e[1]) for e in EXTRA]), open(os.path.join(HERE, "mass.json"), "w"), indent=1)
    for n, (m, mat, _) in parts.items():
        if mat in ("ppa", "petg"): save(m, os.path.join(STL, n + ".stl"))
    hexa = ext(Polygon([(3.55 * math.cos(math.radians(60 * i)), 3.55 * math.sin(math.radians(60 * i))) for i in range(6)]), 180, 205)     # test screws without a rod: 8 mm core, 6-sided end for a hand drill
    for s_, nm in ((1, "right"), (-1, "left")): save(U(cone(.6, 4, 0, 12), cyl(8, 11.99, 181), flight(s_, 12, 107, 4, 8, 12.), hexa), os.path.join(STL, f"test_screw_{nm}.stl"))
    trimesh.util.concatenate([v[0] for v in parts.values()]).export(os.path.join(STL, "whole_dart.stl"))
    bad, lifts = collisions(parts, h, P["gap"] / 2, -np.arange(0, 120, 6)); print("lift of the body while turning, mm:", np.round(lifts, 1)); assert parts["cross_plate"][0].body_count == 1 and parts["body"][0].body_count == 1; print("collisions (mm3):", {k: round(v, 1) for k, v in bad.items()} or "none")
