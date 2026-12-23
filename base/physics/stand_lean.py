"""D58: how far the gear stand leans under the pull of the winch, and what its two deck screws then carry.

    python -m physics.stand_lean            (GRAPPSTAR_BUILD=D51)

The teeth of the three gears push 10 mm in front of the stand's 8 mm plate, so the plate bends towards the motor and the posts lean.
A model of small cubes (2.7 mm, so three through the plate) of the real part, PLA 3000 MPa, standing on the deck (it can lift off) and
held by its two screws. Good to about 25 percent: read it as "half a millimetre or five". FAIL over LEAN_MAX or when a screw carries
more than SCREW_MAX. Writes stand_lean.json (physics.holds takes the screws' pull from it)."""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p_ in (BASE, os.path.join(BASE, "cad", "parts")):
    if p_ not in sys.path:
        sys.path.insert(0, p_)

H = 2.7
E, NU = 3000.0, 0.35
K_SCREW, K_DECK = 15000.0, 2.0e4            # N/mm of a screw with its insert; N/mm a mm2 of the deck under the foot (pushes only)
LEAN_MAX = {"50 N pull": 0.8, "fuse pins break": 3.5}      # mm at the gears: 12 mm wide teeth, 8.5 left at the very worst
SCREW_MAX = 320.0                           # N: 600 for the insert, 480 with 30 percent infill in the deck


def post_loads(P, T_main):
    """Force (x, z) of the teeth on each of the three posts for a torque T_main (N mm) at the main shaft, pulling direction."""
    import winch as W
    n = W.N(P)
    c = [np.zeros(2)] + [np.array(q, float) for q in n["row"]] + [np.array(n["d"], float)]
    ft, ta = T_main / (W.M_G * W.Z_BUS / 2), math.tan(math.radians(20.0))
    F, w = [np.zeros(2) for _ in c], -1.0
    for i in range(len(c) - 1):
        e = (c[i + 1] - c[i]) / np.linalg.norm(c[i + 1] - c[i])
        v = w * np.array([e[1], -e[0]])                                  # the driving teeth move this way at the contact
        F[i + 1] += ft * v + ta * ft * e
        F[i] -= ft * v + ta * ft * e
        w = -w
    return F[1:-1]


def _cubes(P):
    """The part as cubes: which are filled, and the corner of the grid (the plate's back face lies on a grid plane)."""
    import winch as W
    from cad.lib import prim, tf
    from matplotlib.path import Path
    m = W.bracket_solid(P)
    lo, hi = (np.array(q, float) for q in prim.bbox(m))
    lo[0] -= H * 0.25
    lo[1] = W.BR_Y[0] - H * math.ceil((W.BR_Y[0] - lo[1]) / H - 1e-6)
    N = np.ceil((hi - lo) / H - 1e-3).astype(int)
    xs, zs = (lo[a] + (np.arange(N[a]) + 0.5) * H for a in (0, 2))
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    occ, up = np.zeros(N, bool), prim.place(m, tf.Rx(90))                  # y -> z, z -> -y
    for j in range(N[1]):
        inside = np.zeros(X.size, int)
        for q in up.slice(lo[1] + (j + 0.5) * H).to_polygons():
            inside += Path(np.vstack([q, q[:1]])).contains_points(np.c_[X.ravel(), -Z.ravel()])
        occ[:, j, :] = (inside % 2 == 1).reshape(X.shape)
    return occ, lo, m.volume()


