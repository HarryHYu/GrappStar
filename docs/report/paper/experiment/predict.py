"""What the classic formulas say BEFORE the first pull. Writes predictions.csv, predictions.json. Needs numpy. About 20 s.
Upright stiff pin, free to turn, level pull just above the ground. Soil push from Brinch Hansen or from Broms: the project's own code in
kedge/soil (stick.py, soil.py), used unchanged. CALCULATED, never tested."""
import csv, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, *[".."] * 4, "kedge", "soil"))
from stick import stick, _p, CL
from soil import wedge
from design import *
SOIL = {"dug": "bed_dug", "left": "loam_settled"}      # the soil classes of kedge/soil/SOIL_CHECK.md

def soils(k, n=60, seed=11):
    r = np.random.default_rng(seed); c, p, g = CL[k][0]; return [(r.uniform(*c) * 1e3, r.uniform(*p), r.uniform(*g) * 1e3) for _ in range(n)]
def moment(L, w, c, ph, g, f, P, e):
    """largest bending moment in the pin (N m) at the pull P"""
    z, p = _p(L, w, c, ph, g, f, 60); s = np.cumsum(p); i = int(np.searchsorted(s, P)); i = min(i, len(z) - 1)
    return P * (e + z[i]) - float((p[:i] * (z[i] - z[:i])).sum())
def section(core, flat):
    """smallest section modulus (mm3) of a round bar with a flat side, bent square to the flat"""
    y = np.linspace(-min(flat, core / 2), core / 2, 4001); b = 2 * np.sqrt(np.maximum(core * core / 4 - y * y, 0)); d = y[1] - y[0]
    A = b.sum() * d; m = (b * y).sum() * d / A; return float((b * (y - m) ** 2).sum() * d / max(y[-1] - m, m - y[0]))
if __name__ == "__main__":
    out, rows = {}, []
    for st, k in SOIL.items():
        S = soils(k)
        for w in WIDTHS:
            for L in DEPTHS:
                v = {(f, q): np.array([stick(L / 1e3, d / 1e3, c, p, g, f, CORD / 1e3, 24) for c, p, g in S]) for f in ("hansen", "broms") for q, d in (("out", w), ("core", CORE[w]))}
                h, b = v["hansen", "out"], v["broms", "out"]
                r = dict(state=st, width=w, depth=L, best=np.median(h), low=min(np.median(b), np.percentile(h, 10)), high=1.3 * np.percentile(h, 90), hansen=np.median(h), broms=np.median(b),
                         core_over_out_hansen=np.median(v["hansen", "core"] / h), core_over_out_broms=np.median(v["broms", "core"] / b))
                rows.append({a: (round(float(x), 3) if isinstance(x, (float, np.floating)) else x) for a, x in r.items()})
        ex = {}
        for f in ("hansen", "broms"):
            q = lambda L, w: np.median([stick(L / 1e3, w / 1e3, c, p, g, f, CORD / 1e3, 24) for c, p, g in S])
            ex[f] = dict(depth=float(np.mean([math.log(q(100, w) / q(50, w)) / math.log(2) for w in WIDTHS])), width=float(np.mean([math.log(q(L, 24) / q(L, 16)) / math.log(1.5) for L in DEPTHS])))
        c, ph, g = (np.mean(x) for x in CL[k][0]); W = wedge(.1, .024, 90, ph, 0, c * 1e3, g * 1e3); ex["reach_mm"] = W[2] * 1e3
        out[st] = ex
    out["core_over_out"] = float(np.exp(np.mean([math.log(r["core_over_out_hansen"]) for r in rows])))
    c, ph, g = 8e3, 33, 18e3                         # the strongest soil of the "left" class
    for w in WIDTHS:
        P = LIMIT_KG[w] * G; M = max(moment(.1, w / 1e3, a, ph, g, "hansen", P, CORD / 1e3) for a in (5e3, c)); out[f"pin_{w}"] = dict(moment_Nm=M, stress_screw_MPa=M * 1e3 / section(CORE[w], FLAT[w]), stress_peg_MPa=M * 1e3 / section(w, FLAT[w]))
    with open(os.path.join(HERE, "predictions.csv"), "w", newline="") as f: d = csv.DictWriter(f, rows[0]); d.writeheader(); d.writerows(rows)
    json.dump(out, open(os.path.join(HERE, "predictions.json"), "w"), indent=1)
    for r in rows: print(r)
    print(json.dumps(out, indent=1))
