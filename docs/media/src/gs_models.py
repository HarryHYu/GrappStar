"""The dart (kedge/out37) and the launcher (export_base.py) as Blender objects with joints. Inside: millimetres; objects in metres."""
import bpy, bmesh, math, json, os, re
import numpy as np
from mathutils import Matrix, Vector
import gs_mats as G
from gs_mats import M
from mission import T, Rot, BaseKin, DATA

REPO = os.environ.get("GS_REPO") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
MM = 0.001


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c


def mesh(name, v, f, mats, mi=None, smooth=30.0):
    """triangles (array) or list of polygons -> mesh datablock; v in metres"""
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32).reshape(-1, 3)
    if isinstance(f, np.ndarray) and f.ndim == 2: sizes = np.full(len(f), f.shape[1], np.int32); loops = f.astype(np.int32).ravel()
    else: sizes = np.array([len(p) for p in f], np.int32); loops = np.fromiter((i for p in f for i in p), np.int32, count=int(sizes.sum()))
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops); me.polygons.add(len(sizes))
    me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(sizes)[:-1]].astype(np.int32)); me.update(calc_edges=True)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    return me


def weld(v, f, tol=1e-3):
    k = np.round(np.asarray(v, float) / tol).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    f = inv.reshape(-1)[np.asarray(f, np.int64)]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return np.asarray(v)[i], f[ok]


def slit(v, f, axis, at):
    """the same shape with an edge all round where it crosses the plane (so that two materials can meet there in a straight line)"""
    v, f = weld(v, f); bm = bmesh.new(); V = [bm.verts.new(p) for p in v]
    for t in f:
        try: bm.faces.new([V[i] for i in t])
        except ValueError: pass
    co, no = [0, 0, 0], [0, 0, 0]; co[axis] = at; no[axis] = 1; bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=co, plane_no=no, dist=1e-4); bmesh.ops.triangulate(bm, faces=list(bm.faces)); bm.verts.index_update()
    v = np.array([q.co[:] for q in bm.verts], float); f = np.array([[q.index for q in t.verts] for t in bm.faces], np.int64); bm.free(); return v, f


def obj(name, me, col, parent=None, matrix=None):
    o = bpy.data.objects.new(name, me); coll(col).objects.link(o)
    o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4)
    if matrix is not None: o.matrix_basis = mat(matrix)
    return o


def mat(m):
    m = np.array(m, float); m[:3, 3] *= MM; return Matrix(m)


class Build:
    """small solids with materials, millimetres"""
    def __init__(s): s.v, s.f, s.mi, s.m, s.n = [], [], [], [], 0
    def _add(s, v, faces, m):
        if m not in s.m: s.m.append(m)
        k = s.m.index(m); s.v.append(np.asarray(v, float))
        for p in faces: s.f.append([i + s.n for i in p]); s.mi.append(k)
        s.n += len(v); return s
    def _bm(s, bm, m, X=None):
        bm.verts.ensure_lookup_table(); bm.verts.index_update(); v = np.array([q.co[:] for q in bm.verts]); fc = [[q.index for q in g.verts] for g in bm.faces]; bm.free()
        if X is not None: v = v @ np.asarray(X)[:3, :3].T + np.asarray(X)[:3, 3]
        return s._add(v, fc, m)
    def box(s, lo, hi, m, bev=0.15, seg=2):
        lo, hi = np.array(lo, float), np.array(hi, float); lo, hi = np.minimum(lo, hi), np.maximum(lo, hi); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); d = hi - lo
        for q in bm.verts: q.co = Vector([q.co[i] * d[i] for i in range(3)])
        if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, d.min() * 0.45), segments=seg, affect="EDGES", profile=0.5)
        return s._bm(bm, m, T((lo + hi) / 2))
    def cyl(s, a, b, r, m, r2=None, seg=28):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=L)
        X = np.eye(4); X[:3, :3] = np.array(Vector((0, 0, 1)).rotation_difference(Vector(d / L)).to_matrix()); X[:3, 3] = (a + b) / 2; return s._bm(bm, m, X)
    def ball(s, c, r, m, sc=(1, 1, 1)):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r); X = np.diag([*sc, 1.0]); X[:3, 3] = c; return s._bm(bm, m, X)
    def make(s, name, col, parent=None, matrix=None): return obj(name, mesh(name, np.vstack(s.v) * MM, s.f, s.m, s.mi), col, parent, matrix)


