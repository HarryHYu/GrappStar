"""Does the launcher stay where it stands? The kick of the shot and the push on the hand crank, for 1, 2 and 3 springs.

    python -m physics.kick             (GRAPPSTAR_BUILD=D51, after physics/d51.py)

The machine is one stiff block (its mass, centre and inertia come from the posed CAD parts) on the four corners of the deck; it
can slide forward and back, hop, tip and roll. The launcher stands left of the middle, so it matters where a weight stands. During the stroke the springs throw sled and dart forward, so the block is pushed back and down along the rail;
50 ms later the sled runs into the bumpers and pushes it forward and up. Loose weights stand on the deck: they press on it,
they cannot pull. Second question: turning the crank by hand pushes the handle forward at its highest point and tries to tip
the launcher over its front edge. Both decide how much weight must lie on the deck when it is not screwed down (ADVICE, checked
here). FAIL when the advice is not enough."""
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

G = 9.81
MU = 0.30                 # deck on a smooth floor, bottles on the deck (careful: wood, carpet and grass hold better)
CRANK_R = 0.110           # handle of the hand crank
CRANK_SF = 1.5            # the crank must not tip the launcher with this much more push than needed
SPOTS = [(-0.131, -0.025, 2.0), (-0.125, 0.135, 2.0), (-0.023, -0.025, 2.0)]    # x, y, kg: bottle in the right rear corner; flat bag under the rail at the rear; bottle in front of the first
ADVICE = {1: 1, 2: 2, 3: 3}                                              # springs: how many of these spots carry a weight
HANDLE = (-90.0, 0.0)     # the sheet says: only push DOWN, from the handle pointing forward to its lowest point, then back up (it runs free); 0 = front, 90 = top
HOP_MAX, SLIDE_MAX = 15.0, 20.0                                          # mm a corner may hop, the deck may slide: after the dart has gone
RHO = {"PLA": 1.24e-6, "PPA-CF": 1.20e-6, "TPU": 1.21e-6}
BOUGHT_KG = {"launch_sprag": 0.13, "launch_backstop": 0.13}
STAGE4_NOT = ("motor", "drum_", "winch_idler", "winch_bracket", "winch_gear", "winch_sw", "launch_sw", "frame_ebay", "frame_pcb", "frame_perf", "frame_fuse",
              "base_jetson", "launch_dart", "launch_line", "winch_line", "launch_spring", "launch_carriage")
STAGE5_NOT = ("launch_dart", "launch_line", "winch_line", "launch_spring", "launch_carriage", "base_jetson")


def block(P, leave_out):
    """Mass, centre (x, y, z) and inertia matrix of the machine without sled, springs and dart (posed, sled at the front)."""
    from tools import stages as ST
    parts, F = ST.asm(P).parts, ST.placed(P, ["*"], dict(cock=0.0))
    rows = []
    for k, s in F.items():
        if k.startswith(leave_out):
            continue
        p = parts[k]
        w = BOUGHT_KG.get(k) or (p.mass_g() or 0.0) / 1000.0 or s.volume() * RHO.get(p.material, 1.24e-6)
        if k == "motor_gearbox":
            w = 1.1                                              # guess: a wiper motor weighs 0.9 to 1.5 kg
        lo, hi = np.array(s.bounding_box()[:3]) / 1000.0, np.array(s.bounding_box()[3:]) / 1000.0
        rows.append((w, 0.5 * (lo + hi), hi - lo))
    m = sum(q[0] for q in rows)
    c = sum(q[0] * q[1] for q in rows) / m
    I = np.zeros((3, 3))
    for w, q, d in rows:
        e = q - c
        I += w * (float(e @ e) * np.eye(3) - np.outer(e, e)) + np.diag([w * (d[1] ** 2 + d[2] ** 2), w * (d[0] ** 2 + d[2] ** 2), w * (d[0] ** 2 + d[1] ** 2)]) / 12.0
    return m, c, I


