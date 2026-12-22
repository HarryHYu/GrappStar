"""The photo measuring script on drawn pictures with a known answer, and from there to the finished cover and disc.

    python3 -m pytest base/tools/tests/test_measure_photo.py       or run the file directly

The photo half needs OpenCV. When this Python has none, another one on the machine is used for that half; when there is none at
all the tests are SKIPPED (they used to pass without having done anything)."""
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import measure_photo as MP                                   # noqa: E402

try:
    import cv2
except ImportError:                                          # pragma: no cover
    cv2 = None

TRUE = dict(rim=(80.0, 100.0, 29.0, 71.4), ear1=(88.6, 136.3, 29.0, 3.2), ear2=(42.9, 98.3, 29.0, 3.2),
            ear3=(106.1, 73.1, 29.0, 3.2), rim_in=(80.0, 100.0, 29.0, 66.6),
            wheel=(83.0, 101.4, 22.0, 55.0), hub=(83.0, 101.4, 24.5, 20.0), pin=(83.0, 101.4, 26.0, 6.0))
CAN = dict(can_edge_a=((80.0, 20.0, 17.4), (80.0, 63.0, 17.4)), can_edge_b=((118.0, 63.0, 17.4), (118.0, 20.0, 17.4)))     # at 0.6 of the rim's height
W, H, F = 3000, 2250, 2300.0


def look(pos, at, up):
    z = np.array(at, float) - pos
    z /= np.linalg.norm(z)
    x = np.cross(z, up)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z])


def draw(fn, pos, at, up):
    R = look(np.array(pos, float), at, np.array(up, float))
    K = np.array([[F, 0, W / 2], [0, F, H / 2], [0, 0, 1]])

    def px(X):
        q = (np.asarray(X, float) - pos) @ R.T @ K.T
        return q[:, :2] / q[:, 2:3]

    def circ(x, y, z, d, n=200):
        t = np.linspace(0, 2 * math.pi, n, False)
        return px(np.c_[x + d / 2 * np.cos(t), y + d / 2 * np.sin(t), np.full(n, z)])
    im = np.full((2 * H, 2 * W, 3), 80, np.uint8)            # drawn twice as big, then halved (fillPoly swells shapes)
    fill = lambda p, c: cv2.fillPoly(im, [np.round((p * 2 + 0.5) * 16).astype(np.int32)], c, cv2.LINE_8, 4)
    P, D = MP.pattern()
    a, b, z = 210 + 9.5, 180 + 9.5, MP.CARD_T / 2
    fill(px([(-9.5, -9.5, z), (a, -9.5, z), (a, b, z), (-9.5, b, z)]), (225, 225, 225))
    fill(px([(24.5, 24.5, z), (185.5, 24.5, z), (185.5, b + 1, z), (24.5, b + 1, z)]), (80, 80, 80))
    for (x, y), d in zip(P, D):
        fill(circ(x, y, z, d), (80, 80, 80))
    col = dict(rim=(170, 172, 175), rim_in=(60, 58, 55), wheel=(245, 245, 240), hub=(205, 205, 200), pin=(100, 95, 90))
    for n in ("rim", "rim_in", "wheel", "hub", "pin", "ear1", "ear2", "ear3"):
        x, y, h, d = TRUE[n]
        for k in range(12 if n == "hub" else 0):              # the hub's side, darker than its top
            fill(circ(x, y, 22.0 + 2.5 * k / 12, d), (150, 150, 146))
        if n.startswith("ear"):
            fill(circ(x, y, h, 10.0), (170, 172, 175))
        fill(circ(x, y, h, d), col.get(n, (40, 40, 40)))
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    im = cv2.GaussianBlur(im, (0, 0), 1.2).astype(np.float32) + np.random.default_rng(1).normal(0, 4, im.shape)
    cv2.imwrite(fn, np.clip(im, 0, 255).astype(np.uint8))
    out = {n: (circ(*TRUE[n], n=9) + np.random.default_rng(len(n)).normal(0, 3, (9, 2))).tolist() for n in TRUE}
    return dict(out, **{n: px(v).tolist() for n, v in CAN.items()})


def measure(log=lambda *a: None):
    """The drawn photos -> (solution, the numbers for the cover)."""
    import tempfile
    d = tempfile.mkdtemp()
    cams = dict(top=((112, 80, 455), (103, 88, 0), (0, 1, 0)), left=((-190, 60, 350), (100, 90, 5), (0, 0, 1)),
                front=((120, -240, 330), (105, 90, 5), (0, 0, 1)))
    pts = {n: draw(os.path.join(d, n + ".png"), *c) for n, c in cams.items()}
    doc = dict(photos={n: os.path.join(d, n + ".png") for n in cams}, circles={k: {n: pts[n][k] for n in cams} for k in TRUE},
               lines={k: {"top": pts["top"][k]} for k in CAN})
    S = MP.run_solve(doc, log=log)
    shutil.rmtree(d)
    return {n: {k: float(v) for k, v in q.items() if k != "kind"} for n, q in S["res"].items()}, MP.summary(S["res"], S["lines"], log=log)


_DONE = {}


def measured():
    """measure(), in this Python when it has OpenCV, else in another one that has; None when there is none."""
    if "x" not in _DONE:
        _DONE["x"] = None
        if cv2 is not None:
            _DONE["x"] = measure()
        else:
            for py in ("python3", "/usr/bin/python3"):
                q = shutil.which(py) and subprocess.run([py, os.path.abspath(__file__), "json"], capture_output=True, text=True)
                if q and q.returncode == 0 and q.stdout.startswith("["):
                    _DONE["x"] = json.loads(q.stdout)
                    break
    if _DONE["x"] is None:
        import pytest
        pytest.skip("no Python with OpenCV here")
    return _DONE["x"]


