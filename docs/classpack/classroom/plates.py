"""Print files for one class: 7 groups and 1 spare set, one evening each. Sliced by the real Bambu Studio (BAMBU_STUDIO).  python plates.py NAME"""
import os, sys, json, tempfile, zipfile, trimesh
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H+"/../../.."); sys.path.insert(0, R+"/base"); from tools import ready_to_print as T
P = {"4_ploughs_print_twice": [("plough", 4)], "8_sticks": [("stick", 8)]}
n = sys.argv[1]; ob = []; k = 0
for f, c in P[n]:
    for i in range(c):
        m = trimesh.load(f"{H}/../print/{f}.stl"); col = i % 4; row = i//4; m.apply_translation([-m.bounds.mean(0)[0]+128+(col-1.5)*44, -m.bounds.mean(0)[1]+128+(0 if c <= 4 else (row-.5)*112), -m.bounds[0][2]]); k += 1; ob.append((f"{f}_{k}", m.vertices, m.faces))
with tempfile.TemporaryDirectory(dir=R) as d:
    f = f"{d}/{n}_PLA.3mf"; T.write(f, ob, None)
    with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", "<config>"+"".join(f'<object id="{2+2*i}"><metadata key="name" value="{o[0]}"/></object>' for i, o in enumerate(ob))+"</config>")
    j = T.Job(os.path.relpath(f, R), "PLA", brim=None, walls=6, infill=20, out=os.path.relpath(H, R)); T.make(j); r = T.check(j, pictures=d)
json.dump(r, open(f"{H}/slicer_{n}.json", "w"), indent=1); print(n, {k: r.get(k) for k in ("time_h", "grams", "warnings", "notes", "bad", "supports", "filled")})
