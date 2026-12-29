"""SIMULATED, NOT MEASURED. Thousands of drives of a small 4-wheel rover in soft ground, all at once, with numpy.

Wheel on soil (see README for the sources):
  pressure-sinkage  p = (kc/b + kphi) z^n                                   Bekker; soil values from Shibly 2018, Table 1 (after Wong)
  static sinkage    z0 = [3 W / ((3-n) b k sqrt(2R))]^(2/(2n+1))              Bekker's rigid wheel
  push of the soil  H = (A c + W tan phi) (1 - K/(s l) (1 - exp(-s l/K)))     Janosi and Hanamoto 1961, s = slip, l = contact length
  compaction        Rc = b k z^(n+1) / (n+1),   bulldozing: Rankine passive pressure on the front of the wheel
  digging in        a spinning rim throws out a layer d of soil, the pit is filled from both sides (sum 2 of the project's
                    point_of_no_return page; d fitted there to measured wheels). Rolling on leaves the pit behind.
Point of no return: backing straight out needs more than the soil and the motors can give."""
from __future__ import annotations

import numpy as np

HZ, T = 10, 600                                        # signals ten times a second, drives of 60 s
G = 9.81
# name: n, kc [kN/m^(n+1)], kphi [kN/m^(n+2)], c [kPa], phi [deg]. First three: Shibly 2018 Table 1.
SOILS = {"dry_sand": (1.10, 0.99, 1528.4, 1.04, 28.0), "lete_sand": (0.79, 102.0, 5301.0, 1.30, 31.1), "loam": (0.73, 41.6, 2471.0, 0.69, 33.3),
         "clay": (0.50, 13.19, 692.0, 4.14, 13.0),
         # the two below are MADE UP to be unlike the rest (not from any source)
         "fluff": (1.25, 0.5, 700.0, 0.20, 26.0), "crust": (0.60, 20.0, 1200.0, 2.50, 22.0)}
TRAIN_SOILS, NEW_SOILS = ("dry_sand", "lete_sand", "loam"), ("clay", "fluff", "crust")


