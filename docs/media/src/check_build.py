"""Does any part go through another one in the two building films? Runs the timing of build_plan.py on the exact shapes and measures the common volume of every pair of parts near each other.

    kedge/.venv/bin/python docs/media/src/check_build.py [dart] [launcher] [dart2] [launcher2]      (needs manifold3d; reads only)
Counted is what a pair shares on the way MORE than at its final place (screws cut their thread, some parts are pressed in)."""
import json, os, sys, time
import numpy as np, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import build_plan as BP
REPO = os.environ.get("GS_REPO") or os.path.abspath(os.path.join(HERE, "..", "..", "..")); OUT = os.path.join(REPO, "kedge", "out37"); LIMIT = float(os.environ.get("LIMIT", 1.0)); FPS = 72


def solid(v, f):
    m = m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)); m.merge(); s = m3.Manifold(m); return None if s.is_empty() or s.status() != m3.Error.NoError else s


def dart_shapes(split=True):
    PJ = {p["name"]: p for p in json.load(open(os.path.join(OUT, "parts.json")))["parts"]}; S = {}; mid = json.load(open(os.path.join(BP.DATA, "build.json")))["mid"]
    for n, p in PJ.items():
        if n in ("drill_lead_L_span", "drill_lead_R_span", "drill_lead_L", "drill_lead_R", "tow_line", "drill_leg_L_lead", "drill_leg_R_lead"): continue           # soft things that are not moved as one piece
        d = np.load(os.path.join(OUT, n + ".npz")); q = PJ[p["parent"]] if p.get("parent") else p; v = np.asarray(d["v"], float) + np.array(q.get("pos") or (0, 0, 0)); s = solid(v, d["f"])
        if s is None: print("no closed shape:", n); continue
        if n in ("screws", "inserts"):
            for c in s.decompose():
                b = np.array(c.bounding_box()); c0 = (b[:3] + b[3:]) / 2; k = min((k for k in mid if k.startswith("d:" + n[:-1])), key=lambda k: np.linalg.norm(np.array(mid[k]) - c0)); S[k] = S[k] + c if k in S else c
        else: S["d:" + n] = s
    return S


def launcher_shapes():
    P = json.load(open(os.path.join(BP.DATA, "base.json")))["parts"]; Z = np.load(os.path.join(BP.DATA, "base_mesh.npz")); S = {}
    for k, p in P.items():
        if k in ("crank", "ext", "bar", "dummy", "crank_w", "s:crank", "s:ext", "winch_line_pack"): continue
        M = np.array(p["M0"], float); v = Z[k + "|v"].astype(float) @ M[:3, :3].T + M[:3, 3]; s = solid(v, Z[k + "|f"])
        if s is None: print("no closed shape:", k); continue
        S["dart" if k == "launch_dart" else k] = s
    return S


def check(name):
    pl = dict(dart=BP.dart_plan, launcher=BP.launcher_plan, dart2=BP.dart_plan2, launcher2=BP.launcher_plan2)[name](); S = dart_shapes() if name.startswith("dart") else launcher_shapes(); ids = [i for i in S if i in pl.by or i in pl.start]; print(name, len(ids), "shapes; without a move:", sorted(set(S) - set(ids)), "; without a shape:", sorted((set(pl.by) | set(pl.start)) - set(S)))
    B = {i: np.array(S[i].bounding_box()) for i in ids}; rest, last, worst, n, t0 = {}, {}, {}, 0, time.time()
    for q in range(int(pl.length * FPS) + 1):
        t = q / FPS; st = {}; nod = {}; T_ = {}
        for i in ids:
            on, o, _, _ = pl.place(i, t)
            if on:
                st[i] = o; g = pl.tilt(i, t)
                if g: c = np.array(g[1], float); nod[i] = round(g[0], 2); T_[i] = S[i].translate(tuple(-c)).rotate(tuple(float(x) * g[0] for x in g[2])).translate(tuple(c))
        L = list(st); BB = {i: np.array(T_[i].bounding_box()) if i in T_ else B[i] for i in L}; lo = np.array([BB[i][:3] + st[i] for i in L]); hi = np.array([BB[i][3:] + st[i] for i in L]); O = np.array([st[i] for i in L])
        for a in range(len(L)):
            if np.abs(O[a]).max() > 700: continue
            near = np.where((lo[a] < hi - 0.02).all(1) & (hi[a] - 0.02 > lo).all(1))[0]
            for b in near[near > a]:
                k = (L[a], L[b]); d = O[b] - O[a]; g = (nod.get(k[0], 0), nod.get(k[1], 0)); g = (0, 0) if g[0] == g[1] else g
                if k in last and np.abs(last[k][0] - d).max() < 0.15 and last[k][1] == g: continue
                last[k] = (d, g)
                if np.abs(d).max() < 0.05 and g == (0, 0): continue                                     # they stand to each other as in the finished machine
                if k not in rest: rest[k] = (S[k[0]] ^ S[k[1]]).volume()
                n += 1; A_, B_ = (S[k[0]], S[k[1]]) if g == (0, 0) else (T_.get(k[0], S[k[0]]), T_.get(k[1], S[k[1]])); v = (A_ ^ B_.translate(tuple(float(x) for x in d))).volume() - rest[k]
                if v > LIMIT and v > worst.get(k, (0,))[0]: worst[k] = (round(v, 1), round(t, 2), [round(float(x), 1) for x in d])
    print(name, n, "pairs measured in", round(time.time() - t0), "s; more than", LIMIT, "mm3 shared on the way:", len(worst))
    for k, w in sorted(worst.items(), key=lambda q: -q[1][0]): print("  ", k[0], "|", k[1], "| %.1f mm3 at %.2f s, second part off by %s" % w)


for a in sys.argv[1:] or ["dart", "launcher"]: check(a)
