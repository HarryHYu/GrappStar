"""Slices every part as it lies in print/ (PrusaSlicer, 0.2 mm, 100 % full) and looks for faces that hang in the air.  python slice.py settings.ini"""
import json, os, re, subprocess, sys, tempfile, trimesh
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); Q = json.load(open(H+"/parts.json"))
def one(n):
    f = f"{H}/print/{n}.stl"; m = trimesh.load(f); c = m.triangles_center; hang = float(m.area_faces[(m.face_normals[:, 2] < -.8) & (c[:, 2] > .3)].sum()); sup = n == "ground"
    with tempfile.TemporaryDirectory() as t:
        g = t+"/o.gcode"; r = subprocess.run(["prusa-slicer", "--load", sys.argv[1], "--layer-height", ".2", "--first-layer-height", ".2", "--perimeters", "4", "--fill-density", "100%", "--fill-pattern", "rectilinear", "--brim-width", "4", *(["--support-material"] if sup else []), *(["--max-volumetric-speed", "3"] if "TPU" in n else []), "--export-gcode", "-o", g, f], capture_output=True, text=True); s = open(g).read()
    x = re.search(r"estimated printing time \(normal mode\) = (.*)", s)[1]; h = sum(float(v)*dict(d=24, h=1, m=1/60, s=1/3600)[u] for v, u in re.findall(r"(\d+)([dhms])", x))
    return n, dict(number=Q[n]["number"], grams=round(float(re.search(r"total filament used \[g\] = ([\d.]+)", s)[1]), 1), hours_prusa=round(h, 2), hours=round(h*.74, 2), height=round(float(m.extents[2])), hanging_mm2=round(hang), supports=sup)
if __name__ == "__main__":
    with ThreadPoolExecutor(4) as e: R = dict(e.map(one, Q))
    [print(n, v) for n, v in R.items()]; print("sum g", round(sum(v["grams"]*v["number"] for v in R.values())), "hours", round(sum(v["hours"]*v["number"] for v in R.values()), 1)); json.dump(R, open(H+"/slicer.json", "w"), indent=1)
