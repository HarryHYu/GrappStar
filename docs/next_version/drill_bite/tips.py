"""Three new ends for today's drill (last 40 mm), left and right, joined to the real drill of kedge/out38 so that hub, nut pocket, lock wire hole and thread run on unchanged.
c = thin core with the thread from the point on, d = two cutting lips (twist drill end), e = core cut short, with a hole for a steel wire that is wound into a double corkscrew. Plus the winding tool.
Run: python tips.py (seconds). Writes stl/, checks volume, one body, closed, same envelope as today, wall round the motor shaft."""
import os, math, ast, numpy as np, trimesh, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(HERE, "../../../kedge"); STL = os.path.join(HERE, "stl"); os.makedirs(STL, exist_ok=True)
from trimesh.transformations import rotation_matrix as RM
_want = {"m3_of", "tm_of", "revolve", "buttress_flight"}; _src = open(os.path.join(K, "kedge_v37.py")).read()
for n in ast.parse(_src).body:                                    # the project's own thread functions, not copied
    if isinstance(n, ast.FunctionDef) and n.name in _want: exec(compile(ast.Module([n], []), "kedge_v37.py", "exec"))
import json; P = json.load(open(os.path.join(K, "out38/parts.json")))["P"]
TIP, XT0, SPINE_END, CUT, PITCH, RF = P["POD_TIP"], P["POD_TIP"] - 14., P["SHAFT_END"] + .5, P["POD_TIP"] - 40., 12., 6.5
XE0 = P["POD_XS"] + 1.; XR = XE0 + P["D_NECK"]; hr, rc0 = P["HUB_D"] / 2, P["D_CORE0"] / 2
Z0 = XE0 + (XR - XE0) * math.acos(2 * (RF - .5 - rc0) / (hr - rc0) - 1) / math.pi + P["D_LAND"]            # start of today's thread: fixes its phase
def r_today(z): return rc0 + (3.0 - rc0) * (z - XR) / (XT0 - XR)
def core_fn(tab): s, d = zip(*tab); return lambda z: float(np.interp(TIP - z, s, d)) / 2 if TIP - z < 34 else (lambda t: (1 - t) * d[-1] / 2 + t * r_today(z))(min(1., (TIP - z - 34) / 5.8))
def body(r, z_end, r_end): zs = np.concatenate([np.linspace(CUT - 4, z_end, 140)]); return revolve([(0., CUT - 4)] + [(max(r(z), r_end), float(z)) for z in zs] + [(0., z_end)])
def flight(r, r_out, z1, left, start=0., land=.5, lead=10., z_from=None):
    n = math.floor((CUT - 6 - Z0) / PITCH) if z_from is None else (z_from - Z0) / PITCH; z0 = Z0 + n * PITCH; f = buttress_flight(z0, z1, PITCH, r, r_out, 45., lead, land, lefthand=left)
    a = 360 * n * (-1 if left else 1) + start; return f.rotate([0, 0, a % 360])
def lips(left, z_top, lift, r, k=2, n=180, a0=0.):
    """front of a twist drill: two ramps that fall away behind each edge faster than the drill moves forward"""
    h = -1 if left else 1; v, f = [], []; zb = z_top - lift - 1.5
    for i in range(n):
        a = 2 * math.pi * i / n; u = ((i + .5) * k / n) % 1.; z = z_top - lift * (1 - u); b = h * a + math.radians(a0)
        for q, zz in ((r, zb), (r, z), (.02, z), (.02, zb)): v.append((q * math.cos(b), q * math.sin(b), zz))
    for i in range(n):
        j = (i + 1) % n
        for q in range(4): p, s, p2, s2 = 4 * i + q, 4 * i + (q + 1) % 4, 4 * j + q, 4 * j + (q + 1) % 4; f += [[p, s, p2], [s, s2, p2]]
    m = trimesh.Trimesh(v, f); m.fix_normals(); m.invert() if m.volume < 0 else None; return m3_of(m)
def spine(): b = P["D_SPINE_BORE"] / 2 + .02; return revolve([(0., CUT - 2), (b, CUT - 2), (b, SPINE_END), (0., SPINE_END + b)], 72)
Z2X = RM(math.pi / 2, [0, 1, 0])
def old(left):
    m = trimesh.load(os.path.join(K, f"out38/drill_leg_{'L' if left else 'R'}_auger.stl")); m.apply_transform(np.linalg.inv(Z2X)); return m3_of(m)
def big(z0, z1): return m3.Manifold.cylinder(z1 - z0, 30).translate([0, 0, z0])
def join(new, left): return ((old(left) ^ big(0, CUT + .02)) + (new ^ big(CUT, TIP + 5))) - spine()
def tip_c(left):
    r = core_fn([(0, .8), (11, 3.2), (14.4, 4.9), (34, 4.9)]); ro = lambda z: min(RF, float(np.interp(TIP - z, [.8, 28], [1.2, RF]))); return join(body(r, TIP, .3) + flight(r, ro, TIP - .8, left), left)
def tip_d(left):
    top = TIP - 1.2; lift = 7.; r = core_fn([(0, 4.9), (34, 4.9)]); ro = lambda z: min(RF, float(np.interp(TIP - z, [1.5, 28], [2.9, RF])))
    zf = top - .3; turn = (zf - Z0) / PITCH * 360; h = -1 if left else 1                                     # angle at which today's thread arrives at the front: the first edge stands there
    b = body(r, top + .5, .1); c = m3.Manifold.cylinder(4.2, 1.1, .3, 48).translate([0, 0, TIP - 4.2])      # small middle point, 1.2 mm ahead of the edges
    f2 = flight(lambda z: 2.45 if z > top - 20 else r(z), ro, zf, left); s2 = flight(lambda z: 2.45, lambda z: ro(z) if z > top - 9 else max(2.5, ro(top - 9) - (top - 9 - z) * .5), zf, left, start=180., z_from=top - 13)
    keep = lips(left, top, lift, 7.2, a0=h * turn) + m3.Manifold.cylinder(top - lift - 1.4 - CUT + 5, 9, 9, 64).translate([0, 0, CUT - 5])                            # the thread's front follows the same ramps: nothing rubs behind an edge
    return join(((b + f2 + s2) ^ keep) + c, left)
