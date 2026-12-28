"""Is the movement of the two drill shots possible? Looks at every picture.   python -m pytest -q test_drill_pose.py   (numpy only)"""
import math, os, sys
import numpy as np
import pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drill_pose as P
import timeline as TL
FPS = 24; SHOTS = [("ea6_drill", P.In), ("ea8_up", P.Out)]


@pytest.fixture(params=SHOTS, ids=lambda q: q[0])
def run(request): k, c = request.param; c = c(); assert abs(c.END - TL.SEC[k]) < 1e-6; return k, c, [c.pose(i / FPS) for i in range(TL.pictures(k) + 1)]


def test_never_under_the_ground(run):
    for p in run[2]: assert P.lowest(p) > -0.05


def test_on_the_ground_when_nothing_holds_it(run):
    """only while the rope holds it up, or while it stands on drills that sit deep enough, the body may be in the air"""
    k, c, Q = run
    for i, p in enumerate(Q):
        t = i / FPS; air = c.LIFT1 < t < c.IN3 if k == "ea6_drill" else c.SPIN < t < c.FREE + 0.05
        if not air: assert P.lowest(p) < 0.05


def test_arm_stays_out_of_the_soil(run):
    """the motor cup may press only the last 3 mm into the loose heap, as in kedge/soil/geom.json"""
    for p in run[2]:
        a = math.radians(p["slope"]); b = P._v("drill_leg_L")[:, [0, 2]]; z = (P.turned(P.AX, p["tilt"])[1] + p["z"]) + (-b[:, 0] * math.sin(a) + b[:, 1] * math.cos(a)); assert z.min() > -0.01


def test_ends_as_in_the_drawing(): p = P.pose(P.FULL, P.WAY); assert abs(p["depth"] - 46.33) < 0.05 and abs(p["tilt"]) < 1e-6 and abs(p["slope"] - P.FULL) < 1e-6


def test_drills_in_straight():
    """while it drills, the slope does not change; it changes only while the rope lifts (and by four degrees while the tips bite)"""
    c = P.In(); s = lambda t: c.pose(t)["slope"]
    assert abs(s(c.IN1) - s(5.2)) < 4.0
    for a, b in ((c.UP1, c.LIFT2), (c.UP2, c.TOW)): assert max(abs(s(t) - s(a)) for t in np.linspace(a, b, 60)) < 0.05
    x = [q["tip"][0] - q["depth"] / math.tan(math.radians(q["slope"])) for q in (P.pose(P.FULL, w) for w in np.linspace(P.W4, P.W5, 30))]; assert max(x) - min(x) < 1e-3
    assert s(c.UP1 - 0.1) - s(c.LIFT1) > 7 and s(c.UP2) - s(c.LIFT2) > 9 and s(c.LEVEL) - s(c.TOW) > 4


def test_rope_lifts_only_what_holds():
    """the drill turns about a point in the soil: at the ground it moves less than its own thickness"""
    for a, b in ((P.W1, P.W2), (P.W3, P.W4), (P.W5, P.WAY)): assert 0 < P.CROSS(b) - P.CROSS(a) < 6.5


def test_no_step_without_turning(run):
    k, c, Q = run
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        if k == "ea8_up" and i / FPS > c.TIPS - 0.1: continue                              # there it tips over: the soil lets go of the points
        d, r = b["way"] - a["way"], b["turn"] - a["turn"]; assert d * (1 if k == "ea6_drill" else -1) >= -1e-9; assert abs(d) <= abs(r) * P.PITCH * 1.001 + 1e-9, i / FPS          # never faster than the thread allows


def test_tips_hold(run):
    """while it stands up or lies down on its tips the tips stay where they are"""
    x = [p["tip"][0] - run[1].shake(i / FPS) for i, p in enumerate(run[2]) if p["way"] == 0 and p["arm"] > P.TOUCH + 0.05]; assert max(x) - min(x) < 0.05


def test_speed_never_jumps(run):
    k, c, _ = run; t = np.arange(0, c.END, 1 / 240); Q = [c.pose(q) for q in t]
    body = np.array([[*(P.turned(np.array([172.0, 0]), p["tilt"]) + [p["u"], p["z"]]), *(P.turned(np.array([0.0, 0]), p["tilt"]) + [p["u"], p["z"]]), *p["tip"]] for p in Q]); v = np.diff(body, axis=0) * 240; a = np.abs(np.diff(v, axis=0)).max(1)
    if k == "ea8_up": a = a[(t[2:] < c.FREE - 0.1) | (t[2:] > c.FREE + 0.1)]                    # there the nose falls onto the ground
    j = int(a.argmax()); assert a[j] < 16, (t[j], a[j])
    w = np.diff([p["turn"] for p in Q]) * 240; assert np.abs(np.diff(w)).max() < 0.12


def test_the_tail_goes_up(): t = P.pose(P.FULL, 0); assert t["tilt"] > 20 and P.stand(0, P.TOUCH)[3] > P.WEIGHT          # the tips are behind the middle of the weight
def test_out_begins_where_in_ended(): a, b = P.pose(P.FULL, P.WAY), P.pose(P.FULL, P.Out.LONGEST, True); assert all(abs(a[k] - b[k]) < 0.02 for k in ("u", "z", "tilt", "depth"))
