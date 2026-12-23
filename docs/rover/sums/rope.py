"""What does the rope touch when the dart lies to the side? Taut string from the yoke's hole over the sled's nose, from the real meshes.
Solid = column ray cast along z on a grid; a chain with constant tension is pulled tight and pushed out of the solid (no friction).
The rope starts in the nose's valley (dart straight ahead) and is then swung step by step to the side: it shows if it stays in."""
import json, math, sys, numpy as np
from scipy import ndimage as ND
from model import *
import pull as PU
lo, hi, st = np.array([-6., 92., 84.]), np.array([246., 188., 240.]), 0.75
n3 = np.round((hi - lo) / st).astype(int); nx, ny, nz = n3
xs, ys, zc = lo[0] + st * (np.arange(nx) + .503), lo[1] + st * (np.arange(ny) + .507), lo[2] + st * (np.arange(nz) + .5)
NAMES = [n for n in J["rows"] if not n.startswith(("launch_line", "winch_line", "launch_dart", "launch_spring")) and J["rows"][n]["printed"]]
def build():
    own = {}
    for n in NAMES:
        v, f = posed(n)
        if not ((v.max(0) > lo).all() and (v.min(0) < hi).all()): continue
        t = v[f]; A, B = t.min(1), t.max(1); t = t[(B[:, 0] > lo[0]) & (A[:, 0] < hi[0]) & (B[:, 1] > lo[1]) & (A[:, 1] < hi[1])]
        hit = [[] for _ in range(nx * ny)]
        for a, b, c in t:
            i0, i1 = np.searchsorted(xs, [min(a[0], b[0], c[0]), max(a[0], b[0], c[0])]); j0, j1 = np.searchsorted(ys, [min(a[1], b[1], c[1]), max(a[1], b[1], c[1])])
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if i0 == i1 or j0 == j1 or abs(d) < 1e-9: continue
            X, Y = xs[i0:i1, None], ys[None, j0:j1]
            u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
            zz = a[2] + u * (b[2] - a[2]) + w * (c[2] - a[2])
            for i, j in np.argwhere((u >= 0) & (w >= 0) & (u + w <= 1)): hit[(i0 + i) * ny + j0 + j].append(zz[i, j])
        s = np.zeros((nx * ny, nz), bool); odd = 0
        for k, h in enumerate(hit):
            if len(h) % 2: odd += 1; continue
            h.sort()
            for a, b in zip(h[::2], h[1::2]): s[k, np.searchsorted(zc, a):np.searchsorted(zc, b)] = True
        s = s.reshape(nx, ny, nz); print(n, "solid", round(s.sum() * st ** 3 / 1000, 2), "cm3, bad columns", odd, flush=True)
        if s.any(): own[n] = s
    np.savez_compressed(H + "/solid.npz", **own)
if __name__ == "__main__":
    if "build" in sys.argv: build()
    Z = np.load(H + "/solid.npz"); names = list(Z.files); allS = np.zeros((nx, ny, nz), bool)
    for n in names: allS |= Z[n]
    S = (ND.distance_transform_edt(~allS) - ND.distance_transform_edt(allS)).astype(np.float32) * st        # mm, + outside
    each = {n: (ND.distance_transform_edt(~Z[n]) * st).astype(np.float32) for n in names}
    gr = np.stack(np.gradient(S, st), 0)
    def at(A, p): return ND.map_coordinates(A, ((p - lo) / st - .5).T, order=1, mode="nearest")
    R = 0.5 + st / 2                                                    # rope 1 mm thick, and the grid's half step
    c, s = math.cos(PU.th), math.sin(PU.th)
    Y0 = np.array([10.12, 138.5, 105.26])                               # out of the yoke's hole (line path of the CAD)
    # start: straight ahead, chain in the valley
    N = 121; s0 = PU.setup(); far = lambda az: NOSE + 45 * PU.rope_dir(s0, 3., az)      # links of about 0.8 mm round the nose; the long straight piece behind is one link
    def relax(P, az, it=9000):
        P = P.copy(); q0 = P[-1].copy(); k0 = int(np.argmin(np.linalg.norm(P - NOSE, axis=1))) + 4; w = np.clip((np.arange(N) - k0) / (N - 1 - k0), 0, 1)[:, None]; P = P + w * (far(az) - q0)   # swing the free end, no jump
        for k in range(it):
            for o in (1, 2):
                i = np.arange(o, N - 1, 2); a, b = P[i - 1], P[i + 1]; La = np.linalg.norm(P[i] - a, axis=1)[:, None] + 1e-3; Lb = np.linalg.norm(P[i] - b, axis=1)[:, None] + 1e-3
                q = (a / La + b / Lb) / (1 / La + 1 / Lb)
                for _ in range(2):
                    d = at(S, q); m = d < R
                    if m.any(): g = np.stack([at(gr[t], q[m]) for t in range(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6; q[m] += (R - d[m])[:, None] * g
                P[i] = q
            if k % 25 == 24 and k < it - 30:                              # keep the points evenly spaced (they slide off the crest)
                Q = P[1:]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(0, l[-1], len(Q)); P[1:] = np.stack([np.interp(u, l, Q[:, t]) for t in range(3)], 1)
        return P
    top = NOSE + np.array([-s, 0, c]) * (G["nose"][2] + 1.5)
    back = top + (Y0 - top) / np.linalg.norm(Y0 - top) * 50
    P = np.vstack([Y0, back + (top - back) * np.linspace(0, 1, 63)[:, None], top + (far(0) - top) * np.linspace(0, 1, N - 63)[1:, None]]); P[1:, 1] = 140.; N = len(P)
    out = {}
    for sgn in (1, -1):
        Q = relax(P, 0, 3000)
        for az in (0, 10, 20, 30, 40, 45, 50, 60, 75, 90, 110):
            Q = relax(Q, sgn * az, 4000 if az == 0 else 2500); d = at(S, Q); t = np.diff(Q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
            tc = np.where(d < R + .35)[0]; tc = tc[(tc > 2) & (tc < N - 2)]; who = {}
            for i in tc:
                k = min(names, key=lambda n: at(each[n], Q[i:i + 1])[0]); who.setdefault(k, []).append(i)
            wrap = math.degrees(math.acos(np.clip(t[0] @ t[-1], -1, 1))); e = Q[tc[-1]] if len(tc) else NOSE
            bend = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))); j = int(bend.argmax()); L = np.linalg.norm(np.diff(Q, axis=0), axis=1)
            g_ = [bool((at(S, Q[0] + (Q[1] - Q[0]) * np.linspace(.08, 1, 300)[:, None]) < R - .4).any())]
            sideN = 2 * math.sin(math.radians(wrap) / 2)
            out[sgn * az] = dict(leaves=[round(float(x), 1) for x in e], side=round(float(e[1] - 140), 1), wrap=round(wrap), touch={k: [np.round(Q[v[0]], 1).tolist(), np.round(Q[v[-1]], 1).tolist()] for k, v in who.items()}, sharpest=[round(float(bend[j])), round(float(L[j:j + 2].mean()), 1)])
            print(sgn * az, "deg: last touch y-140 =", out[sgn * az]["side"], "at", out[sgn * az]["leaves"], "| bends", round(wrap), "deg in all, pushes with", round(sideN, 2), "x the pull | touches", out[sgn * az]["touch"], "| straight piece behind touches:", g_[0], "| longest link", round(float(L[1:].max()), 2), "| sharpest", out[sgn * az]["sharpest"], flush=True)
    json.dump(out, open(H + "/rope.json", "w"), indent=1)
