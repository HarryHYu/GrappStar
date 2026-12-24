"""How far can the sizes be trusted? Hundreds of pretended photos (fake.py) with known sizes, measured with photo.py.   python3 bench.py [number of scenes]   -> results.json, RESULTS.md
Every scene has its own errors: lens bend, tilt, blur, noise, JPEG, a card printed up to 0.4 % too small, holes 0.05 mm off, a reader who points 3 pixels beside the edge."""
import json
import math
import multiprocessing as mp
import os
import sys
import tempfile

import cv2
import numpy as np

import card
import fake as F
import photo as Q

H = os.path.dirname(os.path.abspath(__file__))
cv2.setNumThreads(1)


def jitter(rng, px, s=3.0):
    return (np.asarray(px) + rng.normal(0, s, np.shape(px))).tolist()


# name: (distance mm, zoom, tilt from .. to, shrink by a chat program, light)
THINGS = {"60 cm, zoom 2x, soft light": (600, 2, 0, 5, 1, "sky"), "60 cm, zoom 2x, one lamp": (600, 2, 0, 5, 1, "lamp"), "40 cm, no zoom, one lamp": (400, 1, 0, 5, 1, "lamp"),
          "26 cm, no zoom, one lamp": (260, 1, 0, 5, 1, "lamp"), "60 cm, zoom 2x, leaning 15 to 30, one lamp": (600, 2, 15, 30, 1, "lamp"),
          "60 cm, zoom 2x, soft light, made small by a chat (1600 pixels)": (600, 2, 0, 5, 1600 / 4032, "sky")}


def things(job):
    name, seed = job
    dist, zoom, t0, t1, shrink, light = THINGS[name]
    rng = np.random.default_rng([seed, 7])
    sc = F.things_scene(rng)
    s = F.Shot((rng.normal(0, 12), rng.normal(0, 12)), dist * rng.uniform(.93, 1.07), rng.uniform(t0, t1), rng.uniform(0, 360), zoom, k1=rng.uniform(-.02, .02), seed=seed, roll=rng.uniform(-6, 6), dark=1.0 if light == "lamp" else 0.35)
    with tempfile.TemporaryDirectory() as d:
        fn = d + "/a.jpg"
        px = F.things_photo(fn, s, sc, blur=rng.uniform(.8, 2.2), noise=rng.uniform(2, 6), quality=rng.integers(75, 95), shrink=shrink)
        a, f35 = Q.safe_open(fn)
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        assert f35 == (round(26 * zoom) if shrink == 1 else None)
    px = {k: (v + .5) * shrink - .5 for k, v in px.items()}
    tr = F.things_truth(sc)
    pick = lambda v, n: v[np.linspace(0, len(v), n, False).astype(int)]
    out = {}
    for mode in ("height known", "height forgotten", "lens number lost"):
        h = lambda k: 0.0 if mode == "height forgotten" else tr[k][1] + rng.normal(0, .25)
        jt = lambda v, q=3.0: jitter(rng, v, q * max(shrink, .5))
        doc = dict(paper=jt(px["paper"], 2.0), ruler=dict(mm=200, px=jt(px["ruler"], 1.2), h=1.0), circles={k: dict(px=jt(pick(px[k], 9)), h=h(k)) for k in ("bearing_od", "bearing_hole", "insert_standing_d")},
                   lengths={k: dict(px=jt(px[k], 1.5), h=h(k)) for k in ("insert_lying_l", "insert_lying_d", "screw_all", "screw_head", "board_w", "board_l")})
        r, cam = Q.measure_things(doc, g, None if mode == "lens number lost" else 26.0 * zoom)
        out[mode] = {k: (v["mm"] - tr[k][0], v["err"]) for k, v in r.items()}
    return name, out


# top, left, front: (distance, zoom), and how many photos
MOTORS = {"3 photos, 60 cm, zoom 2x": (600, 2, 3), "3 photos, 40 cm, no zoom": (400, 1, 3), "only the one from above, 60 cm, zoom 2x": (600, 2, 1), "only the one from above, 40 cm, no zoom": (400, 1, 1)}


