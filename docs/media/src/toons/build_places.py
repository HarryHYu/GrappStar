"""Where every single part of the build is in every picture, without rendering: for labels that are put on finished pictures (over_build.py).
  python build_places.py dump bu2c_launcher [from=0] [to=..]     -> GS_FRAMES/toons/places/ID_FROM.npz: camera and place of every piece in every picture, and which of its points can be seen
  python build_places.py list                                     -> the pieces"""
import os, sys, math, json
import numpy as np
import film
from film import *


def dump(name, a, b, every=6, n=200):
    import bpy, gs_render as Rr, toon as K, anim as A; from mathutils import Vector
    film.load(); s = film.SHOTS[name]; Rr.clean(); K._m.clear(); sc = Rr.setup(480, 270, 1, threads=2, noise=0.5, exposure=0, look="AgX - Medium High Contrast", persistent=False, blur=False); fr = s["f"](dict(w=480, h=270)); b = min(b, s["n"] - 1)
    obs = {}
    IT = fr.PD + fr.PL
    for q in IT:
        for o, *_ in q.items: obs[o.name] = o
    for o in bpy.data.objects:
        if o.name.startswith(("dart_wires", "dart_rope", "dart_knot", "rope", "dart_span", "drill_lead", "dart_drill_lead")) and o.type in ("MESH", "CURVE"): obs[o.name] = o
    names = sorted(obs); pts = {}
    for k in names:
        o = obs[k]
        if o.type != "MESH" or not len(o.data.vertices): continue
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); f = np.array([p.center for p in o.data.polygons], np.float32) if len(o.data.polygons) < 200000 else v; r = np.random.default_rng(5); pts[k] = f[r.permutation(len(f))[:n]]
    import build_labels as BL
    want = {n for v in BL.P.values() for p in v[2] for n in names if n == p or p in BL.GROUP and n.startswith(BL.GROUP[p])}; dad = {o.parent for o in bpy.data.objects if o.parent}      # only pieces with a label are looked for; ground, rocks and rover do not stand in the way and only cost time
    for o in bpy.data.objects:
        if o.name not in obs and o not in dad and o.type in ("MESH", "CURVE", "EMPTY") and not o.name.startswith(("base_", "dart_", "el_")): o.hide_viewport = True
    I = list(range(a, b + 1)); CM, LE, MW, HI = [], [], np.zeros((len(I), len(names), 4, 4), np.float32), np.zeros((len(I), len(names)), bool); VIS = {}
    soft_ = ("frame", "cover", "hatch", "tail_plate")                    # what is glass in the first half of the build: one looks through it
    for z, i in enumerate(I):
        fr(i); sc.frame_set(i + 10); bpy.context.view_layer.update(); cam = sc.camera; CM.append(np.array(cam.matrix_world)); LE.append(cam.data.lens)
        for j, k in enumerate(names): MW[z, j] = np.array(obs[k].matrix_world); HI[z, j] = obs[k].hide_render
        if not every or i % every: continue                                # every=0: only the places (for build_labels.py follow)
        for k in names: obs[k].hide_viewport = obs[k].hide_render
        dg = bpy.context.evaluated_depsgraph_get(); e = cam.matrix_world.translation.copy()
        for j, k in enumerate(names):
            if HI[z, j] or k not in pts or k not in want: continue
            w = pts[k] @ MW[z, j][:3, :3].T + MW[z, j][:3, 3]; ok = []
            for m, p in enumerate(w):
                p = Vector(p); d = p - e; L = d.length; d.normalize(); s0 = e.copy(); left = L; hit = None
                for _ in range(8):
                    h, loc, nn, ix, ob, mm = sc.ray_cast(dg, s0, d, distance=left)
                    if not h: hit = None; break
                    if (loc - e).length > L * 0.997 or ob.name == k and (loc - e).length > L * 0.985: hit = None; break
                    if name == "bu1c_dart" and ob.name != k and any(q in ob.name for q in soft_): s0 = loc + d * L * 1e-4; left = L - (s0 - e).length; continue
                    hit = ob.name; break
                if hit is None: ok.append(m)
            VIS[(i, k)] = ok
        if z % 24 == 0: print(name, i, flush=True)
    out = os.path.join(film.FR, "places"); os.makedirs(out, exist_ok=True); q = os.path.join(out, f"{name}_{a:04d}.npz")
    np.savez_compressed(q, I=I, CM=np.array(CM), LE=np.array(LE), names=names, MW=MW, HI=HI, vis=json.dumps({f"{i}|{k}": v for (i, k), v in VIS.items()}), **{"p:" + k: v for k, v in pts.items()}); print("READY", q)
    json.dump([(q_.name, q_.ids, round(q_.click, 3), [o.name for o, *_ in q_.items]) for q_ in IT], open(os.path.join(out, name + "_parts.json"), "w"))


if __name__ == "__main__":
    o = dict(q.split("=", 1) for q in sys.argv if "=" in q); dump(sys.argv[2], int(o.get("from", 0)), int(o.get("to", 9999)), int(o.get("every", 6)))
