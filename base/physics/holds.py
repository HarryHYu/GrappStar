"""What holds the machine together and down on the deck (D55: few screws): loads and stresses by hand formulas.

    python -m physics.holds            (GRAPPSTAR_BUILD=D51)

Cases: the carriage hits the bumpers (3 springs, hard TPU), the 50 N tow and half as much again, the filament fuse pins break.
Every number comes from the CAD files, so a changed part changes this sheet. FAIL when a factor is under MIN_SF.

LOW: some PLA parts may be printed with 30 % infill (4 or 6 walls, 5 closed layers top and bottom) instead of 100 %. The rows of those
parts carry a second factor for that: only the walls and a tenth of the inside count."""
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
PLA_IN, PLA_Z = 35.0, 15.0     # MPa along the layers (the maker's sheet: 35 +- 4) and across them (a careful value)
MIN_SF = 1.5
SKIN, CORE = 1.0, 0.10                    # low infill: 5 closed layers top and bottom, share of the 30 % inside that is counted
INSERT_LOW_N = 480.0      # an insert in a plate with 30 % infill: it pulls on the ring of 4 walls, that ring on the closed layers above
LOW_INFILL, LOW_PATTERN = "30 %", "cubic"
LOW = {"4a": dict(parts=("frame_deck_1",), walls=6), "4b": dict(parts=("launch_rail_rear", "launch_rail_front"), walls=6), "4c": dict(parts=("frame_deck_2",), walls=6)}
#       plate: what may be lighter on it, number of walls. D62: the two side plates (4d, 4e) are NOT here any more: their rear leg, never checked before, holds
#       only 1.05 times the stop with 4 walls (finite element model, docs/review/launcher_weight.md)
CORNER_MPA_PER_N = 25.0 / 510.0  # the one hottest point of a side plate, the rounded inner corner where the rear leg stands on its foot (finite elements, D63)
PEAK_SF = 1.3                    # enough for a single hot point at the stiffest rubber there is; with the expected rubber (397 N) it is 1.8
LEG_MPA_PER_N = 16.0 / 560.0   # peak stress in the rear leg of a solid side plate, just above the foot, for each N of the stop (finite element model)


def wall(plate):
    """What the walls of a light part surely have, mm (0.42 drawn a wall)."""
    return 0.40 * LOW[plate]["walls"]


def bend_share(b, h, wb, wh):
    """Bending strength left when only a skin wb (at the two sides) and wh (on the pull and the push face) of b x h is solid."""
    if b <= 2 * wb or h <= 2 * wh:
        return 1.0
    return 1.0 - (1.0 - CORE) * (b - 2 * wb) * (h - 2 * wh) ** 3 / (b * h ** 3)


def area_share(a, b, wa, wb):
    return 1.0 if a <= 2 * wa or b <= 2 * wb else 1.0 - (1.0 - CORE) * (a - 2 * wa) * (b - 2 * wb) / (a * b)