# ---------------------------------------------------------------------------------------------- lines
def resample(p, step):
    p = np.asarray(p, float); d = np.linalg.norm(np.diff(p, axis=0), axis=1); keep = np.r_[True, d > 1e-6]; p = p[keep]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0, s[-1], max(2, int(math.ceil(s[-1] / step)) + 1)); return np.stack([np.interp(q, s, p[:, i]) for i in range(3)], 1)


def smooth_path(p, n=6):
    """Catmull-Rom through the points"""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []; t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])


def frames(p):
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12; n = np.cross(t[0], [0.3, 0.2, 1.0]); n /= np.linalg.norm(n); A = np.empty_like(p); B = np.empty_like(p)
    for i in range(len(p)):
        n = n - t[i] * (n @ t[i]); n /= np.linalg.norm(n) + 1e-12; A[i] = n; B[i] = np.cross(t[i], n)
    return t, A, B


def tube(p, r, seg=8, F=None):
    t, A, B = F or frames(p); n = len(p); a = np.arange(seg) * 2 * math.pi / seg; r = np.broadcast_to(np.asarray(r, float), (n,))
    v = (p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3)
    i = np.arange(n - 1)[:, None] * seg; k = np.arange(seg)[None]; k2 = (k + 1) % seg; f = np.stack([i + k, i + k2, i + seg + k2, i + seg + k], -1).reshape(-1, 4); return v, f


