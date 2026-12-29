"""The exported model (export.py) -> site/explore/model.js: thinned, quantised, gzipped, base64.
    <python with numpy, meshoptimizer> site/explore/src/build.py MACHINE.npz"""
import os, sys, json, gzip, base64
import numpy as np
from common import C, HERE, table, load, pieces

src, meta, owner = load(sys.argv[1]); objs = meta["objects"]; extra = meta["extra"]
groups = {}                                                       # (part, material, joint) -> [(v, f)]
for i, mat, tv, tf in pieces(src, meta, 1.35):
    o = objs[i]; j = o["joint"][5:] if o["joint"].startswith("dart_") else ""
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
