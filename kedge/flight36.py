"""KEDGE v36 flight check: flight35.py's model (strip aero, planar pitch and yaw, tail tie, 0.25 N payout drag) on the folded out36
geometry (slim body, pods recessed, 160 long, line tied in the tail plate at x 160, z -2.4), against v35 (out35).
  .venv/bin/python flight36.py [RES]   -> RES/flight36.json (default phys36)"""
import json, math, os, sys
import numpy as np
import flight35 as F
import mass34
HERE = os.path.dirname(os.path.abspath(__file__))

def main(res):
    R = dict(what=__doc__.split("\n")[0], v0=6.8, tether_N=0.25, elevations=[6, 10, 15, 20, 25, 30, 34, 40, 47])
    builds = {}
    for tag, out, keys in (("v36", "out36", ("putty, bought x1.0", "putty, bought x aft", "putty, bought z up")), ("v35", "out35", ("putty, bought x1.0", "no putty, bought x1.0"))):
        rows = mass34.load(os.path.join(HERE, out))[0]
        air = F.Air(os.path.join(HERE, out)); C = mass34.cases(rows)
        for k in keys:
            cc = C[k]; builds[f"{tag} {k.replace('putty, ', '') if tag == 'v36' else k}"] = (air, cc["mass_g"] / 1000, cc["cg_mm"], cc["I_gmm2"] * 1e-9,
                                                                                         dict(kind="point", x=160.0 if tag == "v36" else 152.0, z=-2.4))
    R["inputs"] = {k: dict(source=v[0].out, mass_g=round(v[1] * 1000, 1), cg_mm=[round(float(x), 2) for x in v[2]],
                           Iyy_kgm2=float("%.4g" % v[3][1, 1]), Izz_kgm2=float("%.4g" % v[3][2, 2]), tie=v[4]) for k, v in builds.items()}
    R["cases"] = {}
    for bk, (air, M, cg, I, tow) in builds.items():
        E = {}
        for plane in ("pitch", "yaw"):
            b = F.Body(air, M, cg, I[1, 1] if plane == "pitch" else I[2, 2], plane)
            E[plane] = dict(linear=F.linear(air, b, tow["x"] / 1000 - b.cgx, 0.25), tow_arm_mm=round(tow["x"] - cg[0], 1))
        bp = F.Body(air, M, cg, I[1, 1], "pitch"); by = F.Body(air, M, cg, I[2, 2], "yaw")
        allnf = True; worst = 0.0; worsty = 0.0
        for elev in R["elevations"]:
            for dn, (dth, w0) in F.DIST.items():
                o = F.fly(bp, 6.8, elev, 0.25, tow, dth=dth, w0=w0, h0=F.launch_h(elev))
                sp = F.summary_pitch(o)
                oy = F.fly(by, 6.8, elev, 0.25, tow, dth=dth, w0=w0, tf=float(o[-1, 0]))
                sp.update({"yaw_" + k: v for k, v in F.summary_yaw(oy).items()})
                E[f"rail {elev} deg, {dn}"] = sp
                allnf = allnf and sp["nose_first"] and sp["yaw_nose_first"]
                worst = max(worst, abs(sp["aoa_peak_after_0p15s_deg"])); worsty = max(worsty, abs(sp["yaw_sideslip_peak_after_0p15s_deg"]))
        E["summary"] = dict(nose_first_every_case=bool(allnf), worst_aoa_after_0p15s_deg=round(worst, 1), worst_sideslip_deg=round(worsty, 1))
        R["cases"][bk] = E
    os.makedirs(res, exist_ok=True)
    json.dump(R, open(os.path.join(res, "flight36.json"), "w"), indent=1)
    return R

if __name__ == "__main__":
    R = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "phys36"))
    for k, E in R["cases"].items():
        print(k, R["inputs"][k]["mass_g"], R["inputs"][k]["cg_mm"], "| arm", E["pitch"]["tow_arm_mm"], "| pitch", E["pitch"]["linear"], "| yaw", E["yaw"]["linear"], "|", E["summary"])
