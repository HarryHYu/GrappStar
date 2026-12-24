import numpy as np
import pytest

from smart_rover import backout as B
from smart_rover import demo
from smart_rover.camera_motion import Motion
from smart_rover.sim.slip_clips import Clip


class World:
    """a rover that answers the motors: drives, digs in at t_dig, and comes out backwards or not"""

    def __init__(self, comes_out, seed=0, t_dig=6.0):
        self.out, self.r, self.t_dig, self.y = comes_out, np.random.default_rng(seed), t_dig, 0.0

    def speed(self, t, v):
        return v * .9 if t < self.t_dig or v < 0 and self.out else 0.0


def play(world, bo, seconds=30, order=.2, hz=10, blind_from=1e9, yes=lambda s: False):
    steps, v = [], 0.0
    for i in range(int(seconds * hz)):
        t = i / hz
        real = world.speed(t, v)
        shake = 0.0 if t < world.t_dig else .04 * np.sin(9 * t)
        m = Motion(real + shake + world.r.normal(0, .012), 0.0, sigma_v=.02, ok=t < blind_from)
        s = bo.update(t, order, 0.0, m, yes(steps[-1]) if steps else False)
        v = s.v
        steps.append((t, s))
    return steps


def first(steps, state):
    return next((t for t, s in steps if s.state == state), None)


@pytest.mark.parametrize("seed", range(5))
def test_wheels_off_at_once_then_back_and_free(seed):
    bo = B.BackOut(B.PretendMotors())
    st = play(World(True, seed), bo)
    t = first(st, B.STOPPED)
    assert 6 < t < 7.2
    assert all(s.v == 0 for u, s in st if t <= u < t + .95)              # it waits with the wheels off
    assert min(s.v for _, s in st) == -bo.rule.back_speed                # slowly
    end = st[-1][1]
    assert end.state == B.FREE and end.v == 0 and end.came_m >= .30 and end.bad == 0


@pytest.mark.parametrize("seed", range(5))
def test_two_pushes_for_nothing_then_off_for_good(seed):
    m = B.PretendMotors()
    st = play(World(False, seed), B.BackOut(m))
    end = st[-1][1]
    assert end.state == B.GAVE_UP and end.v == 0 and "Call a person" in end.say and end.pushes == end.bad == 2
    assert [v for v, _ in m.log] == [.2, 0.0, -.04, 0.0, -.04, 0.0]      # forward, off, push, off, push, off: nothing else
    rim = sum(-s.v * .1 for _, s in st if s.v < 0)
    assert .079 < rim < .09                                              # never more than two short pushes of 4 cm


def test_it_comes_a_little_then_sticks():
    class Half(World):
        def speed(self, t, v):
            return super().speed(t, v) if v >= 0 or self.y > -.12 else 0.0
    w = Half(True)
    bo = B.BackOut(B.PretendMotors())
    old = w.speed

    def speed(t, v):
        x = old(t, v)
        w.y += x * .1 if v < 0 else 0
        return x
    w.speed = speed
    end = play(w, bo)[-1][1]
    assert end.state == B.GAVE_UP and end.bad == 2 and .08 < end.came_m < .16 and end.pushes >= 4


def test_the_driver_cannot_drive_on_after_the_warning():
    st = play(World(False), B.BackOut(B.PretendMotors()), order=.2)
    t = first(st, B.STOPPED)
    assert not any(s.v > 0 for u, s in st if u >= t)


def test_blind_or_a_person_stops_it():
    st = play(World(True), B.BackOut(B.PretendMotors()), blind_from=7.0)
    assert st[-1][1].state == B.GAVE_UP and "can't see" in st[-1][1].say and st[-1][1].v == 0
    bo = B.BackOut(B.PretendMotors())
    play(World(True), bo, seconds=8.2)
    assert bo.state == B.BACK
    bo.stop()
    assert bo.motors.v == 0 and bo.update(8.3, .2, 0, Motion(ok=True)).v == 0


def test_real_motors_need_a_yes_before_backing():
    class Real(B.PretendMotors):
        real = True
    st = play(World(True), B.BackOut(Real()), seconds=15)
    assert st[-1][1].state == B.ASK and st[-1][1].v == 0 and "behind" in st[-1][1].say
    st = play(World(True), B.BackOut(Real()), yes=lambda q: q[0] > 9)
    assert not any(s.v < 0 for u, s in st if u < 9) and st[-1][1].state == B.FREE


