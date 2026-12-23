"""What the launcher puts behind the dart's tail, seen from the dart (round 10 coordinates: x 160 = tail face, +y left, z up).
Every launcher part (but the line's own model) in every state launcher_fit.py uses. The parts are rigid, so only the DISTINCT positions of a
part relative to the dart count (rounded to 0.02 mm). Each is cut to a box round the tail. -> launcher_tail.npz (read by key.py). About 70 s."""
import os, sys, time, numpy as np
os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../../..")
sys.path.insert(0, ROOT + "/base"); os.chdir(ROOT + "/base")
import manifold3d as m3
from tools.assembly import Assembly
from tools.timeline import timeline
from cad.lib import prim
DX = 0.0                                     # since D54 the base holds the 160 long dart itself: its tail face (x 160) lies ON the pusher. (kedge/round10/run_all38.sh still shifts by -8.)
LO, HI = np.array([156., -16., -26.]), np.array([176., 16., 2.])
t = time.time(); A = Assembly.load()
st = [S for S in A.extra_states if str(S.get("phase", "")).startswith("launch")]
st += [S for S in timeline(A.P) if any(float(S.get(k, 0) or 0) > 0 for k in ("dart_flight", "dart_return")) or S.get("phase") in ("load", "aim", "fire")]
box = m3.Manifold.cube((HI - LO).tolist()).translate(LO.tolist()); sq = lambda M: np.vstack([np.asarray(M, float)[:3], [0, 0, 0, 1.]])
D = np.eye(4); D[0, 3] = -DX
seen = {}; out = {}; bb = {n: np.array(prim.bbox(p.solid), float) for n, p in A.parts.items()}
for S in st:
    W = A.world(S); inv = D @ np.linalg.inv(sq(W["launch_dart"]))
    for n, p in A.parts.items():
        if n == "launch_dart" or n.startswith("launch_line"): continue
        T = inv @ sq(W[n]); k = (n, *np.round(T[:3, :3], 5).ravel(), *np.round(T[:3, 3] / 0.02))
        if k in seen: continue
        seen[k] = 1; a, b = bb[n]; c = np.array([[(a, b)[i >> j & 1][j] for j in range(3)] + [1] for i in range(8)]) @ T.T
        if (c[:, :3].min(0) > HI).any() or (c[:, :3].max(0) < LO).any(): continue
        q = p.solid.transform(T[:3].tolist()) ^ box
        if q.volume() > 1e-3: out.setdefault(n, []).append((str(S.get("phase")), q))
sv = {}
for n, L in out.items():
    for i, (ph, q) in enumerate(L):
        m = q.to_mesh(); sv[f"{n}|{ph}|{i}|v"] = np.asarray(m.vert_properties)[:, :3]; sv[f"{n}|{ph}|{i}|f"] = np.asarray(m.tri_verts)
    b = np.array([q.bounding_box() for _, q in L]); print(n, len(L), "pieces, box", b[:, :3].min(0).round(2), b[:, 3:].max(0).round(2), sorted({p for p, _ in L}))
np.savez_compressed(HERE + "/launcher_tail.npz", **sv); print("states", len(st), "distinct positions", len(seen), "seconds", round(time.time() - t))
