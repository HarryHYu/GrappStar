"""Coarser triangle lists over the same points: `near` for close-ups, `far` for a machine that is small in the picture, `sha` for the shadow map.

    python lod.py --work WORK        (needs numpy, meshoptimizer)"""
import argparse
import json
import os

import meshoptimizer as mo
import numpy as np


def cut(v, idx, target, err, opt):
    u, idx = np.unique(idx, return_inverse=True)                                # only the points in use, or the rest lock their places
    dst = np.zeros(len(idx), np.uint32)
    n = mo.simplify(dst, idx.reshape(-1).astype(np.uint32), v[u].astype(np.float32), target_index_count=target // 3 * 3, target_error=err, options=opt)
    return u[dst[:n]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    for name, e_near, e_far, e_sha in (("dart", 0.03, 0.16, 0.22), ("launcher", 0.05, 0.35, 0.55)):
        z = np.load(os.path.join(a.work, name + ".npz"))
        v, f = z["v"], z["i"].reshape(-1)
        parts = json.load(open(os.path.join(a.work, name + "_parts.json")))
        _, first, inv = np.unique(np.round(v / 1e-3).astype(np.int64), axis=0, return_index=True, return_inverse=True)
        first = first[inv.reshape(-1)]
        out = {"near": [], "far": [], "sha": []}
        cnt = {"near": [], "far": [], "sha": []}
        for p in parts:
            i = f[p["i0"]:p["i0"] + p["ni"]] - p["v0"]
            pv = v[p["v0"]:p["v0"] + p["nv"]]
            for k, e in (("near", e_near), ("far", e_far), ("sha", e_sha)):
                j = i
                if k == "sha":                                              # corners of the same place become one: only the outline counts
                    fl = np.full(p["nv"], -1)
                    fi = first[p["v0"]:p["v0"] + p["nv"]]
                    _, a0, b0 = np.unique(fi, return_index=True, return_inverse=True)
                    j = a0[b0.reshape(-1)][i]
                    t = j.reshape(-1, 3)
                    j = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])].reshape(-1)
                r = j if len(j) < 180 else cut(pv, j, int(len(j) * dict(near=.3, far=.22, sha=.08)[k]), e, mo.SIMPLIFY_ERROR_ABSOLUTE)
                out[k].append(r + p["v0"])
                cnt[k].append(len(r))
        np.savez_compressed(os.path.join(a.work, name + "_lod.npz"), near=np.concatenate(out["near"]), nnear=cnt["near"], far=np.concatenate(out["far"]), sha=np.concatenate(out["sha"]), nfar=cnt["far"], nsha=cnt["sha"])
        print(name, len(f) // 3, "near", sum(cnt["near"]) // 3, "far", sum(cnt["far"]) // 3, "shadow", sum(cnt["sha"]) // 3)


if __name__ == "__main__":
    main()
