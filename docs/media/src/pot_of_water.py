"""The stills "pot_of_water" (docs/media/pot_of_water.jpg wide, pot_of_water_tall.jpg): the float test of
docs/next_version/faster_print/good_piece/GOOD_PIECE.pdf. A glass bowl of water on a kitchen table: a thick stick and a long screw
lie on the bottom, a second long screw of the same shape floats.
    python pot_of_water.py OUT.png W H SAMPLES [key=value ...]        needs what farm.sh sets up
Shapes: the printed files (anchor_tests/stl), the words in the thick end left out. How deep it floats is calculated from
faults.json (weight of the nearly hollow piece against water), how it leans (6 degrees, head lower) and the rest are drawn.
Nothing here has been tried. Metres."""
import os, sys, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, trimesh
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
from gs_models import mesh, obj

REPO = D.REPO
OPT = dict(a.split("=", 1) for a in sys.argv[5:])
def o(k, d): v = OPT.get(k); return d if v is None else tuple(float(x) for x in v.split(",")) if isinstance(d, tuple) else type(d)(v)

RI, T_, HIGH, ROUND = 0.118, 0.0045, 0.110, 0.011                 # the bowl: inner radius, wall, height inside, radius of the lower corner
LEVEL = 0.074                                                     # water over the inside of the floor
DENSITY = json.load(open(os.path.join(REPO, "docs/next_version/faster_print/good_piece/faults.json")))["water"]["long_screw"]["hollow"]
TILT = math.radians(6.0)


def piece(name):
    """the printed mesh, lying along +x (head at -x), metres, middle at 0; the words in the head end pressed flat"""
    m = trimesh.load(os.path.join(REPO, "docs/next_version/anchor_tests/stl", name + ".stl")); v = np.array(m.vertices, float); f = np.array(m.faces)
    r = np.hypot(v[:, 0], v[:, 1]); head = r[v[:, 2] < 2].max()
    v[(np.abs(v[:, 2] - 0.6) < 0.2) & (r < head - 1.0), 2] = 0.0
    q = np.c_[v[:, 2] - v[:, 2].max() / 2, v[:, 1], -v[:, 0]] / 1000.0
    return q, f


def turn(v, roll, pitch, yaw):
    def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return v @ (rz(yaw) @ ry(pitch) @ rx(roll)).T


def below(v, f, zw):
    """volume of the closed mesh under the height zw: every triangle cut at zw, then (mean height - zw) times its area seen from above"""
    t = v[f]; d = t[:, :, 2] - zw; full = (d <= 0).all(1); cut = ~full & (d <= 0).any(1)
    def part(t): return float(((t[:, :, 2].mean(1) - zw) * 0.5 * ((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1]))).sum())
    total = part(t[full])
    for tri, dd in zip(t[cut], d[cut]):
        poly = []
        for i in range(3):
            j = (i + 1) % 3
            if dd[i] <= 0: poly.append(tri[i])
            if (dd[i] <= 0) != (dd[j] <= 0): poly.append(tri[i] + (tri[j] - tri[i]) * dd[i] / (dd[i] - dd[j]))
        total += part(np.array([[poly[0], poly[k], poly[k + 1]] for k in range(1, len(poly) - 1)]))
    return total


def floating(v, f):
    """the height to move the piece so that DENSITY of its volume is under the water"""
    whole = below(v, f, v[:, 2].max() + 0.001); lo, hi = v[:, 2].min(), v[:, 2].max()
    for _ in range(40):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if below(v, f, mid) < DENSITY * whole else (lo, mid)
    print("floating: %.0f %% of %.1f cm3 under water, lowest point %.1f mm under, highest %.1f mm over" % (100 * DENSITY, whole * 1e6, (lo - v[:, 2].min()) * 1000, (v[:, 2].max() - lo) * 1000), flush=True)
    return LEVEL - lo


