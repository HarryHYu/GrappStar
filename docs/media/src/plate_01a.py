"""Print 01a finished on the plate, seen as somebody with a phone sees it; and the same with three typical faults (for the page "is my print good").
   python plate_01a.py OUT.png W H SAMPLES [threads=4] [upright=1] [faults=1] [report=1]
Meshes and places: docs/next_version/faster_print/print_these_next/01a_garden_first_three.3mf (the same file as in Print_these_next.zip): the three stand, loop end down,
brim outside 8 mm, no supports. The plate is 256 x 256 mm, x to the right and y to the back, its middle at (0, 0), its top at z = 0.
faults: strings between the thick stick and the long screw; one side of the middle stick's rim lifted; the point of the thick stick broken off (it lies beside it)."""
import sys, os, re, math, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, bpy, trimesh
from mathutils import Matrix, Vector
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
import first_week as FW, dart_table as DT

MM = D.MM; OPT = {}


def places():
    """where the file puts the three, on a plate with its middle at (0, 0): (x, y) of each, thick stick, long screw, middle stick"""
    s = zipfile.ZipFile(FW.PLATE).read("3D/3dmodel.model").decode()
    return [(float(t.split()[9]) - 128, float(t.split()[10]) - 128) for t in re.findall(r'<item [^>]*transform="([^"]+)"', s)]


def obj_(name, v, f, mat, smooth=35.0, matrix=None):
    o = D.obj(name, D.mesh(name, np.asarray(v, float) * MM, [list(map(int, q)) for q in f], [mat], smooth=smooth), "DART")
    if matrix is not None: M = np.array(matrix, float); M[:3, 3] *= MM; o.matrix_world = Matrix(M.tolist())
    o["print_up"] = [0.0, 0.0, 1.0]; o["dirt"] = 0.0; o["dirt_z"] = -1e4
    return o


def lifted(V, z0, towards, height):
    """the rim peeled off the plate on one side: points of the rim far out in that direction go up"""
    a = math.radians(towards); d = np.array([math.cos(a), math.sin(a)]); r = np.linalg.norm(V[:, :2], axis=1); ang = (V[:, :2] @ d) / np.maximum(r, 1e-9)
    w = np.clip((ang - 0.15) / 0.85, 0, 1) ** 1.5 * np.clip((r - 9.5) / (r.max() - 9.5), 0, 1) ** 1.6
    V = V.copy(); V[:, 2] += height * w; return V


def broken(v, f, cut, seed=4):
    """cut the point off at height cut (mesh z) with a torn face; returns (stump), (point)"""
    m = trimesh.Trimesh(v, f, process=True); out = []
    for sign in (-1, 1):
        part = m.slice_plane((0, 0, cut), (0, 0, sign), cap=True)
        part = part.subdivide_to_size(1.6) if hasattr(part, "subdivide_to_size") else part
        p = np.asarray(part.vertices, float).copy(); on = np.abs(p[:, 2] - cut) < 0.05
        # the same tear on both halves: a height that depends only on the place in the cross section
        r = np.linalg.norm(p[:, :2], axis=1); tear = 0.24 * p[:, 0] + 0.55 * np.sin(p[:, 0] * 0.55 + seed) * np.cos(p[:, 1] * 0.40 - seed) + 0.22 * np.sin(p[:, 0] * 1.9 - p[:, 1] * 1.5)
        p[on, 2] += tear[on]
        out.append((p, np.asarray(part.faces)))
    return out


def strings(centres, mat):
    """hairs of plastic drawn from one piece to the next, sagging"""
    (x1, y1), (x2, y2) = centres; rng = np.random.default_rng(12)
    for k, z in enumerate((27.0, 36.5, 41.0, 52.0, 58.5, 69.0)):
        a = np.array([x1 + 11.9, y1 + rng.uniform(-4, 3), z + rng.uniform(-1, 1)]); b = np.array([x2 - 10.4, y2 + rng.uniform(-4, 3), z + rng.uniform(-6, 7)])
        t = np.linspace(0, 1, 40)[:, None]; p = a + (b - a) * t; sag = rng.uniform(1.0, 6.0)
        p[:, 2] -= sag * 4 * t[:, 0] * (1 - t[:, 0]); p[:, 1] += rng.uniform(-1.6, 1.6) * np.sin(t[:, 0] * math.pi * rng.uniform(1, 2.5))
        rad = 0.23 + 0.18 * np.abs(2 * t[:, 0] - 1) ** 6 + (0.05 if k % 2 else 0.0)
        v, f = D.tube(p, rad, 7); obj_(f"string{k}", v, f, mat, 60.0)
    for k in range(3):                                              # short wisps that reach nowhere
        a = np.array([x1 + 12.0, y1 - 3 + 2 * k, 45.0 + 11 * k]); t = np.linspace(0, 1, 20)[:, None]
        p = a + np.array([7.0, -3.0, -4.5]) * t + np.c_[np.zeros(20), 1.3 * np.sin(t[:, 0] * 7), -3.0 * t[:, 0] ** 2]
        v, f = D.tube(p, 0.2, 6); obj_(f"wisp{k}", v, f, mat, 60.0)


