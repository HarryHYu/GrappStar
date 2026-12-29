"""A machine's config and models -> its page folder: model.js and index.html (app.js is the same for every machine).
    <python with numpy, meshoptimizer> src/build.py machine.json MODELS [OUTFOLDER]
MODELS is the .npz of export.py, or a folder of .stl files (millimetres, z up), one per piece. OUTFOLDER: the folder of the config."""
import os, sys, json, gzip, base64, html
import numpy as np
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
    r = table[p]; d = dict(k=r["key"], n=r["name"], d=r.get("detail", ""), s=r.get("text", ""), g=r.get("group", "all"), e=int(bool(r.get("electric"))))
    for a, b in (("shift", "shift"), ("off", "way"), ("shell", "shell")):
        if a in r: d[b] = r[a]
    out_parts.append(d)
used = {m[1] for m in meshes}
head = dict(mid=mid.round(4).tolist(), step=step, config={k: v for k, v in CFG.items() if k != "parts"}, parts=out_parts, meshes=meshes, mats={k: C[k] for k in used}, **{k: extra[k] for k in ("piv", "stroke", "R") if k in extra})
packed = gzip.compress(bytes(blob), 9, mtime=0)
js = "/* made by site/explore/src/build.py from our own part files; do not edit */\nwindow.GS_MODEL=" + json.dumps(head, separators=(",", ":"), ensure_ascii=False) + ";\nwindow.GS_DATA=\"" + base64.b64encode(packed).decode() + "\";\n"
os.makedirs(OUT, exist_ok=True); open(os.path.join(OUT, "model.js"), "w").write(js)
TRY = '''<div id="try" hidden><h2 id="tryh"></h2><p id="tryp" aria-live="polite"></p>
    <div class="row"><span>Line</span><button class="step" data-line="high">High, 9 cm</button><button class="step" data-line="low">Low, 2 cm</button></div>
    <div class="row" id="anchors"><span>Anchor</span></div>
    <label class="row"><span>Pull</span><input type="range" id="pull" min="0" max="1000" value="0" aria-label="Pull the line"></label></div>'''
page = open(os.path.join(HERE, "page.html")).read()
brand = CFG.get("brand") or html.escape(CFG["name"]).replace("Star", "<b>Star</b>")
views = CFG["views"] + ([dict(id="how", label="How it works")] if CFG.get("how") else [])
buttons = "\n".join(f'    <button data-view="{v["id"]}" aria-pressed="{str(i == 0).lower()}">{html.escape(v["label"])}</button>' for i, v in enumerate(views))
# the row of the three models (only where the config says which of them this one is)
row = f'<p>{html.escape(CFG.get("hint", ""))}</p>'
if CFG.get("row"):
    cards = []
    for m in json.load(open(os.path.join(HERE, "models.json"))):
        pic = base64.b64encode(open(os.path.join(HERE, "thumbs", m["id"] + ".jpg"), "rb").read()).decode()
        here = ' aria-current="page"' if m["id"] == CFG["row"] else ""
        cards.append(f'<a href="../{m["id"]}/index.html"{here}><img src="data:image/jpeg;base64,{pic}" alt="">{html.escape(m["name"])}</a>')
    row = '<nav id="models" aria-label="The three models">' + "".join(cards) + "</nav>"
for k, v in dict(row=row, name=html.escape(CFG["name"]), brand=brand, description=html.escape(CFG.get("description", "")), note=html.escape(CFG.get("note", "")), buttons=buttons, **{"try": TRY if CFG.get("try") else ""}).items():
    page = page.replace("{{" + k + "}}", v)
open(os.path.join(OUT, "index.html"), "w").write(page)
print(f"parts {len(out_parts)}  meshes {len(meshes)}  triangles {tris}  raw {len(blob)/1e6:.2f} MB  gz {len(packed)/1e6:.2f} MB  model.js {len(js)/1e6:.2f} MB")
