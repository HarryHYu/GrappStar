#!/usr/bin/env python3
"""The hand pieces for garden and sand that have joints: cart, rib rings, small screw with its key, turning rod in the drill. Way out free, and does a hand get hold?   PY hand_pieces.py > out_hand.txt"""
import os
import sys

import manifold3d as m3
import numpy as np
import trimesh

H = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(H, "..", "..", "next_version")
sys.path[:0] = [H, os.path.join(N, "test_cart"), os.path.join(N, "wheels_first", "rib_ring"), os.path.join(N, "set_before", "machine"), os.path.join(N, "set_before"), os.path.join(N, "drill_bite", "guide")]
from grips import grips, words  # noqa: E402

mf = lambda t: m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))).simplify(0.05)


def show(words_, Q, fixed, d, far=40.0):
    d = np.asarray(d, float) / np.linalg.norm(d)
    Q, fixed = Q.simplify(0.05), [f.simplify(0.05) for f in fixed]
    r0 = sum((Q ^ f).volume() for f in fixed)
    w = max((sum((Q.translate(tuple(d * t)) ^ f).volume() for f in fixed) - r0, t) for t in np.arange(0.5, far, 1.0))
    print(f"{words_}: {'way free' if w[0] < 0.5 else f'BLOCKED {w[0]:.0f} mm3 after {w[1]:.0f} mm'}; {words(grips(Q, fixed, d, n=400))}", flush=True)


import cart as C  # noqa: E402
deck, wh, ax, pin_up, pin_mid = (mf(t) for t in (C.deck(), C.place(C.wheel(), 1, 1), C.put_axle(1, 1), C.put_pin(1, 1), C.put_pin(1, 1, False)))
ground = m3.Manifold.cube((600, 600, 10)).translate((-300, -300, -10))
show("cart: locking pin, lever turned to the middle", pin_mid, [deck, wh, ax], (0, 1, 0))
show("cart: locking pin, lever still up (must be blocked)", pin_up, [deck, wh, ax], (0, 1, 0))
show("cart: axle, screw out, wheel on", ax, [deck, wh], (0, 1, 0))
a = ax.bounding_box()
print("   axle head and wheel, y:", [round(float(q), 1) for q in (a[4], wh.bounding_box()[4])], " axle's inner end and inner face of the ear:", [round(float(q), 1) for q in (a[1], C.HALF - C.EAR)])
show("cart: wheel, axle out", wh, [deck], (0, 1, 0))

import rib_ring as R  # noqa: E402
s = R.SIZES[0][1]
A, B = (mf(t) for t in s.all())
w = mf(s.wheel())
lo = np.array(A.bounding_box())
d = np.array([1.0, 0, 0]) if abs(lo[0] + lo[3]) > abs(lo[1] + lo[4]) else np.array([0, 1.0, 0])
d *= np.sign((lo[0] + lo[3]) if d[0] else (lo[1] + lo[4]))
show("rib ring of the cart: one half off, 2 screws out", A, [B, w], d)

import parts as S  # noqa: E402
g, k = S.ground(), S.key()
print("small screw, box", np.round(g.bounds, 1).tolist(), " key, box", np.round(k.bounds, 1).tolist())
G, K = mf(g), mf(k)
best = None
for dz in np.arange(-30, 170, 0.5):                                     # the key in its place on the head: the lowest overlap that still holds the head from below
    q = K.translate((0, 0, float(dz)))
    v = (q ^ G).volume()
    up = (q.translate((0, 0, 1.2)) ^ G).volume()
    dn = (q.translate((0, 0, -1.2)) ^ G).volume()
    if v < 0.5 and up > 3 and dn > 3:
        best = dz
        break
print("   key sits at", best)
if best is not None:
    for v in ((0, 1, 0), (0, -1, 0)):
        show(f"small screw: key off toward {v}", K.translate((0, 0, float(best))), [G], v, 45)
import guide_cad as D  # noqa: E402
show("turning rod out of the drill", D.rod(), [D.drill("L")], (0, 0, 1), 45)
show("stand off the drill", D.stand(), [D.drill("L"), D.rod()], (0, 0, -1), 5)
