"""Drag simulation: how an anchor with one flat fluke digs in when a line pulls it. Side view, slow (no inertia).
Every plate is cut into strips. A strip is loaded only on the face that moves INTO the soil. Pressure on it:
    p = N(e) * g * z + M(e) * c      z depth, g soil weight, c cohesion, e = how much that face looks up (+90) or down (-90)
N: up = lifting a lid of soil, level = passive wall with side wedges, down = bearing. In between a smooth curve through the three.
Friction p*tan(delta) acts along the plate against the sliding. The line cuts into the soil (Neubecker and Randolph form).
Unknowns each step: sideways motion of the line eye, turning of the shank, turning of the fluke (hinge with a stop).
x points to the rover, z up. SI units. The three sand numbers (Nu, Nh, Nb) are FITTED to two published dry sand tests,
see check_drag.py. So this is a calculator tuned with other people's measurements, not a proof."""
import numpy as np, math
from numba import njit
from dataclasses import dataclass, replace

@dataclass
class Soil:
    name: str; g: float; c: float; phi: float; delta: float
    Nu: float; Nh: float; Nb: float; Mu: float = 0.0; Mh: float = 0.0; Mb: float = 0.0

@dataclass
class Anchor:
    name: str; Lf: float; wf: float; tf: float      # fluke length, mean width of all flukes together, thickness (m)
    Ls: float; hs: float; ts: float                 # shank length, height, thickness (thickness = seen from above)
    beta: float; m: float; xg: float = 0.3          # stop angle (deg), mass (kg), centre of mass (part of the shank length from the hinge)
    aft: float = 0.0; line: float = 0.8e-3; taper: float = 0.5   # fluke behind the hinge (part of Lf), line thickness, tip width / root width
    edge: float = 0.35                              # sharpened front edge: part of the thickness that bears
    hp: float = 0.0; wp: float = 0.0                # heel plate at the hinge, square to the fluke: half height, width
    mt: float = 0.0                                 # extra weight at the fluke tips (kg), on top of m
    q: float = 0.0; te: float = 4e-4; tn: float = 4e-4; nw: float = .017; w0: float = .03; w1: float = .2   # ground hardness (Pa, from 50 mm down; half at the surface),
    # thickness that must push soil aside: blade edge, steel nose; widths: nose, blade tip, blade root

def pack(an, so):
    ln = lambda v: math.log(max(v, 1e-9))
    return np.array([an.Lf, an.wf, an.tf, an.Ls, an.hs, an.ts, an.m, an.xg, an.aft, an.taper, an.edge,
        so.g, so.c, math.tan(math.radians(so.delta)), ln(so.Nu), ln(so.Nh), ln(so.Nb), ln(so.Mu), ln(so.Mh), ln(so.Mb), an.mt, an.hp, an.wp, an.q, an.te, an.tn, an.nw, an.w0, an.w1])

@njit(cache=True)
def curve(lo, mid, hi, s): return math.exp(mid + (hi - lo) / 2 * s + ((hi + lo) / 2 - mid) * s * s)

@njit(cache=True)
def strip(k, z, vx, vz, nx, nz, A, eps):
    sp = math.sqrt(vx * vx + vz * vz) + 1e-6
    vn = (vx * nx + vz * nz) / sp; vt = (vx * nz - vz * nx) / sp; d = -z
    if d <= 0: return 0.0, 0.0
    s = nz * math.tanh(vn / eps); p = curve(k[16], k[15], k[14], s) * k[11] * d
    if k[12] > 0:                                     # a thin skin of soil cannot press a flat blade down: full lid only from 50 mm of cover
        p += curve(k[19], k[18], k[17] + math.log(max(.02, min(1.0, d / .05))), s) * k[12] * min(1.0, d / .002)
    a = math.tanh(vn / eps); f = p * A * abs(a) * k[13] * math.tanh(vt / eps)
    return -p * A * a * nx - f * nz, -p * A * a * nz + f * nx

