"""A toy car in dry sand: the home tests testkit/drive_back and testkit/stuck_car, simulated before anybody does them.   python toysim.py
NOTHING HERE IS MEASURED BY US. MuJoCo moves the car (body and wheels); the sand is OUR force law, not grains, and not part of MuJoCo.
The car is seen from the side (one front and one rear wheel, half the mass; left and right alike). The sand is a height line under the wheels:
  pressure on a piece of rim or belly = K x its depth under the sand;  behind a rolling wheel the sand stays pressed down (it keeps 82 to 95 % of the depth): that is the track;
  rubbing = pressure x tan(friction angle), against the sliding;  where the rim slides over the sand it takes a thin layer along and drops it further on;
  sand steeper than 33 degrees slides down."""
import json, math, sys
from multiprocessing import Pool
import numpy as np, mujoco
from numba import njit

G, DX, X0, NX = 9.81, .0025, -.9, 640
REPOSE = math.tan(math.radians(33.0))
CHI_BLOCK = 1.0   # FITTED: the same for a taped wheel that slides (locked wheel measured by others: drag about 0.9 x its load)
CHI = 1.9     # FITTED: a rolling wheel heaps sand in front; drag = chi x the work of pressing its track, to give the measured drag of a free wheel


@njit(cache=True)
def surface(h, x):
    s = (x - X0) / DX; i = int(s)
    if i < 0 or i >= NX - 1: return 0.0
    return h[i] + (h[i + 1] - h[i]) * (s - i)


@njit(cache=True)
def add(h, x, area):
    s = (x - X0) / DX; i = int(s)
    if i < 1 or i >= NX - 2: return
    f = s - i; h[i] += area * (1 - f) / DX; h[i + 1] += area * f / DX


@njit(cache=True)
def relax(h, sweeps):
    lim = REPOSE * DX
    for k in range(sweeps):
        for j in range(NX - 1):
            i = j if k % 2 == 0 else NX - 2 - j
            d = h[i + 1] - h[i]
            if d > lim: m = .5 * (d - lim); h[i] += m; h[i + 1] -= m
            elif d < -lim: m = .5 * (-d - lim); h[i] -= m; h[i + 1] += m


@njit(cache=True)
def wheel_force(h, x, z, vx, vz, w, r, b, K, lam, mu, layer, dt, chi=CHI):
    """w: rim turns with angle rate, positive = drives the car to +x. Returns force x, force z on the wheel, and the torque that the sand puts AGAINST that turning."""
    n = 48; th0 = 1.45; dth = 2 * th0 / n
    zl = surface(h, x) - (z - r)                 # how deep the lowest point stands
    # the wheel presses its track: on the side it comes from, the sand stays down (springs back 1 - lam only)
    if zl > 0 and abs(vx) > .002:
        floor = z - r + (1 - lam) * zl; sgn = 1.0 if vx > 0 else -1.0
        for j in range(2, int(r / DX) + 1):
            px = x - sgn * j * DX
            i = int((px - X0) / DX)
            if i >= 0 and i < NX and h[i] > floor and j <= 4: h[i] = floor
    way = math.tanh(vx / .004)
    Fx = 0.0; Fz = 0.0; T = 0.0
    for k in range(n):
        th = -th0 + (k + .5) * dth; s = math.sin(th); c = math.cos(th)
        px = x + r * s; pz = z - r * c; top = surface(h, px); d = top - pz
        if d <= 0: continue
        p = K * d
        dA = r * dth * b
        N = p * dA
        nx = -s; nz = c                                 # into the wheel
        tx = c; tz = s                                  # along the rim
        slide = vx * tx + vz * tz - w * r                # rim speed over the sand, along t
        Ft = -mu * N * math.tanh(slide / .004)
        fx = N * nx + Ft * tx; fz = N * nz + Ft * tz
        Fx += fx; Fz += fz
        T += Ft * r
        if layer > 0 and abs(slide) > .002 and c > .2:
            q = layer * min(d / (.004), 1.0) * abs(slide) * dt * dth / .9   # area of sand taken off this piece in this step
            add(h, px, -q)
            back = -1.0 if slide < 0 else 1.0           # the rim moves towards -t when slide < 0 relative to the sand: sand goes where the rim goes
            add(h, x - back * 0.0 + (-1.0 if slide < 0 else 1.0) * (r * .95 + .012), q * .85)
    if zl > 0: Fx -= (chi - 1) * .5 * K * b * zl * zl * way      # sand heaped in front: more than pressing the track alone
    return Fx, Fz, T


