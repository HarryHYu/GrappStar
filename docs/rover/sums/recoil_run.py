"""Recoil of the shot: runs recoil.c for the loose launcher (check of the building sheet) and for whole rovers."""
import json, math, subprocess, sys, numpy as np
from model import *
D = json.load(open(H + "/../../../base/out/d51/physics/d51_physics.json")); PRE = D["tow_push"]["preload_n"]      # rest force of three springs
th = math.radians(G["pitch"]); E_ = np.array([math.cos(th), 0, math.sin(th)])
SH = {3: D, 2: D["two_springs"], 1: D["one_spring"]}
STROKE = G["stroke"] / 1000
movers = [q for q in rows(dart=True) if q[0] in ("launch_carriage", "launch_carriage_yoke", "launch_pin_yoke_l", "launch_pin_yoke_r", "dart")]
MM, CM, _ = total(movers); MS, CS, _ = total([q for q in movers if q[0] != "dart"])
print("sled + dart", round(MM, 4), CM.round(1), " sled", round(MS, 4), CS.round(1))


def case(id, m, c, I, wheels, k, kz=2e4, mu=0.6, crr=-1, slope=0, weights=()):
    """c: centre in the world frame (mm), wheels: contact points (mm), all in the launcher's frame"""
    q = SH[k]; F0 = 3 * 0 + q["launch_accel"]["f_carriage_full_n"]; Fp = PRE * k / 3
    mm, ms = MM + SPRING_KG * k / 3, MS + SPRING_KG * k / 3
    v = q["at_34"]["v_muzzle"]; gain = 0.5 * mm * v * v / (0.5 * (F0 + Fp) * STROKE)
    mw = m / 4 + sum(w[3] for w in weights) / 4; cz = 2 * 0.25 * math.sqrt(kz * mw)
    P = (CM - c) / 1000
    a = [id, m, I[0, 0], I[1, 1], I[2, 2], I[0, 1], I[0, 2], I[1, 2]] + list(((np.array(wheels, float) - c) / 1000).ravel()) + [kz, cz, mu, crr, slope] + list(P) + list(E_) \
        + [mm, ms, F0, Fp, STROKE, gain, 28.6e3 if True else 0, len(weights)]
    for w in weights: a += list((np.array(w[:3]) - c) / 1000) + [w[3]]
    return " ".join(x if isinstance(x, str) else f"{x:.8g}" for x in a)


KEYS = "hop_rr hop_rl hop_fr hop_fl back slide_end side yaw nose_up nose_down roll nose_when_dart_leaves v t_stroke t_end load_max".split()
def run(lines):
    o = subprocess.run([H + "/recoil"], input="\n".join(lines) + "\n", capture_output=True, text=True).stdout.split("\n")
    return {l.split()[0]: dict(zip(KEYS, map(float, l.split()[1:]))) for l in o if l.strip()}


if __name__ == "__main__":
    out = {}
    # ---- A the loose launcher of stage 4 on a smooth floor
    NOT = ("motor", "drum_", "winch_idler", "winch_bracket", "winch_gear", "winch_sw", "launch_sw", "frame_ebay", "frame_pcb", "frame_perf", "frame_fuse", "base_jetson", "wires")
    S4 = [q for q in rows(jetson=False) if not q[0].startswith(NOT)]
    m, c, I = total(S4); print("stage 4 launcher", round(m, 2), "kg", c.round())
    cor = [(FP[0], FP[2], DECK_BOT), (FP[0], FP[3], DECK_BOT), (FP[1], FP[2], DECK_BOT), (FP[1], FP[3], DECK_BOT)]
    sp = [(-131, -25, DECK_TOP, 2.0), (-125, 135, DECK_TOP, 2.0), (-23, -25, DECK_TOP, 2.0)]
    L = []
    for k in (1, 2, 3):
        L.append(case(f"s4_{k}_bare", m, c, I, cor, k, kz=2e5, mu=0.3))
        for n in (1, 2, 3): L.append(case(f"s4_{k}_{2*n}kg", m, c, I, cor, k, kz=2e5, mu=0.3, weights=sp[:n]))
    r = run(L); out["loose"] = r
    for k, q in r.items(): print(f"{k:10s} hops {q['hop_rr']:.0f} {q['hop_rl']:.0f} {q['hop_fr']:.0f} {q['hop_fl']:.0f} mm, back {q['back']:.0f}, end {q['slide_end']:.0f}, yaw {q['yaw']:.1f}, v {q['v']}, {1000*q['t_stroke']:.0f} ms")
    # ---- B on a rover
    mb, cb, Ib = total(rows())
    def rover(mr, wb=300., tr=300., H=150., hr=100., dx=0., dy=0.):
        """rover of mr kg incl. battery; wheel base wb, track tr; deck underside H over the ground, rover's centre hr over the ground.
        The deck's middle stands dx ahead of and dy left of the rover's middle."""
        mx, my = (FP[0] + FP[1]) / 2 - dx, (FP[2] + FP[3]) / 2 - dy; zg = DECK_BOT - H
        cr = np.array([mx, my, zg + hr]); s = np.array([wb + 60, tr - 60, 80.]) / 1000
        Ir = mr / 12 * np.diag([s[1]**2 + s[2]**2, s[0]**2 + s[2]**2, s[0]**2 + s[1]**2])
        return total([("rover", mr, cr, Ir * 1e6)] + rows()), [(mx - wb/2, my - tr/2, zg), (mx - wb/2, my + tr/2, zg), (mx + wb/2, my - tr/2, zg), (mx + wb/2, my + tr/2, zg)]
    L = []
    for mr in (3, 5, 10, 15):
        (m, c, I), W = rover(mr)
        for k in (1, 2, 3):
            L.append(case(f"{mr}kg_{k}_locked", m, c, I, W, k))
            L.append(case(f"{mr}kg_{k}_rolling", m, c, I, W, k, crr=0.05))
        L.append(case(f"{mr}kg_3_ice", m, c, I, W, 3, mu=0.3))
        L.append(case(f"{mr}kg_3_hard", m, c, I, W, 3, kz=1e5))
        for sl in (-20, 20): L.append(case(f"{mr}kg_3_slope{sl}", m, c, I, W, 3, slope=sl))
        (m2, c2, I2), W2 = rover(mr, dy=-81.); L.append(case(f"{mr}kg_3_centred", m2, c2, I2, W2, 3)); L.append(case(f"{mr}kg_3_centredroll", m2, c2, I2, W2, 3, crr=0.05))
        (m2, c2, I2), W2 = rover(mr, wb=200., tr=220.); L.append(case(f"{mr}kg_3_short", m2, c2, I2, W2, 3))
        (m2, c2, I2), W2 = rover(mr, H=250., hr=180.); L.append(case(f"{mr}kg_3_high", m2, c2, I2, W2, 3))
    r = run(L); out["rover"] = r
    for k, q in r.items(): print(f"{k:18s} hop rear {q['hop_rr']:5.1f} {q['hop_rl']:5.1f} front {q['hop_fr']:5.1f} {q['hop_fl']:5.1f} | back {q['back']:6.1f} end {q['slide_end']:6.1f} yaw {q['yaw']:5.2f} | up {q['nose_up']:.2f} down {q['nose_down']:.2f} roll {q['roll']:.2f} | dart leaves {q['nose_when_dart_leaves']:.2f} deg | load {q['load_max']:.0f}")
    json.dump(out, open(H + "/recoil.json", "w"), indent=1)