def test_measure():
    res, m = measured()
    for n, (x, y, h, dia) in TRUE.items():
        r = res[n]
        assert math.hypot(r["x"] - x, r["y"] - y) < 0.15, (n, r)
        assert abs(r["d"] - dia) < 0.25 and abs(r["h"] - h) < 0.3, (n, r)
    assert abs(m["wheel_below_rim"] - 7.0) < 0.3 and abs(m["hub_h"] - 2.5) < 0.3 and abs(m["hub_d"] - 20.0) < 0.3, m
    assert abs(m["can_dir_deg"] + 90.0) < 1.0 and abs(m["can_offset"] - 16.0) < 0.5, m         # it points out of the gearbox
    assert m["faults"] == [], m["faults"]


def _params(extra):
    """params with these measured numbers, as spec/params.py loads them from spec/motor_measured.json."""
    import types
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path[:0] = [base, os.path.join(base, "cad", "parts")]
    old = os.environ.get("GRAPPSTAR_BUILD")
    os.environ["GRAPPSTAR_BUILD"] = "D51"
    try:
        from tools.params import load_params
        P = load_params()
    finally:
        os.environ.pop("GRAPPSTAR_BUILD") if old is None else os.environ.update(GRAPPSTAR_BUILD=old)
    Q = types.SimpleNamespace(**{k: getattr(P, k) for k in dir(P) if not k.startswith("__")})
    Q.MOTOR = P.motor_measured(P.MOTOR, extra)
    return Q


def test_photos_to_cover_and_disc():
    """The numbers of the drawn photos (a wheel with a raised middle, 20 across and 2.5 high) give a disc and a cover that go onto
    the TRUE motor without touching it anywhere they should not: that one was lost once (hub_h was never written)."""
    m = dict(measured()[1])
    m.pop("faults")
    from cad.lib import prim, tf
    from cad.parts import motor as MO
    P = _params(m)
    assert MO.fit_checks(P) == []
    x0, y0, z0 = TRUE["wheel"][0], TRUE["wheel"][1], TRUE["rim"][2]              # card frame -> frame of the cover (its middle, z 0 on the rim)
    at = lambda n: (TRUE[n][0] - x0, TRUE[n][1] - y0, TRUE[n][2] - z0, TRUE[n][3])
    cy = lambda n, deep: prim.cyl(at(n)[3] / 2, deep, x=at(n)[0], y=at(n)[1], z=at(n)[2] - deep)
    wheel = cy("wheel", 12.0) + cy("hub", 5.0) + cy("pin", 15.0)
    box = cy("rim", 24.0) - cy("rim_in", 21.0)
    cover, disc = MO.cover_solid(P), MO.disc_solid(P)
    iv = tf.mul(tf.inv(MO.M_motor(P)), MO.M_shaft(P))
    puck, shaft = prim.place(MO.puck_solid(P), iv), prim.place(MO.shaft_solid(P), iv)
    sit = lambda a, up: a.translate((0, 0, up))                               # the photos are 0.3 mm out at most: lay the parts on their seats
    disc_up = next(u for u in np.arange(-0.4, 0.61, 0.02) if (sit(disc, u) ^ wheel).volume() < 0.5)
    assert abs(disc_up) <= 0.35, f"the disc sits {disc_up:.2f} mm off"
    assert (sit(disc, disc_up) ^ box).volume() < 0.01
    up = max(0.0, disc_up)
    # everything resting on the wheel, the cover on the gearbox: it must close, with some room left
    for a, u in ((disc, disc_up), (puck, disc_up - MO.JG), (shaft, disc_up - 2 * MO.JG)):
        assert (sit(a, u) ^ cover).volume() < 0.01
    room = shaft.min_gap(cover ^ prim.cyl(MO.R_J, 50.0, z=MO.cfg(P)["z_fl"] + MO.FLANGE_T - 0.01), 5.0) + 2 * MO.JG - up
    assert 0.8 < room < 1.8, room                                               # drawn: 1.3 mm up and down
    assert (cover ^ box).volume() < 1.0
    for n in ("ear1", "ear2", "ear3"):                                          # a 3.2 screw goes through every ear
        q = prim.cyl(1.6, 10.0, x=at(n)[0], y=at(n)[1], z=-5.0)
        assert (q ^ cover).volume() < 0.01, n


def test_unknown_or_half_measured_numbers_stop():
    import pytest
    P = _params({"rim_d": 71.0})
    for bad in ({"hub_heigth": 2.0}, {"hub_d": 20.0}):
        with pytest.raises(ValueError):
            P.motor_measured(P.MOTOR, bad)
    # a hub seen in one photo only: said, not dropped
    res = {n: dict(x=v[0], y=v[1], h=v[2], d=v[3], sd_xy=0.02, sd_h=0.02, sd_d=0.02, photos=1 if n == "hub" else 3) for n, v in TRUE.items()}
    m = MP.summary(res, {}, log=lambda *a: None)
    assert any("raised middle" in f for f in m["faults"]) and any("can_dir_deg" in f for f in m["faults"])
    m = MP.summary(res, {}, log=lambda *a: None, caliper={"hub_below_rim": 4.4})
    assert abs(m["hub_h"] - 2.6) < 1e-6 and not any("raised middle" in f for f in m["faults"])
    res["wheel"]["sd_h"] = 0.3
    assert any("only sure to" in f for f in MP.summary(res, {}, log=lambda *a: None)["faults"])


if __name__ == "__main__":
    if cv2 is None:
        print("skipped: no OpenCV")
    elif sys.argv[1:] == ["json"]:
        print(json.dumps(measure()))
    else:
        print(json.dumps(measure(print)[1], indent=1))
