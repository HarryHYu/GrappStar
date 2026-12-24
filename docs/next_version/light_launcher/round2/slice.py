"""Turns every part the way it is printed, looks for faces that hang in the air, and slices it (PrusaSlicer, 100 % full).  python slice.py settings.ini"""
import json, os, re, subprocess, sys, tempfile, numpy as np, trimesh
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); INI = sys.argv[1]; T_ = {"241": "_long", "163": "_short"}.get(os.environ.get("STROKE"), ""); Q = json.load(open(f"{H}/parts{T_}.json"))
TURN = {"rail_rear": ("x", 180), "rail_front": ("x", 180), "splice": ("x", -90), "sled": ("y", -90), "pusher": ("x", 90), "hook": ("x", 90), "spring_pin": ("x", -90), "hook_pin": ("x", 0), "red_bar": ("y", -90), "front_leg": ("y", 90), "winch_box": ("x", -90), "winch_cheek": ("x", 90), "drum": ("x", -90), "crank": ("x", -90), "pawl": ("x", 90)}
os.makedirs(H+"/print"+T_, exist_ok=True)
def one(n):
    m = trimesh.load(f"{H}/stl{T_}/{n}.stl"); a, d = TURN.get(n, ("x", 0)); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(d), dict(x=(1,0,0), y=(0,1,0))[a])); m.apply_translation((*(128-m.bounds.mean(0)[:2]), -m.bounds[0][2])); f = f"{H}/print{T_}/{n}.stl"; m.export(f)
    c = m.triangles_center; hang = (m.face_normals[:, 2] < -.8) & (c[:, 2] > .3); bed = m.area_faces[c[:, 2] < .05].sum(); sup = n in ("drum", "pusher")
    with tempfile.TemporaryDirectory() as t:
        g = f"{t}/o.gcode"; soft = "TPU" in n; r = subprocess.run(["prusa-slicer", "--load", INI, "--layer-height", ".2", "--first-layer-height", ".2", "--perimeters", "4", "--fill-density", "100%", "--fill-pattern", "rectilinear", "--brim-width", "0" if n.startswith("rail") else "4", *(["--support-material"] if sup else []), *(["--max-volumetric-speed", "3"] if soft else []), "--export-gcode", "-o", g, f], capture_output=True, text=True)
        if not os.path.exists(g): return n, dict(error=r.stderr[-300:])
        s = open(g).read()
    t = re.search(r"estimated printing time \(normal mode\) = (.*)", s)[1]; h = sum(float(v)*dict(d=24, h=1, m=1/60, s=1/3600)[u] for v, u in re.findall(r"(\d+)([dhms])", t))
    return n, dict(number=Q[n]["number"], grams=round(float(re.search(r"total filament used \[g\] = ([\d.]+)", s)[1]), 1), hours=round(h, 2), height=round(float(m.bounds[1][2])), bed_mm2=round(float(bed)), hanging_mm2=round(float(m.area_faces[hang].sum())), supports=sup)
if __name__ == "__main__":
    with ThreadPoolExecutor(os.cpu_count()) as e: R = dict(e.map(one, Q))
    for n, v in R.items(): print(n, v)
    ok = [v for v in R.values() if "error" not in v]; print("sum g", round(sum(v["grams"]*v["number"] for v in ok)), "hours", round(sum(v["hours"]*v["number"] for v in ok), 1)); json.dump(R, open(f"{H}/slicer{T_}.json", "w"), indent=1)