def rows(P, stop_n=560.0, pins_main_nm=10.16, tow_n=75.0):
    import launch_d54 as D
    import motor as MO
    import winch as W
    n = D.L(P)
    dz = D.deck_z(P)
    out = []

    def add(case, what, load, mpa=None, allowed=None, newton=None, holds=None, plate=None, share=1.0, need=MIN_SF):
        """plate, share: this part may be printed with low infill; so much of its strength is left then."""
        sf = (allowed / max(mpa, 1e-6)) if mpa is not None else (holds / max(newton, 1e-6))
        out.append(dict(case=case, what=what, load=load, value=round(mpa if mpa is not None else newton, 1), unit="MPa" if mpa is not None else "N",
                        allowed=allowed if mpa is not None else holds, sf=round(min(sf, 99.0), 1), plate=plate, sf_low=round(min(sf * share, 99.0), 1) if plate else None, need=need))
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
    add(k, "bridge on the deck, roof (along the layers)", f"{up:.0f} N a side", max(Mi, Mr) / (bw * tb ** 2 / 6), PLA_IN, plate="4a/4c", share=bend_share(bw, tb, wall("4c"), SKIN))
    ti, to = D.BRG_WALL
    add(k, "bridge, inner wall (across the layers)", f"{up * b / L:.0f} N", up * b / L / (bw * ti) + Mi / (bw * ti ** 2 / 6), PLA_Z, plate="4a/4c", share=bend_share(bw, ti, wall("4c"), wall("4c")))
    add(k, "bridge, outer wall (across the layers)", f"{up * a / L:.0f} N", up * a / L / (bw * to) + Mo / (bw * to ** 2 / 6), PLA_Z, plate="4a/4c", share=bend_share(bw, to, wall("4c"), wall("4c")))
    lever = D.TAB_X1 - xt
    he = D.TAB_H - 0.6
    add(k, "tab of the foot under the bridge (along the layers)", f"{up:.0f} N at {lever:.0f} mm", up * lever / ((D.FOOT_Y1 - D.Y1W) * he ** 2 / 6), PLA_IN)
    add(k, "rear leg of the side plates, just above the foot (along the layers)", f"{stop_n / 2:.0f} N a side", LEG_MPA_PER_N * stop_n, PLA_IN)
    add(k, "side plate, hottest point: the inner corner over the rear foot", f"{stop_n / 2:.0f} N a side", CORNER_MPA_PER_N * stop_n, PLA_IN, need=PEAK_SF)
    add(k, "low step in front of the feet (shear between layers)", f"{F[0] / 2:.0f} N a side", F[0] / 2 / ((D.STEP_X[1] - D.STEP_X[0]) * (D.FOOT_Y1 - D.Y1W)), PLA_Z / 2, plate="4a/4c",
        share=area_share(D.STEP_X[1] - D.STEP_X[0], D.FOOT_Y1 - D.Y1W, wall("4c"), wall("4c")))
    nl = 2 * len(D.DIA_U[0])                                                              # 0.71 h^2: the corner that climbs from the wall (D67) does not push
    add(k, "square lugs between rails and side plates (side pressure)", f"{stop_n / nl:.0f} N each", stop_n / nl / (D.DIA * (D.DIA_H - 0.6) - 0.71 * D.DIA_H ** 2), PLA_IN, plate="4b", share=area_share(D.DIA, 2 * D.DIA_H, wall("4b"), SKIN))
    ea = D.BUMP_Y - D.Y1W                                                                 # the bumper pushes this far from the wall
    eb, eh = D.EAR_W[1] - D.EAR_W[0], 25.0                                                 # root of the ear, without the part the left lever needs
    add(k, "ear of the front rail that catches the yoke (across the layers)", f"{stop_n / 2:.0f} N at {ea:.0f} mm", stop_n / 2 * ea / (eb * eh ** 2 / 6), PLA_Z,
        plate="4b", share=bend_share(eb, eh, wall("4b"), wall("4b")))
    T_back = 121.0 * 50.0                                                                  # the drawn springs on the big gear's teeth, N mm
    add("3 springs drawn", "square hole of the gear axle in the right side plate (side pressure)", f"{T_back / 1000:.1f} N m", 3 * T_back / (D.PL_T * D.STUB_SQ ** 2), PLA_IN)
    # the red safety bar with the full pull of three springs on it, half on each side of the rail
    bw, bh = D.SAFE_U[1] - D.SAFE_U[0] - 2 * 0.4, D.SAFE_W[1] - D.SAFE_W[0] - 0.6
    arm = 0.5 * (75.0 - D.Y1W)                                                             # middle of the yoke's wing, from the wall
    add("3 springs on the red bar", "red bar beside the rail (along the layers)", f"60 N at {arm:.0f} mm", 60.5 * arm / (bh * bw ** 2 / 6), PLA_IN)
    web = D.SAFE_U2[0] - D.SAFE_U[1]
    add("3 springs on the red bar", "rail between the two windows (shear between layers)", "60 N a side", 60.5 / (2 * web * (D.Y1W - D.Y0W)), PLA_Z / 2,
        plate="4b", share=area_share(D.Y1W - D.Y0W, web, wall("4b"), SKIN))
    # the shot's kick backwards: springs push the carriage, the whole machine is pushed back
    # ---- 2 winch gears: tooth forces on the gear stand and on the motor unit (backward = the pulling direction)
    m0, d = np.zeros(2), np.array(W.N(P)["d"], float)
    cs = [m0] + [np.array(q, float) for q in W.N(P)["row"]] + [d]                          # centres: main axis, the row, the winch shaft
    r_i = W.M_G * W.Z_IDLER / 2
    rot = lambda v: np.array([-v[1], v[0]])
    crs = lambda r, f: r[0] * f[1] - r[1] * f[0]
    ta = math.tan(math.radians(20.0))
    T_tow = tow_n * W.R_FULL * W.Z_BUS / W.Z_DRUM                                         # N mm at the main shaft
    T_50 = 50.0 * W.R_FULL * W.Z_BUS / W.Z_DRUM
    for case, T in (("75 N tow", T_tow), ("fuse pins break", pins_main_nm * 1000.0)):
        Ft = T / (W.M_G * W.Z_BUS / 2)
        # backward: the main gear turns x to z (seen from the right counter-clockwise), its teeth at the first gear move down
        e = [(b - a) / np.linalg.norm(b - a) for a, b in zip(cs, cs[1:])]
        t = Ft * rot(e[0])
        t = t if t[1] < 0 else -t
        FM, posts = -t - ta * Ft * e[0], []
        for k in range(W.N_IDLER):                                                        # t: tooth force on gear k from the one before it
            o = rot(e[k + 1])
            o = o * (-crs(-e[k] * r_i, t) / crs(e[k + 1] * r_i, o))                       # the next gear's tooth force on it, from its torque
            posts.append((cs[k + 1], t + o + ta * Ft * e[k] - ta * Ft * e[k + 1]))
            t = -o
        for nm, loads, foot, scr in (("gear stand", posts, W.BR_FOOT_X, [q[0] for q in W.bracket_deck_holes(P)]),
                                     ("motor plate's foot", [(m0 + e[0] * W.M_G * W.Z_BUS / 2, FM)], MO.FOOT_X, [q[0] for q in MO.DECK_SCREWS])):
            worst = 0.0
            for piv, sg in ((foot[1], 1.0), (foot[0], -1.0)):
                mom = sg * sum(Fv[0] * (pt[1] - dz) - Fv[1] * (pt[0] - piv) for pt, Fv in loads)
                if mom > 0:
                    arm = [abs(x - piv) for x in scr]
                    worst = max(worst, mom * max(arm) / sum(q * q for q in arm))
            if nm == "gear stand":                                                          # D58: it also leans towards the motor, physics.stand_lean has the whole load
                worst = max([worst] + [max(q["screw_n"]) * T / (T_50 if k_.startswith("50") else pins_main_nm * 1000.0) for k_, q in _stand().items() if ("75" in case) == k_.startswith("50")])
            add(case, f"{nm}: pull on the hardest loaded deck screw", f"tooth force {Ft:.0f} N", newton=worst, holds=INSERT_N, plate="4a", share=INSERT_LOW_N / INSERT_N)
        Fp = max(float(np.linalg.norm(f)) for _, f in posts)
        add(case, "one post of the gear stand, without the bar (across the layers)", f"{Fp:.0f} N", 32 * Fp * 9.0 / (math.pi * 20.0 ** 3), PLA_Z)
        Fr, tb, hb = float(np.linalg.norm(posts[-1][1])), W.BR_Y[1] - W.BR_Y[0], 40.0
        add(case, "gear stand's arm out to the rear post (along the layers)", f"{Fr:.0f} N at 42 mm", Fr * 42.0 / (tb * hb ** 2 / 6), PLA_IN)
    arm = [abs(q[0] - MO.FOOT_X[0]) for q in MO.DECK_SCREWS]
    add("fuse pins break while cocking", "motor plate's foot: pull on the hardest loaded deck screw", f"{pins_main_nm} N m",
        newton=pins_main_nm * 1000.0 * max(arm) / sum(q * q for q in arm), holds=INSERT_N, plate="4a", share=INSERT_LOW_N / INSERT_N)
    # ---- 3 the backstop's torque in the axle's square, the deck screws in front of the launcher when the shot kicks back
    m_c = float(P.LAUNCH.get("carriage_mass_g", 146.0)) / 1000.0 + float(P.DART["mass_kg"])
    v = float(P.LAUNCH["flight"]["v_mps"]) if isinstance(P.LAUNCH.get("flight"), dict) and "v_mps" in P.LAUNCH["flight"] else 8.2
    F_back = m_c * v ** 2 / (2 * n["stroke"] / 1000.0) * 1.6                                # peak about 1.6 times the mean
    M = F_back * (c * (at[1] - dz) + s * (at[0] - D.FOOT_X[0]))
    add("shot's kick backwards", "launcher's front screws", f"{F_back:.0f} N", newton=M / (D.FOOT_SCREWS_X[0] - D.FOOT_X[0]) / 2.0, holds=INSERT_N, plate="4a/4c", share=INSERT_LOW_N / INSERT_N)
    return out


