"""A machine's config and models -> its page folder: model.js and index.html (app.js is the same for every machine).
    <python with numpy, meshoptimizer> src/build.py machine.json MODELS [OUTFOLDER]
MODELS is the .npz of export.py, or a folder of .stl files (millimetres, z up), one per piece. OUTFOLDER: the folder of the config."""
import os, sys, json, gzip, base64, html
import numpy as np
import meshoptimizer as mo
from common import C, HERE, load, pieces

CFG, src, meta, owner = load(sys.argv[1], sys.argv[2]); objs = meta["objects"]; extra = meta["extra"]; table = CFG["parts"]
measured = os.path.join(sys.argv[2], "geom.json")                  # where the things are that "try it" moves, written with the .stl files
if "try" in CFG and os.path.exists(measured): CFG["try"].update(json.load(open(measured)))
OUT = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(sys.argv[1])))
groups = {}                                                       # (part, material, joint) -> [(v, f)]
for i, mat, tv, tf in pieces(src, meta, 1.35):
    o = objs[i]; j = o["joint"][5:] if o["joint"].startswith("dart_") else ""
    groups.setdefault((owner[i], mat, j), []).append((tv, tf))

lo = np.min([v.min(0) for g in groups.values() for v, _ in g], 0); hi = np.max([v.max(0) for g in groups.values() for v, _ in g], 0)
mid, step = (lo + hi) / 2, max(float((hi - lo).max() / 65000), 0.04)      # 0.04 mm: far below a screen dot
# packed so that it compresses well: points and corners in the order they are used, stored as differences, low and high bytes apart
shuffled = lambda a: a.astype(np.uint16).view(np.uint8).reshape(-1, 2).T.reshape(-1).copy()
diffs = lambda q: shuffled(np.diff(q, axis=0, prepend=0).T.reshape(-1) & 0xffff) if len(q) else np.zeros(0, np.uint8)
def gaps(f):
    d = np.diff(f, prepend=0); return shuffled(np.where(d >= 0, 2 * d, -2 * d - 1) & 0xffff) if len(f) else np.zeros(0, np.uint8)
def packed_mesh(q, f, raw=False):
    f = f.reshape(-1).astype(np.uint32); order = np.zeros_like(f); mo.optimize_vertex_cache(order, f, vertex_count=len(q)); f = order
    used = np.array(list(dict.fromkeys(f.tolist())), np.int64); new = np.empty(len(q), np.int64); new[used] = np.arange(len(used)); q, f = q[used].astype(np.int32), new[f]
    return q, f
blob, full, meshes, tris = bytearray(), bytearray(), [], 0
LITE = CFG.get("lite"); lite_tris, boxes = [], {}
def putter(to):
    def put(a):
        while len(to) % 4: to.append(0)
        at = len(to); to.extend(a.tobytes()); return at
    return put
put, put_full = putter(blob), putter(full)