def test_it_goes_back_along_the_same_curve():
    bo = B.BackOut(B.PretendMotors())
    for i in range(60):
        bo.update(i / 10, .2, .1, Motion(.2, .1, sigma_v=.02, ok=True))
    for i in range(60, 95):
        s = bo.update(i / 10, .2, .1, Motion(0, 0, sigma_v=.02, ok=True))
        if s.state == B.BACK:
            break
    assert s.state == B.BACK
    s = bo.update(i / 10 + .1, .2, .1, Motion(0, 0, sigma_v=.02, ok=True))
    assert s.v == -.04 and s.w == pytest.approx(-.02)


def test_another_rule_can_be_put_in():
    class Rocking(B.Rule):
        def speed(self, seconds):
            return .03 if seconds % 1 < .5 else 0.0
    st = play(World(False), B.BackOut(B.PretendMotors(), Rocking(bad_pushes=3)), seconds=40)
    assert {round(s.v, 2) for _, s in st} == {.2, 0.0, -.03} and st[-1][1].pushes == 3 and st[-1][1].state == B.GAVE_UP


@pytest.mark.parametrize("pull_back,end", [(True, "FREE"), (False, "GIVE UP")])
def test_the_show_on_the_table(pull_back, end):
    """pictures, not numbers: push, shake on the spot, then pull back or not"""
    c, d, y, r, words, off = Clip(3), demo.Rescue(.415, 10), 0.0, np.random.default_rng(2), [], None
    for i in range(230):
        t = i / 10
        y += .012 if t < 6 else 0
        if pull_back and d.word == "BACKING OFF":
            y -= .006
        sh = .5 if t >= 6 else .05
        out = d.step(c.picture(y, *r.normal(0, sh, 3)), t)
        words.append(d.word)
        if off is None and d.motors.words == "MOTORS OFF":
            off = t
        if d.word == end:
            break
    assert out.shape == (demo.H, demo.W, 3)
    order = [w for i, w in enumerate(words) if i == 0 or words[i - 1] != w]
    assert order[-4:] == ["MOVING", "DIGGING IN", "BACKING OFF", end], order
    assert 6 < off < 7.6 and d.motors.v == 0
    d.key("again")
    assert d.word == "PUSH ME"


def blind_push(good, eye=False, real=False, yes=lambda t: False):
    """drives 6 s, then the ground stands still until the wheels go off; from there good(seconds since the stop) says if the camera sees"""
    class Eye:
        def remember(self, p):
            self.p = p

        def way(self, p):
            return None if not self.p else 0.0

    class M(B.PretendMotors):
        pass
    M.real = real
    m, off = M(), None
    bo = B.BackOut(m, eye=Eye() if eye else None)
    for i in range(200):
        t = i / 10
        ok = off is None or good(t - off)
        s = bo.update(t, .2, 0.0, Motion(.2 if t < 6 else 0.0, sigma_v=.02, ok=ok), yes(t))
        off = t if off is None and s.state == B.STOPPED else off
    return s, m


@pytest.mark.parametrize("name,good,kw", [
    ("blind from the stop on", lambda s: False, {}),
    ("only one look, then blind", lambda s: s <= .1, {}),
    ("blind in the moment of the push", lambda s: s < .8, {}),
    ("a person says yes, but the camera is covered", lambda s: s < 2, dict(real=True, yes=lambda t: t > 9.5)),
    ("still pictures wanted, none came", lambda s: True, dict(eye=True))])
def test_no_push_while_nothing_measures_the_way(name, good, kw):
    s, m = blind_push(good, **kw)
    assert min(v for v, _ in m.log) == 0.0, (name, m.log)                 # never backwards, not even once
    assert s.v == 0 and s.state == B.GAVE_UP and "can't see" in s.say


def test_a_short_blind_moment_only_makes_it_wait():
    s, m = blind_push(lambda s: not .7 < s < 1.3)
    assert s.state == B.GAVE_UP and s.pushes == 2 and "Call a person" in s.say
