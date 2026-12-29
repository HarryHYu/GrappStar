"""The line pulls to the SIDE: 0, 30 or 60 degrees from straight ahead. Does the ruler rule, with half the track width, still hold?   python side.py
Three-dimensional: MuJoCo moves a rigid body with four wheels; the sand under each side is a height line (the law of toysim.py for the rolling direction);
sideways a wheel slides with friction plus the wall of sand it has sunk behind. A SIMULATION; nothing is measured."""
import json, math, sys
from multiprocessing import Pool
import numpy as np, mujoco
import toysim as T

B, MASS = .22, 2.0
XML = """<mujoco><option timestep="0.001" gravity="0 0 -9.81" integrator="implicitfast"/><worldbody><body name="car">
<freejoint/><inertial pos="{cx} 0 0.016" mass="2.0" diaginertia="0.05 0.05 0.05"/></body></worldbody></mujoco>"""


def rule_over(q, k=1.8):
    """the line leaves at height h over the balance point, pulled psi from straight ahead: over if h > k x the reach towards the nearer tipping edge"""
    reach = q["a"] + (q["n"] if q["c"] <= .5 * q["n"] else 0.0); psi = math.radians(q["psi"])
    lim = reach / math.cos(psi)
    if q["psi"]: lim = min(lim, q["w"] / math.sin(psi))
    return q["h"] > k * lim


def run(q):
    """all lengths / axle distance; w = HALF the track width"""
    r = q["rw"] * B; a = q["a"] * B; shift = B / 2 - a; half = q["w"] * B; dep = q["dep"]
    c = T.Car(MASS, 2 * r, 1, q["seed"], wb_rel=B / (2 * r), clear=1.15)          # only its sand numbers are used
    m = mujoco.MjModel.from_xml_string(XML.format(cx=shift)); d = mujoco.MjData(m); dt = m.opt.timestep
    b = .4 * 2 * r; gx = T.X0 + T.DX * np.arange(T.NX)
    hl = [np.zeros(T.NX), np.zeros(T.NX)]; hn = np.zeros(T.NX)
    z0 = r - dep * r; give = .08 * r
    xw = [B / 2, -B / 2]; nose, low = q["n"] * B, q["c"] * B - r
    xs = B / 2 + np.linspace(0, nose, 1 + int(math.ceil(nose / .008)))[1:] if nose > 0 else np.zeros(0)
    an = nose / len(xs) * b * 2.8 if len(xs) else 0.0                              # the nose: as wide as before, once, in the middle
    if dep > 0:
        for h in hl:
            for x in xw:
                k = np.abs(gx - x) < r; h[k] = np.minimum(h[k], z0 - np.sqrt(r * r - (gx[k] - x) ** 2) + give)
        if len(xs):
            k = (gx > B / 2) & (gx < B / 2 + nose + .004); hn[k] = np.minimum(hn[k], z0 + low + give)
    d.qpos[:] = [0, 0, z0, 1, 0, 0, 0]; mujoco.mj_forward(m, d)
    om = [0.0] * 4; Iw = 6e-3; car = 1
    wheels = [(xw[i], s * half, 0 if s > 0 else 1) for i in (0, 1) for s in (1, -1)]
    psi = math.radians(q["psi"]); u_pull = np.array([math.cos(psi), math.sin(psi), 0.0])
    rel = np.array([shift, 0.0, q["h"] * B - r]); E = None; k_line = MASS / 2 * T.G / .004; Fs = best = 0.0; after = "nothing"; start = None
    for i in range(int((0.6 + 45) / dt)):
        R = d.xmat[car].reshape(3, 3); o = d.xpos[car].copy(); com = d.xipos[car].copy()
        v0 = d.qvel[:3].copy(); wv = R @ d.qvel[3:6]                              # free joint: turning rate is in body axes
        F = np.zeros(3); M = np.zeros(3)
        def push(p, f):
            nonlocal F, M
            F += f; M += np.cross(p - com, f)
        head = R[:, 0].copy(); head[2] = 0; head /= np.linalg.norm(head); across = np.array([-head[1], head[0], 0.0])
        for j, (x, y, side) in enumerate(wheels):
            p = o + R @ np.array([x, y, 0.0]); vp = v0 + np.cross(wv, p - o)
            s = float(p[0]); va, vl = float(vp @ head), float(vp @ across)         # the height line runs along the start direction
            Fx, Fz, Tq = T.wheel_force(hl[side], s, p[2], va, vp[2], om[j], r + .0015, b, c.K, c.kappa, c.mu, c.layer, dt, T.CHI)
            drag = .05 * MASS / 4 * T.G * r * math.tanh(om[j] * r / .004)
            om[j] += dt * (-Tq - drag) / Iw
            depth = max(0.0, T.surface(hl[side], s) - (p[2] - r))
            chord = 2 * math.sqrt(max(0.0, 2 * r * min(depth, r) - min(depth, r) ** 2))
            wall = .5 * 15500 * 3.3 * chord * depth * depth
            Fl = -(c.mu * max(Fz, 0.0) + wall) * math.tanh(vl / .004)
            push(p, Fx * head + np.array([0, 0, Fz])); push(p - np.array([0, 0, r]), Fl * across)
        for xr in xs:
            p = o + R @ np.array([xr, 0.0, low]); deep = T.surface(hn, float(p[0])) - p[2]
            if deep <= 0: continue
            vp = v0 + np.cross(wv, p - o); N = c.K * deep * an; vh = vp[:2]; sp = float(np.linalg.norm(vh))
            ft = -c.mu * .8 * N * math.tanh(sp / .004) * vh / max(sp, 1e-9)
            push(p, np.array([ft[0], ft[1], N]))
        F[2] -= 40 * v0[2]; M -= .5 * np.array([wv[0], wv[1], 0.0]); M[2] -= .05 * wv[2]
        P = o + R @ rel
        if i * dt >= .6:
            if E is None: E = P + .6 * u_pull; start = o.copy()
            t = i * dt - .6; uv = E + .01 * t * u_pull - P; n = float(np.linalg.norm(uv)); f = uv / n * max(0.0, k_line * (n - .6)); push(P, f)
            Fs += (float(np.linalg.norm(f)) - Fs) * dt / .2; best = max(best, Fs)
        d.xfrc_applied[car, :3] = F; d.xfrc_applied[car, 3:] = M
        if i % 8 == 0: T.relax(hl[0], 2); T.relax(hl[1], 2)
        mujoco.mj_step(m, d)
        if i % 20 == 0 and E is not None:
            if d.xmat[car][8] < math.cos(.6): after = "over"; break
            if np.linalg.norm(d.xpos[car][:2] - start[:2]) > .68 * B: after = "dragged out"; break
            if not np.all(np.isfinite(d.qpos)): after = "broke"; break
    return dict(q, after=after, over=after == "over", share=best / T.G / MASS * (1.0))