def shot(b, js, weights, fp, z_floor, th, y_rail, w_cg, w_bump, dt=1e-5, t_end=0.6):
    """b = (mass, centre, inertia). weights = [(x, y, kg)] loose on the deck. How far the deck's corners hop and how far it slides (mm)."""
    m, c, I3 = b
    m_mov, m_sl, S, k_stop = js["m_mov"], js["m_sled"], js["stroke"], js["k_stop"]
    F0, Fpre = js["F_full"], js["F_pre"]
    ex, ez = math.cos(th), math.sin(th)
    gain = 0.5 * m_mov * js["v"] ** 2 / (0.5 * (F0 + Fpre) * S)                 # what is left of the spring energy after friction
    # small angles: up at (x, y) = z + a (x - cx) + r (y - cy); a = nose up, r = left side up
    J = np.linalg.inv(np.array([[I3[1, 1], -I3[0, 1]], [-I3[0, 1], I3[0, 0]]]))      # (a, r) from the moments (sum f (x-cx), sum f (y-cy))
    X = [(q, y) for q in fp["x"] for y in fp["y"]]
    P_ = np.array([(q / 1000.0 - c[0], y / 1000.0 - c[1]) for q, y in X])
    W_ = np.array([(x - c[0], y - c[1]) for x, y, _ in weights]).reshape(-1, 2)
    mw = np.array([kg for _, _, kg in weights])
    KC, DC, KW, DW = 2e5, 150.0, 2e5, 150.0
    z = a = r = vz = va = vr = xs = vx = 0.0
    wz, wv, wx, wvx = np.zeros(len(mw)), np.zeros(len(mw)), np.zeros(len(mw)), np.zeros(len(mw))
    hf, ht = z_floor - c[2], z_floor + 0.008 - c[2]
    s = v = comp = vc = 0.0
    phase, hop, tilt_out = 0, np.zeros(4), None
    for i in range(int(t_end / dt)):
        fz, fx, Ma, Mr = -m * G, 0.0, 0.0, 0.0
        if phase < 2:
            if phase == 0:
                Fs = (F0 + (Fpre - F0) * s / S) * gain
                v += Fs / m_mov * dt
                s += v * dt
                F, w = -Fs, w_cg
                if s >= S:
                    phase, vc, tilt_out = 1, v, math.degrees(a)
            else:
                F = k_stop * comp * (1.0 if vc > 0 else 0.45)                   # soft rings: they give back a little less than half
                w = w_bump
                vc -= F / m_sl * dt
                comp += vc * dt
                if comp <= 0:
                    phase = 2
            qx, qz = -w * ez - c[0], w * ex - c[2]                               # a point on the line of the push, from the centre
            fx += F * ex
            fz += F * ez
            Ma += qx * F * ez - qz * F * ex
            Mr += (y_rail - c[1]) * F * ez
        up = z + P_ @ np.array([a, r])
        vu = vz + P_ @ np.array([va, vr])
        hop = np.maximum(hop, up)
        N = np.where(up < 0, np.maximum(0.0, -KC * up - DC * vu), 0.0)
        T = -MU * N * math.tanh((vx - hf * va) / 2e-3)
        fz += N.sum()
        fx += T.sum()
        Ma += float(N @ P_[:, 0]) - hf * T.sum()
        Mr += float(N @ P_[:, 1])
        if len(mw):
            gap = wz - (z + W_ @ np.array([a, r]))
            dv = wv - (vz + W_ @ np.array([va, vr]))
            N = np.where(gap < 0, np.maximum(0.0, -KW * gap - DW * dv), 0.0)
            T = -MU * N * np.tanh((wvx - (vx - ht * va)) / 2e-3)
            wv = wv + (N / mw - G) * dt
            wz = wz + wv * dt
            wvx = wvx + T / mw * dt
            fz -= N.sum()
            fx -= T.sum()
            Ma += -float(N @ W_[:, 0]) + ht * T.sum()
            Mr += -float(N @ W_[:, 1])
        da, dr = J @ np.array([Ma, Mr])
        vz += fz / m * dt
        va += da * dt
        vr += dr * dt
        vx += fx / m * dt
        z += vz * dt
        a += va * dt
        r += vr * dt
        xs += vx * dt
        if phase == 2 and i * dt > 0.12 and abs(vx) < 2e-3 and abs(vz) < 5e-3 and hop.max() > 0 and up.max() < 2e-4:
            break
    return dict(hop_mm={n: round(1000 * float(q), 1) for n, q in zip(("rear right", "rear left", "front right", "front left"), hop)}, slide_mm=round(1000 * xs, 1),
                tilt_when_the_dart_leaves_deg=round(tilt_out, 2))