def simulate(N: int, soils=TRAIN_SOILS, seed: int = 0, cam_noise: float = .12, seen_for: float = 45) -> dict:
    """N drives of 60 s. Returns signals (N, T) as the rover would read them, and the truth."""
    r = np.random.default_rng(seed)
    U = lambda a, b, size=N: r.uniform(a, b, size)
    pick = r.integers(len(soils), size=N)
    base = np.array([SOILS[s] for s in soils])[pick]
    n = base[:, 0] * U(.85, 1.15)
    kc, kphi = base[:, 1] * 1e3, base[:, 2] * 1e3 * np.exp(U(-.5, .5))
    coh, phi = base[:, 3] * 1e3 * U(.6, 1.4), np.radians(base[:, 4] + U(-3, 3))
    K = np.exp(U(np.log(.008), np.log(.03)))
    mass, R, b = U(3, 15), U(.040, .075), U(.030, .070)
    ribbed = r.random(N) < .7
    d_turn = np.where(ribbed, np.exp(U(np.log(.002), np.log(.013))), np.exp(U(np.log(.0004), np.log(.002))))
    grip = np.where(ribbed, U(1.0, 1.35), U(.7, 1.0))
    v_cmd = np.exp(U(np.log(.06), np.log(.45)))
    motor = U(.7, 1.4)                                  # most the motors can push, as a share of the weight
    belly = U(.6, 1.2) * R                               # sinkage at which the belly lies on the ground
    wb = U(.20, .35)
    W = mass * G

    # the ground along the way: firm ground with soft patches, and hills
    cell, nx = .25, 160                                  # 40 m of ground in 25 cm pieces
    soft = np.ones((N, nx))
    for i in range(N):
        x = 0
        while True:
            x += int(r.exponential(28)) + 4
            if x >= nx:
                break
            w = int(r.integers(2, 12))
            soft[i, x:x + w] = np.exp(r.uniform(np.log(.12), np.log(1.0)))          # this much of the stiffness is left
            x += w
    firm = np.exp(U(np.log(8.0), np.log(30.0)))            # away from patches the ground is this much stiffer
    hill = np.radians(np.clip(np.cumsum(r.normal(0, .9, (N, nx)), 1) * .6 + U(-5, 6)[:, None], -8, 14))

    # things that look like trouble and are not: stones, turning, the driver stopping
    stone = np.zeros((N, T)); turn = np.zeros((N, T)); go = np.ones((N, T)); speedf = np.ones((N, T)); blind = np.zeros((N, T), bool)
    for i in range(N):
        for _ in range(r.poisson(1.5)):
            a = r.integers(T); stone[i, a:a + r.integers(2, 12)] = r.uniform(.15, .8)
        for _ in range(r.poisson(2.0)):
            a = r.integers(T); turn[i, a:a + r.integers(8, 40)] = r.uniform(.05, .35)
        for _ in range(r.poisson(.7)):
            a = r.integers(T); go[i, a:a + r.integers(8, 40)] = 0
        for _ in range(r.poisson(1.5)):
            a = r.integers(T); speedf[i, a:] = r.uniform(.6, 1.3)
        a = 0
        while a < T:                                       # the camera often cannot say: in real pictures 1 in 5 to 3 in 5
            a += int(r.exponential(seen_for)) + 1; w = int(r.exponential(14)) + 1; blind[i, a:a + w] = True; a += w
    cur_gain, cur_idle, cam_scale = np.exp(r.normal(0, .2, N)), U(.15, .45), np.exp(r.normal(0, .15, N))
    pitch0, drift = np.radians(r.normal(0, 3, N)), np.radians(r.normal(0, .04, N))

    # how hard the wall of the pit is: the project has two sums that do not agree (wall as steep as loose soil stands, or
    # lifting work spread over the way out). Each drive lies somewhere between, nearer the second.
    blend = U(0, .6)

    def wall(zex, cc):
        ramp = np.maximum(2 * R * np.minimum(zex, R) - np.minimum(zex, R) ** 2, (.1 * R) ** 2) ** .5
        return blend * np.minimum(np.tan(phi), np.sqrt(1 - cc ** 2) / cc) * np.clip(zex / (.3 * R), 0, 1) + (1 - blend) * np.minimum(np.tan(phi), zex / ramp)

    out = {k: np.zeros((N, T), np.float32) for k in ("current", "wheel", "cmd", "camera", "pitch", "v", "margin", "slip", "depth", "turns", "resist_back", "push_back")}
    x, zex_f, zex_r, turns, stuck = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N, bool)
    drift_p = np.zeros(N)
    dt, ix = 1 / HZ, np.arange(N)
    for t in range(T):
        j = np.minimum((x / cell).astype(int), nx - 1)
        stiff = np.where(soft[ix, j] < 1, soft[ix, j], firm)
        th = hill[ix, j]
        kk = (kc / b + kphi) * stiff
        Wn = W * np.cos(th) / 2                             # per axle; uphill the rear one carries more
        shift = W * np.sin(th) * .35
        load = np.stack([(Wn - shift) / 2, (Wn + shift) / 2])                                     # per wheel: front, rear
        load = np.maximum(load, .05 * W)
        z0 = np.minimum((3 * load / ((3 - n) * b * kk * np.sqrt(2 * R))) ** (2 / (2 * n + 1)), .9 * R)
        zex = np.stack([zex_f, zex_r])
        z = z0 + zex
        hang = np.clip((z.mean(0) - belly) / (.35 * R), 0, 1)                                     # share of the weight on the belly
        on = load * (1 - .6 * hang)
        length = np.sqrt(np.maximum(2 * R * np.minimum(z, R) - np.minimum(z, R) ** 2, (.25 * R) ** 2))
        Hmax = grip * (b * length * coh + on * np.tan(phi))                                       # per wheel
        Kp = np.tan(np.pi / 4 + phi / 2) ** 2
        roll = b * kk * z0 ** (n + 1) / (n + 1) + b * (.5 * 14000 * z0 ** 2 * Kp + coh * z0 * np.sqrt(Kp)) * .5 + .04 * load
        cc = np.clip(1 - zex / R, .05, 1)
        climb = load * wall(zex, cc)
        dragging = .55 * W * hang
        rock = stone[:, t] * W
        resist = 2 * (roll + climb).sum(0) + dragging + W * np.sin(th) + rock + turn[:, t] * W * .6
        F_motor = motor * W
        moving = go[:, t] > 0

        def push(s):
            q = np.maximum(s, 1e-4) * length / K
            return (2 * Hmax * (1 - (1 - np.exp(-q)) / q)).sum(0)

        lo, hi = np.zeros(N), np.ones(N)
        for _ in range(18):
            mid = (lo + hi) / 2
            less = push(mid) < resist
            lo, hi = np.where(less, mid, lo), np.where(less, hi, mid)
        s = np.where(resist <= 0, 0.0, hi)
        full = push(np.ones(N))
        spin = full < resist                                 # the soil cannot give what is asked
        s = np.where(spin, 1.0, s)
        need = np.minimum(np.maximum(resist, 0), full)
        stall = need > F_motor                               # the motors cannot: the wheels stand
        gross = np.minimum(need, F_motor)
        om = v_cmd * speedf[:, t] / R * moving * np.where(stall, .03, 1 - .3 * np.clip(gross / F_motor, 0, 1))
        s = np.where(stall, 0.5, s) * moving
        v = R * om * (1 - s)

        # digging: the pit grows with slip, and is left behind when the rover moves on
        for axle, zz in enumerate((zex_f, zex_r)):
            rim = R * om * np.clip((s - .2) / .8, 0, 1) ** 1.5
            share = np.clip(2 * load[axle] / (load[0] + load[1]), .5, 1.5)
            q = b * d_turn * share * rim * np.clip(1.2 / np.sqrt(stiff), .15, 2.0)          # soft ground is thrown out more easily
            area = 2 * length[axle] * (b + zz / np.tan(phi))
            zz += dt * q / area
            zz -= np.minimum(1, dt * v / (length[axle] + .02)) * zz
            np.clip(zz, 0, 1.3 * R, out=zz)

        # can it still back out? (forward uphill: backing is downhill)
        cc = np.clip(1 - np.stack([zex_f, zex_r]) / R, .05, 1)
        back = 2 * (.35 * roll + load * wall(np.stack([zex_f, zex_r]), cc)).sum(0) + dragging - W * np.sin(th)          # back in its own ruts: pressed already
        have = np.minimum(F_motor, .9 * full)
        margin = have - back
        turns += om * dt / (2 * np.pi)
        x += v * dt

        drift_p += drift * np.sqrt(dt) * r.normal(0, 1, N)
        tilt = th + np.arctan((zex_r - zex_f + z0[1] - z0[0]) / wb) + pitch0 + drift_p
        friction = .08 * W * moving
        amps = cur_idle * moving + cur_gain * (gross + friction) / W * 2.0
        out["current"][:, t] = np.maximum(0, amps * (1 + .08 * r.normal(0, 1, N)) + .03 * r.normal(0, 1, N))
        out["wheel"][:, t] = np.maximum(0, R * om * (1 + .03 * r.normal(0, 1, N)) + .004 * r.normal(0, 1, N))
        out["cmd"][:, t] = v_cmd * speedf[:, t] * moving
        cam = v * cam_scale * (1 + cam_noise * r.normal(0, 1, N)) + .012 * r.normal(0, 1, N)
        out["camera"][:, t] = np.where(blind[:, t], np.nan, cam)
        out["pitch"][:, t] = np.degrees(tilt) + .7 * r.normal(0, 1, N)
        out["v"][:, t], out["slip"][:, t], out["margin"][:, t] = v, s, margin / W
        out["depth"][:, t] = np.stack([zex_f, zex_r]).max(0) / R
        out["turns"][:, t] = turns
        out["resist_back"][:, t], out["push_back"][:, t] = back / W, have / W

    # point of no return: first moment with no way back that lasts half a second, while the rover is under way
    bad = (out["margin"] < 0) & (out["depth"] > .15) & (out["cmd"] > 0)
    run = np.zeros(N, int); ponr = np.full(N, -1)
    for t in range(T):
        run = np.where(bad[:, t], run + 1, 0)
        ponr = np.where((ponr < 0) & (run >= 5), t - 4, ponr)
    out["ponr"] = ponr
    out["soil"] = np.array(soils)[pick]
    out["mass"], out["R"] = mass, R
    return out
