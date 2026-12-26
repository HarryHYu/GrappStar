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


def test_never_under_the_ground_never_floating(run):
    for p in run[2]: assert abs(P.lowest(p)) < 1e-6


def test_arm_stays_out_of_the_soil(run):
    """the motor cup may press only the last 3 mm into the loose heap, as in kedge/soil/geom.json"""
    for p in run[2]:
        a = math.radians(p["slope"]); b = P._v("drill_leg_L")[:, [0, 2]]; z = (P.turned(P.AX, p["tilt"])[1] + p["z"]) + (-b[:, 0] * math.sin(a) + b[:, 1] * math.cos(a)); assert z.min() > -0.01


def test_tip_is_as_deep_as_it_is_screwed_in(run):
    """depth of the tip = sum of all small steps along the drill and the turning of the drill about its hole; and it is the depth of the drawing at the end of the way"""
    for p in run[2]:
        if p["way"] > 0: assert abs(p["depth"] - np.interp(p["way"], P._S, P._H)) < 0.02
        else: assert p["depth"] <= -P.under(max(p["slope"], 0.01)) + 0.02 or p["arm"] < P.TOUCH
    assert abs(P._H[-1] - 46.5) < 0.5


def test_no_step_without_turning(run):
    k, c, Q = run
    for a, b in zip(Q, Q[1:]):
        d, r = b["way"] - a["way"], b["turn"] - a["turn"]; assert d * (1 if k == "ea6_drill" else -1) >= -1e-9; assert abs(d) <= abs(r) * P.PITCH * 1.001 + 1e-9          # never faster than the thread allows


def test_hole_keeps_its_place():
    x = [q["tip"][0] - q["depth"] / math.tan(math.radians(q["slope"])) for q in (P.pose(P.FULL, P.WAY * k) for k in np.linspace(0.08, 1, 40))]; assert max(x) - min(x) < 0.7


def test_tips_and_nose_hold(run):
    """while it stands up or lies down on its tips the tips stay where they are"""
    x = [p["tip"][0] - run[1].shake(i / FPS) for i, p in enumerate(run[2]) if p["way"] == 0 and p["arm"] > P.TOUCH + 0.05]; assert max(x) - min(x) < 0.05


def test_speed_never_jumps(run):
    c = run[1]; t = np.arange(0, c.END, 1 / 240); Q = [c.pose(q) for q in t]
    body = np.array([[*(P.turned(np.array([172.0, 0]), p["tilt"]) + [p["u"], p["z"]]), *(P.turned(np.array([0.0, 0]), p["tilt"]) + [p["u"], p["z"]]), *p["tip"]] for p in Q]); v = np.diff(body, axis=0) * 240; a = np.abs(np.diff(v, axis=0)).max(1); k = int(a.argmax()); assert a[k] < 14, (t[k], a[k])          # mm/s from one 1/240 s to the next
    w = np.diff([p["turn"] for p in Q]) * 240; assert np.abs(np.diff(w)).max() < 0.12


def test_length_of_drilling(): c = P.In(); assert 9 <= c.STOP - c.SPIN <= 15 and c.base + 0.40 <= 1.0
def test_the_tail_goes_up(): t = P.pose(P.FULL, 0); assert t["tilt"] > 20 and P.stand(0, P.TOUCH)[3] > P.WEIGHT          # the tips are behind the middle of the weight
