"""Any rover, in axle distances: does it go over with this line and this nose?  python gen.py
The car of forecast.py stretched to the drawn shape (axles 22 cm, 2 kg, pressed into sand), line level. A SIMULATION; nothing is measured."""
import json, math, sys
from multiprocessing import Pool
import numpy as np
import toysim as T

B, MASS = .22, 2.0
XML0 = T.XML


def run(q):
    """q: h line height, n nose ahead of the front axle, c its height above ground, rw wheel radius, a front axle to balance point, dep hole depth in radii: all lengths / axle distance.
    back=True: the line leaves backwards. seed: the filling"""
    r = q["rw"] * B; a = q["a"] * B; shift = B / 2 - a                      # balance point ahead of the middle of the axles
    T.XML = XML0.replace('pos="0 0 {cz}"', 'pos="%.4f 0 {cz}"' % shift)
    c = T.Car(MASS, 2 * r, 1, q["seed"], wb_rel=B / (2 * r), clear=1.15)
    c.run(.5, "free"); T.bury(c, q["dep"]); c.run(.6, "free")
    m, d = c.model, c.d; dt = m.opt.timestep
    h, nose, up = q["h"] * B, q["n"] * B, q["c"] * B; sgn = -1.0 if q.get("back") else 1.0
    low = up - r
    xs = c.a + np.linspace(0, nose, 1 + int(math.ceil(nose / .006)))[1:] if nose > 0 else np.zeros(0)
    ax = (nose / len(xs)) * c.b * 1.4 if len(xs) else 0.0
    if len(xs):                                                             # a sunk rover has pressed the sand under its nose too
        gx = T.X0 + T.DX * np.arange(T.NX); x, z = float(d.qpos[0]), float(d.qpos[1])
        mk = (gx > x + c.a) & (gx < x + c.a + nose + .004)
        c.h[mk] = np.minimum(c.h[mk], z + low + .08 * r)
    rel = np.array([shift, 0.0, h - r])
    point = lambda: d.xpos[1] + d.xmat[1].reshape(3, 3) @ rel
    P0 = point().copy(); x0 = float(d.qpos[0]); E = P0 + np.array([.6 * sgn, 0, 0])
    k = c.m * T.G / .004; best = Fs = 0.0; after = "nothing"; rear_up = False
    for i in range(int(45 / dt)):
        P = point(); u = E + np.array([sgn * .01 * i * dt, 0, 0]) - P; n = float(np.linalg.norm(u))
        f = u / n * max(0.0, k * (n - .6))
        d.xfrc_applied[1, :3] = f; d.xfrc_applied[1, 3:] = np.cross(P - d.xipos[1], f)
        if len(xs):
            x, z, p = d.qpos[:3]; vx, vz, vp = d.qvel[:3]; cp, sp = math.cos(p), math.sin(p)
            Fx = Fz = M = 0.0
            for xr in xs:
                rx, rz = xr * cp + low * sp, -xr * sp + low * cp
                deep = T.surface(c.h, x + rx) - (z + rz)
                if deep <= 0: continue
                N = c.K * deep * ax; ft = -c.mu * .8 * N * math.tanh((vx + rz * vp) / .004)
                Fx += ft; Fz += N; M += rz * ft - rx * N
            v = np.array([Fx, 0.0, Fz]); d.xfrc_applied[1, :3] += v
            d.xfrc_applied[1, 3:] += np.array([0.0, M, 0.0]) + np.cross(d.xpos[1] - d.xipos[1], v)
        c.step("free", 0.0, 0.0)
        if i % 8 == 0: T.relax(c.h, 2)
        Fs += (float(np.linalg.norm(f)) - Fs) * dt / .2; best = max(best, Fs)
        if i % 20 == 0:
            x, z, p = d.qpos[:3]
            if z + sgn * c.a * math.sin(p) - r > .015: rear_up = True
            if abs(p) > .6: after = "over"; break
            if sgn * (x - x0) > .68 * B: after = "dragged out"; break
            if 2 * best / T.G > 14: after = "stopped"; break
    return dict(q, after=after, over=after == "over", share=2 * best / T.G / MASS, rear_up=rear_up)


def rule_over(q, k=1.8, m=.5):
    """the ruler rule: it goes over if the line is higher than k x (balance point to the foremost low point)"""
    reach = q["a"] + (q["n"] if q["c"] <= m * q["n"] else 0.0)
    return q["h"] > k * reach


def drawn(n=200, seed=5):
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        out.append(dict(h=float(g.uniform(.2, 2.4)), n=float(g.uniform(0, 1.3)) if g.random() < .75 else 0.0, c=float(g.uniform(0, .45)), rw=float(g.uniform(.14, .32)),
                        a=float(g.uniform(.35, .65)), dep=float(g.uniform(.3, 1.0)), seed=1 + i))
    return out


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    with Pool(4) as p: R = p.map(run, drawn(seed=seed), chunksize=2)
    json.dump(R, open("drawn%d.json" % seed, "w"))
    for k in (1.6, 1.7, 1.8, 1.9, 2.0):
        wrong = [o for o in R if rule_over(o, k) != o["over"]]
        print("k %.1f: disagree %d of %d (%d rule says over but not, %d the other way)" % (k, len(wrong), len(R), sum(rule_over(o, k) for o in wrong), sum(not rule_over(o, k) for o in wrong)))
    print("over", sum(o["over"] for o in R), "dragged", sum(o["after"] == "dragged out" for o in R), "other", sum(o["after"] not in ("over", "dragged out") for o in R))