def _stiffness():
    """24 x 24 stiffness of one cube, with the bending modes that keep a thin plate from being too stiff."""
    S = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]) * 2 - 1.0
    lam, mu = E * NU / ((1 + NU) * (1 - 2 * NU)), E / (2 * (1 + NU))
    C = np.zeros((6, 6))
    C[:3, :3] = lam
    C[[0, 1, 2], [0, 1, 2]] += 2 * mu
    C[[3, 4, 5], [3, 4, 5]] = mu
    K = np.zeros((33, 33))
    for r in S / math.sqrt(3):
        d = np.array([[s[0] * (1 + s[1] * r[1]) * (1 + s[2] * r[2]), s[1] * (1 + s[0] * r[0]) * (1 + s[2] * r[2]),
                       s[2] * (1 + s[0] * r[0]) * (1 + s[1] * r[1])] for s in S]) / 8
        d = np.vstack([d, np.diag(-2 * r)]) * (2 / H)
        B = np.zeros((6, 33))
        for a, (x, y, z) in enumerate(d):
            B[:, 3 * a:3 * a + 3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
        K += B.T @ C @ B * (H / 2) ** 3
    return K[:24, :24] - K[:24, 24:] @ np.linalg.solve(K[24:, 24:], K[24:, :24])


def lean(P, torques):
    import scipy.sparse as sp
    import scipy.sparse.linalg as sl
    import winch as W
    occ, lo, vol = _cubes(P)
    ijk, nn = np.argwhere(occ), np.array(occ.shape) + 1
    corners = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])
    con = np.stack([np.ravel_multi_index((ijk + c).T, nn) for c in corners], 1)
    u, inv = np.unique(con, return_inverse=True)
    con = inv.reshape(con.shape)
    xyz = np.stack(np.unravel_index(u, nn), 1) * H + lo
    dof = (con[:, :, None] * 3 + np.arange(3)).reshape(len(ijk), 24)
    K = sp.csr_matrix((np.tile(_stiffness().ravel(), len(ijk)), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(3 * len(u),) * 2)
    foot = np.where(np.abs(xyz[:, 2] - lo[2]) < 1e-6)[0]
    scr = [np.where((np.hypot(xyz[:, 0] - x, xyz[:, 1] - y) < 4.0) & (xyz[:, 2] > lo[2] + 0.1) & (xyz[:, 2] < lo[2] + H + 0.1))[0] for x, y in W.bracket_deck_holes(P)]
    row = [np.array(q) for q in W.N(P)["row"]]
    ring = lambda c, y0, y1: np.where((np.hypot(xyz[:, 0] - c[0], xyz[:, 2] - c[1]) < W.POST_R + 0.6) & (xyz[:, 1] > y0) & (xyz[:, 1] < y1))[0]
    out = {}
    for name, T in torques.items():
        f = np.zeros(3 * len(u))
        for c, F in zip(row, post_loads(P, T)):
            s = ring(c, W.GEAR_Y[0] - 0.1, W.GEAR_Y[1] + 0.1)
            f[3 * s] += F[0] / len(s)
            f[3 * s + 2] += F[1] / len(s)
        down = set(foot.tolist())
        for _ in range(15):
            D = np.zeros(3 * len(u))
            for s in scr:
                for k in range(3):
                    D[3 * s + k] += K_SCREW / len(s)
            D[3 * np.array(sorted(down), int) + 2] += K_DECK * H * H / 4
            x = sl.splu((K + sp.diags(D)).tocsc(), permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0, options=dict(SymmetricMode=True)).solve(f)
            new = set(foot[x[3 * foot + 2] < 0].tolist())
            if len(new ^ down) <= max(1, 0.01 * len(foot)):
                break
            down = new
        U = x.reshape(-1, 3)
        out[name] = dict(lean_mm=[round(float(-U[ring(c, W.GEAR_Y[0] - 0.1, W.GEAR_Y[1] + 0.1), 1].mean()), 2) for c in row],
                         screw_n=[round(float(K_SCREW * U[s, 2].mean()), 0) for s in scr])
    return dict(cases=out, part_cm3=round(vol / 1000, 1), cubes_cm3=round(float(occ.sum()) * H ** 3 / 1000, 1))


def main():
    from tools.params import load_params
    import winch as W
    P = load_params()
    od = os.path.join(BASE, "out", "d51", "physics")
    pins = json.load(open(os.path.join(od, "d51_physics.json")))["cock"]["shear_pin_nm"]
    r = lean(P, {"50 N pull": 50.0 * W.R_FULL * W.Z_BUS / W.Z_DRUM, "fuse pins break": pins * 1000.0})
    bad = 0
    for k, q in r["cases"].items():
        ok = max(q["lean_mm"]) <= LEAN_MAX[k] and max(q["screw_n"]) <= SCREW_MAX
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {k:16s} posts lean {q['lean_mm']} mm at the gears (limit {LEAN_MAX[k]}), its screws carry {q['screw_n']} N")
    json.dump(r, open(os.path.join(od, "stand_lean.json"), "w"), indent=1)
    print("STAND " + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
