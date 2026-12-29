"""The whole machine as the film builds it (dart, launcher, electronics) -> OUT.npz, millimetres in the launcher's own frame (x forward, z up).
    <python with bpy> site/explore/src/export.py OUT.npz        (run from anywhere; needs the repository's film code, docs/media/src)
The main computer is a plain block drawn here. No maker's model is read."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
T = os.path.join(REPO, "docs", "media", "src", "toons"); sys.path[:0] = [os.path.dirname(T), T]; os.environ["GS_REPO"] = REPO
os.environ["GS_JETSON"] = "/nonexistent"                        # never the maker's own model
OUT = os.path.abspath(sys.argv[1]); sys.argv = [sys.argv[0]]
import numpy as np, bpy
import film, film_base as FB, gs_models as D

def own_computer(m):
    """main computer: our own simple block of the same size: a dark box, a finned cooler, a row of plugs"""
    b = D.Build(); x0, x1, y0, y1, z = -43.2, 47.3, -55.0, 48.0, -165.0
    b.box((x0, y0, z), (x1, y1, z + 10), m["black"], 1.5)
    b.box((x0 + 12, y0 + 12, z + 10), (x1 - 22, y1 - 12, z + 16), m["cool"], 0.6)
    for k in range(9):
        y = y0 + 13 + k * (y1 - y0 - 28) / 8; b.box((x0 + 12, y, z + 16), (x1 - 22, y + 2, z + 33), m["cool"], 0.4)
    for k in range(4): b.box((x1 - 14, y0 + 8 + 24 * k, z + 10), (x1 - 1, y0 + 24 + 24 * k, z + 22), m["alu"], 0.8)
    return b

FB.MAKERS["computer"] = own_computer
film.load()
import gs_render as Rr, gs_models as GM
Rr.clean(); Rr.setup(320, 180, 1, threads=4)
fr = film.SHOTS["bu2c_launcher"]["f"](dict(w=320, h=180))
bpy.context.view_layer.update()
droot, lroot = bpy.data.objects["dart"], bpy.data.objects["launcher"]
info = json.load(open(os.path.join(FB.SH.DATA, "base.json")))
seat = np.array(info["dart_place"], float)                     # dart frame -> launcher frame (mm)
out, names = {}, []
dg = bpy.context.evaluated_depsgraph_get()

def under(o, root):
    while o:
        if o == root: return True
        o = o.parent
    return False

for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE"): continue
    where = "dart" if under(o, droot) else "launcher" if under(o, lroot) else None
    if not where: continue
    # matrix relative to the root, from the chain of parents (the roots themselves are moved and scaled by the film)
    root = droot if where == "dart" else lroot; M, q = np.eye(4), o
    while q != root:
        M = np.array(q.matrix_parent_inverse @ q.matrix_basis, float) @ M; q = q.parent
    e = o.evaluated_get(dg); me = e.to_mesh()
    me.calc_loop_triangles(); nt = len(me.loop_triangles)
    if not nt: e.to_mesh_clear(); continue
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float)
    f = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", f); f = f.reshape(-1, 3)
    mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", mi)
    v = (v @ M[:3, :3].T + M[:3, 3]) * 1000.0
    if where == "dart": v = v @ seat[:3, :3].T + seat[:3, 3]
    mats = [m.name if m else "none" for m in me.materials] or ["none"]
    k = len(names); names.append(dict(name=o.name, where=where, mats=mats, joint=(o.parent.name if o.parent else "")))
    out[f"v{k}"], out[f"f{k}"], out[f"m{k}"] = v.astype(np.float32), f.astype(np.int32), mi
    e.to_mesh_clear()

cols = {}
def colour(sock, depth=0):
    if sock.links and depth < 6:
        n = sock.links[0].from_node
        if n.type == "MIX": return colour([i for i in n.inputs if i.type == "RGBA"][0], depth + 1)
        if n.type == "VALTORGB": return list(n.color_ramp.evaluate(0.5))[:3]
        for i in n.inputs:
            if i.type == "RGBA": return colour(i, depth + 1)
    return list(sock.default_value)[:3]

for m in bpy.data.materials:
    if not m.node_tree: continue
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b: cols[m.name] = dict(rgb=[round(float(x), 4) for x in colour(b.inputs["Base Color"])], metal=round(float(b.inputs["Metallic"].default_value), 2), rough=round(float(b.inputs["Roughness"].default_value), 2), trans=round(float(b.inputs["Transmission Weight"].default_value), 2))
piv = {}
for n in ("dart_leg", "dart_podL", "dart_podR", "dart_augL", "dart_augR", "dart_axle"):
    q, M = bpy.data.objects.get(n), np.eye(4)
    if not q: continue
    while q != droot:
        M = np.array(q.matrix_parent_inverse @ q.matrix_basis, float) @ M; q = q.parent
    M[:3, 3] *= 1000.0; M = seat @ M; piv[n] = dict(at=M[:3, 3].round(3).tolist(), x=M[:3, 0].round(6).tolist(), y=M[:3, 1].round(6).tolist())
extra = dict(piv=piv, seat=seat.tolist(), R=info["R"], stroke=info["stroke"], joints={j["name"]: dict(origin=j["origin"]) for j in info["joints"]})
np.savez_compressed(OUT, meta=json.dumps(dict(objects=names, materials=cols, extra=extra)), **out)
print("objects", len(names), "triangles", sum(len(out[f"f{k}"]) for k in range(len(names))))
