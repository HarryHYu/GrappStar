"""How dark the corners are: for each point of a part how much of the sky the part itself hides, and round each machine a
coarse block of cells that knows from which side light still gets in (mean and direction). Rays by embree.

    python ao.py --work WORK [--only dart]"""
import argparse
import json
import os
import time

import numpy as np
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh

SET = dict(dart=dict(h=1.25, pad=7.0, far=70.0, near=25.0, skip=()), launcher=dict(h=4.0, pad=14.0, far=170.0, near=60.0, skip=("launch_carriage", "launch_carriage_yoke", "frame_ebay_lid")))


def sphere(n):
    k = np.arange(n) + 0.5
    z = 1 - 2 * k / n
    a = np.pi * (1 + 5 ** 0.5) * k
    r = np.sqrt(1 - z * z)
    return np.c_[r * np.cos(a), r * np.sin(a), z]


def scene_of(v, f):
    s = rtcs.EmbreeScene()
    TriangleMesh(s, v[f].astype(np.float32))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--only")
    a = ap.parse_args()
    rng = np.random.default_rng(1)
    for name, S in SET.items():
        if a.only and name != a.only:
            continue
        t0 = time.time()
        z = np.load(os.path.join(a.work, name + ".npz"))
        v, n, f, pid = z["v"], z["n"], z["i"], z["pid"]
        parts = json.load(open(os.path.join(a.work, name + "_parts.json")))
        # ---- each part against itself
        ao = np.ones(len(v))
        N = 40
        D = sphere(2 * N)
        for k, p in enumerate(parts):
            i = np.arange(p["v0"], p["v0"] + p["nv"])
            fk = f[p["i0"] // 3:(p["i0"] + p["ni"]) // 3]
            sc = scene_of(v, fk)
            nn = n[i] / (np.linalg.norm(n[i], axis=1, keepdims=True) + 1e-9)
            org = np.repeat(v[i] + nn * 0.06, N, 0)
            u = rng.normal(size=(len(i), 1, 3))
            q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
            d = (D[:N] @ q.T)[None] * np.ones((len(i), 1, 1))
            d = d + nn[:, None, :] * 1.001                          # cosine law: a ball that touches the surface
            d /= np.linalg.norm(d, axis=2, keepdims=True) + 1e-9
            d = d.reshape(-1, 3)
            t = sc.run(org.astype(np.float32), d.astype(np.float32), query="DISTANCE")
            t = np.where(t > S["near"], S["near"], t) / S["near"]
            ao[i] = np.sqrt(t).reshape(-1, N).mean(1)               # near walls count most
        np.save(os.path.join(a.work, name + "_ao.npy"), np.round(np.sqrt(np.clip(ao, 0, 1)) * 255).astype(np.uint8))
        print(name, "points", len(v), "mean", ao.mean().round(3), f"{time.time() - t0:.0f} s", flush=True)
        # ---- the block of cells
        keep = np.concatenate([np.arange(p["i0"] // 3, (p["i0"] + p["ni"]) // 3) for p in parts if p["m"] != 9 and p["id"] not in S["skip"]])
        fk = f[keep]
        tri = v[fk]
        ng = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        sc = scene_of(v, fk)
        h = S["h"]
        lo = np.floor((v.min(0) - S["pad"]) / h) * h
        dim = np.ceil((v.max(0) + S["pad"] - lo) / h).astype(int) + 1
        gz, gy, gx = np.meshgrid(*[np.arange(d) for d in dim[::-1]], indexing="ij")
        P = np.c_[gx.ravel(), gy.ravel(), gz.ravel()] * h + lo
        M = 64
        W = sphere(M)
        a0, a1, back = np.zeros(len(P)), np.zeros((len(P), 3)), np.zeros(len(P))
        for w in W:
            r = sc.run(P.astype(np.float32), np.broadcast_to(w.astype(np.float32), P.shape).copy(), query="INTERSECT", output=1)
            hit = r["primID"] >= 0
            t = np.where(hit, r["tfar"], 1e9)
            vis = np.clip(t / S["far"], 0, 1) ** 0.6
            b = np.zeros(len(P), bool)
            b[hit] = (ng[r["primID"][hit]] @ w) > 0
            back += b
            vis[b] = 0
            a0 += vis
            a1 += vis[:, None] * w
        a0 /= M
        a1 *= 3.0 / M
        bad = back > 0.30 * M
        A = np.c_[a1, a0].reshape(*dim[::-1], 4)
        ok = ~bad.reshape(dim[::-1])
        A[~ok] = 0
        for _ in range(4):                                          # cells inside the material take the value of their open neighbours
            acc, cnt = np.zeros_like(A), np.zeros(ok.shape)
            for dz in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == dy == dz == 0:
                            continue
                        sh = np.roll(ok, (dz, dy, dx), (0, 1, 2))
                        w = 1.0 / (dx * dx + dy * dy + dz * dz)
                        acc += np.roll(A, (dz, dy, dx), (0, 1, 2)) * sh[..., None] * w
                        cnt += sh * w
            new = (~ok) & (cnt > 0)
            A[new] = acc[new] / cnt[new][:, None]
            ok = ok | new
        A[~ok] = (0, 0, 0, 0.4)
        enc = np.empty(A.shape, np.uint8)
        enc[..., :3] = np.round(np.clip(A[..., :3] / 1.5 * 0.5 + 0.5, 0, 1) * 255)
        enc[..., 3] = np.round(np.clip(A[..., 3], 0, 1) * 255)
        enc = enc & 0xFE                                             # one bit less packs a good deal better
        np.savez_compressed(os.path.join(a.work, name + "_field.npz"), f=enc, lo=lo, h=h)
        print(name, "cells", dim, "inside", round(float(bad.mean()), 3), f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
