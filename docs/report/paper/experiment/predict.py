"""What the classic formulas say BEFORE the first pull. Writes predictions.csv, predictions.json. Needs numpy. A few seconds.
Upright stiff pin, free to turn, level pull just above the ground. Soil push from Brinch Hansen or from Broms: the project's own code in
kedge/soil (stick.py, soil.py), used unchanged. CALCULATED, never tested."""
import csv, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, *[".."] * 4, "kedge", "soil"))
from stick import stick, _p, CL
from soil import wedge
from design import *
SOIL = {"dug": "bed_dug", "left": "loam_settled"}      # the soil classes of kedge/soil/SOIL_CHECK.md

def soils(k, n=400, seed=11):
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
    out, rows, core = {}, [], {}
    for st, k in SOIL.items():
        S = soils(k); v = {(f, w): np.array([stick(DEPTH / 1e3, w / 1e3, c, p, g, f, CORD / 1e3, 24) for c, p, g in S]) for f in ("hansen", "broms") for w in PEGS}
        for w in PEGS:
            h, b = v["hansen", w], v["broms", w]; own = np.exp(np.log(np.random.default_rng(1).choice(h, 40000)) + np.random.default_rng(2).normal(0, .25, 40000))
            rows.append(dict(state=st, width=w, best=round(float(np.median(h)), 1), low=round(float(min(np.median(b), np.percentile(h, 10))), 1), high=round(float(1.3 * np.percentile(h, 90)), 1),
                             hansen=round(float(np.median(h)), 2), broms=round(float(np.median(b)), 2), over_limit=round(float((own > LIMIT_KG["peg", w] * G).mean()), 3)))
        core.update({(f, st, w): float(np.median(v[f, CORE[w]] / v[f, w])) for f in ("hansen", "broms") for w in SCREWS})
        ex = {f: dict(width=math.log(np.median(v[f, 24]) / np.median(v[f, 12])) / math.log(2)) for f in ("hansen", "broms")}
        c, ph, g = (np.mean(x) for x in CL[k][0]); ex["reach_mm"] = wedge(DEPTH / 1e3, .024, 90, ph, 0, c * 1e3, g * 1e3)[2] * 1e3; out[st] = ex
    for f in ("hansen", "broms"): out["core_over_out" + ("" if f == "hansen" else "_broms")] = math.exp(np.mean([math.log(x) for q, x in core.items() if q[0] == f]))
    out["each"] = {" ".join(map(str, q)): round(x, 3) for q, x in core.items()}
    for a, w in PINS:                                # the strongest soil of the "left" class, and one with less cohesion
        P = LIMIT_KG[a, w] * G; M = max(moment(DEPTH / 1e3, w / 1e3, c, 33, 18e3, "hansen", P, CORD / 1e3) for c in (5e3, 8e3)); out[f"{a}_{w}"] = dict(limit_kg=P / G, moment_Nm=round(M, 2), stress_MPa=round(M * 1e3 / section(thick(a, w), FLAT[w]), 1))
    with open(os.path.join(HERE, "predictions.csv"), "w", newline="") as f: d = csv.DictWriter(f, rows[0]); d.writeheader(); d.writerows(rows)
    json.dump(out, open(os.path.join(HERE, "predictions.json"), "w"), indent=1)
    for r in rows: print(r)
    print(json.dumps(out, indent=1))
