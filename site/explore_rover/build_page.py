"""The classroom set -> index.html, one file that works offline.
    <python with numpy, meshoptimizer> build_page.py STLFOLDER NODEFOLDER     (STLFOLDER: from make_stl.py; NODEFOLDER: has node_modules with three and esbuild)"""
import os, sys, json, gzip, base64, html, subprocess, tempfile, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "explore", "src"); sys.path.insert(0, KIT); sys.dont_write_bytecode = True
from common import stl, thin
stls, mods = sys.argv[1], os.path.abspath(sys.argv[2])
COLOUR = dict(side_wheel_side="#2456c9", side_pawl_side="#3a6fe0", winch="#e8622c", pawl="#e9bd1f", wheels_rear="#3b3f48", wheels_front="#3b3f48", anchor_plate="#b9bdc2", anchor_screw="#b9bdc2", anchor_peg="#b9bdc2")
data = {n: stl(os.path.join(stls, n + ".stl")) for n in COLOUR}
step = float(max(np.abs(v).max() for v, _ in data.values()) / 32000)
blob, meshes, tris = bytearray(), [], 0
def put(a):
    while len(blob) % 4: blob.append(0)
    at = len(blob); blob.extend(a.tobytes()); return at
for name, (v, f) in data.items():
    v, f = thin(name, v.astype(float), f.astype(np.int64), 1.2, 1500 if name.startswith("anchor") else 2600); tris += len(f)
    meshes.append([name, COLOUR[name], put(np.round(v / step).astype(np.int16)), len(v), put(f.astype(np.uint16)), len(f) * 3])
D = dict(step=step, geom=json.load(open(os.path.join(stls, "geom.json"))), meshes=meshes, blob=base64.b64encode(gzip.compress(bytes(blob), 9, mtime=0)).decode())
with tempfile.TemporaryDirectory(dir=mods) as d:
    shutil.copy(os.path.join(HERE, "teach.js"), d)
    js = subprocess.check_output([os.path.join(mods, "node_modules", ".bin", "esbuild"), os.path.join(d, "teach.js"), "--bundle", "--minify", "--format=iife", "--target=es2020", "--legal-comments=none"], text=True)
cards = []
for m in json.load(open(os.path.join(KIT, "models.json"))):
    pic = base64.b64encode(open(os.path.join(KIT, "thumbs", m["id"] + ".jpg"), "rb").read()).decode(); here = ' aria-current="page"' if m["id"] == "explore_rover" else ""
    cards.append(f'<a href="../{m["id"]}/index.html"{here}><img src="data:image/jpeg;base64,{pic}" alt="">{html.escape(m["name"])}</a>')
licence = open(os.path.join(HERE, "..", "explore", "LICENSE_three.txt")).read().replace("*/", "* /")
page = open(os.path.join(HERE, "teach.page.html")).read()
for k, x in (("{{row}}", '<nav id="models" aria-label="The three models">' + "".join(cards) + "</nav>"), ("/*DATA*/", "window.GS_D=" + json.dumps(D, separators=(",", ":"))),
             ("/*APP*/", "/*\n" + licence + "*/\n" + js.replace("</script", "<\\/script"))):
    assert page.count(k) == 1; page = page.replace(k, x)
open(os.path.join(HERE, "index.html"), "w").write(page)
print(f"index.html {len(page.encode()) / 1000:.0f} kB, {tris} triangles")
