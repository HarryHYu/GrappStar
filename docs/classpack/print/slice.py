#!/usr/bin/env python3
"""Slice the plates for real with PrusaSlicer (0.2 mm layers, PLA, 256 mm bed, no supports): hours, grams, the slicer's own warnings -> slices.json
    cd <repo>; nice -n 10 kedge/.venv/bin/python -B -W ignore docs/classpack/print/slice.py"""
import glob, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "base")); os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
from tools.stage_kit import SLICE_CFG, MATERIAL          # read only: the project's slicer settings
o = {}
for f in sorted(glob.glob(os.path.join(HERE, "plate_*.3mf"))):
    for name, walls, fill in (("6 walls, 20 % inside", 6, 20), ("solid", 4, 100)):
        if name == "solid" and "one_kit" not in f: continue
        cfg = dict(SLICE_CFG, **MATERIAL["PLA"]); cfg.update(perimeters=walls, fill_density=f"{fill}%", fill_pattern="gyroid" if fill < 100 else "rectilinear", support_material=0)
        with tempfile.TemporaryDirectory() as d:
            open(f"{d}/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n")
            r = subprocess.run(["prusa-slicer", "-g", "--load", f"{d}/c.ini", "--dont-arrange", "--output", f"{d}/o.gcode", f], capture_output=True, text=True, timeout=1500)
            log = r.stdout + r.stderr
            if not os.path.exists(f"{d}/o.gcode"): print(f, log[-800:]); sys.exit(1)
            g = open(f"{d}/o.gcode").read()
        tm = re.search(r"estimated printing time \(normal mode\) = (.*)", g).group(1); gr = max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", g))
        h = sum(float(a) * {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u] for a, u in re.findall(r"(\d+)([dhms])", tm))
        m = re.search(r"(stability issues:.*?)\n\s*Consider", log, re.S)
        info = subprocess.run(["prusa-slicer", "--info", f], capture_output=True, text=True).stdout
        o[f"{os.path.basename(f)[:-4]}, {name}"] = q = dict(hours=round(h, 2), grams=round(gr, 1), supports="Support material" in g, layers=g.count(";LAYER_CHANGE"), warnings=[x.strip() for x in m.group(1).splitlines()] if m else [],
                                                              errors=[x for x in log.splitlines() if "[error]" in x], parts_not_closed=info.count("manifold = no"))
        print(os.path.basename(f), name, q, flush=True)
json.dump(o, open(os.path.join(HERE, "slices.json"), "w"), indent=1)
