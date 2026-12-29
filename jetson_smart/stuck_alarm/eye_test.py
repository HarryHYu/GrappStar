"""The eye on MADE pictures with a known speed: real ground photos (Poly Haven, CC0) seen by a moving webcam.
    python3 eye_test.py TEXTURE_FOLDER [--quick]        (get the folder with --fetch: python3 eye_test.py TEXTURE_FOLDER --fetch)
The ground is flat: stones and grass blades have no height here, which is kind to the eye. Writes results_eye.json."""
from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.request
import zlib
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eye as E  # noqa: E402

W, H, FPS = 640, 480, 15
ASSETS = dict(sand=("coast_sand_03", "coast_sand_04", "forrest_sand_01", "gravelly_sand"), soil=("dirt_floor", "park_dirt", "red_dirt_mud_01", "red_laterite_soil_stones"),
              gravel=("coral_gravel", "floor_pebbles_01", "ganges_river_pebbles", "gravel_ground_01"), grass=("grass_ground", "grass_path_2"), mud=("brown_mud", "brown_mud_dry"))
SPEEDS = (0.0, .03, .08, .2, .4)
ELECTRONS = 3.9                     # per lux and 1/60 s on a mid grey pixel: ROUGH estimate for a small webcam at f/2 (could be 3 times off)


def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "generic-research-client/1.0"}), timeout=60).read()
    all_ = json.loads(get("https://api.polyhaven.com/assets?type=textures"))
    for kind, names in ASSETS.items():
        for n in names:
            url = json.loads(get("https://api.polyhaven.com/files/" + n))["Diffuse"]["2k"]["jpg"]["url"]
            with open(os.path.join(folder, f"{kind}__{n}__{int(all_[n]['dimensions'][0])}.jpg"), "wb") as f:
                f.write(get(url))


_tex = {}


def ground(folder, kind, seed):
    """-> big grey picture of the ground, pixels per metre"""
    if kind == "even_sand":                                  # dry, raked smooth: only the grains, hardly any contrast
        key = ("even", seed % 3)
        if key not in _tex:
            r = np.random.default_rng(seed % 3)
            n = cv2.GaussianBlur(r.normal(0, 1, (4096, 4096)).astype(np.float32), (0, 0), .8)
            _tex[key] = (np.clip(150 + 6 * n / n.std(), 0, 255).astype(np.uint8), 2000.0)        # 0.5 mm grain
        return _tex[key]
    files = sorted(f for f in os.listdir(folder) if f.startswith(kind + "__"))
    f = files[seed % len(files)]
    if f not in _tex:
        g = cv2.imread(os.path.join(folder, f), cv2.IMREAD_GRAYSCALE)
        ppm = g.shape[1] / (int(f.rsplit("__", 1)[1][:-4]) / 1000)
        _tex[f] = (np.pad(g, ((0, g.shape[0]), (0, g.shape[1])), mode="symmetric"), ppm)
    return _tex[f]