def motor(job):
    name, seed = job
    dist, zoom, n = MOTORS[name]
    rng = np.random.default_rng([seed, 11])
    P, _ = card.pattern()
    sc, dots = 1 - rng.uniform(0, .004), rng.normal(0, .05, P.shape)
    how = lambda: dict(blur=rng.uniform(.8, 2.0), noise=rng.uniform(2, 6), quality=rng.integers(78, 95))
    k1 = rng.uniform(-.02, .02)
    with tempfile.TemporaryDirectory() as d:
        px, files = {}, {}
        for i, (p, tilt, turn) in enumerate((("top", rng.uniform(0, 5), rng.uniform(0, 360)), ("left", rng.uniform(33, 48), 180 + rng.normal(0, 8)), ("front", rng.uniform(33, 48), 270 + rng.normal(0, 8)))[:n]):
            s = F.Shot((105 + rng.normal(0, 8), 95 + rng.normal(0, 8)), dist * rng.uniform(.95, 1.08), tilt, turn, zoom, k1=k1, seed=seed * 10 + i)
            px[p] = F.motor_photo(f"{d}/{p}.jpg", s, sc, dots, **how())
            files[p] = f"{d}/{p}.png"
            Q.clean(f"{d}/{p}.jpg", files[p])
        near = lambda k, p: k != "wheel" or p == "top"
        doc = dict(photos=files, circles={k: {p: jitter(rng, px[p][k][::8]) for p in files if near(k, p)} for k in F.MOTOR if k != "rim_in"}, lines={})
        doc["circles"]["wheel"] = {p: jitter(rng, px[p]["wheel"][::8]) for p in files}
        try:
            R = Q.motor_sizes(doc, log=lambda *a: None)[0]
        except SystemExit as e:
            return name, dict(failed=str(e)[:80])
    out = {}
    M, pin = F.MOTOR, R["pin"]
    for k in F.MOTOR:
        if k == "rim_in":
            continue
        t, r = M[k], R[k]
        out[k + " across"] = (r["d"] - t[3], r["err_d"])
        if k != "pin":
            out[k + " place from the pin"] = (math.hypot(r["x"] - pin["x"] - (t[0] - M["pin"][0]), r["y"] - pin["y"] - (t[1] - M["pin"][1])), r["err_xy"])
        if k != "rim" and n > 1:
            out[k + " depth under the rim"] = ((R["rim"]["h"] - r["h"]) - (M["rim"][2] - t[2]), r["err_h"])
    return name, out


def p95(v):
    return float(np.percentile(np.abs(v), 95))


def main(n=40):
    jobs = [(things, (k, i)) for k in THINGS for i in range(n)] + [(motor, (k, i)) for k in MOTORS for i in range(n)]
    with mp.get_context("fork").Pool(4) as pool:
        res = [r.get() for r in [pool.apply_async(f, (j,)) for f, j in jobs]]
    T, M, fails = {}, {}, {}
    for name, o in res:
        if name in THINGS:
            for mode, q in o.items():
                for k, (e, s) in q.items():
                    T.setdefault(name, {}).setdefault(mode, {}).setdefault(k, []).append((e, s))
        elif "failed" in o:
            fails[name] = fails.get(name, 0) + 1
        else:
            for k, (e, s) in o.items():
                M.setdefault(name, {}).setdefault(k, []).append((e, s))
    st = lambda v: dict(p95=round(p95([a for a, _ in v]), 3), mean=round(float(np.mean([a for a, _ in v])), 3), worst=round(max(abs(a) for a, _ in v), 3), said=round(float(np.median([b for _, b in v])), 3),
                        inside=round(float(np.mean([abs(a) <= b for a, b in v])), 3), n=len(v))
    out = dict(scenes=n, things={a: {m: {k: st(v) for k, v in q.items()} for m, q in b.items()} for a, b in T.items()}, motor={a: {k: st(v) for k, v in b.items()} for a, b in M.items()}, failed=fails)
    json.dump(out, open(os.path.join(H, "results.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
    for a, b in o["things"].items():
        print("##", a)
        for m, q in b.items():
            print("  ", m, {k: (v["p95"], v["mean"], v["said"], v["inside"]) for k, v in q.items()})
    for a, b in o["motor"].items():
        print("##", a)
        for k, v in b.items():
            print(f"   {k:28s} p95 {v['p95']:.2f} mean {v['mean']:+.2f} worst {v['worst']:.2f} said {v['said']:.2f} inside {v['inside']:.2f}")
    print("failed", o["failed"])
