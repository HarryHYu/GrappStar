"""D53 motor chain by hand formulas: what torque the white wheel must give, and the stress in every link from the wheel to
the main gear (cad/parts/motor.py), for the cocking peak and for the moment the filament shear pins break.

    GRAPPSTAR_BUILD=D51 python physics/motor_chain.py [--cock 4.6 --cock2 3.1] [--out ../out/d51/physics]

Plain strength of materials, no simulation. Allowed stresses (printed, 100 percent, dry): PPA-CF 80 MPa along the layers,
30 across them; PLA 40 along, 15 across; nylon of the wheel 25 bearing; teeth 25 (PPA-CF). Prints a table, writes
motor_chain.json."""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for p_ in (BASE, os.path.join(BASE, "cad", "parts")):
    if p_ not in sys.path:
        sys.path.insert(0, p_)

MU = 0.15                 # greased printed bearing (0.12 to 0.25 dry; the bottle test covers it)
MU_WORST = 0.25
FIL_SHEAR = (28.0, 40.0)  # MPa, PLA filament across its axis: low and high
A_FIL = math.pi * 0.875 ** 2


def lewis_y(z):
    return math.pi * (0.154 - 0.912 / z)


def chain(P, T_main, mu=MU):
    """Torques (N m) back from the main shaft: pinion, bearings, wheel."""
    import motor as MO
    r2 = MO.MOD * MO.Z2 / 2000.0
    r1 = MO.MOD * MO.Z1 / 2000.0
    Ft = T_main / r2 / 0.96 * (1 + mu * MO.STUB_R / 1000.0 / r2)         # mesh 4 percent, stub friction
    F = Ft / math.cos(math.radians(20.0))
    Tp = Ft * r1
    m = MO.cfg(P)
    # pinion force at the middle of the teeth (y 8); front bearing y -8..1.5 (centre -3), rear bearing in the cover floor
    yb1, yb2 = -3.0, m["y_rim"] + m["z_roof"] + MO.FLOOR / 2
    R1 = F * (8.0 - yb2) / (yb1 - yb2)
    R2 = R1 - F
    Tb = mu * (abs(R1) + abs(R2)) * MO.SHAFT_D / 2000.0
    Tw = Tp + Tb
    Fa = 27.0 * Tw / 2.55                                                # worm's push along the wheel's axis
    Tt = mu * Fa * 0.017
    return dict(T_main=T_main, F_mesh=F, T_pinion=Tp, R_front=R1, R_rear=R2, T_bearing=Tb, T_thrust=Tt, T_wheel=Tw + Tt)


def stresses(P, Tp, once=False):
    """MPa in each link at pinion torque Tp (N m), with the allowed value and the safety factor. once: the pins break, a single
    event, so the gear teeth may go to the material's strength (PPA-CF 60, PLA 40) and not only to what they take for ever."""
    import drum as DR
    import motor as MO
    from cad.lib import fits
    m = MO.cfg(P)
    N = Tp * 1000.0
    rows = []

    def add(link, what, s, allow):
        rows.append(dict(link=link, load=what, mpa=round(s, 1), allowed=allow, factor=round(allow / s, 1) if s > 0 else None))
    f = MO.GEAR_Y[1] - MO.GEAR_Y[0]
    Ft = N / (MO.MOD * MO.Z1 / 2)
    add("teeth of the 16T pinion (PPA-CF)", f"{Ft:.0f} N on one tooth", Ft / (f * MO.MOD * lewis_y(MO.Z1)), 60.0 if once else 25.0)
    add("teeth of the 44T gear (PLA)", f"{Ft:.0f} N on one tooth", Ft / (f * MO.MOD * lewis_y(MO.Z2)), 40.0 if once else 15.0)
    g = DR.G(P)
    Lh, side = g["rsl_journal"][1] - g["sock_s"], g["hex_af"] / math.sqrt(3.0)
    Tm = N * MO.Z2 / MO.Z1                                                # each half face carries a triangle of pressure
    add("six sided socket of the main gear (PLA)", f"{Tm / 1000:.1f} N m", 2.0 * Tm / (Lh * side ** 2), 40.0)
    d = MO.SHAFT_D
    J = math.pi * d ** 3 / 16 - MO.PIN_D * d * d / 6 * 1.0               # solid less one cross hole
    add("shaft d20 across the layers (PPA-CF)", f"twist {Tp:.1f} N m", N / J * 1.6, 15.0)
    M = Ft / math.cos(math.radians(20)) * 11.0
    add("shaft bending at the front bearing", f"{M / 1000:.2f} N m", M / (math.pi * d ** 3 / 32), 30.0)
    rd = 0.5 * (MO.DOG_R0 + MO.R_J)
    Fd = N / (2 * rd)
    L = MO.R_J - MO.DOG_R0
    add("dogs of the floating joint, bending across the layers", f"{Fd:.0f} N each", Fd * 3.4 / (L * MO.DOG_W ** 2 / 6), 30.0)
    add("dogs of the floating joint, side pressure", f"{Fd:.0f} N each", Fd / (L * 5.0), 40.0)
    neck = MO.NOTCH_R0
    add("puck between its slots", f"{Fd:.0f} N at r {rd:.0f}", Fd * (rd - neck + 5) / (MO.PUCK_T * (1.4 * neck) ** 2 / 6), 60.0)
    if m.get("crank"):
        h = -m["crank_below_rim"] - m["z_wheel"]
        Fc = N / m["crank_r"]
        add("crank pin alone in the disc's slot (PPA-CF)", f"{Fc:.0f} N", Fc / (m["crank_d"] * min(h, m["z_disc"] - m["z_wheel"])), 60.0)
        add("crank pin alone: wheel's centre pin in the disc", f"{Fc:.0f} N", Fc / (m["pin_d"] * max(0.5, -m["pin_below_rim"] - m["z_wheel"])), 60.0)
    Fs = N / (MO.SCREW_R * len(MO.SCREW_A))
    add("4 x M3 x 8 alone: side pressure in the nylon", f"{Fs:.0f} N each", Fs / (3.0 * (8.0 - MO.UNDER)), 25.0)
    add("4 x M3 x 8 alone: side pressure in the disc", f"{Fs:.0f} N each", Fs / (3.0 * MO.UNDER), 60.0)
    re_ = min(math.hypot(x, y) for x, y, _ in m["ears_m"])
    Fe = N * 1.0 / (re_ * len(m["ears_m"]))
    add("ear screws under the cover (PPA-CF 3 mm)", f"{Fe:.0f} N each", Fe / (3.0 * MO.EAR_T), 60.0)
    Fb = N / (MO.BOLT_R * MO.BOLT_N) + 30.0 / 3
    add(f"cover on the motor plate, {MO.BOLT_N} x M3 (PLA 3 mm)", f"{Fb:.0f} N each", Fb / (3.0 * 3.0), 40.0)
    Fst = Ft / math.cos(math.radians(20))
    add("stub d26 on the motor plate, bending across the layers (PLA)", f"{Fst:.0f} N at 8 mm", Fst * 8.0 / (math.pi * 26.0 ** 3 / 32), 15.0)
    return rows


