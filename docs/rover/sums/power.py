"""Motor, battery and heat for one mission and for a day. The motor is the project's guess (6 N m and 12 A held still, 1.5 A and
45 turns a minute free, at 12 V); a second column takes a motor from a shop's list (4.4 N m, 10 A, 2 A, 55 turns, 1.28 kg)."""
import json, math
from model import H
MOT = {"guess": dict(ts=6.0, istall=12.0, ifree=1.5, n0=45.0, vr=12.0), "shop list": dict(ts=4.4, istall=10.0, ifree=2.0, n0=55.0, vr=12.0)}
GAIN = 1.978                      # wheel torque to main shaft (d51_physics.json)
V, RSRC = 11.4, 0.076             # battery under load; battery, wires, driver (ohm), from base/physics/common.py
def op(M, t_main, duty=1.0):
    """current (A), battery power (W), main shaft turns a minute, heat in the motor and gearbox (W) at a torque on the main shaft (N m)"""
    tw = t_main / GAIN; kt = M["ts"] / (M["istall"] - M["ifree"]); i = M["ifree"] + tw / kt
    r = M["vr"] / M["istall"]; ke = (M["vr"] - M["ifree"] * r) / M["n0"]; vm = V * duty - i * RSRC; n = max(0.0, (vm - i * r) / ke)
    out = t_main * (n / 2.75) * 2 * math.pi / 60; pin = vm * i; return i, (V * duty) * i, n / 2.75, pin - out, i * i * r
def draw(M, k):
    """24 steps: forward 17.1 deg against k springs, backward about 45 deg empty, two reversals of 0.3 s each"""
    e = t = q = ipk = 0
    for s in range(24):
        f = (s + .5) / 24; F = k * (7.0 + 0.1246 * (24 + 233 * f)); tm = F * .05 / (40 / 26) / .85
        i, p, n, h, _ = op(M, tm); dt = 17.1 / (6 * n); i0, p0, n0, h0, _ = op(M, .1); dt0 = 36 / (6 * n0); dtb = 45 / (6 * n0 * .6)
        e += p * dt + p0 * dt0 + .6 * p0 * dtb; q += h * dt + h0 * dt0 + h0 * .6 * dtb; t += dt + dt0 + dtb + .6; ipk = max(ipk, i)
    return t, e, q, ipk
def wind(M, L, T, duty=1.0, r=25.0):
    tm = (T + 1.5) * 1.091 * r / 1000 * 1.5 / .649; i, p, n, h, _ = op(M, tm, duty); v = n * 1.5 / 60 * 2 * math.pi * r / 1000; t = L / v; return t, p * t, h * t, i, v
if __name__ == "__main__":
    BASE_W = dict(jetson=15.0, receiver=2.4, launcher_board=0.5, camera=1.5)
    out = {}
    for nm, M in MOT.items():
        print("\nmotor:", nm)
        for k in (1, 2, 3):
            t, e, q, ip = draw(M, k); print(f"  draw {k} springs: {t:.0f} s, {e/3600:.3f} Wh, highest {ip:.1f} A, heat {q:.0f} J"); out[f"{nm}_draw{k}"] = (round(t), round(e / 3600, 3), round(ip, 1), round(q))
        rows = [("draw, 2 springs", *draw(M, 2)[:3]), ("shot", 2.5, op(M, 1.5)[1] * 2.5, op(M, 1.5)[3] * 2.5), ("gentle wind-in, 1 m", 40, op(M, .2)[1] * 15, op(M, .2)[3] * 15)]
        for T in (15, 27, 40): tt, e, q, i, v = wind(M, 2.2, T); rows.append((f"pull 2.2 m at {T} N", tt, e, q)); print(f"  pull {T} N: {i:.2f} A, {100*v:.1f} cm/s, {tt:.0f} s for 2.2 m")
        tt, e, q, i, v = wind(M, 1.0, 3); tt2, e2, q2, _, _ = wind(M, 1.0, 3, .3); rows.append(("bring the dart home, 2 m", tt + tt2, e + e2, q + q2))
        for r in rows: print(f"    {r[0]:28s} {r[1]:5.0f} s {r[2]/3600:6.3f} Wh {r[3]:6.0f} J")
        use = [r for r in rows if "15 N" not in r[0] and "27 N" not in r[0]]; Et = sum(r[2] for r in use) / 3600; Qt = sum(r[3] for r in use); tm = sum(r[1] for r in use)
        print(f"  one mission, motor only: {tm:.0f} s, {Et:.2f} Wh = {1000*Et/11.1:.0f} mAh, heat {Qt:.0f} J"); out[f"{nm}_mission"] = dict(s=round(tm), Wh=round(Et, 2), J=round(Qt))
        i, p, n, h, cu = 0, 0, 0, 0, 0
        vst = V / (M["vr"] / M["istall"] + RSRC); r = M["vr"] / M["istall"]; cu = vst ** 2 * r
        print(f"  held still at full voltage: {vst:.1f} A, {cu:.0f} W in the winding; 60 g of copper: {cu/(60*.385):.1f} K/s, 120 g: {cu/(120*.385):.1f} K/s; from 40 to 155 C in {115*60*.385/cu:.0f} to {115*120*.385/cu:.0f} s")
        out[f"{nm}_stall"] = dict(A=round(vst, 1), W=round(cu))
        # slow heating of the whole motor: 0.5 to 0.7 kg of steel and copper at the can, 1.28 kg in all; to the air about 0.25 W/K
        C, K = 1.0 * 470, 0.25
        for gap in (0, 5, 10):
            T = 0; per = tm + gap * 60 ; dT = Qt / C; f = math.exp(-per * K / C); print(f"  missions one after the other, {gap} min pause between: warmer by {dT:.0f} K after one, {dT/(1-f):.0f} K in the end")
    PW = sum(BASE_W.values()); E = 5.2 * 11.1; use = .8 * E
    print("\nbattery", round(E, 1), "Wh, usable 80 %:", round(use, 1), "Wh; standing by", PW, "W ->", round(use / PW, 1), "h without the rover's own wheels")
    for mins in (10, 20, 30):
        for M in ("guess",): e1 = PW * mins / 60 + out[f"{M}_mission"]["Wh"]; print(f"  one mission every {mins} min: {e1:.1f} Wh each ({100*out[f'{M}_mission']['Wh']/e1:.0f} % of it the motor) -> {use/e1:.0f} missions per charge")
    json.dump(out, open(H + "/power.json", "w"), indent=1)