def crank_weight(b, T, z_axis, x_front, z_floor, x_w, handle=(-180.0, 180.0)):
    """Weight (kg) at x_w that keeps the launcher down when the crank needs the torque T (N m): worst handle position in the range."""
    m, c, _ = b
    F = T / CRANK_R * CRANK_SF
    worst = 0.0
    for q in np.radians(np.arange(handle[0], handle[1] + 1, 5)):                       # handle angle from forward (+x), up is 90
        hx, hz = CRANK_R * math.cos(q), z_axis + CRANK_R * math.sin(q)
        fx, fz = F * math.sin(q), -F * math.cos(q)                   # counter-clockwise seen from the left: top goes forward
        tip = fx * (hz - z_floor) - fz * (hx - x_front)              # turns the nose down about the front edge
        worst = max(worst, tip)
    return max(0.0, (worst - m * G * (x_front - c[0])) / (G * (x_front - x_w))), F / CRANK_SF


def main():
    from tools.params import load_params
    import launch_d54 as D
    P = load_params()
    js = json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))
    n = D.L(P)
    fp = P.LAYOUT["footprint"]
    x_edge = [q / 1000.0 for q in fp["x"]]
    z_floor = D.deck_z(P) / 1000.0 - 0.008
    th = math.radians(D.pitch(P))
    out, bad = {}, 0
    cases = {3: js, 2: js["two_springs"], 1: js["one_spring"]}
    for nm, no in (("stage 4", STAGE4_NOT), ("stage 5", STAGE5_NOT)):
        b = block(P, no)
        print(f"{nm}: {b[0]:.2f} kg, centre x {1000 * b[1][0]:.0f}, y {1000 * b[1][1]:.0f}, z {1000 * b[1][2]:.0f}, inertia about y {b[2][1, 1]:.3f} kg m2")
        rows = []
        for k in (1, 2, 3):
            q = cases[k]
            on = SPOTS[:ADVICE[k]] if nm == "stage 4" else []
            kg = sum(q_[2] for q_ in on)
            x_w = sum(q_[0] * q_[2] for q_ in on) / kg if on else -0.10
            spr = 0.076 * k                                                    # springs, a third of them moves
            sled, dart = js["cad"]["carriage_kg"], js["cad"]["dart_kg"]
            d = dict(m_mov=sled + dart + spr / 3, m_sled=sled + spr / 3, v=q["at_34"]["v_muzzle"], F_full=q["launch_accel"]["f_carriage_full_n"],
                     F_pre=js["tow_push"]["preload_n"] / 2 * k, k_stop=q["stop"]["hard_tpu"]["k_n_mm"] * 1000, stroke=n["stroke"] / 1000.0)
            T = q["cock"]["torque_nm_full"]
            need, Fh = crank_weight(b, T, 0.0, x_edge[1], z_floor, x_w, HANDLE)
            top, _ = crank_weight(b, T, 0.0, x_edge[1], z_floor, x_w)
            r = shot(b, d, on, fp, z_floor, th, n["Y0"] / 1000.0, 0.075, 0.051)
            r0 = r if not on else shot(b, d, [], fp, z_floor, th, n["Y0"] / 1000.0, 0.075, 0.051)
            ok = bool(nm != "stage 4" or (kg >= need and max(r["hop_mm"].values()) <= HOP_MAX and abs(r["slide_mm"]) <= SLIDE_MAX))
            bad += not ok
            rows.append(dict(springs=k, weight_kg=kg, crank_n=round(Fh, 1), crank_needs_kg=round(need, 1), crank_over_the_top_needs_kg=round(top, 1), shot=r, shot_without_weight=r0, ok=ok))
            h = lambda q_: ", ".join(f"{a_} {b_}" for a_, b_ in q_["hop_mm"].items())
            print(f"  {'ok  ' if ok else 'FAIL'} {k} spring(s), {kg:g} kg on the deck: crank push {Fh:.0f} N needs {need:.1f} kg (over the top {top:.1f}); hops (mm) {h(r)}; "
                  f"slides {r['slide_mm']}; tilt when the dart leaves {r['tilt_when_the_dart_leaves_deg']}" + (f"  | nothing on it: {h(r0)}, slides {r0['slide_mm']}" if on else ""))
        out[nm] = dict(mass_kg=round(b[0], 2), centre_x_mm=round(1000 * b[1][0]), rows=rows)
    json.dump(out, open(os.path.join(BASE, "out", "d51", "physics", "kick.json"), "w"), indent=1)
    print("KICK " + ("OK" if not bad else f"FAIL ({bad})"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
