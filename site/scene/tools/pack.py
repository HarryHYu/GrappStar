"""Puts everything the scene loads into three files: data/scene.json (names, places, looks), data/scene.bin (numbers of dart and mission, gzip)
and data/launcher.bin (numbers of the launcher, gzip), which may come later.

    python pack.py --work WORK --data page_data.json [--out ../data]

A number block is stored by column, as differences, low bytes and high bytes apart: that packs to about a third."""
import argparse
import gzip
import json
import os

import numpy as np

from export import oct16, unb64
from looks import BASE, DART, MAT, load, owner

HERE = os.path.dirname(os.path.abspath(__file__))


class Bin:
    def __init__(self):
        self.buf, self.toc, self.at = [], {}, 0

    def add(self, name, a, delta=True):
        """a: (n, columns) or (n,) of int16, uint16, uint8 or int32."""
        a = np.asarray(a)
        a2 = a.reshape(len(a), -1)
        size = a.dtype.itemsize
        U = {1: np.uint8, 2: np.uint16, 4: np.uint32}[size]
        x = a2.astype(U, copy=False).T.copy()
        if delta:
            x[:, 1:] = x[:, 1:] - x[:, :-1]
            bits = size * 8                                      # zigzag, so small steps down are small numbers too
            s = x.astype({1: np.int8, 2: np.int16, 4: np.int32}[size])
            x = ((s.astype(np.int64) << 1) ^ (s.astype(np.int64) >> (bits - 1))).astype(U)
        b = x.reshape(-1).view(np.uint8).reshape(-1, size).T.reshape(-1).tobytes()
        self.toc[name] = dict(o=self.at, n=int(a2.shape[0]), c=int(a2.shape[1]), t={1: "u1", 2: "u2", 4: "u4"}[size] if a.dtype.kind == "u" else {1: "i1", 2: "i2", 4: "i4"}[size], d=int(delta))
        self.buf.append(b)
        self.at += len(b)
        return len(gzip.compress(b, 9))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "data"))
    a = ap.parse_args()
    head = json.load(open(os.path.join(a.work, "head.json")))
    B, S = Bin(), {}
    for name in ("dart", "launcher"):
        z = np.load(os.path.join(a.work, name + ".npz"))
        v, n, i, pid = z["v"], z["n"], z["i"].reshape(-1).astype(np.int64), z["pid"]
        ao = np.load(os.path.join(a.work, name + "_ao.npy")) if os.path.exists(os.path.join(a.work, name + "_ao.npy")) else np.full(len(v), 255, np.uint8)
        L = np.load(os.path.join(a.work, name + "_lod.npz"))                  # three lists of triangles; points that none of them uses are left out
        used = np.unique(np.concatenate([L["near"], L["far"], L["sha"]]))
        new = np.full(len(v), -1)
        new[used] = np.arange(len(used))
        v, n, ao = v[used], n[used], ao[used]
        for x, q0, q1, q2 in zip(head["blocks"][name]["parts"], L["nnear"], L["nfar"], L["nsha"]):
            x["v0"], x["nv"] = int(np.searchsorted(used, x["v0"])), int(np.searchsorted(used, x["v0"] + x["nv"]) - np.searchsorted(used, x["v0"]))
            x.update(ni=int(q0), nf=int(q1), ns=int(q2))
            x.pop("i0", None)
        head["blocks"][name].update(nv=len(v), ni=len(L["near"]))
        lo, hi = v.min(0), v.max(0)
        s = float((hi - lo).max()) / 65535.0
        S[name] = [B.add(name + ".p", np.round((v - lo) / s).astype(np.uint16)),
                   B.add(name + ".n", (oct16(n).astype(np.int32) // 32).astype(np.int16)),          # 11 bits are enough
                   B.add(name + ".a", ao)] + [B.add(name + k2, new[L[k1]].astype(np.uint32)) for k1, k2 in (("near", ".i"), ("far", ".far"), ("sha", ".sha"))]
        head["blocks"][name].update(lo=[float(x) for x in lo], s=s)
        f = os.path.join(a.work, name + "_field.npz")
        if os.path.exists(f):
            z = np.load(f)
            S[name].append(B.add(name + ".f", z["f"].reshape(-1, 4), delta=True))
            head["blocks"][name]["field"] = dict(lo=z["lo"].tolist(), h=float(z["h"]), n=[int(x) for x in z["f"].shape[2::-1]])
    # the course of everything over the mission: samples where it moves fast, few where it creeps
    D = load(a.data)
    T = np.array(D["tracks"]["t"], float)
    ev = D["events"]
    want = []
    for lo, hi, h in ((0, 2.0, 0.5), (2.0, ev["fire0"], 0.04), (ev["fire0"], ev["release"] - 0.02, 0.02), (ev["release"] - 0.02, ev["sep"] + 0.06, 0.002),
                      (ev["sep"] + 0.06, ev["impact"], 0.0166), (ev["impact"] - 0.02, ev["righting0"], 0.008), (ev["righting0"], ev["deploy0"], 0.03), (ev["deploy0"], ev["tow0"], 0.1),
                      (ev["tow0"], ev["rover0"], 0.02), (ev["rover0"], ev["tow1"], 0.25), (ev["tow1"], ev["reel0"], 0.1), (ev["reel0"], ev["seated"] + 0.5, 0.1)):
        want.append(np.arange(lo, hi, h))
    want = np.unique(np.concatenate(want + [np.array(sorted(ev.values()))]))
    want = want[want <= ev["seated"] + 0.6]
    k = np.unique(np.clip(np.searchsorted(T, want - 1e-6), 0, len(T) - 1))
    t = T[k]
    S["t"] = B.add("t", np.round(t * 10000).astype(np.int32))
    cols, J = [], []
    for j, src in zip(head["joints"], D["tracks"]["joints"]):
        j.pop("vals", None)
        if "v" in src:
            j["t"] = len(cols)
            j.pop("c", None)
            cols.append(np.round(unb64(src["v"], np.float32)[k] * 100).astype(np.int32))
        J.append(j)
    S["joints"] = B.add("j", np.array(cols).T)
    p = unb64(D["dart_track"]["p"], np.float32).reshape(-1, 3)[k]
    q = unb64(D["dart_track"]["q"], np.float32).reshape(-1, 4)[k]
    S["dart_p"] = B.add("dp", np.round(p * 20).astype(np.int32))
    S["dart_q"] = B.add("dq", np.round(q * 32000).astype(np.int16))
    L = unb64(D["tracks"]["line"]["p"], np.float32).reshape(len(T), -1, 3)[k]
    S["line"] = B.add("l", np.round(L * 5).astype(np.int32).reshape(len(k), -1))
    head["tracks"] = dict(n=len(k), line=L.shape[1])
    head["events"] = ev
    head["phases"] = [dict(name=x["name"], t0=x["t0"], t1=x["t1"]) for x in D["phases"]]
    head["marks"] = D["marks"]
    head["ground_z"] = D["ground_z"]
    head["states"] = dict(tension=[D["states"]["tension_n"][i] for i in k], line=[D["states"]["line_out_m"][i] for i in k])
    head["toc"] = B.toc
    for b in head["blocks"].values():
        for x in b["parts"]:
            L = DART.get(x["id"]) or BASE.get(x["id"])               # colours may change without a new export
            if L:
                x.update(g=L["g"], m=MAT[L["m"]], c=L["c"])
            elif x["id"][:2] in ("s:", "i:"):
                x["g"] = owner(x["id"])
            for q_ in ("ni", "v0", "nv"):
                x[q_] = int(x[q_])
    os.makedirs(a.out, exist_ok=True)
    raw = [b"", b""]
    for (name, d), b in zip(B.toc.items(), B.buf):
        f = int(name.startswith("launcher"))
        d["o"] = len(raw[f])
        d.update(dict(f=1) if f else {})
        raw[f] += b
    for name, b in zip(("scene.bin", "launcher.bin"), raw):
        with open(os.path.join(a.out, name), "wb") as fh:
            fh.write(gzip.compress(b, 9, mtime=0))
    json.dump(head, open(os.path.join(a.out, "scene.json"), "w"), separators=(",", ":"))
    sizes = [dict(name=n, size=os.path.getsize(os.path.join(a.out, n))) for n in ("scene.json", "scene.bin", "launcher.bin")]
    open(os.path.join(a.out, "files.js"), "w").write("export default " + json.dumps(sizes) + ";\n")
    print("packed bytes:", S)
    print("files", sizes, "raw", [len(b) for b in raw], len(k), "samples")


if __name__ == "__main__":
    main()