def pieces(faults):
    blue = FW.blue_pla(); raw = FW.meshes(); names = ("thick_stick", "long_screw", "middle_stick"); at = places(); top = []
    for k, (nm, (v, f), (x, y)) in enumerate(zip(names, raw, at)):
        v = np.asarray(v, float); z0 = v[:, 2].min(); rv, rf = FW.rim(v); base = np.array([x, y, -z0])
        lift = faults and nm == "middle_stick"
        if lift: rv = lifted(rv, z0, -158, 8.0)
        M = np.eye(4); M[:3, 3] = base
        if lift:                                                    # and the whole piece stands a little askew
            a = math.radians(-2.2); axis = Vector((math.cos(math.radians(-158 + 90)), math.sin(math.radians(-158 + 90)), 0))
            X = np.array(Matrix.Rotation(a, 3, axis)); M[:3, :3] = X; M[:3, 3] = base + X @ np.array([0, 0, z0]) - np.array([0, 0, z0]) + [0, 0, 0.9]
        if faults and nm == "thick_stick":
            (sv, sf), (pv, pf) = broken(v, f, v[:, 2].max() - 13.0); obj_(nm, sv, sf, blue, matrix=M)
            c = pv.mean(0); q = pv - c
            X = min(DT.rests(q), key=lambda r_: abs((r_[2] @ [0, 0, 1.0])[2]))[2]             # it lies on its side, so that one sees it is the point
            a_ = X @ [0, 0, 1.0]; X = DT.rz(205 - math.degrees(math.atan2(a_[1], a_[0]))) @ X; w = q @ X.T
            P = np.eye(4); P[:3, :3] = X; P[:3, 3] = (x - 3 - (w[:, 0].min() + w[:, 0].max()) / 2, y - 36 - (w[:, 1].min() + w[:, 1].max()) / 2, -w[:, 2].min() + 0.03); obj_("point", q, pf, blue, matrix=P)
        else: obj_(nm, v, f, blue, matrix=M)
        obj_(nm + "_rim", rv, rf, blue, matrix=M); top.append((x, y))
    if faults: strings((top[0], top[1]), blue)


def plate():
    pei = FW.pei()
    FW.box("plate", (-128, -128, -1.2), (128, 128, 0.0), pei, 0.5, 2)
    for k, x0 in enumerate((-92, 52)): FW.box(f"tab{k}", (x0, -138, -1.2), (x0 + 40, -127, 0.0), pei, 0.5, 2)
    dark = G.plain("surround", "#1d1e22", 0.62, 0.25, tex=1.2)
    FW.box("under", (-900, -900, -40), (900, 900, -3.0), dark, 0.0, 1)


def lights():
    E.world((0.05, 0.052, 0.06), 1.0)
    A = E.area
    A("key", (-0.45, -0.20, 0.55), (0.0, 0.03, 0.03), (0.30, 0.30), 5.5, (1.0, 0.91, 0.80))
    A("fill", (0.50, -0.35, 0.45), (0.0, 0.03, 0.03), (0.60, 0.60), 2.4, (0.82, 0.89, 1.0))
    A("back", (0.20, 0.45, 0.35), (0.0, 0.03, 0.05), (0.50, 0.12), 3.0, (1.0, 0.96, 0.92))
    A("top", (0.0, 0.0, 0.75), (0.0, 0.0, 0.0), (0.45, 0.45), 1.6, (1.0, 0.97, 0.94))


def scene(upright, faults):
    plate(); pieces(faults); lights()
    if not upright:
        E.camera((0.000, -0.372, 0.520), (0.000, -0.012, 0.018), lens=43.0, fstop=16.0, focus=(0.0, 0.03, 0.05))
    else:
        E.camera((0.000, -0.400, 0.700), (0.000, 0.000, 0.020), lens=54.0, fstop=16.0, focus=(0.0, 0.03, 0.05))


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[5:]:
        k, v = q.split("=", 1); OPT[k] = v
    G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", os.cpu_count())), exposure=float(OPT.get("ev", 0.15)), noise=0.012)
    scene(int(OPT.get("upright", 0)), int(OPT.get("faults", 0)))
    if "report" in OPT:
        from bpy_extras.object_utils import world_to_camera_view as W2C
        bpy.context.view_layer.update(); sc = bpy.context.scene
        for o in sc.objects:
            if o.type != "MESH" or o.name == "under": continue
            q = np.array([W2C(sc, sc.camera, o.matrix_world @ v.co)[:2] for v in o.data.vertices]); lo, hi = q.min(0), q.max(0)
            if lo.min() < 0.01 or hi.max() > 0.99: print("at the edge:", o.name, lo.round(3), hi.round(3))
        print("places", np.round(places(), 1).tolist())
    R.render(out)


if __name__ == "__main__": main()