HOLE_S, FRONT_S, WR = 11.7, 10.2, 4.0
def tip_e(left):
    r = core_fn([(0, 2.6), (FRONT_S, 2.6), (13., 4.9), (34, 4.9)]); ro = lambda z: min(RF, float(np.interp(TIP - z, [13.2, 28], [2.7, RF]))); b = body(r, TIP - FRONT_S, .3) + flight(r, ro, TIP - 13.2, left)
    return join(b, left) - m3.Manifold.cylinder(20, .6, .6, 32).translate([0, 0, -10]).rotate([0, 90, 0]).translate([0, 0, TIP - HOLE_S])
def wire(left, d=1.):
    """the bent wire, for the picture and for checking the envelope"""
    h = -1 if left else 1; pts = []; z0 = TIP - HOLE_S
    leg = lambda s: [(s * x, 0, z0) for x in np.linspace(.0, WR, 9)] + [(s * WR * math.cos(h * t), s * WR * math.sin(h * t), z0 + 12 * t / 2 / math.pi) for t in np.linspace(.05, 2 * math.pi * (HOLE_S - .5) / 12, 60)]
    out = m3.Manifold()
    for s in (1, -1):
        q = leg(s)
        for a, b in zip(q[:-1], q[1:]): out = out + m3.Manifold.hull_points([(p[0] + d / 2 * x, p[1] + d / 2 * y, p[2] + d / 2 * w) for p in (a, b) for x, y, w in SPH])
    return out
SPH = [(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) for a in np.arange(0, 2 * math.pi, math.pi / 5) for b in (-1.57, -.8, 0, .8, 1.57)]
def tool(left):
    """winding tool: stands on the drill's front, two spiral grooves for the two ends of the wire, then it is screwed out forward"""
    rod = m3.Manifold.cylinder(26, 3.75, 3.75, 96).translate([0, 0, TIP - HOLE_S + .1]) + m3.Manifold.cylinder(14, 7, 7, 6).translate([0, 0, TIP + 11]); w = wire(left, 1.25)
    seat = m3.Manifold.cylinder(3.0, 2.2, 1.5, 48).translate([0, 0, TIP - HOLE_S]); ext_ = w + w.rotate([0, 0, 0]); return rod - ext_ - seat - m3.Manifold.cylinder(1.6, 5, 5, 48).translate([0, 0, TIP - HOLE_S + .1 - 1.6])
def back(man):
    """STL joins points that round to the same number and can open a seam: take the finest simplification that reads back closed"""
    import io
    for t in (.004, .008, .012, .016, .02, .03, .04):
        m = tm_of(man.simplify(t)); q = trimesh.load(io.BytesIO(m.export(file_type="stl")), file_type="stl")
        if q.is_watertight and q.is_winding_consistent: return q
    return q
if __name__ == "__main__":
    rep = {}
    for nm, fn in (("c_thin_core", tip_c), ("d_cutting_lips", tip_d), ("e_wire_hole", tip_e), ("e_winding_tool", tool)):
        for left in (False, True):
            man = fn(left); m = back(man); f = f"{nm}_{'left' if left else 'right'}.stl"; m.export(os.path.join(STL, f)); q = trimesh.load(os.path.join(STL, f))
            r = float(np.hypot(q.vertices[:, 0], q.vertices[:, 1])[q.vertices[:, 2] > CUT].max()); print(f"{f:28s} closed {q.is_watertight} bodies {q.body_count} {q.volume*1.24e-3:.1f} g, z {q.bounds[0][2]:.1f} to {q.bounds[1][2]:.2f} (today to {TIP}), widest radius in the new part {r:.2f}")
            if "tool" not in f:
                o = back(old(left)); a = trimesh.boolean.intersection([q, o], engine="manifold").slice_plane([0, 0, CUT - .5], [0, 0, -1], cap=True); b = o.slice_plane([0, 0, CUT - .5], [0, 0, -1], cap=True); assert abs(a.volume / b.volume - 1) < 2e-3, "upper part changed"
                sh = tm_of(m3.Manifold.cylinder(SPINE_END - 40, 1.42, 1.42, 48).translate([0, 0, 40])); x = trimesh.boolean.intersection([q, sh], engine="manifold"); assert len(x.faces) == 0 or abs(x.volume) < .5, "shaft hits plastic"
                assert q.is_watertight and q.body_count == 1 and q.bounds[1][2] <= TIP + .01 and r <= 6.56
    for left in (False, True):
        w = tm_of(wire(left)); print("wire", "left" if left else "right", "tip at", round(w.bounds[1][2], 2), "radius", round(float(np.hypot(w.vertices[:, 0], w.vertices[:, 1]).max()), 2), "length mm", round(w.volume / .785)); w.export(os.path.join(STL, f"e_wire_shape_only_to_look_{'left' if left else 'right'}.stl"))
        x = trimesh.boolean.intersection([w, trimesh.load(os.path.join(STL, f"e_wire_hole_{'left' if left else 'right'}.stl"))], engine="manifold"); print("   wire against drill, mm3:", round(abs(x.volume), 3) if len(x.faces) else 0)
