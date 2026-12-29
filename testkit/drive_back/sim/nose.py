"""The dug-in car of forecast.py with a NOSE ahead of the front axle, line at 40 cm: does the nose stop the tip?   python nose.py
Flat nose: the underside goes straight on at the height of the belly. Skid: a round runner (radius 3 cm, 5 mm lower) under the nose tip.
The nose has no weight of its own (car 2 kg, balance point unchanged). A SIMULATION; nothing here is measured."""
import json, math
from multiprocessing import Pool
import numpy as np
import toysim as T
import forecast as F

H = .40
SANDS = {"soft": .3e6, "as before": None, "firm": 3e6}          # N/m3: pressure = this x depth
RS, DOWN = .03, .005


def run(job):
    nose, skid, sand, seed = job
    c = T.Car(F.MASS, F.D, 1, seed, wb_rel=F.AXLES / F.D, clear=1.15)
    if SANDS[sand]: c.K = SANDS[sand]
    c.run(.5, "free"); T.bury(c, 1.0); c.run(.6, "free")
    m, d, r = c.model, c.d, c.r; dt = m.opt.timestep
    low = -(r - c.clear)                                         # underside of the nose, from the axle
    xs = c.a + np.linspace(0, nose, 1 + int(nose / .005))[1:] if nose else np.zeros(0)
    ax = (nose / len(xs)) * c.b * 1.4 if nose else 0.0
    rel = np.array([0.0, 0.0, H - r])
    point = lambda: d.xpos[1] + d.xmat[1].reshape(3, 3) @ rel
    P0 = point().copy(); x0 = float(d.qpos[0]); E = P0 + np.array([.6, 0, 0])
    k = c.m * T.G / .004; best = Fs = 0.0; end = None; share_end = 0.0; after = "nothing"; dive = 0.0; load = 0.0
    for i in range(int(40 / dt)):
        P = point(); u = E + np.array([.01 * i * dt, 0, 0]) - P; n = float(np.linalg.norm(u))
        f = u / n * max(0.0, k * (n - .6))
        d.xfrc_applied[1, :3] = f; d.xfrc_applied[1, 3:] = np.cross(P - d.xipos[1], f)
        if nose:
            x, z, p = d.qpos[:3]; vx, vz, vp = d.qvel[:3]; cp, sp = math.cos(p), math.sin(p)
            Fx = Fz = M = 0.0
            def place(xr, zr):                                   # a point of the body: where it is (from the origin) and how it moves
                rx, rz = xr * cp + zr * sp, -xr * sp + zr * cp
                return rx, rz, vx + rz * vp, vz - rx * vp
            if skid:
                rx, rz, ux, uz = place(c.a + nose - min(RS, nose) * .5, low - DOWN + RS)
                fx, fz, tq = T.wheel_force(c.h, x + rx, z + rz, ux, uz, 0.0, RS, c.b * 1.4, c.K, c.kappa, .4, 0.0, dt, 1.0)
                Fx += fx; Fz += fz; M += rz * fx - rx * fz
            for xr in xs:                                        # the flat underside
                rx, rz, ux, uz = place(xr, low)
                deep = T.surface(c.h, x + rx) - (z + rz)
                if deep <= 0: continue
                N = c.K * deep * ax; ft = -c.mu * .8 * N * math.tanh(ux / .004)
                Fx += ft; Fz += N; M += rz * ft - rx * N
            d.qfrc_applied[:] = 0
            extra = (Fx, Fz, M)
            tx, tz = place(c.a + nose, low)[:2]
            dive = max(dive, -(z + tz))                          # nose tip under the old sand top
            load = max(load, Fz)
        else:
            extra = (0.0, 0.0, 0.0)
        step(c, extra)
        if i % 8 == 0: T.relax(c.h, 2)
        Fs += (float(np.linalg.norm(f)) - Fs) * dt / .2; best = max(best, Fs)
        if i % 20 == 0:
            x, z, p = d.qpos[:3]
            if end is None:                                      # the plan's rule: what happens first
                if x - x0 > .05: end = "free"
                elif z + c.a * math.sin(p) - r > .015: end = "tips"
                if end: share_end = 2 * best / T.G / F.MASS
            if p > .6: after = "over"; break                     # and if one goes on pulling: over on its back ...
            if x - x0 > .15: after = "dragged out"; break        # ... or 15 cm forward, still on wheels (and nose)
            if 2 * best / T.G > 12: after = "stopped"; break
    if end is None: end = "neither"; share_end = 2 * best / T.G / F.MASS
    return dict(nose=nose, skid=skid, sand=sand, seed=seed, share=share_end, share_all=2 * best / T.G / F.MASS, end=end, after=after, dive=dive, load=load / (c.m * T.G), pitch=float(d.qpos[2]))


def step(c, extra):
    """Car.step with the sand's force on the nose added (step() sets qfrc_applied, so it is handed in through xfrc_applied)"""
    d = c.d
    Fx, Fz, M = extra                                            # about the body origin, +y
    o = d.xpos[1]; com = d.xipos[1]; f = np.array([Fx, 0.0, Fz])
    d.xfrc_applied[1, :3] += f
    d.xfrc_applied[1, 3:] += np.array([0.0, M, 0.0]) + np.cross(o - com, f)
    c.step("free", 0.0, 0.0)


if __name__ == "__main__":
    cases = [(0.0, False)] + [(n, s) for n in (.03, .10, .30) for s in (False, True)]
    jobs = [(n, s, sd, seed) for sd in SANDS for n, s in cases for seed in range(1, 41)]
    with Pool(4) as p: R = p.map(run, jobs, chunksize=2)
    json.dump(R, open("nose.json", "w"))
    for sd in SANDS:
        for n, s in cases:
            g = [o for o in R if (o["nose"], o["skid"], o["sand"]) == (n, s, sd)]; v = [o["share"] for o in g]
            print("%-9s nose %2d %-4s first: free %2d tips %2d | share %.2f (%.2f to %.2f) | then: over %2d dragged out %2d other %2d, highest %.2f | dive cm %.1f | on nose %.2f" % (sd, n * 100, "skid" if s else "flat",
                  sum(o["end"] == "free" for o in g), sum(o["end"] == "tips" for o in g), np.median(v), min(v), max(v), sum(o["after"] == "over" for o in g), sum(o["after"] == "dragged out" for o in g),
                  sum(o["after"] not in ("over", "dragged out") for o in g), np.median([o["share_all"] for o in g]), 100 * np.median([o["dive"] for o in g]), np.median([o["load"] for o in g])))
