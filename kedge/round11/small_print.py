"""Round 11: the two print files of the small plate from round11/small/*.stl, sliced for real.  kedge/.venv/bin/python kedge/round11/small_print.py"""
import os, sys, re, json, subprocess, tempfile, trimesh
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); sys.path[:0] = [K, K + "/../base"]; os.chdir(K)
from cleanmesh import whole, write_3mf
from tools import stage_kit as SK
OUT = K + "/pack_v39/print_now"; os.makedirs(OUT, exist_ok=True)
PL = {"round11_try_today_soft_pieces_TPU": ("TPU", 3, [("soft_bridge", 0, 0), ("soft_bridge", 0, 26), ("soft_ring", 22, 0), ("soft_ring", 22, 26), ("soft_ring", 48, 26), ("spring_collar", 72, 27), ("camera_dummy", 50, 0)]),
      "round11_try_today_hard_pieces_PLA": ("PLA", 0, [("battery_box", 0, 0), ("on_key", 56, 0), ("tail_cover", 0, 30), ("dummy_cell", 56, 34), ("on_key", 82, 0)]),
      "round11_dummy_cell_alone_PLA": ("PLA", 0, [("dummy_cell", 38, 28)])}
def one(n):
    mat, brim, L = PL[n]; P = {}
    for i, (p, x, y) in enumerate(L): m = trimesh.load(f"{H}/small/{p}.stl", process=True); m.merge_vertices(); m.apply_translation([90 + x, 100 + y, 0]); P[f"{p}_{i + 1}"] = whole(m)
    f = f"{OUT}/{n}.3mf"; write_3mf(P, f); cfg = dict(SK.SLICE_CFG, **SK.MATERIAL[mat]); cfg.update(fill_density="100%", fill_pattern="rectilinear")
    if brim: cfg.update(brim_width=brim, brim_type="outer_only")
    with tempfile.TemporaryDirectory() as d:
        open(d + "/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n"); r = subprocess.run(["prusa-slicer", "-g", "--load", d + "/c.ini", "--dont-arrange", "--output", d + "/o.gcode", f], capture_output=True, text=True); g = open(d + "/o.gcode").read()
    return n, dict(time=re.search(r"estimated printing time \(normal mode\) = (.*)", g).group(1), grams=max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", g)), brim=brim, says=[x for x in (r.stdout + r.stderr).splitlines() if x.strip() and "=>" not in x and "Slicing" not in x][:12])
if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex: R = dict(ex.map(one, PL))
    json.dump(R, open(H + "/small/print.json", "w"), indent=1); print(json.dumps(R, indent=1))
