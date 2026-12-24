"""KEDGE v37 flight check: flight35.py's model (strip aero, planar pitch and yaw; v37 line tied round the frame's tie bar (round 3), out of the tail cover's window at x 160,
z from parts.json TIE line_z, -3.0 in round 3) on the folded out37 geometry (100 % infill masses), at the D51 launch from base (base/out/system/system.json checks.separation: v0 9.422 m/s,
tip-off 11.9 deg let in over 0.15 s, 34 deg rail), line drag 1.5 N (expected payout drag) and 0.25 N (worst case, the lowest).
Round 7: the base of that day (D55) was counted at 4.24 / 6.83 / 8.16 m/s (too strong: today 3.8 / 6.0 / 7.2) with 1 / 2 / 3 springs (base/spec/D51.md): these are what is checked now, with the old
9.42 as the fastest case. The dart leaves the half pipe nose first and gravity turns it nose DOWN by about 1 rad/s (3 springs) to 2 rad/s (1 spring), under 1 deg.
Disturbances: flight35's (5 deg + 1 rad/s, cradle tip-off 0.4 rad/s) plus the base tip-off as an attitude (+-11.9 deg), as a rate
(11.9 deg over 0.15 s = +-1.38 rad/s) and the attitude together with 1 rad/s. v36 (out36) at the same inputs for reference.
  .venv/bin/python flight37.py [RES]   -> RES/flight37.json (default phys37)"""
import json, math, os, sys
import numpy as np
import flight35 as F
import mass34
HERE = os.path.dirname(os.path.abspath(__file__))
SEP = dict(v0=9.422, tipoff_deg=11.9)                                             # the worst case of all launchers so far (D51, three springs), kept on purpose: base's own sim now shoots softer
OUT = os.environ.get("FLIGHT_OUT", "out37")                                       # the build to fly (round 10: FLIGHT_OUT=out38)
PT = json.load(open(os.path.join(HERE, OUT, "parts.json")))["P"]
V0 = float(SEP["v0"]); TIP = float(SEP["tipoff_deg"]); WT = math.radians(TIP) / 0.15
SPEEDS = (4.24, 6.83, 8.16, V0)                                                    # m/s: 1, 2, 3 springs on D55, and the old launcher's
DIST = dict(F.DIST)
DIST.update({f"tip-off {TIP} deg nose up": (TIP, 0.0), f"tip-off {TIP} deg nose down": (-TIP, 0.0),
             f"tip-off {WT:.2f} rad/s nose up": (0.0, WT), f"tip-off {WT:.2f} rad/s nose down": (0.0, -WT),
             f"{TIP} deg + 1 rad/s nose up": (TIP, 1.0), f"{TIP} deg + 1 rad/s nose down": (-TIP, -1.0), "5 deg + 2 rad/s nose down": (-5.0, -2.0)})
ELEV = [10, 20, 34, 47]
TENS = (1.5, 0.25)

def builds_of():
    B = {}
    for tag, out, keys in (("v37", OUT, ("putty, bought x1.0", "putty, bought x aft", "putty, bought z up")), ):                    # (round 7: v36 no longer flown beside it)
        rows = mass34.load(os.path.join(HERE, out))[0]
        air = F.Air(os.path.join(HERE, out)); C = mass34.cases(rows)
        for k in keys:
            cc = C[k]
            name = f"{tag} {k.replace('putty, ', '')}"
            B[name] = (air, cc["mass_g"] / 1000, cc["cg_mm"], cc["I_gmm2"] * 1e-9, dict(kind="point", x=160.0, z=float(PT["TIE"]["line_z"]) if tag == "v37" else -2.4))
    return B

def main(res, only=None):
    R = dict(what=__doc__.split("\n")[0], speeds=SPEEDS, tipoff_deg=TIP, tipoff_rate_rad_s=round(WT, 3), tether_N=list(TENS), elevations=ELEV,
             disturbances={k: list(v) for k, v in DIST.items()},
             conventions="aoa / sideslip = angle of the velocity from the body axis; nose_first = |aoa| (|sideslip|) under 45 deg for the whole flight")
    builds = builds_of()
    R["inputs"] = {k: dict(source=v[0].out, mass_g=round(v[1] * 1000, 1), cg_mm=[round(float(x), 2) for x in v[2]],
                           Iyy_kgm2=float("%.4g" % v[3][1, 1]), Izz_kgm2=float("%.4g" % v[3][2, 2]), tie=v[4]) for k, v in builds.items()}
    R["cases"] = {}
    for bk, vl, (air, M, cg, I, tow) in [(k, v, b) for k, b in builds.items() for v in (SPEEDS if k == "v37 bought x1.0" else SPEEDS[2:3])]:
        bk = f"{bk} | {vl:.2f} m/s"
        for T in TENS:
            E = {}
            for plane in ("pitch", "yaw"):
                b = F.Body(air, M, cg, I[1, 1] if plane == "pitch" else I[2, 2], plane)
                E[plane] = dict(linear=F.linear(air, b, tow["x"] / 1000 - b.cgx, T), tow_arm_mm=round(tow["x"] - cg[0], 1))
            bp = F.Body(air, M, cg, I[1, 1], "pitch"); by = F.Body(air, M, cg, I[2, 2], "yaw")
            allnf = True; worst = (0.0, ""); worsty = (0.0, ""); fails = []
            for elev in ELEV:
                for dn, (dth, w0) in DIST.items():
                    o = F.fly(bp, vl, elev, T, tow, dth=dth, w0=w0, h0=F.launch_h(elev))
                    sp = F.summary_pitch(o)
                    oy = F.fly(by, vl, elev, T, tow, dth=dth, w0=w0, tf=float(o[-1, 0]))
                    sp.update({"yaw_" + k: v for k, v in F.summary_yaw(oy).items()})
                    E[f"rail {elev} deg, {dn}"] = sp
                    nf = sp["nose_first"] and sp["yaw_nose_first"]
                    if not nf: fails.append(f"rail {elev} deg, {dn}")
                    allnf = allnf and nf
                    if abs(sp["aoa_peak_after_0p15s_deg"]) > worst[0]: worst = (abs(sp["aoa_peak_after_0p15s_deg"]), f"rail {elev}, {dn}")
                    if abs(sp["yaw_sideslip_peak_after_0p15s_deg"]) > worsty[0]: worsty = (abs(sp["yaw_sideslip_peak_after_0p15s_deg"]), f"rail {elev}, {dn}")
            s34 = {k.split(", ", 1)[1]: (v["aoa_peak_after_0p15s_deg"], v["aoa_impact_deg"], v["range_m"]) for k, v in E.items() if k.startswith("rail 34 deg")}
            E["summary"] = dict(nose_first_every_case=bool(allnf), not_nose_first=fails, worst_aoa_after_0p15s_deg=worst, worst_sideslip_deg=worsty,
                                rail34_aoa_peak_impact_range=s34)
            R["cases"][f"{bk} | line {T} N"] = E
            print(bk, "| line", T, "N | arm", E["pitch"]["tow_arm_mm"], "| U_n", E["pitch"]["linear"]["neutral_speed_m_s"], "| SM10", E["pitch"]["linear"]["static_margin_10deg_cal"],
                  "| nose first", allnf, "| worst aoa", worst, "| worst beta", worsty, flush=True)
    os.makedirs(res, exist_ok=True)
    json.dump(R, open(os.path.join(res, "flight37.json"), "w"), indent=1)
    return R

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "phys37"))
