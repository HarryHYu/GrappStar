"""Data for the film o_scoop_cut: the scoop's shape, its path from the pull calculation, and the sand that gives way to it.  Writes data/scoop_cut.npz
    python export_scoop.py [grain=1.1] [cell=2.5] [out=file] [stop=50]        (Python packages: docs/next_version/anchor_c/requirements.txt)

1. Shape: docs/next_version/one_scoop/scoop_cad.py, the middle size (119 g printed, about 140 g with its coins), cut along its middle.
2. Path: anchor_c/dragsim.py with the model and the 100 dry sands of one_scoop/shape.py and predict.py (edge filed to 0.3 mm). Run taken: sand number 35. It is the middle
   one of the 100 by its highest pull between 60 and 120 cm. The pull stops at 50 N, as if the rover's winch stopped there.
3. Sand: a small calculation in the middle plane (material point method, Drucker and Prager, 36 degrees, no cohesion). The blade is moved along the path of 2 and the sand gives way.
   It is flat (no sand can go sideways round the blade), so it moves more sand than a real narrow blade. It does not act back on the path. It is there for the picture, not for numbers.
Frame here: x = the way of the pull, z up, metres, ground at 0. The film shows it mirrored (pull to the left)."""
import os, sys, math, time
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__)); ONE = os.path.join(HERE, "..", "..", "next_version", "one_scoop"); OPT = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); SOIL = 35; STOP = float(OPT.get("stop", 50))


def path():
    """-> pull (m), hinge x, hinge z, angle of the blade (rad, nose down = below 0), force N, angle of the line at the eye (rad)"""
    sys.path.insert(0, ONE); import shape as S
    a = S.modC(edge=.0003); r = S.design.pull(a, S.soilC("dry sand", SOIL), 1.2, start=S.simC.on_ground(a), stop=STOP); n = int(np.argmax(r["T"] >= r["T"].max() - 1e-9)) + 1; assert r["bad"] == 0
    st = S.simC.on_ground(a); first = [0.0, 0.0, st[0], st[2], 0.0, math.radians(r["line"][0])]; P = np.c_[r["pull"], r["move"], -r["depth"], np.radians(r["fluke"]), r["T"], np.radians(r["line"])][:n]; return np.vstack([first, P])


def smooth(P, w=0.006):
    """the first millimetres shake because the line is a spring: a running mean over 6 mm of way takes that out"""
    s = np.arange(0, P[-1, 0] + 1e-9, 0.0005); Q = np.stack([np.interp(s, P[:, 0], P[:, k]) for k in range(6)], 1); k = int(w / 0.0005); pad = np.vstack([np.repeat(Q[:1], k, 0), Q, np.repeat(Q[-1:], k, 0)]); g = np.hanning(2 * k + 1); g /= g.sum()
    R = np.stack([np.convolve(pad[:, j], g, "valid") for j in range(6)], 1); R[:, 0] = s; return R


def shapes():
    """-> triangles (mm, CAD frame, origin moved to where the arm leaves the blade) of the far half: body, coins; the outline of the cut through the middle"""
    import scoop_cad as SC, trimesh
    p = SC.par(); m = SC.solid(p); e = SC.eye(p); s = p["s"]; big = trimesh.creation.box((900, 900, 900)); big.apply_translation([0, 450, 0]); C = []
    c = trimesh.creation.cylinder(11 * s, 3.5, sections=64); c.apply_translation([p["L"] - 30 * s, 0, 1.75]); C.append(c)
    c = trimesh.creation.cylinder(11, 3, sections=64); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); c.apply_translation(e + np.array([-16, p["ts"] / 2 + 1.6, -7])); C.append(c)
    out = {}; h = np.array([p["hinge"], 0, 0])
    for n, q in (("body", [m]), ("coins", C)):
        k = trimesh.boolean.intersection([trimesh.boolean.union(q, engine="manifold") if len(q) > 1 else q[0], big], engine="manifold"); out[n + "_v"], out[n + "_f"] = (k.vertices - h).astype(np.float32), k.faces.astype(np.int32)
    sec = trimesh.boolean.union([m, C[0]], engine="manifold").section(plane_origin=[0, 0.01, 0], plane_normal=[0, 1, 0]); L = [np.asarray(q)[:, [0, 2]] - h[[0, 2]] for q in sec.discrete]
    out["cut_n"] = np.array([len(q) for q in L]); out["cut"] = np.vstack(L).astype(np.float32); out["eye"] = (e - h)[[0, 2]]; L_, k = p["L"] - p["hinge"], p["keel"]
    out["blade"] = np.array([[-p["hinge"], 0.0], [L_, 0.0], [L_, -p["edge"]], [L_ - 26 * s, -k], [-p["hinge"], -k]]) / 1000; return out


