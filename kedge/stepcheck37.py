"""Reimport every STEP of a v37 OUT and compare it with the part's STL: python3 stepcheck36.py OUT -> OUT/step_check.json"""
import json, sys, glob, os
import numpy as np, trimesh
from build123d import import_step
OUT = sys.argv[1]; R = {}
EF = json.load(open(f"{OUT}/parts.json"))["P"].get("EDGE_FIX", {})    # v37 round 2: the STL carries 0.6 edge chamfers the STEP has not
for f in sorted(glob.glob(f"{OUT}/*.step")):
    n = os.path.basename(f)[:-5]
    try:
        s = import_step(f); v = s.volume; ok = bool(s.is_valid)
        m = trimesh.load(f"{OUT}/{n}.stl"); ch = float(EF.get(n, {}).get("removed_mm3", 0.0)) if not EF.get(n, {}).get("rejected") else 0.0
        ch += float(EF.get(n + "_roundoff", {}).get("removed_mm3", 0.0))      # round 4: the print mesh's local round-offs (roundoff37)
        dv = abs(v - ch - m.volume) / m.volume * 100                      # STEP minus the chamfers against the STL
        R[n] = dict(valid=ok, solids=len(s.solids()), volume_cm3=round(v / 1000, 3), stl_diff_pct=round(dv, 2), chamfers_mm3=round(ch, 2))
    except Exception as e:
        R[n] = dict(valid=False, error=str(e)[:80])
    print(n, R[n], flush=True)
R["ALL_VALID"] = all(r.get("valid") and r.get("stl_diff_pct", 99) < 1.0 for r in R.values() if isinstance(r, dict))
json.dump(R, open(f"{OUT}/step_check.json", "w"), indent=1); print("ALL STEP VALID" if R["ALL_VALID"] else "STEP ISSUES")
