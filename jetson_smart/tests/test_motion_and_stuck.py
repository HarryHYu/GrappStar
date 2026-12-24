import numpy as np
import pytest

from smart_rover.camera_motion import Motion, MotionEye, rays, solve
from smart_rover.sim import stuck_trials
from smart_rover.sim.scene import Scene, rover_camera
from smart_rover.stuck import StuckJudge


@pytest.fixture(scope="module")
def yard():
    return Scene(5, "grass", stones=4), rover_camera(w=640, h=360)


def drive(yard, steps, dt=.1, **kw):
    s, cam = yard
    eye, out = MotionEye(cam), []
    for i, (y, yaw, pitch) in enumerate(steps):
        out.append(eye.update(s.view(cam, 0, y, yaw_deg=yaw, pitch_add=pitch, seed=i, **kw), i * dt))
    return out[1:]


def test_forward_speed(yard):
    m = drive(yard, [(.03 * i, 0, 0) for i in range(5)])
    assert all(q.ok for q in m)
    assert np.median([q.v for q in m]) == pytest.approx(.3, rel=.12)


def test_backward_and_standing(yard):
    assert np.median([q.v for q in drive(yard, [(-.02 * i, 0, 0) for i in range(4)])]) == pytest.approx(-.2, rel=.2)
    assert max(abs(q.v) for q in drive(yard, [(0, 0, 0)] * 4)) < .02


def test_turning_is_not_driving(yard):
    m = drive(yard, [(0, 2.0 * i, 0) for i in range(4)])
    assert np.degrees(np.median([q.yaw for q in m])) == pytest.approx(20, rel=.15)
    assert np.median([abs(q.v) for q in m]) < .05


def test_nodding_is_not_driving(yard):
    m = drive(yard, [(0, 0, .4 * i) for i in range(4)])
    assert np.degrees(np.median([q.pitch_rate for q in m])) == pytest.approx(4, rel=.2)
    assert np.median([abs(q.v) for q in m]) < .04


def test_blind_cases(yard):
    s, cam = yard
    eye, a = MotionEye(cam), s.view(cam)
    eye.update(a, 0)
    assert "frozen" in eye.update(a, .1).why
    assert not eye.update(None, .2).ok
    assert not eye.update(np.zeros_like(a), .3).ok
    assert not eye.update(a, 5).ok            # a gap


def feed(j, n, v, seen, wheel=True, w=0.0, t0=0.0, **kw):
    a = None
    for i in range(n):
        m = seen if isinstance(seen, Motion) or seen is None else Motion(seen, w, sigma_v=.02, ok=True)
        a = j.update(t0 + i / 10, v, w, v if wheel else None, w if wheel else None, m, **kw)
    return a


def test_stuck_and_free():
    j = StuckJudge()
    a = feed(j, 60, .3, 0.0)
    assert a.state == "stuck" and a.p > .95 and a.kind == "wheels spin"
    assert feed(j, 60, .3, .25, t0=6).state == "moving"


@pytest.mark.parametrize("slip", [0, .2, .4, .55])
def test_slip_on_grass_is_no_alarm(slip):
    a = feed(StuckJudge(), 200, .3, .3 * (1 - slip))
    assert a.state != "stuck" and a.p < .5


def test_turning_on_the_spot_is_no_alarm():
    j = StuckJudge()
    for i in range(150):
        a = j.update(i / 10, 0.0, 1.0, 0.0, 1.0, Motion(0.0, .45, sigma_v=.02, ok=True))
    assert a.state != "stuck"


def test_no_camera_says_so():
    a = feed(StuckJudge(), 100, .3, Motion(why="the picture is frozen"))
    assert a.state == "cannot tell" and "frozen" in a.why
    assert feed(StuckJudge(), 100, .3, None).state == "cannot tell"


def test_standing_still_on_purpose_and_slow_start():
    assert feed(StuckJudge(), 100, 0.0, 0.0).state == "standing"
    j = StuckJudge()                                   # real robots took up to 2 s to start (seen in the videos)
    for i in range(25):
        a = j.update(i / 10, .33, 0, 0.0, 0.0, Motion(0.0, sigma_v=.02, ok=True))
    assert a.state != "stuck"
    for i in range(25, 80):
        a = j.update(i / 10, .33, 0, 0.0, 0.0, Motion(0.0, sigma_v=.02, ok=True))
    assert a.state == "stuck" and a.kind == "wheels do not turn"


def test_wheels_do_something_else_than_the_command():
    """from a real video: the command says straight, the wheels turn on the spot, the camera agrees with the wheels"""
    j = StuckJudge()
    for i in range(80):
        a = j.update(i / 10, .32, 0.0, 0.0, .32, Motion(0.0, .32, sigma_v=.02, ok=True))
    assert a.state != "stuck"


def test_many_situations():
    o = stuck_trials.run(200, 70000)
    a, b = o["smart"]["found, camera working"].split(" of ")
    assert int(a) >= .97 * int(b)
    assert o["smart"]["moving trials with a false alarm"] <= 1


def test_far_trees_on_a_slope_are_not_ground():
    """the rover tilts, trees slip under the calculated horizon and stand still in the picture: they must not vote about the way"""
    cam = rover_camera(w=640, h=480)
    r = np.random.default_rng(3)
    R, C = cam.rotation(), np.array([0, 0, cam.height_m])
    def see(P, y):                                               # ground points (x right, y forward) from a camera y metres further on
        q = (np.c_[P, np.zeros(len(P))] - C - (0, y, 0)) @ R
        return np.c_[cam.fx * q[:, 0] / q[:, 2] + cam.cx, cam.fy * q[:, 1] / q[:, 2] + cam.cy]
    P = np.c_[r.uniform(-.4, .4, 4000), r.uniform(.05, 3, 4000)]
    a = see(P, 0)
    near = (a[:, 1] > 340) & (a[:, 1] < 470) & (a[:, 0] > 5) & (a[:, 0] < 635)
    P = P[near][:60]
    dz = rays(cam, np.c_[np.full(480, 320.0), np.arange(480.0)]) @ R[2]
    top = int(np.argmax(dz < -0.05))                             # first line that the program takes for ground
    assert len(P) == 60 and top < 280
    trees = np.c_[r.uniform(5, 635, 200), r.uniform(top, 310, 200)]
    A, B = np.r_[see(P, 0), trees], np.r_[see(P, .04), trees]
    old, new = solve(cam, A, B), solve(cam, A, B, low=320)
    assert abs(old[0][0]) < .01                                  # as it was: "we stand still"
    assert abs(new[0][0] - .04) < .004 and not new[2][60:].any()
