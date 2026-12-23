"""Hours of all plates when the roll is the maker's own "PLA Basic" and the program is told so (instead of "Generic PLA").
   Same shapes, walls, infill and layers; only the filament profile changes. BAMBU_PROFILES=.../profiles/BBL and the two of make_plates.py"""
import os, sys, json, glob, zipfile, tempfile
from concurrent.futures import ThreadPoolExecutor
import make_plates as M, check_plates as C
R = M.R; FP = os.environ["BAMBU_PROFILES"]
def one(a):
    fn, roll = a
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        with zipfile.ZipFile(fn) as z: f = {n: z.read(n) for n in z.namelist()}
        c = json.loads(f["Metadata/project_settings.config"]); n = 0
        if roll != "Generic PLA":
            for k, v in R.flatten(FP, "filament", roll + " @BBL X2D 0.4 nozzle").items():
                if isinstance(v, list) and isinstance(c.get(k), list) and len(v) == len(c[k]) and v != c[k]: c[k] = v; n += 1
        f["Metadata/project_settings.config"] = json.dumps(c).encode(); g = os.path.join(d, "a.3mf"); R.save(g, f)
        r = C.bambu(g, None, d); return dict(file=os.path.basename(fn), roll=roll, h=round(r["h"], 2), g=round(r["g"], 1))
if __name__ == "__main__":
    fs = sorted(glob.glob(f"{M.ROOT}/base/print_sets/ready/[13]_launcher*PLA*.3mf") + glob.glob(f"{M.HERE}/plates/*.3mf"))
    fs = [f for f in fs if len(sys.argv) < 2 or any(w in f for w in sys.argv[1:])]          # words: only these files, the others keep their numbers
    out = os.path.join(M.HERE, "plates", "rolls.json"); old = {(r["file"], r["roll"]): r for r in json.load(open(out))} if os.path.exists(out) else {}
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, [(f, r) for f in fs for r in ("Generic PLA", "Bambu PLA Basic")]): old[r["file"], r["roll"]] = r
    json.dump([old[k] for k in sorted(old)], open(out, "w"), indent=0)
    H = lambda f, r: old[f, r]["h"]; G = lambda f, r: old[f, r]["g"]; names = sorted({f for f, _ in old}); n1 = [f for f in names if f[0] == "1"]
    motor, new = [f for f in names if f[0] == "3"], [f for f in names if f[0] == "F"]; keep = [f for f in n1 if f.split("PLA_")[1][0] in "1346"]; big = [f for f in n1 if "2_of_7" in f]; opt = [f for f in names if f[0] == "O"]
    for f in names: print(f"{f:50s} " + "   ".join(f"{H(f, r):6.2f} h {G(f, r):5.0f} g" for r in ("Generic PLA", "Bambu PLA Basic")))
    for t, l in (("by hand, now", n1), ("by hand, proposed", keep + new + big), ("by hand, proposed with the option", keep + new + opt), ("motor side", motor), ("ALL now", n1 + motor), ("ALL proposed", keep + new + big + motor), ("ALL proposed with the option", keep + new + opt + motor),
                 ("until it moves without springs, now", [f for f in n1 if "2_of_7" not in f]), ("until it moves without springs, proposed", keep + new[:2])):
        print(f"{t:50s} " + "   ".join(f"{sum(H(f, r) for f in l):6.1f} h {sum(G(f, r) for f in l):5.0f} g" for r in ("Generic PLA", "Bambu PLA Basic")), len(l), "plates")