@njit(cache=True)
def belly_force(h, xs, zs, vx, vz, ax, K, mu):
    Fx = 0.0; Fz = 0.0; M = 0.0
    for k in range(xs.shape[0]):
        d = surface(h, xs[k]) - zs[k]
        if d <= 0: continue
        N = K * d * ax
        Ft = -mu * N * math.tanh(vx[k] / .004)
        Fx += Ft; Fz += N
    return Fx, Fz


XML = """<mujoco><option timestep="0.001" gravity="0 0 -9.81" integrator="implicitfast"/>
<worldbody><body name="car" pos="0 0 0">
 <joint name="x" type="slide" axis="1 0 0" armature="{arm}"/><joint name="z" type="slide" axis="0 0 1" armature="{arm}" damping="{dz}"/><joint name="p" type="hinge" axis="0 1 0" pos="0 0 0" armature="{ap}" damping="{dp}"/>
 <inertial pos="0 0 {cz}" mass="{mb}" diaginertia="{I} {I} {I}"/>
 <body name="front" pos="{a} 0 0"><joint name="wf" type="hinge" axis="0 1 0" armature="{aw}"/><inertial pos="0 0 0" mass="{mw}" diaginertia="{Iw} {Iw} {Iw}"/></body>
 <body name="rear" pos="-{a} 0 0"><joint name="wr" type="hinge" axis="0 1 0" armature="{aw}"/><inertial pos="0 0 0" mass="{mw}" diaginertia="{Iw} {Iw} {Iw}"/></body>
</body></worldbody></mujoco>"""