@njit(cache=True)
def forces(k, Px, Pz, psi, b, vx, vz, om, bd, eps):
    Lf, wf, tf, Ls, hs, ts, m, xg, aft, tap, edge = k[:11]
    ux, uz = math.cos(psi), math.sin(psi); Hx, Hz = Px - Ls * ux, Pz - Ls * uz
    a = psi - b; ex, ez = math.cos(a), math.sin(a)
    vHx, vHz = vx - om * (Hz - Pz), vz + om * (Hx - Px); of = om - bd
    Fx = 0.0; Fz = -m * 9.81; M = (Hx + xg * Ls * ux - Px) * Fz; Mh = 0.0
    n = 14
    for i in range(n + 1):
        r = (i + .5) / n
        if i < n:
            q = (r - aft) * Lf; w = wf * (1 - (1 - tap) * r) * 2 / (1 + tap) * Lf / n; nx, nz = -ez, ex
        else:
            q = (1 - aft) * Lf; w = edge * tf * wf * 2 * (1 + tap) / 2 / (1 + tap); nx, nz = ex, ez
        x, z = Hx + q * ex, Hz + q * ez
        f, g = strip(k, z, vHx - of * (z - Hz), vHz + of * (x - Hx), nx, nz, w, eps)
        if i == n and k[23] > 0 and z < 0:            # hard ground: every edge that is in the soil needs q x area to go forward
            s = min((1 - aft) * Lf, -z / max(-ez, .05)); wn = min(k[26], .0016 + s * (k[26] - .0016) / .018)
            wb = min(k[28], k[27] + (k[28] - k[27]) * (s - .010) / (.7 * Lf)) if s > .010 else 0.0
            tx, tz = vHx - of * (z - Hz), vHz + of * (x - Hx); va = (tx * ex + tz * ez) / (math.sqrt(tx * tx + tz * tz) + 1e-6)
            p = k[23] * (.5 + .5 * min(1.0, -z / .05)) * (wn * k[25] + max(0.0, wb - wn) * k[24]) * max(0.0, math.tanh(va / eps))
            if p > math.sqrt(f * f + g * g): f = -p * ex; g = -p * ez
        if i == n: g -= k[20] * 9.81
        Fx += f; Fz += g; M += (x - Px) * g - (z - Pz) * f; Mh += (x - Hx) * g - (z - Hz) * f
    if k[21] > 0:                                     # heel plate, 8 strips from -hp to +hp
        for i in range(8):
            q = ((i + .5) / 4 - 1) * k[21]; x, z = Hx - q * ez, Hz + q * ex
            f, g = strip(k, z, vHx - of * (z - Hz), vHz + of * (x - Hx), ex, ez, k[22] * k[21] / 4, eps)
            Fx += f; Fz += g; M += (x - Px) * g - (z - Pz) * f; Mh += (x - Hx) * g - (z - Hz) * f
    for i in range(n):
        q = (i + .5) / n * Ls; x, z = Hx + q * ux, Hz + q * uz
        wx, wz = vx - om * (z - Pz), vz + om * (x - Px)
        f, g = strip(k, z, wx, wz, -uz, ux, ts * Ls / n, eps)
        if z < 0:                                     # friction on both sides of the shank
            s = 2 * hs * Ls / n * (.5 * k[11] * -z * k[13] + .5 * k[12]) / (math.sqrt(wx * wx + wz * wz) + 1e-6); f -= s * wx; g -= s * wz
        Fx += f; Fz += g; M += (x - Px) * g - (z - Pz) * f
    return Fx, Fz, M, Mh, Hx + (1 - aft) * Lf * ex, Hz + (1 - aft) * Lf * ez, Hz

@njit(cache=True)
def resid(k, S, L, v, lock, sc, eps, visc):
    bd = 0.0 if lock else v[2] / k[0]
    F = forces(k, S[0], S[1], S[2], S[3], L[0] - v[0] * L[1], L[1] + v[0] * L[0], v[1] / k[3], bd, eps)
    r = np.zeros(3); r[0] = (-F[0] * L[1] + F[1] * L[0]) / sc - visc * v[0]; r[1] = F[2] / sc / k[3] - visc * v[1]
    r[2] = v[2] if lock else -F[3] / sc / k[0] - visc * v[2]
    return r

