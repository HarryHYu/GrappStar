"""The scoops with an edge that needs no file: drawn 0.3 mm, outer line 0.35 mm.   BAMBU_HOME=... python make_files.py    -> *_sharp.stl, *_sharp_PLA.3mf, files.json"""
import os, sys, json, zipfile, tempfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
from slice_edge import *
if __name__ == "__main__":
    J = {}
    for name, s, kx in (("small_scoop_sharp", .25, 1.), ("light_scoop_104g_sharp", .70, 1.5), ("middle_scoop_sharp", .8125, 1.)):
        p = par(s, edge=.3, keelx=kx); m = piece(p)[0]; c = (m.bounds[0] + m.bounds[1]) / 2; m.apply_translation([128 - c[0], 128 - c[1], -m.bounds[0][2]]); m.export(f"{H}/{name}.stl")
        with tempfile.TemporaryDirectory(dir=R) as d:
            f = f"{d}/{name}_PLA.3mf"; T.write(f, [(name, m.vertices, m.faces)], None)
            with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", f'<config><object id="2"><metadata key="name" value="{name}"/></object></config>')
            j = T.Job(os.path.relpath(f, R), "PLA", brim="plate", brim_mm=8., walls=4 if s > .5 else 2, infill=100, out=os.path.relpath(H, R), more={"outer_wall_line_width": "0.35"}); T.make(j); r = T.check(j)
        e = edge(beads(KEEP["g"]), m, p); J[name] = {**{k: r.get(k) for k in ("time_h", "grams", "bad", "warnings", "supports", "program")}, "edge": e, "one body": bool(m.is_watertight and m.body_count == 1)}; print(name, J[name]["time_h"], "h", J[name]["grams"], "g, edge", [t[1] for t in e["thick"]], J[name]["bad"], J[name]["warnings"], flush=True)
    json.dump(J, open(H + "/files.json", "w"), indent=1)
