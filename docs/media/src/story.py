"""The dart's versions, folded, one camera and one scale (orthographic): for site/story.html.
    python story.py single N OUT.png W H SPP     one version (29..37), no background
    python story.py lineup OUT.png W H SPP       all of them on the studio table, oldest left
The shapes are the meshes in kedge/outN. The colours follow one rule for all versions; they are not the colours of real prints."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector, Matrix
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import M
from mission import T, Rot

VERSIONS = list(range(29, 38))
YAW, ELEV, AZ = 62.0, 33.0, -90.0      # the dart's long axis, turned on the table (nose to the front left); the camera's height and side
STEP = 0.135                           # m between two darts in the line-up
BOARDS = dict(xiao="pcb_black", drv8833_1="pcb_green", drv8833_2="pcb_green", drv8833_3="pcb_green", ina219="pcb_black", bno085="pcb_black", mp1584="pcb_blue", vtx="pcb_red", bms_2s="pcb_blue")


def material(n, p, v, f):
    """(materials, material index of each triangle or None)"""
    c = v[f].mean(1); m = p.get("material")
    if "auger" in n or n.endswith("_tip"): return [G.pla("drill", "#ff6a13", 0.34)], None
    if n == "nose": return [G.tpu("soft", "#ff6a13")], None
    if m == "PETG": return [G.petg()], None
    if m == "TPU": return [G.tpu("soft", "#ff6a13")], None
    if m: return [G.ppacf()], None
    if n in BOARDS: return [M(BOARDS[n])], None
    if n.startswith("cell_") and "pad" not in n: return [M("cell")], None
    if n.startswith("n20_"): return [M("can")], None
    if n.endswith("_motor"): return [M("can"), M("brass")], (c[:, 0] > v[:, 0].max() - 9.0).astype(int)
    for k, mm in (("shaft", "steel_x"), ("_nut", "brass"), ("_nyloc", "brass"), ("_brg", "steel"), ("brg_", "steel"), ("washer", "zinc"), ("screw", "zinc"), ("insert", "brass"), ("contacts", "steel"), ("jst", "jst"), ("capacitor", "cap_blue"), ("ballast", "putty"), ("antenna", "black"), ("camera", "black"), ("_wire", "steel"), ("_lead", "wire_red")):
        if k in n: return [M(mm)], None
    return [G.ppacf()], None                                              # the printed body parts


def dart(N, x=0.0):
    """version N folded; its middle at x (m), its lowest point on the table"""
    d = os.path.join(D.REPO, "kedge", f"out{N}"); J = json.load(open(os.path.join(d, "parts.json"))); P = {p["name"]: p for p in J["parts"]}; got = []
    for n, p in P.items():
        if n == "tow_line" or n.endswith("_span"): continue
        z = np.load(os.path.join(d, n + ".npz")); v, f = z["v"].astype(float), z["f"]; q = P[p["parent"]] if p.get("parent") else p
        got.append((n, p, v + np.array(q.get("pos") or (0, 0, 0), float), f))
    lo = np.min([v.min(0) for _, _, v, _ in got], axis=0); hi = np.max([v.max(0) for _, _, v, _ in got], axis=0)
    root = bpy.data.objects.new(f"v{N}", None); D.coll("DART").objects.link(root)
    for n, p, v, f in got:
        ms, mi = material(n, p, v, f)
        if mi is None: v, f = D.weld(v, f)
        o = D.obj(f"v{N}_{n}", D.mesh(n, v * D.MM, f, ms, mi), "DART", root)
        up = dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)).get(p.get("print_dir") or "z", (0, 0, 1)); o["print_up"] = [float(a) for a in up]; o["dirt"] = 0.0; o["dirt_z"] = -1.0
    root.matrix_basis = Matrix.Translation((x, 0, 0)) @ D.mat(Rot((0, 0, 1), YAW) @ T((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    return root


def camera(target, width):
    """orthographic: the same millimetre is the same number of pixels everywhere. width: metres across the picture"""
    e, a = math.radians(ELEV), math.radians(AZ); t = Vector(target); at = t + 3.0 * Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    c = E.camera(tuple(at), tuple(t)); c.data.type = "ORTHO"; c.data.ortho_scale = width; return c


def main():
    a = sys.argv[1:]; kind = a.pop(0); N = int(a.pop(0)) if kind == "single" else None; out, w, h, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    R.clean(); R.setup(w, h, spp, threads=os.cpu_count(), exposure=0.2, noise=0.015, transparent=kind == "single")
    if kind == "single":
        dart(N); E.studio(0.0, 1.6, floor=False, key=1.6, rim=1.2); E.area("under", (-0.1, -0.3, -0.3), (0, 0, 0), 0.6, 0.9, (0.9, 0.95, 1.0)); camera((0, 0, 0.052), 0.235)
    else:
        for i, n in enumerate(VERSIONS): dart(n, (i - (len(VERSIONS) - 1) / 2) * STEP)
        E.studio(0.0, 5.0, key=1.5, rim=1.0, glow=0); camera((0, 0, 0.038), STEP * len(VERSIONS) + 0.03)
    R.render(out)


if __name__ == "__main__": main()
