"""Print file for the one box: 2 sticks, 2 ploughs (one set is spare). Sliced by the real Bambu Studio.  python plate.py"""
import os, sys, json, tempfile, zipfile, trimesh
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H+"/../../.."); sys.path.insert(0, R+"/base"); from tools import ready_to_print as T
ob = []
for i, f in enumerate(("stick", "stick", "plough", "plough")): m = trimesh.load(f"{H}/../print/{f}.stl"); c = m.bounds.mean(0); m.apply_translation([128+(i-1.5)*44-c[0], 128-c[1], -m.bounds[0][2]]); ob.append((f"{f}_{i%2+1}", m.vertices, m.faces))
with tempfile.TemporaryDirectory(dir=R) as d:
    f = d+"/one_box_PLA.3mf"; T.write(f, ob, None)
    with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", "<config>"+"".join(f'<object id="{2+2*i}"><metadata key="name" value="{o[0]}"/></object>' for i, o in enumerate(ob))+"</config>")
    j = T.Job(os.path.relpath(f, R), "PLA", walls=6, infill=20, out=os.path.relpath(H, R)); T.make(j); r = T.check(j, pictures=d)
json.dump(r, open(H+"/slicer.json", "w"), indent=1); print({k: r.get(k) for k in ("time_h", "grams", "warnings", "bad", "filled")})