# ---------------------------------------------------------------------------------------------- sand
@njit(cache=True)
def near(P, x, z):
    """distance to the outline P (below 0 inside) and the way out"""
    best = 1e9; ins = False; n = len(P); bx = bz = 0.0
    for i in range(n):
        ax, az = P[i]; cx, cz = P[(i + 1) % n]; ex, ez = cx - ax, cz - az; u = ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez); u = min(1.0, max(0.0, u)); dx, dz = x - ax - u * ex, z - az - u * ez; d = dx * dx + dz * dz
        if d < best: best = d; bx, bz = dx, dz
        if (az > z) != (cz > z) and x < (cx - ax) * (z - az) / (cz - az) + ax: ins = not ins
    d = math.sqrt(best); g = -1.0 if ins else 1.0; q = g / max(d, 1e-9); return g * d, bx * q, bz * q


@njit(parallel=True, cache=True, fastmath=True)
def steps(n, X, V, C, F, J, order, start, dx, dt, nx, nz, org, mass, vol, lam, mu, alpha, P, hin, vel, damp, gm, gv):
    """n small steps. hin: x, z, angle of the blade; vel: their speeds. Returns the new place of the blade"""
    nb = len(start) - 1; inv = 1.0 / dx; hx, hz, th = hin; tand = 0.45
    for _ in range(n):
        gm[:] = 0.0; gv[:] = 0.0; ca, sa = math.cos(th), math.sin(th)
        for colour in range(2):
            for b in prange((nb + 1 - colour) // 2):
                k = 2 * b + colour
                for q in range(start[k], start[k + 1]):
                    p = order[q]; u, w = (X[p, 0] - org[0]) * inv, (X[p, 1] - org[1]) * inv; i, j = int(u - 0.5), int(w - 0.5); fx, fz = u - i, w - j
                    a, b_, c, d = F[p, 0], F[p, 1], F[p, 2], F[p, 3]                                    # Kirchhoff stress from the logarithmic strain
                    B00, B01, B11 = a * a + b_ * b_, a * c + b_ * d, c * c + d * d; m = 0.5 * (B00 + B11); r = math.sqrt((0.5 * (B00 - B11)) ** 2 + B01 * B01); l1, l2 = m + r, max(m - r, 1e-8); e1, e2 = 0.5 * math.log(l1), 0.5 * math.log(l2); tr = e1 + e2; t1, t2 = 2 * mu * e1 + lam * tr, 2 * mu * e2 + lam * tr
                    if r > 1e-14: cc, ss = 0.5 * (B00 - B11) / r, B01 / r
                    else: cc, ss = 1.0, 0.0
                    s_, d_ = 0.5 * (t1 + t2), 0.5 * (t1 - t2); k_ = -dt * vol * 4 * inv * inv; A00, A01, A11 = k_ * (s_ + d_ * cc), k_ * d_ * ss, k_ * (s_ - d_ * cc); A00_, A01_, A10_, A11_ = A00 + mass * C[p, 0], A01 + mass * C[p, 1], A01 + mass * C[p, 2], A11 + mass * C[p, 3]
                    wx = (0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1) ** 2, 0.5 * (fx - 0.5) ** 2); wz = (0.5 * (1.5 - fz) ** 2, 0.75 - (fz - 1) ** 2, 0.5 * (fz - 0.5) ** 2)
                    for ii in range(3):
                        for jj in range(3):
                            W = wx[ii] * wz[jj]; ddx, ddz = (ii - fx) * dx, (jj - fz) * dx; gm[i + ii, j + jj] += W * mass
                            gv[i + ii, j + jj, 0] += W * (mass * V[p, 0] + A00_ * ddx + A01_ * ddz); gv[i + ii, j + jj, 1] += W * (mass * V[p, 1] + A10_ * ddx + A11_ * ddz)
        for i in prange(nx):
            x = org[0] + i * dx
            for j in range(nz):
                if gm[i, j] <= 0: continue
                v0, v1 = gv[i, j, 0] / gm[i, j], gv[i, j, 1] / gm[i, j] - 9.81 * dt; v0 *= damp; v1 *= damp; z = org[1] + j * dx; rx, rz = x - hx, z - hz
                if abs(rx) < 0.16 and abs(rz) < 0.16:
                    d, ex, ez = near(P, rx * ca + rz * sa, -rx * sa + rz * ca)
                    if d < 0.75 * dx:
                        nx_, nz_ = ex * ca - ez * sa, ex * sa + ez * ca; bx, bz = vel[0] - vel[2] * rz, vel[1] + vel[2] * rx; u0, u1 = v0 - bx, v1 - bz; un = u0 * nx_ + u1 * nz_
                        if un < 0 or d < 0:
                            t0, t1_ = u0 - un * nx_, u1 - un * nz_; s = math.sqrt(t0 * t0 + t1_ * t1_); f = max(0.0, 1 - tand * abs(min(un, 0.0)) / (s + 1e-9)); v0, v1 = bx + t0 * f, bz + t1_ * f
                if j < 3: v0 = v1 = 0.0
                if i < 5 or i > nx - 6: v0 = 0.0
                gv[i, j, 0] = v0; gv[i, j, 1] = v1
        hx += vel[0] * dt; hz += vel[1] * dt; th += vel[2] * dt; ca, sa = math.cos(th), math.sin(th)
        for p in prange(len(X)):
            u, w = (X[p, 0] - org[0]) * inv, (X[p, 1] - org[1]) * inv; i, j = int(u - 0.5), int(w - 0.5); fx, fz = u - i, w - j; wx = (0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1) ** 2, 0.5 * (fx - 0.5) ** 2); wz = (0.5 * (1.5 - fz) ** 2, 0.75 - (fz - 1) ** 2, 0.5 * (fz - 0.5) ** 2); a0 = a1 = c0 = c1 = c2 = c3 = 0.0
            for ii in range(3):
                for jj in range(3):
                    W = wx[ii] * wz[jj]; g0, g1 = gv[i + ii, j + jj, 0], gv[i + ii, j + jj, 1]; a0 += W * g0; a1 += W * g1; k_ = 4 * inv * W; c0 += k_ * g0 * (ii - fx); c1 += k_ * g0 * (jj - fz); c2 += k_ * g1 * (ii - fx); c3 += k_ * g1 * (jj - fz)
            V[p, 0], V[p, 1] = a0, a1; C[p, 0], C[p, 1], C[p, 2], C[p, 3] = c0, c1, c2, c3; X[p, 0] += dt * a0; X[p, 1] += dt * a1
            a, b_, c, d = F[p, 0], F[p, 1], F[p, 2], F[p, 3]; q0, q1, q2, q3 = 1 + dt * c0, dt * c1, dt * c2, 1 + dt * c3; a, b_, c, d = q0 * a + q1 * c, q0 * b_ + q1 * d, q2 * a + q3 * c, q2 * b_ + q3 * d
            # back to the yield surface: only the left stretch matters, F is put back as a symmetric matrix
            B00, B01, B11 = a * a + b_ * b_, a * c + b_ * d, c * c + d * d; m = 0.5 * (B00 + B11); r = math.sqrt((0.5 * (B00 - B11)) ** 2 + B01 * B01); e1, e2 = 0.5 * math.log(m + r), 0.5 * math.log(max(m - r, 1e-8)); tr = e1 + e2 + J[p]; dev = 0.5 * (e1 - e2)
            if tr >= 0: J[p] = min(tr, 0.05); e1 = e2 = 0.0
            else:
                J[p] = 0.0; lim = -alpha * (lam + mu) / mu * tr * 0.5; dev = min(dev, lim); e1, e2 = 0.5 * tr + dev, 0.5 * tr - dev
            s1, s2 = math.exp(e1), math.exp(e2); cc, ss = (0.5 * (B00 - B11) / r, B01 / r) if r > 1e-14 else (1.0, 0.0); s_, d_ = 0.5 * (s1 + s2), 0.5 * (s1 - s2); F[p, 0] = s_ + d_ * cc; F[p, 1] = F[p, 2] = d_ * ss; F[p, 3] = s_ - d_ * cc
            rx, rz = X[p, 0] - hx, X[p, 1] - hz                                                          # a grain never stands in the blade
            if abs(rx) < 0.14 and abs(rz) < 0.14:
                dd, ex, ez = near(P, rx * ca + rz * sa, -rx * sa + rz * ca)
                if dd < 0.0003: k_ = 0.0003 - dd; X[p, 0] += k_ * (ex * ca - ez * sa); X[p, 1] += k_ * (ex * sa + ez * ca)
    return hx, hz, th