class Car:
    def __init__(s, mass, D, knob, seed, clear=None, b_rel=.4, wb_rel=1.9, drive4=True):
        g = np.random.default_rng(seed)
        s.r = D / 2; s.b = b_rel * D; s.m = mass / 2; s.a = wb_rel * D / 2; s.knob = knob
        s.K = float(np.exp(g.uniform(math.log(.5e6), math.log(1.5e6))))      # sand stiffness, N/m3 (depth x K = pressure)
        phi = g.uniform(30, 37)
        s.kappa = g.uniform(.82, .95)                     # part of the pressed depth that stays as a track
        s.mu = math.tan(math.radians(phi if knob else g.uniform(.6, .75) * phi))
        s.layer = (.0022 if knob else .0006) * math.exp(g.uniform(-.6, .6))  # thickness of sand a sliding rim takes along
        s.clear = (g.uniform(.4, .7) if clear is None else clear) * s.r       # belly above the lowest point of the wheels
        s.r_eff = s.r + (.0015 if knob else 0.0)
        s.tmax = .9 * s.m * G / 2 * s.r                                       # per wheel: enough to push 0.9 x weight on a hard floor
        s.roll_free = .05                                                     # an unpowered toy gearbox: share of load x radius
        mw = .08 * s.m
        s.model = mujoco.MjModel.from_xml_string(XML.format(a=s.a, cz=.35 * s.r, mb=s.m - 2 * mw, mw=mw, I=(s.m - 2 * mw) * ((2 * s.a) ** 2 + (2 * s.r) ** 2) / 12, Iw=mw * s.r ** 2 / 2,
            arm=2.5 * s.m, dz=60 * s.m, ap=2.5 * s.m * s.a ** 2, dp=30 * s.m * s.a ** 2, aw=2.5 * s.m * s.r ** 2))
        s.d = mujoco.MjData(s.model); s.h = np.zeros(NX); s.drive4 = drive4
        s.d.qpos[1] = s.r - .001
        xs = np.linspace(-(s.a - s.r - .004), (s.a - s.r - .004), 9) if s.a > s.r + .006 else np.zeros(1)
        s.bx = xs; s.ax = (xs[-1] - xs[0] + .008) / len(xs) * s.b * 1.4

    def step(s, mode, v_rim=0.0, pull=0.0):
        """mode: 'drive' (rim speed v_rim, motor limited), 'free', 'block'"""
        d, m = s.d, s.model
        x, z, p, qf, qr = d.qpos; vx, vz, vp, vwf, vwr = d.qvel
        d.qfrc_applied[:] = 0; d.qfrc_applied[0] += pull
        cp, sp = math.cos(p), math.sin(p)
        for i, side in enumerate((1.0, -1.0)):
            wx = x + side * s.a * cp; wz = z - side * s.a * sp
            wvx = vx - side * s.a * sp * vp; wvz = vz - side * s.a * cp * vp
            w = d.qvel[3 + i] + vp                      # absolute turning (hinge axis +y: positive rolls to +x)
            Fx, Fz, T = wheel_force(s.h, wx, wz, wvx, wvz, w, s.r_eff, s.b, s.K, s.kappa, s.mu, s.layer, m.opt.timestep, CHI_BLOCK if mode == 'block' else CHI)
            # sand on the wheel: force at the hub, torque about the axle; T is the sum of Ft x r
            d.qfrc_applied[0] += Fx; d.qfrc_applied[1] += Fz
            d.qfrc_applied[2] += -(side * s.a * cp) * Fz - (side * s.a * sp) * Fx
            tq = -T                                      # about +y: rubbing forward along the rim (+x at the bottom) turns the wheel backwards
            powered = mode == 'drive' and (s.drive4 or side < 0)
            if powered:
                tm = max(-s.tmax, min(s.tmax, (v_rim / s.r - d.qvel[3 + i]) * s.tmax / 1.0))
            elif mode == 'block':
                tm = 0.0
            else:
                tm = -s.roll_free * s.m * G / 2 * s.r * math.tanh(d.qvel[3 + i] * s.r / .004)
            if mode == 'block':                          # tape: hold the wheel at its angle
                tm = -(d.qpos[3 + i]) * 40 * s.tmax - d.qvel[3 + i] * .4 * s.tmax
            d.qfrc_applied[3 + i] += tm + tq
            d.qfrc_applied[2] += tq                      # the hinge sits on the pitching body; the motor's own torque is internal
        lz = -(s.r - s.clear)
        bxw = x + s.bx * cp + lz * sp; bzw = z - s.bx * sp + lz * cp
        Fx, Fz = belly_force(s.h, bxw, bzw, np.full(len(s.bx), vx), np.zeros(len(s.bx)), s.ax, s.K, s.mu * .8)
        d.qfrc_applied[0] += Fx; d.qfrc_applied[1] += Fz
        d.qfrc_applied[2] += -float(np.mean(s.bx)) * Fz + lz * Fx
        mujoco.mj_step(m, d)

    def sink(s):
        """how deep the lowest wheel point sits under the old sand top, in radii (mean of both wheels)"""
        x, z, p = s.d.qpos[:3]
        return float(np.mean([(s.r - (z - side * s.a * math.sin(p))) / s.r for side in (1, -1)]))

    def run(s, t, mode, v_rim=0.0, pull=None, stop=None, hold_x=None):
        best = 0.0
        for i in range(int(t / s.model.opt.timestep)):
            F = 0.0
            if pull: F = pull(s, i * s.model.opt.timestep)
            if hold_x is not None: F = -(s.d.qpos[0] - hold_x) * 60 * s.m * G / s.r - s.d.qvel[0] * 12 * s.m * math.sqrt(G / s.r)
            s.step(mode, v_rim, F)
            if i % 8 == 0: relax(s.h, 2)
            best = max(best, abs(F))
            if stop and i % 20 == 0 and stop(s): break
        return best


def prepare(c, depth, vd=.10):
    """as on the sheet DRIVE_BACK: roll forward one car length (its own track), then hold the car and spin forwards until the wheels stand `depth` radii deep.
    Cannot spin that deep (the belly lands): press it in by hand, "pressed" (as on STUCK_CAR: pits, car in, sand pushed back to the mark).
    Returns: track depth and hole depth, in radii."""
    c.run(.4, 'free')
    x0 = float(c.d.qpos[0]); length = 2 * c.a + 2 * c.r
    c.run(length / vd * 2.0, 'drive', v_rim=vd, stop=lambda c: c.d.qpos[0] > x0 + length)
    x1 = float(c.d.qpos[0]); xs = X0 + DX * np.arange(NX)
    m = (xs > x1 - c.a - 2.6 * c.r) & (xs < x1 - c.a - 1.0 * c.r)         # just behind the rear wheel
    track = float(-np.mean(c.h[m]) / c.r)
    if c.sink() < depth: c.run(30.0 if depth < .7 else 15.0, 'drive', v_rim=.12, hold_x=x1, stop=lambda c: c.sink() >= depth)
    spun = c.sink()
    if spun < depth - .03: bury(c, depth)
    c.run(.5, 'free')
    return track, spun, c.sink()