def pins_nm(n, r=10.0):
    return tuple(round(2 * n * A_FIL * s * r / 1000.0, 2) for s in FIL_SHEAR)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cock", type=float, default=None, help="peak cocking torque at the main shaft, three springs")
    ap.add_argument("--cock2", type=float, default=None, help="the same with the two outer springs only")
    ap.add_argument("--out", default=os.path.join(BASE, "out", "d51", "physics"))
    a = ap.parse_args(argv)
    from tools.params import load_params
    P = load_params()
    js = {}
    fn = os.path.join(a.out, "d51_physics.json")
    if os.path.exists(fn):
        js = json.load(open(fn))
    c3 = a.cock or js.get("cock3_nm") or 4.6
    c2 = a.cock2 or js.get("cock2_nm") or 3.1
    M = P.MOTOR
    out = dict(ratio=M["ratio"], pins={n: pins_nm(n) for n in (1, 2, 3)}, cases={})
    print(f"wheel torque needed (friction {MU:g}, in brackets {MU_WORST:g} dry); assumed stall {M['stall_nm']:g} N m, range {M['stall_range_nm']}")
    for k, T in (("three springs", c3), ("two springs", c2), ("tow 40 N", 40.0 * 1.09 * 0.029 * 1.5 / 0.65), ("tow 50 N", 50.0 * 1.09 * 0.029 * 1.5 / 0.65)):
        c, w = chain(P, T), chain(P, T, MU_WORST)
        out["cases"][k] = dict(c, T_wheel_dry=w["T_wheel"])
        print(f"  {k:14s} main {T:4.1f}  pinion {c['T_pinion']:4.2f}  wheel {c['T_wheel']:4.2f} ({w['T_wheel']:4.2f}) N m  "
              f"= {100 * c['T_wheel'] / M['stall_nm']:.0f} % of stall; mesh {c['F_mesh']:.0f} N, bearings {c['R_front']:.0f} / {c['R_rear']:.0f} N")
    print("filament pins break at (N m on the pinion):", out["pins"])
    Tb = out["pins"][int(M["shear_pins"])][1]
    out["break_nm"], out["break_main_nm"] = Tb, round(Tb * M["ratio"] * 0.96, 1)
    out["links_cock"] = stresses(P, chain(P, c3)["T_pinion"])
    out["links_break"] = stresses(P, Tb, once=True)
    print(f"links, cocking peak / {M['shear_pins']} pins breaking at {Tb} N m (main shaft {out['break_main_nm']} N m):")
    for x, y in zip(out["links_cock"], out["links_break"]):
        print(f"  {x['link']:62s} {x['mpa']:6.1f} (x{x['factor']}) / {y['mpa']:6.1f} (x{y['factor']})  allowed {x['allowed']:g} / {y['allowed']:g}  {y['load']}")
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "motor_chain.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