@njit(cache=True)
def solve(k, S, L, v0, lock, sc, visc):
    best = v0.copy(); be = 1e9
    st = np.array([[0., 0, 0], [-.5, .3, 0], [.3, -.3, 0], [-1, 1, -.5], [-.2, -.5, -.5], [.8, .8, 0], [-1.5, 0, 0]])
    for q in range(8):
        v = v0.copy() if q == 0 else st[q - 1].copy()
        for eps in (.3, .1, .04):
            r = resid(k, S, L, v, lock, sc, eps, visc); e = np.abs(r).max()
            for it in range(40):
                J = np.zeros((3, 3))
                for j in range(3):
                    w = v.copy(); w[j] += 1e-5; J[:, j] = (resid(k, S, L, w, lock, sc, eps, visc) - r) / 1e-5
                if abs(np.linalg.det(J)) < 1e-12: break
                dv = -np.linalg.solve(J, r); m = np.abs(dv).max()
                if m > .5: dv *= .5 / m
                h = 1.0; ok = False
                for ls in range(10):
                    r2 = resid(k, S, L, v + h * dv, lock, sc, eps, visc); e2 = np.abs(r2).max()
                    if e2 < e: ok = True; break
                    h *= .5
                if not ok: break
                v = v + h * dv; r = r2; e = e2
                if e < 1e-6: break
        if e < be: be = e; best = v
        if be < 1e-4: break
    return best, be

@njit(cache=True)
def loop(k, S, b0, bmax, line, th0, n, ds, visc):
    T = 1.0; g0 = np.zeros(3); out = np.zeros((n, 8))
    for i in range(n):
        z = max(-S[1], 0.0); w = curve(k[16], k[15], k[14], -.9) * k[11] * z * z / 2 + (math.exp(k[19]) * k[12] * z if k[12] > 0 else 0.0)
        th = min(math.sqrt(th0 ** 2 + line * w / max(T, .5)), 1.4)
        L = np.array([math.cos(th), math.sin(th)]); sc = max(T, .5); lock = S[3] >= bmax - 1e-6
        v, e = solve(k, S, L, g0, lock, sc, visc)
        if lock:
            F = forces(k, S[0], S[1], S[2], S[3], L[0] - v[0] * L[1], L[1] + v[0] * L[0], v[1] / k[3], 0., .04)
            if F[3] > 0:                              # the soil closes the fluke: let it move
                v2, e2 = solve(k, S, L, g0, False, sc, visc)
                if e2 < .02 and v2[2] < 0: v, e, lock = v2, e2, False
        for j in range(3): v[j] = min(max(v[j], -3.), 3.)
        bd = 0.0 if lock else v[2] / k[0]
        F = forces(k, S[0], S[1], S[2], S[3], L[0] - v[0] * L[1], L[1] + v[0] * L[0], v[1] / k[3], bd, .04)
        Tn = max(-(F[0] * L[0] + F[1] * L[1]), 0.0); T = .7 * T + .3 * Tn
        S[0] += ds * (L[0] - v[0] * L[1]); S[1] += ds * (L[1] + v[0] * L[0]); S[2] += ds * v[1] / k[3]
        S[3] = min(max(S[3] + ds * bd, 0.0), bmax); g0 = v
        out[i] = np.array([i * ds, Tn, -min(F[5], F[6]), math.degrees(S[2]), math.degrees(S[3]), -S[1], math.degrees(th), e])
    return out

def run(an, so, drag=1.0, ds=0.001, line0=2.0, psi0=None, bury=0.0, closed=False, start=0.004, visc=.02, beta0=None):
    """line0: angle of the line above the ground (deg). Columns: drag m, force N, depth of the deepest point m, shank deg, fluke opening deg,
    depth of the eye m, line angle at the eye deg, left over error"""
    bmax = math.radians(an.beta); b = math.radians(4) if closed else (math.radians(beta0) if beta0 is not None else bmax); Pz = .002
    if closed:                                        # lies on the ground: eye, heel plate and tips touch, 1 mm sunk in
        psi0 = -math.asin(min(.9, an.hp / an.Ls)); b = min(bmax, psi0 + math.asin(min(.9, (an.hp + .001) / an.Lf)) + .01); b = max(b, .01); Pz = .001
    if psi0 is None:
        g = np.linspace(-1.3, 1.2, 5001); drop = Pz - an.Ls * np.sin(g) + (1 - an.aft) * an.Lf * np.sin(g - b); ok = np.where(np.diff(np.sign(drop + start)) != 0)[0]; psi0 = g[ok[-1]] if len(ok) else g[np.argmin(np.abs(drop + start))]
    return loop(pack(an, so), np.array([0., Pz - bury, psi0, b]), b, bmax, an.line, math.radians(line0), int(drag / ds), ds, visc)
