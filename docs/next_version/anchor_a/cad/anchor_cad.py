"""One piece scoop anchor with a roll hoop. All sizes in mm. Run: python anchor_cad.py  -> STL files in ../stl, masses, resting poses.
Axes of the assembled anchor: x to the rover (pull), z up, y sideways. The hinge of the sums (rear end of the shank line) is the origin.
Shank line = x axis. The fluke hangs down by BETA and its point looks to the rover."""
import numpy as np, trimesh, math, sys, json, os
from dataclasses import dataclass, asdict
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
RHO_CF, RHO_PLA, RHO_ST = 1.2e-3, 1.24e-3, 7.85e-3      # g/mm3: carbon nylon and PLA (makers' typical values), steel

@dataclass
class P:
    name: str = "scoop"
    L: float = 120; root: float = 140; tipw: float = 26; t: float = 2.2; beta: float = 32; aft: float = 10     # fluke
    S: float = 180; st: float = 5.0; sh: float = 13                                                         # shank: length, thickness, height
    hoop_h: float = 95; hoop_w: float = 128; hoop_b: float = 5; hoop_t: float = 4; hoop_q: float = 1.5     # hoop height above the fluke, width, bar, peak (1 = roof, 2 = round)
    steel: float = 3.0; steel_w: float = 18; steel_l: float = 80; bend: float = 0; bend_l: float = 18; eye_g: float = 0; padw: float = 16; padt: float = 7.0

def ext(poly, h): return trimesh.creation.extrude_polygon(poly, h)
def cyl(r, h, at, n=40): m = trimesh.creation.cylinder(r, h, sections=n); m.apply_translation(at); return m
def sub(a, *b): return trimesh.boolean.difference([a, *b], engine="manifold")
def uni(*a): return trimesh.boolean.union(list(a), engine="manifold")

def fluke_poly(p):
    """seen from above, u along the fluke (0 = hinge, + to the point), v sideways"""
    return Polygon([(-p.aft, -p.root/2), (p.L*.18, -p.root/2), (p.L-18, -p.tipw/2), (p.L-6, -5), (p.L-6, 5), (p.L-18, p.tipw/2), (p.L*.18, p.root/2), (-p.aft, p.root/2)])
HOLES = lambda p: [(8, -4.5), (8, 4.5), (52, -4.5), (52, 4.5)]                 # screws through the fluke into the shank foot
TIPH = lambda p: [(p.L-24, 0), (p.L-37, 0)]
def fluke(p):
    pl = fluke_poly(p); m = ext(pl, p.t)
    # two stiff ribs on the lower side of the print = upper side of the fluke is flat; ribs stand on top here, run along the pull
    ribs = [ext(Polygon([(0, v-1.2), (p.L*.62, v*.62-1.2), (p.L*.62, v*.62+1.2), (0, v+1.2)]), p.t + 5) for v in (-p.root*.30, p.root*.30)]
    rear = ext(box(-p.aft, -p.root/2, -p.aft+2.4, p.root/2), p.t + 5)
    pads = [ext(box(-p.aft, s*p.hoop_w/2-7, 6, s*p.hoop_w/2+7).intersection(pl.buffer(0)), p.t+1.8) for s in (-1, 1)]
    m = uni(m, *ribs, rear, *pads)
    cut = [cyl(1.7, 30, (u, v, 0)) for u, v in HOLES(p) + [(q, s*p.hoop_w/2) for q in (0,) for s in (-1, 1)]] + [cyl(1.25, 30, (u, v, 0)) for u, v in TIPH(p)]
    return sub(m, *cut)
def steel_tip(p):
    """flat steel under the fluke, pointed, last bend_l mm bent down by bend degrees"""
    w = p.steel_w; q = Polygon([(p.L-p.steel_l, -w/2), (p.L-14, -w/2), (p.L+4, -.8), (p.L+4, .8), (p.L-14, w/2), (p.L-p.steel_l, w/2)])
    m = sub(ext(q, p.steel), *[cyl(1.6, 20, (u, v, 0)) for u, v in TIPH(p)])
    if p.bend:
        x0 = p.L+4-p.bend_l; a = m.slice_plane([x0, 0, 0], [-1, 0, 0], cap=True); b = m.slice_plane([x0, 0, 0], [1, 0, 0], cap=True)
        b.apply_transform(trimesh.transformations.rotation_matrix(math.radians(p.bend), [0, 1, 0], [x0, 0, p.steel])); m = uni(a, b)
    return m
def shank(p):
    """side view in x,z: straight arm + foot that lies on the fluke"""
    b = math.radians(p.beta); e = np.array([math.cos(b), -math.sin(b)]); n = np.array([math.sin(b), math.cos(b)])
    f = lambda u, h: tuple(u*e + h*n)
    foot = Polygon([f(-2, 0), f(62, 0), f(62, p.padt), f(-2, p.padt)])
    arm = Polygon([f(-2, 0), f(34, 0), f(40, p.padt), (62, -p.sh*.35), (p.S-14, -p.sh*.30), (p.S, -4.5), (p.S, 4.5), (p.S-14, p.sh*.35), (58, p.sh*.55), (0, p.sh*.75), f(-2, p.padt+4)]).buffer(0)
    web = Polygon([f(38, p.padt-.5), f(60, p.padt-.5), (72, -p.sh*.35), (58, -p.sh*.30)]).buffer(1.0)
    body = unary_union([arm, web]).buffer(.01); a = ext(body, p.st); a.apply_translation([0, 0, -p.st/2])
    ft = ext(foot, p.padw); ft.apply_translation([0, 0, -p.padw/2]); m = uni(a, ft)
    eye = cyl(1.6, 40, (p.S-7, 0, 0)); cuts = [eye]
    for u, v in HOLES(p):                             # brass inserts 4.0 mm hole 6 deep from the fluke side
        c = trimesh.creation.cylinder(2.0, 12.6, sections=32); R = np.eye(4); R[:3, 2] = [n[0], n[1], 0]; R[:3, 0] = [e[0], e[1], 0]; R[:3, 1] = np.cross(R[:3, 2], R[:3, 0])
        q = u*e; R[:3, 3] = [q[0], q[1], v]; c.apply_transform(R); cuts.append(c)
    return sub(m, *cuts)                              # printed lying on its side: x, height, thickness
