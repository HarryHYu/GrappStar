"""Slice every v37 plate for real (PrusaSlicer, the settings of base/tools/stage_kit, tree supports from the BUILD PLATE ONLY as the run sheet
says): hours, grams, the slicer's own warnings -> PACK/slices.json. Fails on supports of two parts running into each other."""
import sys, os, json, glob, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "base"))
from tools import stage_kit as K
from platenames37 import files, path
PK = sys.argv[1]; o = {}; bad = []
SUP = {"0", "A", "C", "E", "T"}; BRIM = {"A": 8, "C": 8, "T": 8, "E": 5}
JOBS = sorted(files(PK)) + (["E_PLA_augers|PPA-CF"] if "K_PLA_key" in files(PK) else [])      # round 11: the drills in both plastics
def one(n):
    n, _, m2 = n.partition("|"); f = path(PK, n); t = n.split("_")[0]
    mat = m2 or ("PPA-CF" if "PPA" in n else "TPU" if "TPU" in n else "PLA"); n += m2 and " in " + m2           # (PETG at the PLA speeds)
    cfg = dict(K.SLICE_CFG, **K.MATERIAL[mat]); cfg["fill_density"] = "100%"; cfg["fill_pattern"] = "rectilinear"
    if t in SUP and not (t == "K"): cfg.update(support_material=1, support_material_auto=1, support_material_buildplate_only=1, support_material_style="organic", support_material_threshold=40)
    if t in BRIM: cfg.update(brim_width=BRIM[t], brim_type="outer_only")
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n")
        r = subprocess.run(["prusa-slicer", "-g", "--load", f"{d}/c.ini", "--dont-arrange", "--output", f"{d}/o.gcode", f], capture_output=True, text=True, timeout=1500)
        if not os.path.exists(f"{d}/o.gcode"): print(n, (r.stdout + r.stderr)[-900:]); bad.append(n); return
        g = open(f"{d}/o.gcode").read()
    tm = re.search(r"estimated printing time \(normal mode\) = (.*)", g).group(1); gr = max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", g))
    h = sum(float(a) * {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u] for a, u in re.findall(r"(\d+)([dhms])", tm))
    err = sorted({x.split("[error]")[-1].strip() for x in (r.stdout + r.stderr).splitlines() if "[error]" in x or "conflict" in x})
    o[n] = dict(time_h=round(h, 2), grams=round(gr, 1), supports="Support material" in g, errors=err)
    if err: bad.append(n)
    print("%-26s %5.2f h %6.1f g  supports %s  %s" % (n, h, gr, o[n]["supports"], err), flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(one, JOBS))          # three plates side by side
o = {n: o[n] for n in sorted(o)}
json.dump(o, open(f"{PK}/slices.json", "w"), indent=1)
print("SLICES", "OK" if not bad else "NOT OK %s" % bad); sys.exit(1 if bad else 0)