def view(tex, ppm, x, y, h, tilt, roll, yaw, fov=60.0):
    """the webcam's picture when the rover is at (x, y) metres"""
    cam = E.webcam(W, H, h, tilt, fov)
    R = cam.rotation()                                       # camera -> rover (right, forward, up)
    cr, sr, cyw, syw = math.cos(roll), math.sin(roll), math.cos(yaw), math.sin(yaw)
    R = np.array([[cyw, -syw, 0], [syw, cyw, 0], [0, 0, 1]]) @ np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]]) @ R
    K = cam.K()
    # texture pixels -> ground metres (right, forward). The ground stays where it is; only the camera moves (x forward, y right)
    T = np.array([[1 / ppm, 0, -tex.shape[1] / 4 / ppm], [0, -1 / ppm, .75 * tex.shape[0] / ppm], [0, 0, 1]])
    Hg2 = K @ np.column_stack([R.T[:, 0], R.T[:, 1], R.T @ np.array([-y, -x, -h])])
    return cv2.warpPerspective(tex, Hg2 @ T, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def clip(folder, kind, v, h, tilt, what, seed, seconds=2.6):
    """yields (picture, t). what: set of troubles"""
    r = np.random.default_rng(seed)
    tex, ppm = ground(folder, kind, seed)
    lux = 60000.0 if "sun" in what else 500.0
    for w_ in what:
        if w_.startswith("lux"):
            lux = float(w_[3:])
    exposure = float(np.clip(1500 / (lux * ELECTRONS * 60), 1 / 2000, 1 / 30))
    wet = [(r.uniform(0, W), r.uniform(0, H), r.uniform(20, 70)) for _ in range(5)] if "wet" in what else []
    mask = None
    if "own_shadow" in what:                                 # the rover's own shadow travels with the camera
        mask = np.zeros((H, W), np.float32)
        pts = np.array([[0, H], [0, r.uniform(.3, .7) * H], [r.uniform(.3, .7) * W, r.uniform(.3, .8) * H], [r.uniform(.5, .9) * W, H]], np.int32)
        cv2.fillPoly(mask, [pts], 1.0)
        mask = cv2.GaussianBlur(mask, (0, 0), 6)
    for i in range(int(seconds * FPS)):
        t = i / FPS
        shake = 1.0 if "rough" in what else .35
        roll, pit, yaw = r.normal(0, math.radians(.8 * shake)), r.normal(0, math.radians(.8 * shake)), r.normal(0, math.radians(.4 * shake))
        hh = h + r.normal(0, .004 * shake)
        acc = 0
        steps = 1 + min(5, int(v * exposure / (h / 500)))     # motion blur: the picture gathers light while the rover moves
        for k in range(steps):
            x = v * (t + exposure * (k + .5) / steps)
            acc = acc + view(tex, ppm, x, 0.0, hh, tilt + math.degrees(pit), roll, yaw).astype(np.float32)
        img = acc / steps
        if "wet" in what:
            img = img * .65
            for gx, gy, gr in wet:                            # glints of the sky: they stay in the picture, the ground runs under them
                yy, xx = np.ogrid[:H, :W]
                img = img + 150 * np.exp(-(((xx - gx - r.normal(0, 2)) ** 2 + (yy - gy - r.normal(0, 2)) ** 2) / gr ** 2) ** 2)
        if mask is not None:
            img = img * (1 - .6 * mask)
        if "dust" in what:
            img = img * .55 + 70 + 0
            for _ in range(250):
                cv2.circle(img, (int(r.integers(W)), int(r.integers(H))), int(r.integers(1, 4)), float(r.uniform(120, 220)), -1)
            img = cv2.GaussianBlur(img, (0, 0), 1.2)
        electrons = np.maximum(img, 0) / 118 * lux * ELECTRONS * 60 * exposure
        noisy = electrons + r.standard_normal(img.shape).astype(np.float32) * np.sqrt(electrons + 9)
        gain = 118 / max(lux * ELECTRONS * 60 * exposure, 25.0)           # the camera turns itself up, but not without end
        img = np.clip(noisy * gain + r.standard_normal(img.shape).astype(np.float32) * 1.2, 0, 255).astype(np.uint8)
        if "covered" in what and i > FPS:
            img = np.clip(12 + r.normal(0, 2, img.shape), 0, 255).astype(np.uint8)
        yield img, t


def run(job):
    folder, kind, v, h, tilt, what, seed = job
    cv2.setNumThreads(1)
    eye = E.eye(h, tilt)
    rows, spent, n = [], 0.0, 0
    for img, t in clip(folder, kind, v, h, tilt, what, seed):
        a = time.perf_counter()
        m = eye.update(img, t)
        spent += time.perf_counter() - a
        n += 1
        if n > FPS:                                          # the answer is for the last second: count from the second one on
            rows.append((float(m.v) if m.ok else None, m.why))
    return job[1:], rows, spent / n


def summary(results):
    """said = share of pictures with an answer; wrong = answers off by more than 25 % and 2 cm/s; err = middle size of the error"""
    said = [(m, job[1]) for job, rows, _ in results for m, _ in rows if m is not None]
    n = sum(len(rows) for _, rows, _ in results)
    if not n:
        return {}
    err = [abs(m - v) for m, v in said]
    wrong = [abs(m - v) > max(.25 * v, .02) for m, v in said]
    rel = [abs(m - v) / v for m, v in said if v >= .05]
    return dict(clips=len(results), answered=round(len(said) / n, 3), wrong_of_answers=round(float(np.mean(wrong)), 4) if said else None,
                error_cm_s_median=round(100 * float(np.median(err)), 2) if said else None, error_share_median=round(float(np.median(rel)), 3) if rel else None,
                says_stopped_while_driving=round(float(np.mean([m < .3 * v for m, v in said if v >= .05])), 4) if rel else None,
                says_driving_while_stopped=round(float(np.mean([abs(m) > .03 for m, v in said if v == 0])), 4) if any(v == 0 for _, v in said) else None)


def main(folder, quick=False):
    kinds = ("sand", "soil", "gravel", "grass", "mud", "even_sand")
    speeds = SPEEDS
    n_seed = 1 if quick else 2
    jobs = lambda h, tilt, what, ks=kinds, vs=speeds: [(folder, k, v, h, tilt, frozenset(what), zlib.crc32(f"{k}{v}{s}".encode())) for k in ks for v in vs for s in range(n_seed)]
    out = {}
    with ProcessPoolExecutor(4) as pool:
        def do(name, js):
            res = list(pool.map(run, js))
            out[name] = summary(res)
            out[name]["ms_per_picture"] = round(1000 * float(np.mean([s for _, _, s in res])), 1)
            print(name, json.dumps(out[name]), flush=True)
            return res
        for h in (.10, .20, .35):
            for tilt in (90, 60, 45):
                do(f"place h={h} tilt={tilt}", jobs(h, tilt, set()))
        best = min((k for k in out if k.startswith("place") and out[k]["wrong_of_answers"] is not None),
                   key=lambda k: (1 - out[k]["answered"]) + 3 * out[k]["wrong_of_answers"])
        h, tilt = float(best.split("h=")[1].split()[0]), int(best.split("tilt=")[1])
        out["best"] = dict(height_m=h, tilt_deg=tilt)
        print("BEST", out["best"], flush=True)
        res = do("plain", jobs(h, tilt, set()))
        for k in kinds:
            out["ground " + k] = summary([r for r in res if r[0][0] == k])
            print("ground " + k, json.dumps(out["ground " + k]), flush=True)
        for what in ("rough", "own_shadow", "wet", "dust", "sun", "covered"):
            do(what, jobs(h, tilt, {what}))
        for lux in (100, 30, 10, 3, 1, .3):
            do(f"light {lux} lux", jobs(h, tilt, {f"lux{lux}"}))
        for v in (.6, .9, 1.3):
            do(f"speed {v}", jobs(h, tilt, set(), vs=(v,)))
    with open(os.path.join(HERE, "results_eye.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch(sys.argv[1])
    else:
        main(sys.argv[1], "--quick" in sys.argv)