order = sorted({p for p, _, _ in groups}); index = {p: k for k, p in enumerate(order)}
for (p, mat, j), pieces in sorted(groups.items()):
    V, F, n = [], [], 0
    def flush():
        global tris, V, F, n
        if not V: return
        v = np.vstack(V); f = np.vstack(F); q = np.round((v - mid) / step).astype(np.int16); tris += len(f)
        q, f3 = packed_mesh(q, f, raw=True)
        if not LITE:
            meshes.append([index[p], mat, j, put(diffs(q)), len(q), put(gaps(f3)), len(f3)]); V, F, n = [], [], 0; return
        coarse = np.zeros(0, np.int64)
        big = float(np.ptp(q, axis=0).max()) * step
        if table[p]["key"] not in LITE["skip"].split() and big > 22:                     # no small screws in the light model
            pts = (q * step).astype(np.float32); src_i = f3.astype(np.uint32); want = max(36, int(len(f3) * LITE["keep"]) // 3 * 3); dst = np.zeros(len(src_i), np.uint32)
            got = mo.simplify(dst, src_i, pts, target_index_count=want, target_error=3.0, options=mo.SIMPLIFY_ERROR_ABSOLUTE)
            if got > want * 1.8: dst = np.zeros(len(src_i), np.uint32); got = mo.simplify_sloppy(dst, src_i, pts, target_index_count=want, target_error=0.04)
            coarse = dst[:got].astype(np.int64)
        used = np.array(list(dict.fromkeys(coarse.tolist())), np.int64); rest = np.setdiff1d(np.arange(len(q)), used); order = np.r_[used, rest].astype(np.int64)
        new = np.empty(len(q), np.int64); new[order] = np.arange(len(q)); q, f3, coarse = q[order], new[f3], new[coarse]; nc = len(used)
        lite_tris.append(len(coarse) // 3)
        meshes.append([index[p], mat, j, put(diffs(q[:nc])), nc, put(gaps(coarse)), len(coarse), put_full(diffs(q[nc:])), len(q), put_full(gaps(f3)), len(f3)])
        boxes.setdefault(p, []).extend([(q.min(0) * step + mid).tolist(), (q.max(0) * step + mid).tolist()])
        V, F, n = [], [], 0
    for v, f in pieces:
        if len(v) > 65535: sys.exit("piece too big")
        if n + len(v) > 65535: flush()
        V.append(v); F.append(f + n); n += len(v)
    flush()

out_parts = []
for p in order:
    r = table[p]; d = dict(k=r["key"], n=r["name"], d=r.get("detail", ""), s=r.get("text", ""), g=r.get("group", "all"), e=int(bool(r.get("electric"))))
    for a, b in (("shift", "shift"), ("off", "way"), ("shell", "shell")):
        if a in r: d[b] = r[a]
    if LITE: d["box"] = [round(float(x), 2) for x in np.r_[np.min(boxes[p], 0), np.max(boxes[p], 0)]]
    out_parts.append(d)
used = {m[1] for m in meshes}
head = dict(enc=1, mid=mid.round(4).tolist(), step=step, config={k: v for k, v in CFG.items() if k != "parts"}, parts=out_parts, meshes=meshes, mats={k: C[k] for k in used}, **{k: extra[k] for k in ("piv", "stroke", "R") if k in extra})
packed = gzip.compress(bytes(blob), 9, mtime=0)
js = "/* made by site/explore/src/build.py from our own part files; do not edit */\nwindow.GS_MODEL=" + json.dumps(head, separators=(",", ":"), ensure_ascii=False) + ";\nwindow.GS_DATA=\"" + base64.b64encode(packed).decode() + "\";\n"
os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, "model.js"), "w").write(js)
if LITE:
    more = "/* the full model, the second half: made by site/explore/src/build.py; do not edit */\nwindow.GS_FULL=\"" + base64.b64encode(gzip.compress(bytes(full), 9, mtime=0)).decode() + "\";\n"
    open(os.path.join(OUT, "model_full.js"), "w").write(more); print(f"light model {sum(lite_tris)} triangles, model.js {len(js) / 1e3:.0f} kB, model_full.js {len(more) / 1e3:.0f} kB")
TRY = '''<div id="try" hidden><h2 id="tryh"></h2><p id="tryp" aria-live="polite"></p>
    <div class="row"><span>Line</span><button class="step" data-line="high">High, 9 cm</button><button class="step" data-line="low">Low, 2 cm</button></div>
    <div class="row" id="anchors"><span>Anchor</span></div>
    <label class="row"><span>Pull</span><input type="range" id="pull" min="0" max="1000" value="0" aria-label="Pull the line"></label></div>'''
page = open(os.path.join(HERE, "page.html")).read()
brand = CFG.get("brand") or html.escape(CFG["name"]).replace("Star", "<b>Star</b>")
views = CFG["views"] + ([dict(id="how", label="How does it work?")] if CFG.get("how") else [])
buttons = "\n".join(f'    <button data-view="{v["id"]}" aria-pressed="{str(i == 0).lower()}">{html.escape(v["label"])}</button>' for i, v in enumerate(views))
# the row of the three models (only where the config says which of them this one is)
row = f'<p>{html.escape(CFG.get("hint", ""))}</p>'
if CFG.get("row"):
    cards = []
    for m in json.load(open(os.path.join(HERE, "models.json"))):
        pic = base64.b64encode(open(os.path.join(HERE, "thumbs", m["id"] + ".jpg"), "rb").read()).decode()
        here = ' aria-current="page"' if m["id"] == CFG["row"] else ""
        cards.append(f'<a href="../{m["id"]}/index.html"{here}><img src="data:image/jpeg;base64,{pic}" alt="">{html.escape(m["name"])}</a>')
    row = '<nav id="models" aria-label="The three models">' + "".join(cards) + "</nav>" + row      # the first thing to do stays under it
for k, v in dict(row=row, name=html.escape(CFG["name"]), brand=brand, description=html.escape(CFG.get("description", "")), note=html.escape(CFG.get("note", "")), buttons=buttons, **{"try": TRY if CFG.get("try") else ""}).items():
    page = page.replace("{{" + k + "}}", v)
open(os.path.join(OUT, "index.html"), "w").write(page)
print(f"parts {len(out_parts)}  meshes {len(meshes)}  triangles {tris}  raw {len(blob)/1e6:.2f} MB  gz {len(packed)/1e6:.2f} MB  model.js {len(js)/1e6:.2f} MB")
