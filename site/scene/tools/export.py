"""Shapes of the dart and the launcher for the film scene: real meshes, thinned, smooth where they are round, one block of
vertices for each of the two machines, all in the machine's rest frame (mm).

    python export.py [--data page_data.json] [--parts items.json] [--out ../data]

page_data.json is what base/tools/system_sim.py writes into OUT/base (joints and their course over the whole mission),
items.json is the list of screws and inserts of the launcher (tools/launcher_items.py). Needs numpy, scipy, manifold3d."""
import argparse
import base64
import json
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
from looks import DART, BASE, MAT, load, tol_of  # noqa: E402
import boards  # noqa: E402


def weld(v, f, eps=1e-3):
    k = np.round(v / eps).astype(np.int64)
    _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    f = inv.reshape(-1)[f]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return v[i], f[ok]


def thin(v, f, tol, cap):
    """Take out every point that moves no surface by more than tol; rise until at most cap triangles are left."""
    import manifold3d as m3
    if len(f) < 60:
        return v, f
    m = m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))
    if m.num_tri() == 0:
        return v, f
    best = (v, f)
    for t in (tol, tol * 1.6, tol * 2.5, tol * 4.0):
        s = m.simplify(t).to_mesh()
        vv, ff = np.asarray(s.vert_properties)[:, :3].astype(float), np.asarray(s.tri_verts).astype(np.int64)
        if len(ff) < len(best[1]):
            best = (vv, ff)
        if len(best[1]) <= cap:
            break
    return weld(*best)


def corner_normals(v, f, crease):
    """A normal for each corner: the faces round the point that bend less than `crease` against this face, weighed by area and
    angle, so flat faces stay flat right up to a rounded edge."""
    p = v[f]
    e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    n = np.cross(e1, e2)
    a = np.linalg.norm(n, axis=1)
    ok = a > 1e-12
    v0, f = v, f[ok]
    p, n, a = p[ok], n[ok], a[ok]
    fn = n / a[:, None]
    ang = np.empty((len(f), 3))
    for k in range(3):
        x, y = p[:, (k + 1) % 3] - p[:, k], p[:, (k + 2) % 3] - p[:, k]
        c = (x * y).sum(1) / (np.linalg.norm(x, axis=1) * np.linalg.norm(y, axis=1) + 1e-30)
        ang[:, k] = np.arccos(np.clip(c, -1, 1))
    corner_v = f.reshape(-1)
    order = np.argsort(corner_v, kind="stable")
    face_of = np.repeat(np.arange(len(f)), 3)
    w = (ang * a[:, None]).reshape(-1)
    out = np.empty((len(corner_v), 3))
    cosc = np.cos(np.radians(crease))
    cs = corner_v[order]
    starts = np.r_[0, np.nonzero(np.diff(cs))[0] + 1, len(cs)]
    for s, e in zip(starts[:-1], starts[1:]):
        c = order[s:e]
        N = fn[face_of[c]]
        g = (N @ N.T) > cosc
        out[c] = g @ (N * w[c][:, None])
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-30
    return v0, f, out.reshape(-1, 3, 3)


def oct16(n):
    n = n / np.abs(n).sum(1, keepdims=True)
    xy = n[:, :2].copy()
    neg = n[:, 2] < 0
    xy[neg] = (1 - np.abs(n[neg][:, [1, 0]])) * np.where(n[neg][:, :2] >= 0, 1.0, -1.0)
    return np.round(np.clip(xy, -1, 1) * 32767).astype(np.int16)