def sand(Q, blade, grain, cell, speed=0.25, key=0.012, x0=-0.34, x1=1.02, deep=0.215, log=True):
    r = np.random.default_rng(5); g = grain / 1000; dx = cell / 1000; rho = 1550.0; E, nu = 3e5, 0.3; lam, mu = E * nu / (1 + nu) / (1 - 2 * nu), E / 2 / (1 + nu); org = (x0 - 4 * dx, -deep - 3 * dx); nx, nz = int((x1 - x0) / dx) + 9, int((deep + 0.16) / dx) + 4
    a, b = np.arange(x0 + g / 2, x1, g), np.arange(-deep + g / 2, -g / 4, g); X = np.stack(np.meshgrid(a, b), -1).reshape(-1, 2); X[:, 0] += np.where(np.arange(len(X)) // len(a) % 2, g / 2, 0); X += r.uniform(-0.28, 0.28, X.shape) * g
    tip = Q[0]; ca, sa = math.cos(tip[3]), math.sin(tip[3]); L = X - tip[1:3]; loc = np.c_[L[:, 0] * ca + L[:, 1] * sa, -L[:, 0] * sa + L[:, 1] * ca]; d = np.array([near(blade, *q)[0] if abs(q[0]) < 0.2 and abs(q[1]) < 0.02 else 1.0 for q in loc]); X = X[d > 0.0003].copy(); n = len(X); home = X.copy()
    V, C, F, J = np.zeros((n, 2)), np.zeros((n, 4)), np.tile([1.0, 0, 0, 1.0], (n, 1)), np.zeros(n); F[:, 3] = np.exp(X[:, 1] * rho * 9.81 / (lam + 2 * mu)); s = math.sin(math.radians(36)); alpha = s * 1.0; gm, gv = np.zeros((nx, nz)), np.zeros((nx, nz, 2)); dt = 0.35 * dx / math.sqrt((lam + 2 * mu) / rho)
    keys = np.r_[np.arange(0, 0.036, 0.003), np.arange(0.036, Q[-1, 0] - 0.004, key), Q[-1, 0]]; at = lambda s: np.array([np.interp(s, Q[:, 0], Q[:, k]) for k in (1, 2, 3)]); out = [home.copy()]; hin = at(0.0); bw = 8; T = time.time()
    def go(n_, hin, vel, damp):
        k = 10
        for i in range(0, n_, k):
            c = np.minimum(((X[:, 0] - org[0]) / dx).astype(np.int64) // bw, nx // bw); order = np.argsort(c, kind="stable"); start = np.searchsorted(c[order], np.arange(nx // bw + 2)); hin = np.array(steps(min(k, n_ - i), X, V, C, F, J, order, start, dx, dt, nx, nz, org, rho * g * g, g * g, lam, mu, alpha, blade, tuple(hin), tuple(vel), damp, gm, gv))
        return hin
    go(int(0.03 / dt), hin, np.zeros(3), 0.995); out = [X.copy()]; last = None
    for a, b in zip(keys[:-1], keys[1:]):
        k = max(1, int(math.ceil((b - a) / 0.003))); pre = X.copy()
        for q in range(k):
            s1 = a + (b - a) * (q + 1) / k; goal = at(s1); w = goal - hin; m = max(10, int((math.hypot(w[0], w[1]) + 0.15 * abs(w[2])) / speed / dt), int((b - a) / k / speed / dt)); hin = go(m, hin, (goal - hin) / (m * dt), 1.0)
        out.append(X.copy()); last = X - pre if b - a > 0.6 * key else last
        if log and len(out) % 8 == 0: print(f"way {b * 1000:4.0f} mm  {time.time() - T:4.0f} s  highest sand {X[:, 1].max() * 1000:.0f} mm  fastest {np.abs(V).max():.2f} m/s", flush=True)
    go(int(0.10 / dt), hin, np.zeros(3), 0.998); out.append(X.copy()); return keys, np.array(out), last


def main():
    Q = smooth(path()); S = shapes(); print(f"way of the pull {Q[-1, 0] * 1000:.0f} mm, hinge {Q[-1, 2] * 1000:.0f} mm, blade {math.degrees(Q[-1, 3]):.1f} degrees, {Q[-1, 4]:.1f} N", flush=True); grain = float(OPT.get("grain", 1.1))
    keys, X, last = sand(Q, S["blade"], grain, float(OPT.get("cell", 2.5))); keys = np.r_[keys, keys[-1] + 0.012]; wedge = np.clip(np.hypot(last[:, 0], last[:, 1]) / 0.012, 0, 1.2)              # share of the blade's own way in the last centimetre
    q = np.round(X / 2e-5).astype(np.int32); moved = np.abs(q - q[0]).max((0, 2)) > 10; d = np.diff(q[:, moved], axis=0).astype(np.int16); f = OPT.get("out", os.path.join(HERE, "data", "scoop_cut.npz"))
    np.savez_compressed(f, path=Q.astype(np.float32), keys=keys.astype(np.float32), first=q[0].astype(np.int16), first_x=q[0][:, 0], moved=np.where(moved)[0].astype(np.int32), dx=d[..., 0], dz=d[..., 1], wedge=(wedge * 200).astype(np.uint8), grain=grain, **S); print(f"{q.shape[1]} grains, {moved.sum()} of them move, {len(keys)} moments, {os.path.getsize(f) / 1e6:.1f} MB")


if __name__ == "__main__": main()
