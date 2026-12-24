#!/usr/bin/env python3
"""Two holes in the back of the big gear, to push the steel bearing out: how much do they weaken it? CALCULATED, nothing printed.

    step 1 (manifold3d): cd base; GRAPPSTAR_BUILD=D51 PY ../docs/review/attack_launcher/by_hand/gear_holes.py voxels
    step 2 (scipy):      PY2 gear_holes.py solve

Small cubes (1.2 mm; CUBE=0.8 only the worst case, ONLY=B:165, 20 minutes), linear, 8-corner bricks. Load A: the motor through the drive gear at the limit of the fuse, 10.2 N m on the main shaft = 15.7 N m on this gear, held
at the sled's tooth. Load B: the sled's hit, 426 N on one tooth of the narrow half (the strength table of the launcher check), held by the key. Read: the stress round the
holes (within 3 mm of their walls), with and without them. A cube model makes steps, so its peaks are rather too high."""
import os
import sys

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("TMPV", "/tmp/gear_vox")
h = float(os.environ.get("CUBE", 1.2))
R0, R1, ZH, PD, PR = 10.35, 53.0, (5.5, 18.5), 8.5, 19.0          # cube, bore, outside, holes from z to z, their diameter and the radius they stand at


ONLY = os.environ.get("ONLY", "")


def voxels():
    os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
    sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "base"))
    from cad.parts import launch_d54 as D
    from cad.lib import prim
    from tools.params import load_params
    P = load_params()
    g = D.big_gear_solid(P)
    a, b = prim.bbox(g)
    print("gear box", np.round(a, 2), np.round(b, 2), "volume", round(g.volume()))
    n = np.ceil((np.array(b) - np.array(a)) / h).astype(int)
    import shapely
    from shapely import Polygon, MultiPolygon
    V = np.zeros(n, bool)
    x, y = (a[0] + h * (np.arange(n[0]) + .5)), (a[1] + h * (np.arange(n[1]) + .5))
    X, Y = np.meshgrid(x, y, indexing="ij")
    for k in range(n[2]):
        s = g.slice(a[2] + h * (k + .5)).to_polygons()
        c = np.zeros(X.shape, bool)
        for p in s:                                                       # even-odd: holes come as loops of their own
            c ^= shapely.contains_xy(Polygon(p), X, Y)
        V[:, :, k] = c
    np.savez(TMP, V=V, a=np.array(a), key=np.array([1.0, 0.0]))
    print("cubes", V.sum(), "volume", round(V.sum() * h ** 3))