def see_through(name, ior, col=(1, 1, 1, 1), rough=0.0):
    """clear glass or water; for shadow rays nearly not there, so that the floor of the bowl is lit"""
    n = N(name); g = n.node("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = ior; g.inputs["Color"].default_value = col; g.inputs["Roughness"].default_value = rough
    t = n.node("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (0.95, 0.97, 0.97, 1); lp = n.node("ShaderNodeLightPath"); m = n.node("ShaderNodeMixShader")
    n.nt.links.new(lp.outputs["Is Shadow Ray"], m.inputs[0]); n.nt.links.new(g.outputs[0], m.inputs[1]); n.nt.links.new(t.outputs[0], m.inputs[2]); return n.finish(m)


def revolved(name, prof, mats, seg=360):
    """prof: list of (radius, height, material of the band that begins here)"""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); m = len(prof)
    V = np.vstack([np.c_[r * np.cos(a), r * np.sin(a), np.full(seg, z)] for r, z, _ in prof]); F, k = [], []
    for i in range(m - 1):
        for j in range(seg): F.append([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg]); k.append(prof[i][2])
    me = mesh(name, V, F, mats[0], smooth=50)
    for x in mats[1:]: me.materials.append(x)
    me.polygons.foreach_set("material_index", np.array(k, np.int32)); me.update(); return obj(name, me, "ENV")


def inner(z0=0.0):
    """the inside of the bowl from the middle of the floor up to the water"""
    p = [(0.0001, 0.0), (RI * 0.45, 0.0), (RI - ROUND, 0.0)]
    p += [(RI - ROUND + ROUND * math.sin(t), ROUND - ROUND * math.cos(t)) for t in np.linspace(0.08, math.pi / 2, 24)]
    return p


def bowl(wet_piece):
    glass = see_through("glass", 1.50, (0.985, 0.995, 0.99, 1)); wet = see_through("glass_water", 1.50 / 1.333); water = see_through("water", 1.333, (0.975, 0.99, 0.99, 1))
    mats = [glass, wet]
    wetp = [(r, z, 1) for r, z in inner()] + [(RI, z, 1) for z in np.linspace(ROUND, LEVEL, 6)[1:]]
    dry = [(RI, z, 0) for z in np.linspace(LEVEL + 0.0024, HIGH, 6)]
    lip = [(RI + T_ / 2 - T_ / 2 * math.cos(t), HIGH + T_ * 0.6 * math.sin(t), 0) for t in np.linspace(0.2, math.pi - 0.2, 10)]
    out = [(RI + T_, z, 0) for z in np.linspace(HIGH, ROUND, 10)]
    out += [(RI - ROUND + (ROUND + T_) * math.sin(t), ROUND - (ROUND + T_) * math.cos(t), 0) for t in np.linspace(math.pi / 2 - 0.05, 0.05, 24)]
    out += [(RI - ROUND, -T_, 0), (RI * 0.45, -T_, 0), (0.0001, -T_, 0)]
    prof = wetp[:-1] + [(RI, LEVEL, 0), (RI, LEVEL + 0.0024, 0)] + dry + lip + out
    revolved("bowl", prof, mats)
    # the surface of the water, rising to the wall (the meniscus) and a little to the floating piece
    seg, rings = 360, 220; a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    rr = np.r_[np.linspace(0.0005, RI - 0.008, rings - 30), RI - 0.008 + 0.008 * np.linspace(0, 1, 31)[1:]]
    x = (rr[:, None] * np.cos(a)[None]).ravel(); y = (rr[:, None] * np.sin(a)[None]).ravel(); r = np.hypot(x, y)
    z = LEVEL + 0.0024 * np.exp(-(RI - r) / 0.0019)
    from scipy.spatial import cKDTree
    line = np.asarray(trimesh.intersections.mesh_plane(trimesh.Trimesh(*wet_piece, process=False), [0, 0, 1], [0, 0, LEVEL])).reshape(-1, 3)
    pts = np.vstack([line[0::2] + (line[1::2] - line[0::2]) * u for u in np.linspace(0, 1, 9)])
    d = cKDTree(pts[:, :2]).query(np.c_[x, y])[0]; z = z + 0.0011 * np.exp(-d / 0.0022)
    z[-seg:] = LEVEL + 0.0024
    n = len(rr); i = np.arange(n - 1)[:, None] * seg; j = np.arange(seg)[None]; F = np.stack([i + j, i + seg + j, i + seg + (j + 1) % seg, i + (j + 1) % seg], -1).reshape(-1, 4)
    V = np.c_[x, y, z]; F = F.tolist() + [list(range(seg))]
    me = mesh("surface", V, F, water, smooth=80); obj("surface", me, "ENV")


def pieces():
    orange = G.pla("piece_orange", "#ff6a13", 0.38)
    def put(name, q, f): obj(name, mesh(name, q, f, orange, smooth=35), "ACT")
    def lay(name, what, roll, yaw, at):
        v, f = piece(what); q = turn(v, roll, 0.0, yaw); q += [at[0], at[1], -q[:, 2].min() + 0.0001]
        assert np.hypot(q[:, 0], q[:, 1]).max() < RI - 0.008, name; put(name, q, f)
    lay("thick", "thick_stick", 1.9, math.radians(o("y1", 24.0)), o("p1", (-0.052, -0.008)))
    lay("screw", "long_screw", 0.6, math.radians(o("y2", -20.0)), o("p2", (0.050, -0.016)))
    v, f = piece("long_screw"); q = turn(v, 0.6, -TILT, math.radians(o("y3", 6.0))); at = o("p3", (-0.004, 0.012)); q += [at[0], at[1], 0.0]; q[:, 2] += floating(q, f)
    put("floating", q, f)
    return q, f


def room():
    n = N("table"); p = n.geo().outputs["Position"]; q = n.sep(p); y = n.math("DIVIDE", q[1], 0.19); plank = n.math("FLOOR", y); seam = n.remap(n.math("ABSOLUTE", n.sub(n.math("FRACT", y), 0.5)), 0.492, 0.498, 0.0, 1.0)
    warp = n.noise(n.comb(n.mul(q[0], 2.5), n.mul(q[1], 10.0), n.mul(plank, 7.3)), 1.0, 4.0, 0.6); g = n.noise(n.comb(n.mul(q[0], 5.0), n.add(n.mul(q[1], 120.0), n.mul(warp, 9.0)), n.mul(plank, 3.1)), 1.0, 3.0, 0.6)
    c = n.mix(n.remap(g, 0.35, 0.65), srgb("#c9a478"), srgb("#e2c69c")); c = n.mix(n.mul(n.noise(n.comb(n.mul(plank, 5.1), 0.0, 0.0), 1.0, 0.0, 0.5), 0.3), c, srgb("#b98c5e")); c = n.mix(seam, c, srgb("#7a5c3c"))
    wood = n.finish(n.bsdf(base=c, rough=0.45, spec=0.35, normal=n.bump(n.sub(n.mul(g, 0.2), seam), 0.0004, 1.0)))
    b = D.Build(); b.box((-1200, -700, -40), (1200, 420, -T_ * 1000 - 0.05), wood, 3.0, 3); b.make("table", "ENV")
    wall = G.plain("wall", "#dfe3e0", 0.9, 0.2); b = D.Build(); b.box((-3000, 900, -900), (3000, 920, 2600), wall, 0, 1); b.make("wall", "ENV")


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time()
    G.OPT["layers"] = 1.0; G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(o("threads", os.cpu_count())), exposure=o("ev", 0.0), noise=0.012)
    room(); fl = pieces(); bowl(fl)
    E.world((0.62, 0.68, 0.76), 0.55)
    E.area("window", (-0.75, 0.25, 0.60), (0.0, 0.0, 0.03), (0.55, 0.55), o("key", 9.0), (1.0, 0.96, 0.90))
    E.area("sky", (0.10, -0.25, 0.90), (0.0, 0.02, 0.0), (0.8, 0.6), o("top", 5.0), (0.93, 0.96, 1.0))
    E.area("fill", (0.90, -0.60, 0.30), (0.0, 0.0, 0.04), (0.5, 0.5), o("fill", 1.6), (1.0, 0.93, 0.86))
    E.area("wall_light", (-0.3, 0.2, 1.1), (0.1, 0.9, 0.2), (0.8, 0.5), o("wl", 8.0), (0.96, 0.98, 1.0))
    c = bpy.context.scene.cycles; c.max_bounces, c.transmission_bounces, c.glossy_bounces, c.transparent_max_bounces = 16, 16, 8, 16
    tall = h > w
    cam = o("cam", (0.0, -0.80, 0.092) if tall else (0.0, -0.70, 0.098)); tgt = o("tgt", (0.0, 0.0, 0.070) if tall else (0.0, 0.0, 0.055))
    E.camera(cam, tgt, o("lens", 60.0 if tall else 64.0), o("f", 7.0), focus=o("focus", (0.0, 0.0, 0.05)))
    print("built in %.0f s" % (time.time() - t), flush=True); R.render(out)


if __name__ == "__main__": main()
