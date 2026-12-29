"""The exported model (export.py) -> site/explore/model.js: thinned, quantised, gzipped, base64.
    <python with numpy, meshoptimizer> site/explore/src/build.py MACHINE.npz"""
import os, sys, json, gzip, base64, fnmatch
import numpy as np
import meshoptimizer as mo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parts as PARTS

# colours of the page, by the film's material names: (colour, metalness, roughness, opacity)
C = dict(ppacf=("#23262b", .15, .62), pla_blue=("#2456c9", .05, .45), pla_grey=("#9da3ab", .05, .5), pla_white=("#e6e6e1", 0, .5), pla_drill=("#e8622c", .05, .45),
         tpu_soft=("#e8622c", 0, .7), petg=("#cfe6f0", .1, .15, .22), black=("#17191d", .1, .55), white=("#e8e8e4", 0, .5),
         zinc=("#c3c8cf", .85, .35), steel=("#b4b9c0", .9, .32), steel_x=("#b4b9c0", .9, .32), steel_y=("#b4b9c0", .9, .32), spring=("#c9ced6", .9, .28), brass=("#c9a24a", .85, .35),
         gold=("#d8ae4b", .9, .3), tin=("#c6cace", .8, .35), can=("#b7bcc3", .8, .4), cast=("#8b9098", .7, .5), cell=("#2f6fb5", .3, .4), cap_blue=("#2148b8", .2, .35), ceramic=("#b79f76", 0, .5),
         ic=("#111215", .2, .5), inductor=("#3b3e44", .4, .5), jst=("#e9e6d8", 0, .55), led=("#ffd34d", 0, .4), lens=("#06080c", .4, .1), flex=("#a87b35", .4, .5), putty=("#80848b", .2, .7),
         pcb_black=("#14171c", .1, .4), pcb_blue=("#17468c", .1, .4), pcb_green=("#1c6a45", .1, .4), pcb_red=("#9b1f1f", .1, .4),
         nylon=("#e7e7df", 0, .5), filament=("#e8622c", 0, .5), fuse=("#e2b13c", .2, .4), rope=("#f0b429", 0, .75), wound=("#f0b429", 0, .75),
         wire_red=("#c92a20", 0, .45), wire_black=("#101114", 0, .45), wire_white=("#e6e6e6", 0, .45), wire_yellow=("#e9bd1f", 0, .45), wire_blue=("#2a63c4", 0, .45), wire_green=("#2b9a52", 0, .45),
         wire_orange=("#e8622c", 0, .45), wire_grey=("#8b8f96", 0, .45), wire_purple=("#7a49b0", 0, .45),
         el_alu=("#8d929a", .8, .35), el_cool=("#202228", .6, .4), el_term=("#1f7a3a", 0, .45), el_cap=("#1b3f9e", .2, .35), el_white=("#e8e8e4", 0, .45), el_wrap=("#262a31", .1, .55),
         el_plate=("#353a43", .35, .6), el_red=("#c4140c", 0, .4), el_yellow=("#f0b000", 0, .4), el_case=("#2e3138", .4, .4),
         brio_alu=("#b9bdc4", .85, .3), brio_black=("#141518", .2, .45), brio_soft=("#24262a", 0, .7), brio_glass=("#0b1226", .5, .08), brio_iris=("#1c2c55", .4, .2), brio_led=("#7ef0a0", 0, .4),
         rc_case=("#9096a0", .75, .4), rc_end=("#c0c4ca", .75, .35), rc_glass=("#0e1620", .3, .1), rc_digit=("#ff453a", 0, .4), rc_ink=("#d8dbe0", 0, .5))

table = [(r, "dart", r[0] in PARTS.DART_ELECTRIC) for r in PARTS.DART] + [(r, "launcher", False) for r in PARTS.LAUNCHER] + [(r, "launcher", True) for r in PARTS.ELECTRONICS]
src = np.load(sys.argv[1]); meta = json.loads(str(src["meta"])); objs = meta["objects"]; extra = meta["extra"]

owner = {}
for i, o in enumerate(objs):
    hits = []
    for n, (row, grp, el) in enumerate(table):
        for pat in row[4].split():
            if pat == o["name"]: hits.append((2, n))
            elif pat.endswith("*") and o["name"].startswith(pat[:-1]): hits.append((1, n))
    if not hits: sys.exit("no part for " + o["name"])
    owner[i] = max(hits)[1]


def weld(v, f, tol=0.002):
    k = np.round(v / tol).astype(np.int64); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    f = inv.reshape(-1)[f]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return v[first].astype(np.float32), f[ok]