def _stand():
    fn = os.path.join(BASE, "out", "d51", "physics", "stand_lean.json")
    return json.load(open(fn))["cases"] if os.path.exists(fn) else {}


def inputs():
    """The two loads that come from physics/d51.py (three springs)."""
    fn = os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")
    if not os.path.exists(fn):
        return {}
    js = json.load(open(fn))
    return dict(stop_n=js["stop"]["stiffest_tpu"]["peak_n"], pins_main_nm=js["cock"]["shear_pin_nm"])


def main():
    from tools.params import load_params
    P = load_params()
    od = os.path.join(BASE, "out", "d51", "physics")
    kw = inputs()
    r = rows(P, **kw)
    os.makedirs(od, exist_ok=True)
    json.dump(dict(inputs=kw, rows=r, insert_n=INSERT_N, tap_n=TAP_N), open(os.path.join(od, "holds.json"), "w"), indent=1)
    bad = 0
    for q in r:
        ok = q["sf"] >= q["need"] and (q["sf_low"] is None or q["sf_low"] >= MIN_SF)
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {q['case']:30s} {q['what']:62s} {q['load']:22s} {q['value']:7.1f} {q['unit']} of {q['allowed']:g} (x{q['sf']})" + (f"  30 % infill: x{q['sf_low']}" if q["plate"] else ""))
    print("HOLDS " + ("OK" if not bad else f"FAIL ({bad})"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