def bury(c, depth):
    z = c.r - depth * c.r; x = float(c.d.qpos[0])
    c.d.qpos[1] = z; c.d.qpos[2] = 0; c.d.qvel[:] = 0; give = .08 * c.r
    xs = X0 + DX * np.arange(NX)
    for wx in (x + c.a, x - c.a):
        m = np.abs(xs - wx) < c.r_eff
        c.h[m] = np.minimum(c.h[m], z - np.sqrt(c.r_eff ** 2 - (xs[m] - wx) ** 2) + give)
    m = (xs > x + c.bx[0] - .004) & (xs < x + c.bx[-1] + .004)
    c.h[m] = np.minimum(c.h[m], z - (c.r - c.clear) + give)
    mujoco.mj_forward(c.model, c.d)


def drive_back(c, vd=.10):
    """slowly backwards for 2 seconds; out = moved back at least one wheel height (2 radii): all wheels have left their holes"""
    x0 = float(c.d.qpos[0])
    c.run(2.0, 'drive', v_rim=-vd)
    back = (x0 - float(c.d.qpos[0])) / c.r
    return bool(back > 2.0), float(back)


def pull_test(c, direction, mode):
    """a soft string pulled 1 cm a second until the car has moved one wheel height: highest force, in kg for the whole car"""
    x0 = float(c.d.qpos[0]); k = c.m * G / .004
    def f(s, t): return direction * max(0.0, k * (.01 * t - direction * (s.d.qpos[0] - x0)))
    best = c.run(3 * 2 * c.r / .01, mode, pull=f, stop=lambda s: direction * (s.d.qpos[0] - x0) > 2 * s.r)
    return 2 * best / G


def one(job):
    mass, D, knob, depth, seed = job[:5]; kw = job[5] if len(job) > 5 else {}
    out = dict(mass=mass, D=D, knob=knob, depth=depth, seed=seed)
    c = Car(mass, D, knob, seed, **kw); track, spun, got = prepare(c, depth)
    qpos, h = c.d.qpos.copy(), c.h.copy()
    def reset():
        mujoco.mj_resetData(c.model, c.d); c.d.qpos[:] = qpos; c.h[:] = h; mujoco.mj_forward(c.model, c.d)
    out.update(track=track, spun=spun, dug=got, pressed=bool(spun < depth - .03))
    out['out'], out['moved'] = drive_back(c); reset()
    if not job[6:] or job[6]:
        out['back'] = pull_test(c, -1.0, 'free'); reset()
        out['fwd'] = pull_test(c, 1.0, 'free'); reset()
        out['blocked'] = pull_test(c, -1.0, 'block')
    return out


def q(v, k=2):
    return [round(float(x), k) for x in np.percentile(v, (10, 50, 90))]


if __name__ == "__main__":
    toys = [(m, D, k, d, sd) for m in (.5, 1.0, 2.0) for D in (.05, .075, .10) for k in (0, 1) for d in (.4, 1.0) for sd in range(1, 21)]
    rover = [(5.0, .12, k, d, sd) for k in (0, 1) for d in (.4, 1.0) for sd in range(1, 41)]
    extra = [(m, D, 1, d, sd) for m, D in ((5.0, .12), (1.2, .075), (.36, .05), (2.9, .10)) for d in (.25, .55, .7, .85) for sd in range(1, 41)]
    with Pool(4) as P:
        R = P.map(one, toys + rover, chunksize=4)
        E = P.map(one, [j + ({}, False) for j in extra], chunksize=4)
    json.dump(dict(main=R, extra=E), open(sys.argv[1] if len(sys.argv) > 1 else "results.json", "w"))