def solve():
    import scipy.sparse as sp
    from scipy.sparse.linalg import cg, LinearOperator
    from scipy import ndimage
    d = np.load(TMP + ".npz")
    V0, a = d["V"], d["a"]
    E, nu = 3000.0, 0.36
    lam, mu = E * nu / (1 + nu) / (1 - 2 * nu), E / 2 / (1 + nu)
    C = np.zeros((6, 6)); C[:3, :3] = lam; C[range(3), range(3)] += 2 * mu; C[range(3, 6), range(3, 6)] = mu
    cor = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])

    def Bm(p):
        dN = np.zeros((8, 3))
        for c, q in enumerate(cor):
            f = [p[t] if q[t] else 1 - p[t] for t in range(3)]
            for t in range(3):
                dN[c, t] = (1 if q[t] else -1) * f[(t + 1) % 3] * f[(t + 2) % 3] / h
        B = np.zeros((6, 24))
        for c in range(8):
            x_, y_, z_ = dN[c]
            B[:, 3 * c:3 * c + 3] = [[x_, 0, 0], [0, y_, 0], [0, 0, z_], [y_, x_, 0], [0, z_, y_], [z_, 0, x_]]
        return B
    gp = (0.5 - 0.5 / 3 ** .5, 0.5 + 0.5 / 3 ** .5)
    Ke = sum(Bm((i, j, k)).T @ C @ Bm((i, j, k)) for i in gp for j in gp for k in gp) * h ** 3 / 8
    ctr = lambda V: a + h * (np.argwhere(V) + .5)
    P0 = ctr(np.ones_like(V0)).reshape(*V0.shape, 3)
    rr = np.hypot(P0[..., 0], P0[..., 1])
    ang = np.arctan2(P0[..., 1], P0[..., 0])
    zz = P0[..., 2]
    hole = np.zeros_like(V0)
    for s in (1, -1):
        hole |= (np.hypot(P0[..., 0], P0[..., 1] - s * PR) < PD / 2) & (zz > ZH[0] - 1)
    near = np.zeros_like(V0)
    for s in (1, -1):
        near |= (np.hypot(P0[..., 0], P0[..., 1] - s * PR) < PD / 2 + 3) & (zz > ZH[0])
    near &= ~hole
    res = {}
    for tag, V in (("no holes", V0), ("two holes", V0 & ~hole)):
        lab, k = ndimage.label(V)
        if k > 1:
            V = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])
        idx = np.argwhere(V)
        sh = np.array(V.shape) + 1
        nid = lambda q: np.ravel_multi_index(q.T, sh)
        en = np.stack([nid(idx + c) for c in cor], 1)
        un, inv = np.unique(en, return_inverse=True)
        en = inv.reshape(en.shape)
        dof = (3 * en[:, :, None] + np.arange(3)).reshape(len(en), 24)
        N = 3 * len(un)
        K = sp.coo_matrix((np.tile(Ke.ravel(), len(en)), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), (N, N)).tocsr()
        xyz = a + h * np.stack(np.unravel_index(un, sh), 1)
        r, th, z = np.hypot(xyz[:, 0], xyz[:, 1]), np.arctan2(xyz[:, 1], xyz[:, 0]), xyz[:, 2]
        t = np.c_[-np.sin(th), np.cos(th), 0 * th]
        bore = (r < R0 + 0.9) & (z > 6)
        def teeth(at, z0, z1):                                            # the outer nodes in a 5 degree wide patch round an angle where there is a tooth
            best = max(np.arange(at - 9, at + 9, .5), key=lambda q: ((np.abs(np.degrees(th) - q) < 1.2) & (z >= z0) & (z <= z1) & (r > 50)).sum())
            return (np.abs(np.degrees(th) - best) < 2.4) & (z >= z0) & (z <= z1) & (r > 48.5)
        inner = (r > 23) & (r < 32) & (z < 5)
        # is the narrow half's sector at these angles? choose the angle with most teeth left on the narrow side
        sec = np.array([((np.abs(np.degrees(th) - q) < 4) & (z < 5.5) & (r > 50)).sum() for q in range(-175, 180, 5)])
        cand = [q for q, s in zip(range(-175, 180, 5), sec) if s > 0.5 * sec.max()]
        for case in ("A", "B"):
            for at in (cand[0], cand[len(cand) // 2], cand[-1]):
                if ONLY and f"{case}:{at}" != ONLY:
                    continue
                f = np.zeros((len(un), 3))
                fix = np.zeros((len(un), 3), bool)
                fix[bore, 0] = fix[bore, 1] = True
                M = 15.7e3 if case == "A" else 426.0 * 50
                if case == "A":
                    on = teeth(((at + 180 + 180) % 360) - 180, 8.5, 18.5) & (z > 8)          # the drive gear on the full half, far from the sled's tooth
                    hold = teeth(at, -6, 5.5)
                else:
                    on = teeth(at, -6, 5.5)
                    hold = (np.abs(xyz[:, 1]) < 4.2) & (xyz[:, 0] > 23.5) & (xyz[:, 0] < 29) & (z < 5.2)        # the key's pocket, at +x
                if on.sum() < 4 or hold.sum() < 4:
                    print("skip", case, at, on.sum(), hold.sum()); continue
                f[on] = t[on] * (M / r[on].sum())
                fix[hold] = True
                free = np.flatnonzero(~fix.ravel())
                A = K[free][:, free]
                D = 1 / A.diagonal()
                u = np.zeros(N)
                u[free], info = cg(A, f.ravel()[free], rtol=1e-5, maxiter=6000, M=LinearOperator(A.shape, lambda q: D * q))
                s = (u[dof] @ (C @ Bm((.5, .5, .5))).T)
                vm = np.sqrt(.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2) + 3 * (s[:, 3:] ** 2).sum(1))
                zt = s[:, 2] / 2 + np.sqrt(s[:, 2] ** 2 / 4 + s[:, 4] ** 2 + s[:, 5] ** 2)                                     # pull across the layers, shear included
                nb = near[tuple(idx.T)]
                web = (rr[tuple(idx.T)] > 23) & (rr[tuple(idx.T)] < 44) & ~nb
                q = (vm[nb].max(), zt[nb].max(), np.percentile(vm[web], 99.9), np.abs(u.reshape(-1, 3)[on]).max())
                res[(tag, case, at)] = q
                print(f"{tag:9s} load {case} tooth at {at:4d}: round the holes {q[0]:5.2f} MPa, across the layers {q[1]:5.2f}; web and hub {q[2]:5.2f}; tooth moves {q[3]:.3f} mm  (cg {info})", flush=True)
    vm = max(q[0] for k, q in res.items() if k[0] == "two holes")
    zt = max(q[1] for k, q in res.items() if k[0] == "two holes")
    print(f"\nworst round the holes: {vm:.1f} MPa in any direction, {zt:.1f} MPa across the layers")
    for nm, al, ac in (("PLA, one pull", 40, 20), ("PLA, many pulls", 15, 7.5), ("black, badly dried, one pull", 40, 20), ("black, badly dried, many pulls", 16.7, 10)):
        print(f"   {nm}: allowed {al} along, {ac} across the layers: {min(al / vm, ac / zt):.1f} times to spare")


globals()[sys.argv[1]]()