def hoop(p):
    """flat arch, printed lying down: y sideways, h up. The feet stand on the fluke with an insert hole from below"""
    W = p.hoop_w/2; ys = np.linspace(W, -W, 61); mid = [(v, 14 + (p.hoop_h-14)*(1-abs(v/W)**p.hoop_q)) for v in ys]
    ln = LineString([(W, 0)] + mid + [(-W, 0)]); poly = ln.buffer(p.hoop_t/2, cap_style=2, join_style=1); feet = [box(s*W-4.2, 0, s*W+4.2, 9) for s in (-1, 1)]
    m = uni(ext(poly, p.hoop_b), *[ext(f, 8.4) for f in feet])
    cut = []
    for s in (-1, 1):
        c = trimesh.creation.cylinder(2.0, 13, sections=32); c.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0])); c.apply_translation([s*W, 0, 4.2]); cut.append(c)
    return sub(m, *cut)

def assemble(p):
    b = math.radians(p.beta); e = np.array([math.cos(b), 0, -math.sin(b)]); n = np.array([math.sin(b), 0, math.cos(b)]); y = np.array([0, 1., 0])
    T = lambda X, Y, Z, o: np.array([[X[0], Y[0], Z[0], o[0]], [X[1], Y[1], Z[1], o[1]], [X[2], Y[2], Z[2], o[2]], [0, 0, 0, 1.]])
    o = {}
    f = fluke(p); f.apply_transform(np.diag([1, 1, -1, 1.])); f.fix_normals(); f.apply_transform(T(e, y, n, (0, 0, 0))); o["fluke"] = (f, RHO_CF)    # ribs look down
    s = steel_tip(p); s.apply_transform(T(e, y, n, tuple(-n*(p.t+p.steel)))); o["steel nose"] = (s, RHO_ST)
    k = shank(p); k.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])); o["shank"] = (k, RHO_CF)
    h = hoop(p); h.apply_transform(T(y, n, np.cross(y, n), tuple(-4.2*np.cross(y, n)))); o["hoop"] = (h, RHO_CF)
    if p.eye_g:
        w = p.eye_g/RHO_ST/20/2; c = [ext(box(p.S-28, -6, p.S-8, 6), w/12) for _ in (0, 1)]             # two steel strips beside the eye end
        for q, y0 in zip(c, (p.st/2, -p.st/2-w/12)): q.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])); q.apply_translation([0, y0+(w/12), 0])
        o["eye weight"] = (trimesh.util.concatenate(c), RHO_ST)
    return o
def screws(p): return 4*(.62+.35) + 2*(.62+.35) + 2*.55                       # g: M3x8 steel .62, brass insert .35, short tip screws
def mass(o, p):
    d = {k: float(m.volume)*r for k, (m, r) in o.items()}; d["screws, inserts"] = screws(p); return d
def cog(o):
    M = [(m.volume*r, m.center_mass) for m, r in o.values()]; w = sum(q[0] for q in M); return sum(q[0]*q[1] for q in M)/w
def poses(o):
    """every face of the convex hull on which it can lie still on flat ground: is the point down and is it the right way up?"""
    h = trimesh.util.concatenate([m for m, _ in o.values()]).convex_hull; c = cog(o); T, pr = trimesh.poses.compute_stable_poses(h, center_mass=c, sigma=0, threshold=.005)
    r = []
    for t, q in zip(T, pr):
        up = (t[:3, :3] @ [0, 0, 1])[2]; r.append((round(float(q), 3), round(float(np.degrees(np.arccos(np.clip(up, -1, 1)))), 0)))
    return r
def head(kind, **k):
    d = dict(wide=dict(name="wide", L=132, aft=12, root=220, tipw=30, beta=37, S=235, st=5, hoop_w=200, hoop_h=115, eye_g=16),
             firm=dict(name="firm", L=115, aft=10, root=127, tipw=22, beta=35, S=315, st=5, eye_g=12, hoop_w=112, hoop_h=80, steel_w=16, steel_l=74))[kind]; d.update(k); return P(**d)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl"); os.makedirs(out, exist_ok=True); info = {}
    for h in ("wide", "firm"):
        p = head(h); o = assemble(p); m = mass(o, p)
        flat = dict(fluke=fluke(p), shank=shank(p), hoop=hoop(p), nose_template=steel_tip(p))
        if h == "firm": flat["shank"].apply_transform(trimesh.transformations.rotation_matrix(math.radians(45), [0, 0, 1]))      # longer than the bed, so diagonal
        for k, q in flat.items():
            q.apply_translation(-q.bounds[0]); assert q.is_watertight and q.extents[0] <= 254 and q.extents[1] <= 254, (h, k, q.extents); q.export(f"{out}/{h}_{k}.stl")
        info[h] = dict(grams={k: round(v, 1) for k, v in m.items()}, total=round(sum(m.values()), 1), fluke_cm2=round(fluke_poly(p).area/100, 1), size_mm=[round(float(v)) for v in trimesh.util.concatenate([q for q, _ in o.values()]).extents])
    json.dump(info, open(f"{out}/masses_anchor.json", "w"), indent=1); print(json.dumps(info, indent=1))
