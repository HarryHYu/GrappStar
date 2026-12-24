"""The four drill ends of plate/DRILL_ENDS_TEST by hand, 45 degrees, 40 turns, with the turning gain that others measured. Same rules for the shapes as ../bite.py (first team) and ../second.py (second team).
Writes ends.json; plate/guide.py puts the numbers into the sheet. Run: python ends.py > ends.txt (about a minute)"""
import turned as t, life, numpy as np, math, json, os
from turned import *
from expect import draws
from bite import DES
HERE = os.path.dirname(os.path.abspath(t.__file__)); NAME = {"TODAY": "a today", "THIN": "c thin core, thread from the tip", "LIPS": "d two cutting lips, open thread", "WIRE": "e steel wire, double corkscrew, 10 mm"}; SOIL = {"ordinary": "settled loam", "bed": "dug bed"}
def job(a):
    end, g, sec = a; d = DES[NAME[end]]; life.ANG[:] = 45.; t.ANG[:] = 45.; o = []; core0 = math.pi / 4 * d["c"] ** 2; ta = thread_area(d)
    out = np.where((S < d["wl"]) & (d["wire"] > 0), 2 * d["wr"] + 1, d["o"]); life.D9 = dict(d, o=out)
    if sec and d["cut"]: core0 = np.where(S > 0, 4.9 ** 2 * math.pi / 4, 0)      # their sum knows no cutting: the whole core pushes at once
    if sec and d["wire"]: core0 = np.where(S < d["wl"], d["wire"], core0)
    for so, kind, c, k, mu, rng in draws(g, sec):
        F = np.zeros((len(LG), len(X)))
        for i, L in enumerate(LG):
            m = S <= L
            if not m.any(): continue
            z = (L - S[m]) / 1e3 * math.sin(R(45)); q = q_at(so, z) / 1e6; cm = np.maximum.accumulate(core0[m]); dA = np.diff(np.concatenate([[0], cm]))
            if kind and not sec: dA = np.zeros_like(dA) if d["cut"] else np.where(cm <= 12.6, dA, 0)
            F[i] = ((q * dA)[:, None] * Rl(np.outer(np.maximum(d["c"][m], 1), X), c, k)).sum(0)
            if not sec:
                F[i] += ((q * np.diff(np.concatenate([[0], np.maximum.accumulate(ta[m])])))[:, None] * Rl(np.outer(np.maximum(d["o"][m], 1), X), c, k)).sum(0)
                if d["cut"] and kind: F[i] += q[0] * (math.pi / 4 * d["cut"][0] ** 2 + d["cut"][1] * (4.9 - d["cut"][0]))
                if d["wire"]:
                    lam = math.atan(PITCH * 1e3 / (2 * math.pi * d["wr"])) if PITCH < 1 else math.atan(PITCH / (2 * math.pi * d["wr"])); tau = so["rem"] * .8 * so["c"] + so["g"] * float(z.mean()) * math.tan(R(so["phi"])) * .6
                    F[i] += (q[0] * d["wire"] + tau * 6.3 * min(L, d["wl"]) / math.sin(lam) * 1e-6) * math.sin(lam)
        G = prep(so, kind, sec, rng)[2]; r = []
        for gram in (150, 300, 1000):
            L = 0.
            for n in range(400):
                i = min(int(L), len(LG) - 2); w = L - i; ok = np.nonzero(F[i] * (1 - w) + F[i + 1] * w <= gram * .00981 + np.interp(L, LG, G))[0]; L = min(60., L + (.1 * math.pi / X[ok[0]] if len(ok) else 0))
                if L >= 60: break
            r.append(L)
        o.append(r)
    o = np.array(o); return a, (100 * (o >= 20).mean(0)).round().astype(int).tolist(), np.median(o, 0).round().tolist()
if __name__ == "__main__":
    with Pool(maxtasksperchild=1) as p: Q = p.map(job, [(e, g, s) for e in NAME for g in SOIL.values() for s in (0, 1)], chunksize=1)
    J = {}
    for (e, g, s), v, m in Q: J[f"{e}|{g}|{'second' if s else 'first'}"] = v; print(f"{e:6s}{g:13s}{'second' if s else 'first ':7s} past 20 mm at 150 / 300 / 1000 g: {v} %, middle depth {m} mm")
    json.dump(J, open(HERE + "/ends.json", "w"), indent=0)