def joint_mats(joints, k):
    """World matrix of every joint at sample k (parent * T(origin) * base * motion), as base/tools/web/viewer_core.js does."""
    W = []
    for j in joints:
        val = float(j["vals"][k]) if j["vals"] is not None else float(j.get("c") or 0.0)
        M = np.eye(4)
        M[:3, 3] = j["origin"]
        if j["base"] is not None:
            M = M @ np.array(j["base"], float).reshape(4, 4)
        a = np.array(j["axis"], float)
        D = np.eye(4)
        if j["kind"] == "slide":
            D[:3, 3] = a * val
        elif j["kind"] == "rev":
            t = np.radians(val)
            a = a / np.linalg.norm(a)
            K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
            D[:3, :3] = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
        W.append((W[j["parent"]] if j["parent"] >= 0 else np.eye(4)) @ M @ D)
    return W


def unb64(s, dt):
    return np.frombuffer(base64.b64decode(s), dt)


class Block:
    """All parts of one machine in one vertex block."""

    def __init__(self, name):
        self.name, self.parts, self.v, self.n, self.i, self.pid = name, [], [], [], [], []
        self.nv = 0

    def add(self, rec, v, f, M, crease=34.0, tol=0.02, cap=99999):
        v, f = weld(np.asarray(v, float), np.asarray(f, np.int64))
        n0 = len(f)
        if tol > 0:
            v, f = thin(v, f, tol, cap)
        v, f, n = corner_normals(v, f, crease)
        P = (v @ M[:3, :3].T + M[:3, 3])[f].reshape(-1, 3)
        N = (n.reshape(-1, 3) @ M[:3, :3].T)
        q = np.c_[np.repeat(f.reshape(-1), 1), np.round(N * 400).astype(np.int64)]
        _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
        inv = inv.reshape(-1)
        # order of first use: neighbours stay close in memory and pack better
        first = np.full(len(i), 1 << 60)
        np.minimum.at(first, inv, np.arange(len(inv)))
        rank = np.empty(len(i), np.int64)
        o = np.argsort(first)
        rank[o] = np.arange(len(i))
        self.v.append(P[i][o])
        self.n.append(N[i][o])
        self.i.append(rank[inv] + self.nv)
        self.pid.append(np.full(len(i), len(self.parts), np.uint16))
        rec = dict(rec, i0=int(sum(len(x) for x in self.i[:-1])), ni=int(len(inv)), v0=self.nv, nv=int(len(i)),
                   lo=[round(float(x), 2) for x in P.min(0)], hi=[round(float(x), 2) for x in P.max(0)])
        self.parts.append(rec)
        self.nv += len(i)
        print(f"  {self.name} {rec['id']:26s} {n0:7d} -> {len(f):6d} tri, {len(i):6d} points", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--items")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data"))
    ap.add_argument("--work", required=True, help="folder for the full files the other tools read (npz)")
    a = ap.parse_args()
    D = load(a.data)
    J = []
    for j in D["tracks"]["joints"]:
        J.append(dict(j, vals=unb64(j["v"], np.float32) if "v" in j else None))
    W0 = joint_mats(J, 0)
    jidx = {j["name"]: i for i, j in enumerate(J)}
    final = os.path.join(ROOT, "docs", "media", "src", "data", "final")   # the launcher's final shapes, the same as in the films
    A = json.load(open(os.path.join(final, "base.json")))["parts"]
    Z = np.load(os.path.join(final, "base_mesh.npz"))
    base = Block("launcher")
    for n, p in A.items():
        if n not in BASE:
            continue
        L = BASE[n]
        ji = jidx[p["joint"]] if p["joint"] else 0
        M = (W0[ji] if p["joint"] else np.eye(4)) @ np.array(p["place"], float)
        pd = np.array(p["print_tf"], float)[2, :3] @ np.linalg.inv(M[:3, :3]) if p["print_tf"] else np.array([0, 0, 1.0])
        rec = dict(id=n, g=L["g"], j=ji, m=MAT[L["m"]], c=L["c"], pd=[round(float(x), 4) for x in pd])
        base.add(rec, Z[n + "|v"], Z[n + "|f"], M, tol=L.get("tol", 0.03), cap=L.get("cap", 7000), crease=L.get("crease", 34.0))
    springs = []                                                        # the wire itself is drawn by the scene: only the two loops' places
    for k in "lrm":
        pl = {e: A[f"launch_spring_{k}_hook_{e}"] for e in "ac"}
        springs.append(dict(id=k, **{e: [round(float(x), 3) for x in (W0[jidx[pl[e]["joint"]]] @ np.array(pl[e]["place"], float))[:3, 3]] for e in "ac"}))
    if a.items:
        it = load(a.items)
        for s in it["items"]:
            z = it["mesh"][s["mesh"]]
            M = np.array(s["m"], float).reshape(3, 4)
            ji = jidx[s["joint"]] if s["joint"] else 0
            M = W0[ji] @ np.vstack([M, [0, 0, 0, 1]])
            rec = dict(id=s["id"], g=s["g"], j=ji, m=MAT[s["mat"]], c=s["c"], pd=[0, 0, 1])
            base.add(rec, np.array(z["v"], float), np.array(z["f"], int), M, tol=0.05, cap=230)
    for b in boards.launcher():
        base.add(dict(id=b["id"], g=b["g"], j=0, m=MAT[b["m"]], c=b["c"], pd=[0, 0, 1]), b["v"], b["f"], np.eye(4), tol=0, crease=28)
    PJ = json.load(open(os.path.join(ROOT, "kedge", "out37", "parts.json")))["parts"]
    PP = {p["name"]: p for p in PJ}
    dart = Block("dart")
    root = jidx["dart_root"]
    inv_root = np.linalg.inv(W0[root])
    spin = {"auger": "dart_auger_", "shaft": "dart_auger_", "nut": "dart_auger_"}
    for n, L in DART.items():
        p = PP[n]
        z = np.load(os.path.join(ROOT, "kedge", "out37", n + ".npz"))
        q = PP[p["parent"]] if p.get("parent") else p
        jn = {"righting_leg": "dart_leg", "drill_leg_L": "dart_pod_L", "drill_leg_R": "dart_pod_R", "coupler_L": "dart_axle",
              "coupler_R": "dart_axle", "deploy_shaft": "dart_axle"}.get(q["name"], "dart_root")
        tail = n.split("_")[-1]
        if n.startswith("drill_leg_") and tail in spin:
            jn = spin[tail] + n[10]
        M = np.eye(4)
        M[:3, 3] = np.array(p["pos"], float) + (np.array(q["pos"], float) if p.get("parent") else 0)
        pd = dict(x=[1, 0, 0], y=[0, 1, 0], z=[0, 0, 1])[p.get("print_dir") or "z"]
        rec = dict(id=n, g=L["g"], j=jidx[jn], m=MAT[L["m"]], c=L["c"], pd=pd)
        dart.add(rec, z["v"], z["f"], M, tol=L.get("tol", 0.012), cap=L.get("cap", 6000), crease=L.get("crease", 34.0))
    for b in boards.dart():
        dart.add(dict(id=b["id"], g=b["g"], j=root, m=MAT[b["m"]], c=b["c"], pd=[0, 0, 1]), b["v"], b["f"], np.eye(4), tol=0, crease=28)
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.work, exist_ok=True)
    head = dict(joints=[{k: (v if k != "vals" else None) for k, v in j.items() if k not in ("v", "f64")} for j in J], blocks={}, springs=springs)
    for B in (dart, base):
        v, n, i, pid = np.vstack(B.v), np.vstack(B.n), np.concatenate(B.i), np.concatenate(B.pid)
        np.savez_compressed(os.path.join(a.work, B.name + ".npz"), v=v, n=n, i=i.reshape(-1, 3), pid=pid)
        json.dump(B.parts, open(os.path.join(a.work, B.name + "_parts.json"), "w"))
        head["blocks"][B.name] = dict(parts=B.parts, nv=len(v), ni=len(i))
        print(B.name, len(i) // 3, "triangles", len(v), "points")
    json.dump(head, open(os.path.join(a.work, "head.json"), "w"))


if __name__ == "__main__":
    main()