def braid(p, d=1.0, pitch=None, strands=8, step=None):
    """a braided line along p: half the strands go one way round, half the other, over and under"""
    pitch = pitch or 6.5 * d; step = step or pitch / 26; q = resample(p, step); t, A, B = frames(q); s = np.arange(len(q)) * np.linalg.norm(q[1] - q[0]) if len(q) > 1 else np.zeros(1); V, Fc, n = [], [], 0; h = strands // 2
    for k in range(strands):
        sg = 1 if k % 2 == 0 else -1; ph = 2 * math.pi * (k // 2) / h + (0 if sg > 0 else math.pi / h); a = sg * 2 * math.pi * s / pitch + ph
        r = 0.335 * d + sg * 0.062 * d * np.cos(h * (2 * math.pi * s / pitch) * 1.0 + (0 if (k // 2) % 2 == 0 else math.pi))
        c = q + r[:, None] * (np.cos(a)[:, None] * A + np.sin(a)[:, None] * B); v, f = tube(c, 0.175 * d, 6); V.append(v); Fc.append(f + n); n += len(v)
    return np.vstack(V), np.vstack(Fc)


def line_obj(name, p, col, d=1.0, near=None, m=None, parent=None, grow=0.0):
    """the 1 mm line along p (mm): braided where it is within near mm of its start/end (a, b), else a tube.
    grow: the line drawn thicker with the distance from its end, by this much per metre (so that it can still be seen far away and out of focus)"""
    m = m or G.rope(); p = np.asarray(p, float)
    if near is None: v, f = braid(p, d)
    else:
        q = resample(p, 2.0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; a, b = near; V, F, n = [], [], 0
        for lo, hi, br in ((0, a, True), (a, L[-1] - b, False), (L[-1] - b, L[-1], True)):
            i = np.where((L >= lo - 1e-6) & (L <= hi + 2.0))[0]
            if len(i) < 2 or hi - lo < 1: continue
            v, f = braid(q[i], d) if br else tube(q[i], 0.47 * d * (1 + grow * np.maximum(0, L[-1] - b - L[i]) / 1000.0), 8); V.append(v); F.append(f + n); n += len(v)
        v, f = np.vstack(V), np.vstack(F)
    return obj(name, mesh(name, v * MM, f, m, smooth=80), col, parent)


# ---------------------------------------------------------------------------------------------- the dart
class Dart:
    def __init__(s, col="DART", inside=True, skip=(), wires=True, drill="#ff6a13", tpu="#ff6a13", dirt=0.0, ways=False, kit="out37"):
        s.ways = {} if ways else None; s.dir = os.path.join(REPO, "kedge", kit); J = json.load(open(os.path.join(s.dir, "parts.json"))); s.P = J["P"]; s.PJ = {p["name"]: p for p in J["parts"]}; s.col = col; s.O = {}
        e = lambda n, par=None: s._empty(n, par)
        s.root = e("dart"); s.g = dict(root=s.root, leg=e("dart_leg", s.root), podL=e("dart_podL", s.root), podR=e("dart_podR", s.root), axle=e("dart_axle", s.root)); s.g["augL"] = e("dart_augL", s.g["podL"]); s.g["augR"] = e("dart_augR", s.g["podR"])
        s.piv = dict(leg=s.PJ["righting_leg"]["pos"], podL=s.PJ["drill_leg_L"]["pos"], podR=s.PJ["drill_leg_R"]["pos"], axle=s.PJ["coupler_L"]["pos"])
        DR = G.pla("drill", drill, 0.34); SOFT = G.tpu("soft", tpu); CF, CL = G.ppacf(), G.petg()
        up = dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))
        for n, p in s.PJ.items():
            if n in skip or n in ("drill_lead_L_span", "drill_lead_R_span") or (not inside and p["group"] == "electronics" and n not in ("screws", "tow_line", "camera", "jst_loop", "jst_charge", "jst_plug", "inserts") and "drill_leg" not in n and n != "leg_shaft"): continue
            g, off = s._group(n); d = np.load(os.path.join(s.dir, n + ".npz")); v, f = d["v"].astype(float), d["f"]
            b = s._board(n)
            if b is not None: o = b.make("dart_" + n, col, s.g[g], T(-np.array(off if g != "root" else (0, 0, 0)))); s.O[n] = o; continue
            if n == "tow_line":
                v2, f2 = s._tie(); o = obj("dart_tow_line", mesh(n, v2 * MM, f2, G.rope(), smooth=80), col, s.root); s.O[n] = o; continue
            cut = {"n20_leg": (2, 12.4), "n20_deploy": (2, 12.4)}.get(n) or ((0, 9.0) if n.endswith("_motor") else None)
            if cut: v, f = slit(v, f, cut[0], v[:, cut[0]].max() - cut[1])
            ms, mi = s._material(n, p, v, f, CF, CL, SOFT, DR); v, f = weld(v, f) if mi is None else (v, f)
            o = obj("dart_" + n, mesh(n, v * MM, f, ms, mi), col, s.g[g], T(np.zeros(3))); s.O[n] = o
            o["print_up"] = [float(x) for x in up[p.get("print_dir") or "z"]]
        if inside and wires: s._wires()
        s.lead = {}
        for o in s.O.values():
            if "print_up" not in o: o["print_up"] = [0.0, 0.0, 1.0]
        s.set_dirt(dirt); s.pose()

    def _empty(s, n, par=None):
        o = bpy.data.objects.new(n, None); coll(s.col).objects.link(o); o.parent = par; o.matrix_parent_inverse = Matrix.Identity(4); return o

    def set_dirt(s, d, z0=-1.0, more=None):
        for n, o in s.O.items(): o["dirt"] = float((more or {}).get(n, d)); o["dirt_z"] = float(z0)

    def _group(s, n):
        spin = n.endswith(("_auger", "_shaft", "_nut")) and n.startswith("drill_leg")
        if spin: return ("augL" if "_L_" in n else "augR"), (0, 0, 0)
        p = s.PJ[n]; q = s.PJ[p["parent"]] if p.get("parent") else p; j = q["name"]
        return dict(righting_leg=("leg", q["pos"]), drill_leg_L=("podL", q["pos"]), drill_leg_R=("podR", q["pos"]), coupler_L=("axle", q["pos"]), coupler_R=("axle", q["pos"]), deploy_shaft=("axle", q["pos"])).get(j, ("root", (0, 0, 0)))

    def _material(s, n, p, v, f, CF, CL, SOFT, DR):
        c = v[f].mean(1)
        if p.get("material") == "PETG": return [CL], None
        if p.get("material") == "TPU": return [SOFT], None
        if p.get("material") == "PLA": return [DR], None
        if p.get("material"): return [CF], None
        if n.startswith("cell_"):
            nx = np.abs(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); e = (nx[:, 0] > 0.7 * np.linalg.norm(nx, axis=1)); return [M("cell"), M("steel_x")], e.astype(int)
        if n in ("n20_leg", "n20_deploy"): return [M("can"), M("brass")], (c[:, 2] > v[:, 2].max() - 12.4).astype(int)
        if n.endswith("_motor"): return [M("can"), M("brass")], (c[:, 0] > v[:, 0].max() - 9.0).astype(int)
        if n.endswith("_lead"):
            lo = c[:, 2]; return [M("wire_red"), M("wire_black")], (c[:, 1] * (1 if "_L_" in n else -1) > np.median(c[:, 1] * (1 if "_L_" in n else -1))).astype(int)
        if n.startswith("drill_lead"): return [M("wire_red"), M("wire_black")], (np.abs(c[:, 1]) > np.median(np.abs(c[:, 1]))).astype(int)
        for k, m in (("shaft", "steel_x"), ("_nut", "brass"), ("_wire", "steel"), ("contacts", "steel"), ("jst", "jst"), ("xiao_antenna", "flex"), ("antenna", "black"), ("capacitor", "cap_blue"), ("screws", "zinc"), ("inserts", "brass"), ("ballast", "putty")):
            if k in n: return [M("steel_y") if n in ("leg_shaft", "deploy_shaft") else M(m)], None
        return [M("black")], None

    def _tie(s, parts=False):
        """the line round the post inside the frame, out through the window, tied to itself (radii and places from parts.json)"""
        d = np.load(os.path.join(s.dir, "tow_line.npz")); v = d["v"].astype(float)
        ax, r = np.array(s.P["TIE"]["u"]["axis"]), s.P["TIE"]["u"]["r"]; kn = np.array(s.P["TIE"]["knot"])
        a = np.linspace(math.pi / 2, 3 * math.pi / 2, 24); arc = np.c_[ax[0] + r * np.cos(a), ax[1] + r * np.sin(a), np.full(24, ax[2])]
        p1 = np.vstack([kn + [0, 0.5, 0.5], [160.6, 3.0, -3.0], [157.5, r, -3.0]]); p2 = np.vstack([[157.5, -r, -3.0], [160.6, -1.2, -3.0], kn + [0, -0.4, -0.4]])
        p = smooth_path(np.vstack([p1, arc[1:-1:3], p2]), 8); V, F = braid(p, 1.0)
        # the knot: a double overhand, as a tight trefoil
        t = np.linspace(0, 2 * math.pi, 90); k = np.c_[1.05 * np.sin(3 * t) * 0.9, (np.sin(t) + 2 * np.sin(2 * t)) * 0.62, (np.cos(t) - 2 * np.cos(2 * t)) * 0.62] + kn + [0.4, 0, 0]
        V2, F2 = braid(np.vstack([k, k[:1]]), 0.95); e = kn + np.array([[1.0, 0.4, 0.6], [3.2, 1.6, 2.0], [6.5, 2.4, 2.7], [9.5, 2.1, 1.9]]); V3, F3 = braid(smooth_path(e, 8), 0.95)
        if parts: return p, (V2, F2), (V3, F3)
        return np.vstack([V, V2, V3]), np.vstack([F, F2 + len(V), F3 + len(V) + len(V2)])

    def _pads(s):
        src = open(os.path.join(REPO, "kedge", "wires37.py")).read(); ns = {}; exec(re.search(r"^def _row.*?(?=^# wire number)", src, re.M | re.S).group(0), ns); return ns["PAD"]

    def _board(s, n):
        """the boards at their places in the CAD, with the parts one sees on the real ones"""
        L = s.P["LAY"]; PAD = getattr(s, "_pad", None) or s._pads(); s._pad = PAD
        if n not in L and n != "camera": return None
        b = Build(); g = lambda pre, z: [b.cyl((x, y, z - 0.02), (x, y, z + 0.12), 0.85, M("gold"), seg=14) and b.ball((x, y, z + 0.1), 0.62, M("tin"), (1, 1, 0.55)) for k, (x, y, zz) in PAD.items() if k.startswith(pre)]
        rs = np.random.default_rng(abs(hash(n)) % 1000 if False else len(n) * 7 + ord(n[-1])); x, y, z = L.get(n, (0, 0, 0))
        def smd(x0, x1, y0, y1, zt, k):
            for _ in range(k):
                a, c = rs.uniform(x0, x1), rs.uniform(y0, y1); w = (1.0, 0.5) if rs.random() < 0.5 else (0.5, 1.0); mm = "ceramic" if rs.random() < 0.6 else "ic"
                b.box((a - w[0] / 2, c - w[1] / 2, zt), (a + w[0] / 2, c + w[1] / 2, zt + 0.5), M(mm), 0.05, 1); q = 0.18
                for t in (-1, 1): b.box((a - w[0] / 2 - 0.02 if w[0] < w[1] else a + t * (w[0] / 2 - q / 2) - q / 2, c - w[1] / 2 - 0.02 if w[0] > w[1] else c + t * (w[1] / 2 - q / 2) - q / 2, zt), (a + w[0] / 2 + 0.02 if w[0] < w[1] else a + t * (w[0] / 2 - q / 2) + q / 2, c + w[1] / 2 + 0.02 if w[0] > w[1] else c + t * (w[1] / 2 - q / 2) + q / 2, zt + 0.52), M("tin"), 0.0)
        def chip(x0, x1, y0, y1, zt, h, along="x", k=8):
            b.box((x0, y0, zt + 0.1), (x1, y1, zt + h), M("ic"), 0.12)
            for i in range(k):
                u = (i + 0.5) / k
                for sd in (-1, 1):
                    if along == "x": cx = x0 + (x1 - x0) * u; e = y1 if sd > 0 else y0; b.box((cx - 0.14, min(e, e + sd * 0.8), zt), (cx + 0.14, max(e, e + sd * 0.8), zt + 0.22), M("tin"), 0.0)
                    else: cy = y0 + (y1 - y0) * u; e = x1 if sd > 0 else x0; b.box((min(e, e + sd * 0.8), cy - 0.14, zt), (max(e, e + sd * 0.8), cy + 0.14, zt + 0.22), M("tin"), 0.0)
        if n == "xiao":
            b.box((x, -8.87, z), (x + 22.75, 8.87, z + 1.2), M("pcb_black"), 0.5); zt = z + 1.2; b.box((x + 2.2, -6.0, zt), (x + 13.6, 6.0, zt + 2.2), M("tin"), 0.35); b.box((x + 15.4, -4.5, zt), (x + 22.75, 4.5, zt + 3.2), M("steel_x"), 1.4, 4)
            for i in range(7):
                for sd in (-1, 1): b.cyl((x + 3.1 + 2.54 * i, sd * 8.0, z - 0.02), (x + 3.1 + 2.54 * i, sd * 8.0, zt + 0.06), 0.85, M("gold"), seg=14)
            b.box((x + 14.0, 5.0, zt), (x + 15.0, 6.0, zt + 0.6), M("led"), 0.1); b.box((x + 14.0, -6.6, zt), (x + 15.2, -5.2, zt + 1.0), M("white"), 0.1)
        elif n.startswith("drv"):
            b.box((x, -6.35, z), (x + 20.31, 6.35, z + 1.6), M("pcb_green"), 0.25); zt = z + 1.6; chip(x + 8.6, x + 13.6, -2.2, 2.2, zt, 1.1, "x", 8); smd(x + 3, x + 7.6, -3.2, 3.2, zt, 6); smd(x + 14.6, x + 18, -3.0, 3.0, zt, 6)
            for i in range(8):
                for sd in (-1, 1): b.cyl((x + 1.34 + 2.54 * i, sd * 5.1, z - 0.02), (x + 1.34 + 2.54 * i, sd * 5.1, zt + 0.05), 0.9, M("gold"), seg=14)
        elif n == "ina219":
            b.box((x, -10.16, z), (x + 25.69, 10.16, z + 1.6), M("pcb_black"), 1.6, 3); zt = z + 1.6; chip(x + 10, x + 13, -3.4, -0.4, zt, 1.1, "x", 4); b.box((x + 9.0, 2.2, zt), (x + 15.4, 5.4, zt + 0.6), M("ic"), 0.1); smd(x + 4, x + 22, -7, 1, zt, 10); b.box((x + 0.4, -3.0, zt), (x + 4.6, 3.0, zt + 2.9), M("jst"), 0.2); b.box((x + 21.1, -3.0, zt), (x + 25.3, 3.0, zt + 2.9), M("jst"), 0.2); g("ina_", zt)
        elif n == "bno085":
            b.box((x, -11.38, z), (x + 25.72, 11.38, z + 1.6), M("pcb_black"), 1.6, 3); zt = z + 1.6; b.box((x + 10.4, -1.9, zt), (x + 15.6, 1.9, zt + 1.1), M("ic"), 0.1); smd(x + 4, x + 22, -7.5, 7.5, zt, 14); b.box((x + 0.4, -3.0, zt), (x + 4.6, 3.0, zt + 2.9), M("jst"), 0.2); b.box((x + 21.1, -3.0, zt), (x + 25.3, 3.0, zt + 2.9), M("jst"), 0.2); g("bno_", zt)
        elif n == "mp1584":
            b.box((x, y - 8.48, z), (x + 22.26, y + 8.48, z + 1.2), M("pcb_blue"), 0.2); zt = z + 1.2; b.box((x + 11.2, y - 3.4, zt), (x + 18.0, y + 3.4, zt + 2.8), M("inductor"), 0.8, 3); chip(x + 5, x + 8.9, y - 2, y + 2, zt, 1.3, "y", 4); smd(x + 3, x + 10.5, y - 6, y - 3, zt, 6); b.cyl((x + 7, y + 5.4, zt), (x + 7, y + 5.4, zt + 1.4), 1.6, M("tin")); b.box((x + 11, y + 4.0, zt), (x + 15, y + 6.4, zt + 1.4), M("ceramic"), 0.1); g("mp_", zt)
        elif n == "vtx":
            src = open(os.path.join(REPO, "kedge", "kedge_v37.py")).read(); pts = eval(re.search(r"^VTX_PTS = (.*)$", src, re.M).group(1)); k = len(pts); zz = (z, z + 1.0)
            V = [(x + p, y + q, h) for h in zz for p, q in pts]; b._add(V, [list(range(k))[::-1], list(range(k, 2 * k))] + [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)], M("pcb_red")); zt = zz[1]
            b.box((x + 15.4, y - 6.4, zt), (x + 29.0, y + 5.2, z + 5.9), M("tin"), 0.3); smd(x + 30.5, x + 38, y - 6.4, y - 2, zt, 8); smd(x + 5, x + 13, y - 1, y + 4, zt, 7); b.cyl((x + 37.8, y - 4.6, zt), (x + 37.8, y - 4.6, zt + 1.4), 1.2, M("gold")); g("vtx_", zt)
        elif n == "bms_2s":
            y0, y1 = 9.8, 11.9; b.box((x, 10.9, z), (x + 40.8, 11.9, z + 8.0), M("pcb_blue"), 0.1)
            for q in (8.0, 15.5, 23.0): b.box((x + q, 9.85, z + 1.8), (x + q + 5.0, 10.9, z + 5.8), M("ic"), 0.1)
            for q in (1.2, 39.0): b.box((x + q - 0.9, 10.8, z + 0.6), (x + q + 0.9, 10.92, z + 7.4), M("gold"), 0.0)
        elif n == "camera":
            zc = -2.4; b.box((4.0, -7.0, -9.7), (15.6, 7.0, 4.9), M("black"), 0.7, 3); b.box((15.6, -7.0, -9.7), (17.2, 7.0, 4.9), M("pcb_black"), 0.1); b.box((17.2, -3.0, -6.0), (19.5, 3.0, -1.0), M("jst"), 0.2)
            b.cyl((1.6, 0, zc), (4.2, 0, zc), 4.0, M("black"), seg=48); b.cyl((1.2, 0, zc), (1.6, 0, zc), 3.7, M("black"), 4.0, seg=48); b.ball((3.2, 0, zc), 3.0, G.glass_lens(), (0.72, 1, 1))
        return b

    def _wires(s):
        w = json.load(open(os.path.join(s.dir, "wirepath.json"))); W = {x["n"]: x for x in json.load(open(os.path.join(DATA, "wires.json")))["wires"]}; od = {"22 AWG": 1.7, "24 AWG": 1.6, "26 AWG": 1.3, "28 AWG": 1.2}
        by = {}
        for x in w["wires"]:
            i = W[x["n"]]; p = np.array(x["path"], float)
            if len(p) < 2: continue
            for _ in range(2): p[1:-1] = 0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:]
            pd = i["pads"]
            if np.linalg.norm(p[0] - pd[0]) > np.linalg.norm(p[-1] - pd[0]): pd = pd[::-1]
            q = resample(smooth_path(np.vstack([[pd[0]], p, [pd[-1]]]) if np.linalg.norm(p[0] - pd[0]) < 3 and np.linalg.norm(p[-1] - pd[-1]) < 3 else p, 4), 0.5)
            v, f = tube(q, od.get(i["g"], 1.3) * 0.46, 10); by.setdefault(i["col"].split("/")[0], []).append((v, f))
            if s.ways is not None: s.ways.setdefault((i["way"], i["col"].split("/")[0]), []).append((v, f))
        if s.ways is not None: return                                     # the building film makes its own pieces out of them
        for c, L in by.items():
            n = 0; V, F = [], []
            for v, f in L: V.append(v); F.append(f + n); n += len(v)
            s.O["wires_" + c] = obj("dart_wires_" + c, mesh("wires_" + c, np.vstack(V) * MM, np.vstack(F), M("wire_" + c), smooth=80), s.col, s.root)

    def _span(s, side, deg):
        """the free piece of the drill leads between slot and arm: a fixed length that bows up when the arm swings (same curve as the CAD's)"""
        out = []
        for q in s.P["LEADS"][side]["path"]:
            R = Rot((0, 1, 0), deg)[:3, :3]; a, ta = np.array(q["A"], float), np.array(q["tA"], float); b = np.array(s.piv["pod" + side]) + R @ np.array(q["B_local"]); tb = R @ np.array(q["tB_local"]); L0 = q.get("L0") or 9.0; ch = np.linalg.norm(b - a); t = np.linspace(0, 1, 30)[:, None]
            f = lambda k: (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * (a + k * ch * ta) + 3 * (1 - t) * t ** 2 * (b + k * ch * tb) + t ** 3 * b
            lo, hi = 0.0, 8.0
            for _ in range(40):
                m = (lo + hi) / 2; lo, hi = (m, hi) if np.linalg.norm(np.diff(f(m), axis=0), axis=1).sum() < L0 else (lo, m)
            out.append(np.vstack([[a - [0, 0.5 * np.sign(a[1]), 0]], f(lo)]))
        return out

    def pose(s, leg=0.0, podL=0.0, podR=None, augL=0.0, augR=0.0, root=None):
        """angles in degrees as in parts.json (leg 0..178, pods 0..49.75), root 4x4 in mm"""
        podR = podL if podR is None else podR; A = {k: Rot((0, 1, 0), d) for k, d in (("leg", -leg), ("podL", podL), ("podR", podR), ("axle", 0.5 * (podL + podR)))}
        for k, R in A.items(): s.g[k].matrix_basis = mat(T(s.piv[k]) @ R)
        s.g["augL"].matrix_basis = mat(Rot((1, 0, 0), augL)); s.g["augR"].matrix_basis = mat(Rot((1, 0, 0), augR))
        if root is not None: s.root.matrix_basis = mat(root)
        for sd, d in (("L", podL), ("R", podR)):
            for i, p in enumerate(s._span(sd, d)):
                nm = f"dart_span_{sd}{i}"; v, f = tube(p, 0.55, 10); o = bpy.data.objects.get(nm)
                if o is None: o = obj(nm, mesh(nm, v * MM, f, M("wire_red" if i == 0 else "wire_black"), smooth=80), s.col, s.root); s.O[nm] = o
                else: o.data.vertices.foreach_set("co", (v * MM).astype(np.float32).ravel()); o.data.update()

    def explode(s, k=1.0, extra=None):
        """parts drawn apart along the ways given in parts.json"""
        for n, o in s.O.items():
            p = s.PJ.get(n); d = (extra or {}).get(n) or (p.get("explode") if p else None)
            if d: o.matrix_basis = Matrix.Translation(Vector([x * k * MM for x in d])) @ o.matrix_basis


# ---------------------------------------------------------------------------------------------- the launcher
class Launcher:
    GREY = ("frame_deck", "frame_ebay", "motor_plate", "winch_bracket", "winch_frame", "launch_rail", "launch_spacer", "launch_winch_key")
    def __init__(s, data, col="BASE", crank=False, bar=False, blue="#1546d2", grey="#a3a7ab", jetson=True, springs=("l", "r", "m")):
        s.info = json.load(open(os.path.join(data, "base.json"))); Z = np.load(os.path.join(data, "base_mesh.npz")); s.kin = BaseKin(s.info); s.col = col; s.O, s.att = {}, {}; s.springs = springs
        s.root = bpy.data.objects.new("launcher", None); coll(col).objects.link(s.root)
        BL, GR, CF, SOFT, WH = G.pla("blue", blue, 0.33), G.pla("grey", grey, 0.38), G.ppacf(), G.tpu("soft", "#ff6a13"), G.pla("white", "#e4e4e0", 0.38); P = s.info["parts"]; s.M0 = {k: np.array(p["M0"], float) for k, p in P.items()}
        ghost = json.load(open(os.path.join(data, "base.json")))["joints"]
        for k, p in P.items():
            if k in ("crank_w", "dummy", "launch_dart", "s:crank", "s:ext") or (k in ("crank", "ext") and not crank) or (k == "bar" and not bar) or re.match(r"launch_spring_[lrm]_\d", k) or (k.startswith("launch_spring_") and k.split("_")[2] not in springs) or (k == "base_jetson" and not jetson): continue
            v, f = Z[k + "|v"].astype(float), Z[k + "|f"].astype(np.int64); m = p.get("material"); mi = None; up = (0, 0, 1)
            if p.get("print_tf") is not None: up = np.array(p["print_tf"])[2, :3]
            if k.startswith("s:"): ms = [M("zinc")]
            elif k.startswith("i:"): ms = [M("brass")]
            elif k in ("crank", "ext"): ms = [G.pla("orange", "#ff6a13")]
            elif k == "bar": ms = [G.pla("red", "#d3140c")]
            elif m == "PLA": ms = [GR if k.startswith(s.GREY) else WH if "_sw_" in k else BL]
            elif m == "PPA-CF": ms = [CF]
            elif m == "TPU": ms = [SOFT]
            else: ms, mi = s._bought(k, p, v, f)
            if ms is None: continue
            if mi is None: v, f = weld(v, f)
            o = obj("base_" + k, mesh(k, v * MM, f, ms, mi), col, s.root); o["print_up"] = [float(x) for x in up]; o["dirt"] = 0.0; o["dirt_z"] = -1.0; s.O[k] = o
            if ":" in k or k in ("crank", "ext", "bar"):
                h = "launch_carriage_yoke" if "yoke" in k else "winch_gear" if "winch gear hub" in k else "launch_sleeve" if k in ("crank", "ext") else None
                if h: s.att[k] = (h, np.linalg.inv(s.M0[h]) @ s.M0[k])
        s.set({})

    def _bought(s, k, p, v, f):
        c = v[f].mean(1)
        if k == "motor_gearbox": return s._motor(v, f, c)
        if k in ("launch_sprag", "launch_backstop"): return [M("steel")], None
        if k.startswith("launch_spring"): return [M("spring")], None
        if k == "winch_line_pack": return [G.wound(axis=int(np.argmin(np.ptp(v, axis=0))))], None
        t = dict(motor_white_wheel="nylon", motor_wheel_pin="steel", motor_disc_screws="zinc", motor_shear_pins="filament", frame_pcb_esp32="pcb_black", frame_pcb_bts7960="pcb_blue", frame_perfboard="pcb_green", frame_fuse_20a="fuse", base_jetson="black")
        return ([M(t[k])], None) if k in t else (None, None)

    def _motor(s, v, f, c):
        return [M("cast"), M("can")], np.zeros(len(f), int)

    def world(s, J): return s.kin.world(J)

    def set(s, J, off=(0, 0, 0)):
        """J: joint values (degrees, mm). off: the whole launcher moved (mm)"""
        W = s.kin.world(J); P = s.info["parts"]; pos = {}
        for k, o in s.O.items():
            p = P[k]
            if k in s.att: continue
            pos[k] = (W[p["joint"]] if p.get("joint") else np.eye(4)) @ np.array(p["place"], float) if "place" in p else s.M0[k]; o.matrix_basis = mat(pos[k])
        for k, (h, L) in s.att.items(): s.O[k].matrix_basis = mat(pos[h] @ L)
        s.root.matrix_basis = mat(T(off)); s.pos = pos; s._coils(pos)

    def _coils(s, pos):
        """extension springs, close wound when free: 16 mm outside, 1.37 mm wire, 103 turns (the shop's data in params.py)"""
        sp = s.info["spring"]; wire, od = sp["wire"], sp["od"]; HL = 12.0; turns = int(round((sp["free_len"] - 2 * HL) / wire)); R = (od - wire) / 2
        for q in s.springs:
            a, c = (pos.get(f"launch_spring_{q}_hook_{e}") for e in "ac")
            if a is None: continue
            A, C = a[:3, 3], c[:3, 3]; d = A - C; L = np.linalg.norm(d); d /= L; n0, n1 = C + d * HL, A - d * HL; z = np.array([0, 0, 1.0]); e1 = z - d * (z @ d); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); k = 22; t = np.linspace(0, turns, turns * k + 1)
            p = n0 + np.outer(t / turns, n1 - n0) + R * (np.cos(2 * math.pi * t)[:, None] * e1 + np.sin(2 * math.pi * t)[:, None] * e2); v, f = tube(p, wire / 2, 8); nm = f"base_coil_{q}"; o = bpy.data.objects.get(nm)
            if o is None: o = obj(nm, mesh(nm, v * MM, f, M("spring"), smooth=80), s.col, s.root); o["dirt"] = 0.0; o["dirt_z"] = -1.0
            else: o.data.vertices.foreach_set("co", (v * MM).astype(np.float32).ravel()); o.data.update()