def thin(name, v, f):
    """fewer triangles, the shape kept within err millimetres"""
    v, f = weld(v, f)
    dart = name.startswith("dart_"); thread = name == "rope" or name.startswith(("dart_wires", "dart_rope", "dart_knot", "dart_ends"))
    err = 0.14 if dart else 0.45
    cap = 20000 if name == "dart_frame" else 3200 if dart else 3600
    if name == "rope": cap, err = 5000, 0.6
    elif name.startswith("dart_wires"): cap, err = 1100, 0.25
    elif name in ("dart_rope", "dart_knot", "dart_ends"): cap, err = 500, 0.2
    elif name.startswith("base_coil"): cap = 4200
    elif name.startswith(("base_s:", "base_i:", "dart_insert", "dart_screw")): cap, err = 90, 0.3
    idx = f.astype(np.uint32).reshape(-1)
    for step in range(5):
        if len(idx) // 3 <= 60: break
        dst = np.zeros(len(idx), np.uint32)
        n = mo.simplify(dst, idx, v, target_index_count=max(36, min(cap * 3, len(idx))) if len(idx) > cap * 3 else 36, target_error=err * (1.6 ** step), options=mo.SIMPLIFY_ERROR_ABSOLUTE)
        out = dst[:n]
        if n // 3 <= cap * 1.15: idx = out; break
        idx = out
    if thread and len(idx) // 3 > cap * 1.3:
        dst = np.zeros(len(idx), np.uint32); n = mo.simplify_sloppy(dst, idx, v, target_index_count=cap * 3, target_error=4.0 * mo.simplify_scale(v) ** 0); idx = dst[:n]
    f = idx.reshape(-1, 3).astype(np.int64)
    used, inv = np.unique(f, return_inverse=True)
    return v[used], inv.reshape(-1, 3)


groups = {}                                                       # (part, material, joint) -> [(v, f)]
for i, o in enumerate(objs):
    v, f, mi = src[f"v{i}"].astype(float), src[f"f{i}"].astype(np.int64), src[f"m{i}"]
    for k, mat in enumerate(o["mats"]):
        sel = f[mi == k] if len(o["mats"]) > 1 else f
        if not len(sel): continue
        used, inv = np.unique(sel, return_inverse=True)
        tv, tf = thin(o["name"], v[used], inv.reshape(-1, 3))
        if not len(tf): continue
        if mat not in C: sys.exit("no colour for " + mat)
        j = o["joint"][5:] if o["joint"].startswith("dart_") else ""
        groups.setdefault((owner[i], mat, j), []).append((tv, tf))

lo = np.min([v.min(0) for g in groups.values() for v, _ in g], 0); hi = np.max([v.max(0) for g in groups.values() for v, _ in g], 0)
mid, step = (lo + hi) / 2, float((hi - lo).max() / 65000)
blob, meshes, tris = bytearray(), [], 0
def put(a):
    while len(blob) % 4: blob.append(0)
    at = len(blob); blob.extend(a.tobytes()); return at

order = sorted({p for p, _, _ in groups}); index = {p: k for k, p in enumerate(order)}
for (p, mat, j), pieces in sorted(groups.items()):
    V, F, n = [], [], 0
    def flush():
        global tris, V, F, n
        if not V: return
        v = np.vstack(V); f = np.vstack(F); q = np.round((v - mid) / step).astype(np.int16); tris += len(f)
        meshes.append([index[p], mat, j, put(q), len(q), put(f.astype(np.uint16)), len(f) * 3])
        V, F, n = [], [], 0
    for v, f in pieces:
        if len(v) > 65535: sys.exit("piece too big")
        if n + len(v) > 65535: flush()
        V.append(v); F.append(f + n); n += len(v)
    flush()

out_parts = []
for p in order:
    row, grp, el = table[p]
    out_parts.append(dict(k=row[0], n=row[1], d=row[2], s=row[3], g=grp, e=int(el)))
used = {m[1] for m in meshes}
head = dict(mid=mid.round(4).tolist(), step=step, parts=out_parts, meshes=meshes, mats={k: C[k] for k in used}, piv=extra["piv"], stroke=extra["stroke"], R=extra["R"])
packed = gzip.compress(bytes(blob), 9, mtime=0)
js = "/* made by site/explore/src/build.py from our own part files; do not edit */\nwindow.GS_MODEL=" + json.dumps(head, separators=(",", ":"), ensure_ascii=False) + ";\nwindow.GS_DATA=\"" + base64.b64encode(packed).decode() + "\";\n"
open(os.path.join(HERE, "..", "model.js"), "w").write(js)
print(f"parts {len(out_parts)}  meshes {len(meshes)}  triangles {tris}  raw {len(blob)/1e6:.2f} MB  gz {len(packed)/1e6:.2f} MB  model.js {len(js)/1e6:.2f} MB")
