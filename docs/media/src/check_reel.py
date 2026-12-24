"""Does the line go onto the drum on the side the turning says?      python docs/media/src/check_reel.py

Read out of the finished 3D pages themselves: where the line leaves the drum, which way that spot of the drum moves
when the drum turns, and whether the line gets longer or shorter at that moment. Longer: the spot must run along the
line, away from the drum. Shorter: back into the drum. Calculated from the drawings, nothing here is tested."""
import base64, json, os, re, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
MOVING = ["base/out/system/sim.html", "base/out/d51/sim.html", "base/out/explainer/chain.html"]            # here the line moves with the dart
STUBS = ["base/out/explainer/reel.html", "base/out/explainer/clutch_drum_cad.html"]                       # here only a short piece of line is drawn: the buttons say what happens


def cad(page, name="CAD_DATA"):
    s = open(os.path.join(ROOT, page), encoding="utf8").read(); m = re.search(name + r"\s*=\s*(?={)", s)
    return json.JSONDecoder().raw_decode(s, m.end())[0]


def b64(s, t): return np.frombuffer(base64.b64decode(s), t)


def away(q, c, axis):
    """the spot where the line leaves the drum, seen from the drum's axis, and the direction of the line there, away from the drum"""
    r = q - c; r = r - np.outer(r @ axis, axis); dist = np.linalg.norm(r, axis=1)
    if dist[0] > dist[-1]: q, r, dist = q[::-1], r[::-1], dist[::-1]
    k = int(np.flatnonzero(dist < dist.min() + 2.0)[-1])                                                  # the last point that still touches the drum
    if k + 1 >= len(q) or dist[k] > 45: return None
    u = q[k + 1] - q[k]; return r[k], u / np.linalg.norm(u)


def reel(page):
    """-> for pay out and wind in: (samples that fit, samples that do not)"""
    T = cad(page)["tracks"]; J = {j["name"]: j for j in T["joints"]}; d = J["winch_drum"]
    B = np.array(d["base"] or np.eye(4).ravel(), float).reshape(4, 4); axis = B[:3, :3] @ np.array(d["axis"], float); c = np.array(d["origin"], float) + B[:3, 3]
    p = d["parent"]
    if page in STUBS:                                                                                       # "Shoot" must pay out, "Motor backward" must wind in
        P = b64(T["line"]["p"], np.float32).reshape(-1, 3).astype(float)[:int(b64(T["line"]["cnt"], np.uint16)[0])]; r, u = away(P, c, axis)
        v = b64(d["v"], np.float64 if d.get("f64") else np.float32).astype(float); out = {}
        for k, name, want in (("shoot", "pays out", 1), ("bwd", "winds in", -1)):
            a, b = cad(page, "EXPL")["modes"][k]["range"]; dv = np.diff(v[a:b + 1]); s = np.sign(dv[np.abs(dv) > .5] * (np.cross(axis, r) @ u)); out[name] = [int((s == want).sum()), int((s == -want).sum())]
        return out
    assert p < 0 or T["joints"][p]["name"] == "rover", "the drum hangs on a part that moves"
    v = b64(d["v"], np.float64 if d.get("f64") else np.float32).astype(float); L = T["line"]; n = b64(L["cnt"], np.uint16).astype(int); P = b64(L["p"], np.float32).reshape(-1, 3).astype(float); off = np.r_[0, np.cumsum(n)]
    rv = J.get("rover"); rx = b64(rv["v"], np.float64 if rv.get("f64") else np.float32) if rv and "v" in rv else np.zeros(len(v))
    out = {"pays out": [0, 0], "winds in": [0, 0]}; Q = [P[off[i]:off[i + 1]] - [rx[i] if p >= 0 or rv else 0, 0, 0] for i in range(len(n))]
    length = np.array([np.linalg.norm(np.diff(q, axis=0), axis=1).sum() if len(q) > 1 else np.nan for q in Q])
    for i in range(len(n) - 1):
        dv, dl = v[i + 1] - v[i], length[i + 1] - length[i]; q = Q[i]
        if len(q) < 2 or not np.isfinite(dl) or abs(dl) < 2.0 or abs(dv) < 2.0: continue                  # too little to tell
        w = away(q, c, axis)
        if w is None: continue
        speed = np.cross(axis, w[0]) * np.sign(dv); u = w[1]
        out["pays out" if dl > 0 else "winds in"][0 if (speed @ u > 0) == (dl > 0) else 1] += 1
    return out


def good(o): return all(a > 20 and b <= a / 25 for a, b in o.values())                                     # a few moments tell nothing: a loose line settles or is laid out anew while the drum turns


if __name__ == "__main__":
    bad = 0
    for q in MOVING + STUBS:
        o = reel(q); bad += not good(o); print(f"{q}: " + ", ".join(f"{k}: {a} moments fit, {b} do not" for k, (a, b) in o.items()))
    sys.exit(bool(bad))
