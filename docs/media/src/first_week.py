"""The three prints of the first week, just taken off and laid down on the printer's textured plate, evening light.
   python first_week.py OUT.png W H SAMPLES [threads=4] [upright=1]
The meshes are those of docs/next_version/faster_print/print_these_next/01a_garden_first_three.3mf (printed standing, loop end down),
with the 8 mm rim of the first layer still on them. All in millimetres, the top of the plate at z = 0."""
import sys, os, re, math, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Matrix
from scipy.spatial import ConvexHull
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
import dart_table as DT

PLATE = os.path.join(HERE, "../../next_version/faster_print/print_these_next/01a_garden_first_three.3mf")
MM = D.MM; LAYER = 0.28; BRIM = 8.0; OPT = {}
DECK = -24.0                                                   # the printer's deck beside the plate


# ------------------------------------------------------------------------------------------------ the three pieces
def meshes():
    """thick stick, long screw, middle stick: vertices (mm, printing direction = z) and triangles"""
    z = zipfile.ZipFile(PLATE); out = []
    for i in (1, 2, 3):
        s = z.read(f"3D/Objects/object_{i}.model").decode()
        v = np.array([[float(a) for a in m] for m in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', s)])
        f = [[int(a) for a in m] for m in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', s)]
        out.append((v, f))
    return out


def rim(v, seg=240):
    """the first layer round the foot: a ring 8 mm wide, its edge a little uneven as peeled off a plate"""
    base = v[v[:, 2] < v[:, 2].min() + 0.4]; r0 = float(np.linalg.norm(base[:, :2], axis=1).max()); z0 = float(v[:, 2].min())
    a = np.arange(seg) * 2 * math.pi / seg; rng = np.random.default_rng(int(r0 * 10))
    out = r0 + BRIM + 0.03 * np.sin(a * 7 + rng.uniform(0, 6))
    pts = [np.c_[r * np.cos(a), r * np.sin(a), np.full(seg, h)] for r, h in ((r0 - 0.3, z0), (out, z0), (out, z0 + LAYER), (r0 - 0.3, z0 + LAYER))]
    V = np.vstack(pts); F = [[j * seg + i, j * seg + (i + 1) % seg, ((j + 1) % 4) * seg + (i + 1) % seg, ((j + 1) % 4) * seg + i] for j in range(4) for i in range(seg)]
    return V, F


def blue_pla():
    n = N("pla_blue"); p = n.mm(); h, per, slow, top, ridge = G._print(n, LAYER)
    c = srgb("#1757c8"); hi = tuple(min(1, x * 1.3 + 0.01) for x in c[:3]) + (1,); lo = tuple(x * 0.74 for x in c[:3]) + (1,)
    big = n.noise(p, 0.05, 3.0, 0.6); fine = n.noise(p, 2.5, 3.0, 0.6)
    base = n.mix(n.mul(per, 0.55), c, hi); base = n.mix(n.remap(slow, 0.35, 0.7, 0.0, 0.45), base, lo)
    rough = n.add(0.30, n.add(n.mul(n.sub(big, 0.5), 0.18), n.add(n.mul(n.sub(per, 0.5), 0.16), n.mul(top, 0.06))))
    hh = n.add(n.mul(h, 1.35), n.mul(fine, 0.18))
    return n.finish(n.bsdf(base=base, rough=rough, spec=0.5, normal=n.bump(hh, 0.00005, 1.0, n.bevel(0.00025))))


def lay(name, v, f, mat, x, y, heading):
    """lay a piece down: it comes to rest on its rim's edge and its far end; the point end looks towards `heading` (degrees, 0 = +x); lowest point on the plate"""
    rv, rf = rim(v); V = np.vstack([v, rv]); F = f + [[i + len(v) for i in q] for q in rf]
    X = None
    for height, area, Xr in DT.rests(V):                        # the lowest way it can lie in which it lies, not stands
        if abs((Xr @ [0, 0, 1.0])[2]) < 0.4: X = Xr; break
    axis = X @ [0, 0, 1.0]                                      # from the foot to the point
    X = DT.rz(heading - math.degrees(math.atan2(axis[1], axis[0]))) @ X; w = V @ X.T
    mid = (w.min(0) + w.max(0)) / 2; t = np.array([x - mid[0], y - mid[1], -w[:, 2].min() + 0.03])
    o = D.obj(name, D.mesh(name, V * MM, F, [mat], smooth=35.0), "DART")
    M4 = np.eye(4); M4[:3, :3] = X; M4[:3, 3] = t * MM; o.matrix_world = Matrix(M4.tolist()); o["print_up"] = [0.0, 0.0, 1.0]
    tilt = math.degrees(math.asin(max(-1, min(1, (X @ [0, 0, 1.0])[2])))); print(f"{name}: tilted {tilt:.1f} degrees on its rim")
    return o


# ------------------------------------------------------------------------------------------------ plate, printer, scraper
def pei():
    """textured spring steel plate: gold-brown, grainy, glints"""
    n = N("pei"); p = n.obj(); g1 = n.voro(n.vm("SCALE", p, scale=1000.0), 1.7, "SMOOTH_F1"); g2 = n.noise(p, 1500.0, 3.0, 0.7); big = n.noise(p, 22.0, 4.0, 0.6)
    c = n.mix(n.remap(g2, 0.35, 0.68), srgb("#6e5326"), srgb("#b08c48")); c = n.mix(n.mul(big, 0.3), c, srgb("#5c451f"))
    h = n.add(n.mul(g1, -1.0), n.mul(g2, 0.7))
    return n.finish(n.bsdf(base=c, rough=n.add(0.36, n.mul(big, 0.14)), metal=0.72, spec=0.5, normal=n.bump(h, 0.00022, 0.85)))


def box(name, lo, hi, m, bev=1.0, seg=3):
    b = D.Build(); b.box(lo, hi, m, bev, seg); return b.make(name, "ENV")


def printer(dz):
    """dz: the gantry parked lower (mm), so that the wide picture holds the head"""
    black = G.plain("printer_black", "#17181b", 0.42); deck = G.plain("printer_deck", "#202227", 0.55, tex=1.5)
    alu = G.metal("printer_alu", "#9a9da3", 0.38); rod = G.metal("printer_rod", "#3a3c40", 0.22); steel = G.M("zinc")
    plate = pei()
    box("plate", (-128, -128, -0.9), (128, 128, 0.0), plate, 0.4, 2)
    box("plate_tab_l", (-92, -137, -0.9), (-52, -127, 0.0), plate, 0.4, 2); box("plate_tab_r", (52, -137, -0.9), (92, -127, 0.0), plate, 0.4, 2)
    box("heatbed", (-130, -128, -7.0), (130, 131, -0.95), alu, 0.8)
    box("carriage", (-105, -105, -15.0), (105, 110, -7.0), black, 2.0)
    box("deck", (-330, -300, DECK - 20), (330, 215, DECK), deck, 3.0)
    for i, (x, y) in enumerate(((-118, -118), (118, -118), (-118, 118), (118, 118))):
        b = D.Build(); b.cyl((x, y, -0.02), (x, y, 0.35), 0.01, steel); b.cyl((x, y, -7.0), (x, y, -5.8), 4.0, steel, seg=24); b.make(f"bed_screw{i}", "ENV")
    for k, x in enumerate((-190, 190)):                                                     # the frame at the back
        box(f"post{k}", (x - 16, 170, DECK), (x + 16, 202, 420), black, 3.0)
        b = D.Build(); b.cyl((x * 0.86, 168, DECK), (x * 0.86, 168, 400), 5.0, steel); b.make(f"zrod{k}", "ENV")
    for z in (100 - dz, 122 - dz):
        b = D.Build(); b.cyl((-176, 178, z), (176, 178, z), 4.0, rod); b.make(f"xrod{z}", "ENV")
    box("head", (-118, 150, 90 - dz), (-70, 192, 146 - dz), black, 7.0, 4)                  # parked at the left, just above the print
    box("head_duct", (-106, 154, 82 - dz), (-82, 176, 91 - dz), black, 2.0)
    b = D.Build(); b.cyl((-94, 160, 83 - dz), (-94, 160, 77 - dz), 4.0, alu); b.cyl((-94, 160, 77 - dz), (-94, 160, 72 - dz), 3.0, G.M("brass"), 0.6); b.make("nozzle", "ENV")


def scraper(x, y, yaw, z=DECK):
    """a flat scraper: thin steel blade with a ground edge, a dark handle with two rivets"""
    steel = G.metal("blade", "#c2c5ca", 0.26, brush=0.25, dirt=False); grip = G.plain("handle", "#2b2d31", 0.5); rivet = G.M("zinc")
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a); P = lambda u, v, h: (x + c * u - s * v, y + s * u + c * v, z + h)
    def prism(name, outline, h0, h1, m):
        n = len(outline); b = D.Build(); b._add([P(u, v, h) for h in (h0, h1) for u, v in outline], [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], m); b.make(name, "ENV")
    prism("scraper_blade", [(0, -9), (34, -12), (74, -28), (80, -28), (80, 28), (74, 28), (34, 12), (0, 9)], 4.6, 5.9, steel)
    b = D.Build(); b.cyl(P(-86, 0, 8.0), P(2, 0, 8.0), 8.0, grip, 9.0, seg=40); b.ball(P(-86, 0, 8.0), 8.0, grip, (1, 1, 1)); b.make("scraper_grip", "ENV")
    for k, u in enumerate((-60, -20)):
        b = D.Build(); b.cyl(P(u, 0, 15.6), P(u, 0, 17.1), 3.2, rivet, seg=24); b.make(f"rivet{k}", "ENV")


def room(off):
    """behind the printer, far out of focus: a warm wall, a window with the last light in it, the glow of a lamp. off: moves it to where the camera looks"""
    n = N("evening_wall"); q = n.sep(n.obj()); x, z = q[0], n.add(q[2], off)
    c = n.ramp(n.remap(z, -0.3, 0.55), [(0.0, srgb("#2e2018")), (0.5, srgb("#7a5434")), (1.0, srgb("#3a2c2c"))])
    win = n.mul(n.remap(n.math("ABSOLUTE", n.sub(x, 0.17)), 0.13, 0.19, 1.0, 0.0, smooth=True), n.remap(n.math("ABSOLUTE", n.sub(z, 0.22)), 0.14, 0.20, 1.0, 0.0, smooth=True))
    sky = n.ramp(n.remap(z, 0.07, 0.37), [(0.0, srgb("#f6ae60")), (0.45, srgb("#c4908a")), (1.0, srgb("#4a68a0"))])
    bar = n.remap(n.math("ABSOLUTE", n.sub(x, 0.17)), 0.008, 0.016, 1.0, 0.0, smooth=True)
    c = n.mix(win, c, n.mix(bar, sky, srgb("#4a3526")))
    lx, lz = n.sub(x, -0.27), n.sub(z, 0.17); d = n.math("SQRT", n.add(n.mul(lx, lx), n.mul(lz, lz)))
    c = n.mix(n.remap(d, 0.02, 0.16, 1.0, 0.0, smooth=True), c, srgb("#ffc27a"))
    em = n.node("ShaderNodeEmission"); n.put(em.inputs[0], c); em.inputs[1].default_value = 0.9; wall = n.finish(em.outputs[0])
    box("wall", (-1500, 700, -900), (1500, 710, 1200), wall, 0.0, 1)


def lights():
    E.world((0.030, 0.026, 0.030), 1.0)
    A = E.area
    A("sun_low", (-0.55, -0.06, 0.17), (0.0, 0.0, 0.01), (0.07, 0.07), 4.6, (1.0, 0.58, 0.28))
    A("fill", (0.45, -0.50, 0.48), (0.0, 0.0, 0.0), (0.55, 0.55), 1.7, (0.66, 0.78, 1.0))
    A("back", (0.30, 0.14, 0.30), (0.0, 0.0, 0.02), (0.30, 0.06), 1.8, (1.0, 0.72, 0.48))
    A("soft", (-0.10, -0.15, 0.60), (0.0, 0.0, 0.0), (0.45, 0.45), 1.3, (1.0, 0.88, 0.76))


def scene(upright):
    printer(0 if upright else 34); room(0.36 if upright else 0.34); lights(); blue = blue_pla()
    thick, screw, middle = meshes(); names = ("thick_stick", "long_screw", "middle_stick")
    if not upright:
        for (nm, (v, f)), (x, y, h) in zip(zip(names, (thick, screw, middle)), ((-66, 6, -118), (-6, -4, -106), (48, 8, -96))):
            lay(nm, v, f, blue, x, y, h)
        scraper(150, -4, 98)
        E.camera((0.015, -0.515, 0.258), (0.015, 0.004, 0.012), lens=56.0, fstop=8.0, focus=(-0.006, -0.02, 0.022), shift=(0.0, 0.045))
    else:
        for (nm, (v, f)), (x, y, h) in zip(zip(names, (thick, screw, middle)), ((-47, 16, -108), (1, -12, -98), (45, 12, -90))):
            lay(nm, v, f, blue, x, y, h)
        scraper(2, -183, 12)
        E.camera((0.0, -0.660, 0.455), (0.0, -0.002, 0.012), lens=72.0, fstop=8.0, focus=(0.0, -0.02, 0.022), shift=(0.0, 0.015))


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[5:]:
        k, v = q.split("=", 1); OPT[k] = v
    G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", os.cpu_count())), exposure=float(OPT.get("ev", 0.3)), noise=0.012)
    scene(int(OPT.get("upright", 0)))
    if "border" in OPT:                                          # only this part (x0,x1,y0,y1 from the lower left), the rest stays empty
        r = bpy.context.scene.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [float(x) for x in OPT["border"].split(",")]
    R.render(out)


if __name__ == "__main__": main()
