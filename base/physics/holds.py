"""What holds the machine together and down on the deck (D55: few screws): loads and stresses by hand formulas.

    python -m physics.holds            (GRAPPSTAR_BUILD=D51)

Cases: the carriage hits the bumpers (3 springs, hard TPU), the 50 N tow and half as much again, the filament fuse pins break.
Every number comes from the CAD files, so a changed part changes this sheet. FAIL when a factor is under MIN_SF."""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p_ in (BASE, os.path.join(BASE, "cad", "parts")):
    if p_ not in sys.path:
        sys.path.insert(0, p_)

INSERT_N = 600.0          # pull an M3 x 4 x 5 insert holds in printed PLA (published tests 600 to 1200)
TAP_N = 300.0             # pull an M3 screw holds straight in PLA, 5 mm of thread (by shear about 480; careful value)
PLA_IN, PLA_Z = 40.0, 15.0     # MPa along the layers and across them, already careful values
MIN_SF = 1.5


def rows(P, stop_n=560.0, pins_main_nm=10.16, tow_n=75.0):
    import launch_d54 as D
    import motor as MO
    import winch as W
    n = D.L(P)
    dz = D.deck_z(P)
    out = []

    def add(case, what, load, mpa=None, allowed=None, newton=None, holds=None):
        sf = (allowed / max(mpa, 1e-6)) if mpa is not None else (holds / max(newton, 1e-6))
        out.append(dict(case=case, what=what, load=load, value=round(mpa if mpa is not None else newton, 1), unit="MPa" if mpa is not None else "N",
                        allowed=allowed if mpa is not None else holds, sf=round(min(sf, 99.0), 1)))
    # ---- 1 the carriage runs into the bumpers: the force acts along the rail at the bumpers' height
    th = math.radians(D.pitch(P))
    c, s = math.cos(th), math.sin(th)
    w = 0.5 * (D.BUMP_W[0] + D.BUMP_W[1])
    at = np.array([D.ear_u(P) * c - w * s, D.ear_u(P) * s + w * c])                     # world x, z
    F = stop_n * np.array([c, s])
    pv = np.array([D.FOOT_X[1], dz])
    M = F[0] * (at[1] - pv[1]) - F[1] * (at[0] - pv[0])                                  # tips the nose down
    xt = 0.5 * (D.FOOT_X[0] + D.BRG_X[1])
    up = M / (pv[0] - xt) / 2.0
    k = f"{stop_n:.0f} N stop"
    a = D.Y1W + D.PL_T / 2 - (D.Y1W - 0.4)                                               # the plate pulls this far from the inner wall
    L = D.FOOT_Y1 + 0.4 - (D.Y1W - 0.4)
    b = L - a
    tb = D.BRG_TOP - D.TAB_H - D.BRG_GAP
    bw = D.BRG_X[1] - D.BRG_X[0]
    Mi, Mo = up * a * b ** 2 / L ** 2, up * a ** 2 * b / L ** 2
    Mr = 2 * up * a ** 2 * b ** 2 / L ** 3
    add(k, "bridge on the deck, roof (along the layers)", f"{up:.0f} N a side", max(Mi, Mr) / (bw * tb ** 2 / 6), PLA_IN)
    ti, to = D.BRG_WALL
    add(k, "bridge, inner wall (across the layers)", f"{up * b / L:.0f} N", up * b / L / (bw * ti) + Mi / (bw * ti ** 2 / 6), PLA_Z)
    add(k, "bridge, outer wall (across the layers)", f"{up * a / L:.0f} N", up * a / L / (bw * to) + Mo / (bw * to ** 2 / 6), PLA_Z)
    lever = D.TAB_X1 - xt
    he = D.TAB_H - 0.6
    add(k, "tab of the foot under the bridge (along the layers)", f"{up:.0f} N at {lever:.0f} mm", up * lever / ((D.FOOT_Y1 - D.Y1W) * he ** 2 / 6), PLA_IN)
    add(k, "low step in front of the feet (shear between layers)", f"{F[0] / 2:.0f} N a side", F[0] / 2 / ((D.STEP_X[1] - D.STEP_X[0]) * (D.FOOT_Y1 - D.Y1W)), PLA_Z / 2)
    nl = 2 * len(D.DIA_U[0])
    add(k, "square lugs between rails and side plates (side pressure)", f"{stop_n / nl:.0f} N each", stop_n / nl / (D.DIA * (D.DIA_H - 0.6)), PLA_IN)
    # the shot's kick backwards: springs push the carriage, the whole machine is pushed back
    # ---- 2 winch gears: tooth forces on the gear stand and on the motor unit (backward = the pulling direction)
    m0, i, d = np.zeros(2), np.array(W.N(P)["i"], float), np.array(W.N(P)["d"], float)
    r_i = W.M_G * W.Z_IDLER / 2
    rot = lambda v: np.array([-v[1], v[0]])
    crs = lambda r, f: r[0] * f[1] - r[1] * f[0]
    e1, e2 = (i - m0) / np.linalg.norm(i - m0), (d - i) / np.linalg.norm(d - i)
    ta = math.tan(math.radians(20.0))
    T_tow = tow_n * W.R_FULL * W.Z_BUS / W.Z_DRUM                                         # N mm at the main shaft
    for case, T in (("75 N tow", T_tow), ("fuse pins break", pins_main_nm * 1000.0)):
        Ft = T / (W.M_G * W.Z_BUS / 2)
        # backward: the main gear turns x to z (seen from the right counter-clockwise), its teeth at the idler move down
        f1 = Ft * rot(e1)
        f1 = f1 if f1[1] < 0 else -f1
        f2 = rot(e2)
        f2 = f2 * (-crs(-e1 * r_i, f1) / crs(e2 * r_i, f2))
        FI = f1 + f2 + ta * Ft * e1 - ta * Ft * e2
        FM = -f1 - ta * Ft * e1
        for nm, Fv, pt, foot, scr in (("gear stand", FI, i, W.BR_FOOT_X, [q[0] for q in W.bracket_deck_holes(P)]),
                                      ("motor plate's foot", FM, m0 + e1 * W.M_G * W.Z_BUS / 2, MO.FOOT_X, [q[0] for q in MO.DECK_SCREWS])):
            worst = 0.0
            for piv, sg in ((foot[1], 1.0), (foot[0], -1.0)):
                mom = sg * (Fv[0] * (pt[1] - dz) - Fv[1] * (pt[0] - piv))
                if mom > 0:
                    arm = [abs(x - piv) for x in scr]
                    worst = max(worst, mom * max(arm) / sum(q * q for q in arm))
            add(case, f"{nm}: pull on the hardest loaded deck screw", f"tooth force {Ft:.0f} N", newton=worst, holds=INSERT_N)
    arm = [abs(q[0] - MO.FOOT_X[0]) for q in MO.DECK_SCREWS]
    add("fuse pins break while cocking", "motor plate's foot: pull on the hardest loaded deck screw", f"{pins_main_nm} N m",
        newton=pins_main_nm * 1000.0 * max(arm) / sum(q * q for q in arm), holds=INSERT_N)
    # ---- 3 the backstop's torque in the axle's square, the deck screws in front of the launcher when the shot kicks back
    m_c = float(P.LAUNCH.get("carriage_mass_g", 146.0)) / 1000.0 + float(P.DART["mass_kg"])
    v = float(P.LAUNCH["flight"]["v_mps"]) if isinstance(P.LAUNCH.get("flight"), dict) and "v_mps" in P.LAUNCH["flight"] else 8.2
    F_back = m_c * v ** 2 / (2 * n["stroke"] / 1000.0) * 1.6                                # peak about 1.6 times the mean
    M = F_back * (c * (at[1] - dz) + s * (at[0] - D.FOOT_X[0]))
    add("shot's kick backwards", "launcher's front screws", f"{F_back:.0f} N", newton=M / (D.FOOT_SCREWS_X[0] - D.FOOT_X[0]) / 2.0, holds=INSERT_N)
    return out


def main():
    from tools.params import load_params
    P = load_params()
    od = os.path.join(BASE, "out", "d51", "physics")
    kw = {}
    fn = os.path.join(od, "d51_physics.json")
    if os.path.exists(fn):
        js = json.load(open(fn))
        try:
            c3 = [q for q in js["cases"] if q["n_springs"] == 3][0] if isinstance(js["cases"], list) else js["cases"]["3"]
            kw = dict(stop_n=c3["stop"]["peak_force_n"], pins_main_nm=c3["cock"]["shear_pin_nm"])
        except Exception:
            pass
    r = rows(P, **kw)
    os.makedirs(od, exist_ok=True)
    json.dump(dict(inputs=kw, rows=r, insert_n=INSERT_N, tap_n=TAP_N), open(os.path.join(od, "holds.json"), "w"), indent=1)
    bad = 0
    for q in r:
        ok = q["sf"] >= MIN_SF
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {q['case']:30s} {q['what']:62s} {q['load']:22s} {q['value']:7.1f} {q['unit']} of {q['allowed']:g} (x{q['sf']})")
    print("HOLDS " + ("OK" if not bad else f"FAIL ({bad})"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
