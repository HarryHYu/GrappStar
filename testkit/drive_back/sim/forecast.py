"""LAUNCH's line test, forecast: a 2 kg toy car pressed into sand to its axles, pulled FORWARD by a level line at three heights.   python forecast.py
The car, heights and rules are those of docs/report/paper/where_it_helps/experiment/PLAN.md (branch film/launch, commit 84ce636a).
A SIMULATION with the car and sand law of toysim.py, knobbly wheels. Nothing here is measured."""
import json
from multiprocessing import Pool
import numpy as np
import toysim as T

MASS, D, AXLES = 2.0, .092, .22
HEIGHTS = (.05, .18, .40)                        # above the floor the wheels stand on
WHEELS = {"rolling freely": ("free", 0.0), "taped": ("block", 0.0), "driven slowly": ("drive", .02), "driven fast": ("drive", .15)}


def run(job):
    h, wheels, seed = job
    c = T.Car(MASS, D, 1, seed, wb_rel=AXLES / D, clear=1.15)          # belly clear of the sand
    c.run(.5, "free"); T.bury(c, 1.0); c.run(.6, "free")               # pressed straight in, up to the axles
    mode, v = WHEELS[wheels]; m, d = c.model, c.d; r = c.r; dt = m.opt.timestep
    rel = np.array([0.0, 0.0, h - r])            # a stiff mast over the balance point
    point = lambda: d.xpos[1] + d.xmat[1].reshape(3, 3) @ rel
    P0 = point().copy(); x0 = float(d.qpos[0]); E = P0 + np.array([.6, 0, 0]); L0 = .6
    k = c.m * T.G / .004; best = Fs = 0.0; end = "neither"
    for i in range(int(30 / dt)):
        P = point(); u = E + np.array([.01 * i * dt, 0, 0]) - P; n = float(np.linalg.norm(u))
        f = u / n * max(0.0, k * (n - L0))
        d.xfrc_applied[1, :3] = f; d.xfrc_applied[1, 3:] = np.cross(P - d.xipos[1], f)
        c.step(mode, v, 0.0)
        if i % 8 == 0: T.relax(c.h, 2)
        Fs += (float(np.linalg.norm(f)) - Fs) * dt / .2; best = max(best, Fs)      # as a needle scale shows it; half a car
        if i % 20 == 0:
            x, z, p = d.qpos[:3]
            if x - x0 > .05: end = "free"; break
            if z + c.a * np.sin(p) - r > .015: end = "tipped"; break             # rear wheels a finger above the sand
            if 2 * best / T.G > 12: end = "stopped"; break
    return dict(h=h, wheels=wheels, seed=seed, kg=2 * best / T.G, end=end, pitch=float(d.qpos[2]), moved=float(d.qpos[0] - x0))


if __name__ == "__main__":
    jobs = [(h, w, s) for h in HEIGHTS for w in WHEELS for s in range(1, 41)]
    with Pool(4) as p: R = p.map(run, jobs, chunksize=2)
    json.dump(R, open("forecast.json", "w"))
    for h in HEIGHTS:
        for w in WHEELS:
            g = [o for o in R if o["h"] == h and o["wheels"] == w]; kg = [o["kg"] for o in g]
            print("h %2d cm %-15s free %2d tipped %2d other %2d | kg median %.2f, 10-90 %.2f-%.2f | /W %.2f" % (h * 100, w, sum(o["end"] == "free" for o in g), sum(o["end"] == "tipped" for o in g),
                  sum(o["end"] not in ("free", "tipped") for o in g), *np.percentile(kg, (50, 10, 90)), np.median(kg) / MASS))