def drawn(n=200, seed=23):
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        out.append(dict(h=float(g.uniform(.2, 2.4)), n=float(g.uniform(0, 1.3)) if g.random() < .75 else 0.0, c=float(g.uniform(0, .45)), rw=float(g.uniform(.14, .32)),
                        a=float(g.uniform(.35, .65)), w=float(g.uniform(.3, .7)), dep=float(g.uniform(.3, 1.0)), psi=30 if i % 2 else 60, seed=1 + i))
    return out


if __name__ == "__main__":
    ahead = [dict(q, psi=0, seed=q["seed"]) for q in drawn()[:100]]
    with Pool(4) as p: R = p.map(run, drawn() + ahead, chunksize=2)
    json.dump(R, open("side.json", "w"))
    for psi in (0, 30, 60):
        g = [o for o in R if o["psi"] == psi]
        for k in (1.2, 1.5, 1.8, 2.1):
            w = [o for o in g if rule_over(o, k) != o["over"]]
            print("psi %2d k %.1f: %d rovers, over %d, disagree %d (careful %d, risky %d)" % (psi, k, len(g), sum(o["over"] for o in g), len(w), sum(rule_over(o, k) for o in w), sum(not rule_over(o, k) for o in w)))
    print("broke", sum(o["after"] == "broke" for o in R), "nothing", sum(o["after"] == "nothing" for o in R))
