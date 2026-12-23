import pytest

from smart_rover.pull import PullGuide, PullLook, Rover, tipping_pull
from smart_rover.sim.compare import one, smart
from smart_rover.sim.yard import Case, Yard


@pytest.mark.parametrize("kg,row", [(3, (14, 22, 30)), (5, (17, 27, 37)), (10, (26, 40, 54)), (15, (34, 53, 72))])
def test_tipping_like_rover_fit_5_1(kg, row):
    for wb, want in zip((.2, .3, .4), row):
        assert tipping_pull(Rover(kg, wb), 4.4) == pytest.approx(want, abs=1.1)


def test_tipping_on_slopes_and_while_falling():
    assert tipping_pull(Rover(5), 4, 20) == pytest.approx(38, abs=1.5)
    assert tipping_pull(Rover(5), 4, -20) == pytest.approx(12, abs=1.5)
    assert tipping_pull(Rover(5), 4, 0, 10) == pytest.approx(21, abs=1)
    assert tipping_pull(Rover(5), 4, 0, 20) == pytest.approx(14, abs=1)


def run(g, pull, line=lambda t: .001 * t, rover=lambda t: 0.0, pitch=lambda t: 0.0, moving=lambda t: False, T=60, **kw):
    a, seen = None, []
    for i in range(int(T * 10)):
        t = i / 10
        a = g.update(PullLook(t, pull(t, a), line(t), rover(t), pitch(t), moving(t), **kw))
        seen.append(a)
        if a.end:
            break
    return a, seen


def follow(t, a):
    return a.limit_n if a else 0.0


def test_pull_grows_in_small_steps_and_never_over_the_limits():
    for test, cap, top in ((30, None, 20), (None, None, 15), (100, None, 40), (100, 5, 5)):
        a, s = run(PullGuide(tip_test_n=test, program_cap_n=cap), follow)
        assert max(x.limit_n for x in s) <= top + .01
        d = [y.limit_n - x.limit_n for x, y in zip(s, s[1:])]
        assert max(d) <= 4.01


def test_without_a_tipping_test_never_over_15():
    for tilt in (None, 0.0):
        a, s = run(PullGuide(), follow, pitch=lambda t: tilt)
        assert max(x.limit_n for x in s) <= 15.01


def test_nose_goes_down_stops():
    a, _ = run(PullGuide(tip_test_n=60), follow, pitch=lambda t: 0 if t < 10 else -(t - 10) * 1.2)
    assert a.end and a.do == "stop" and "nose" in a.why


def test_anchor_slips_stops():
    a, _ = run(PullGuide(tip_test_n=60), follow, moving=lambda t: t > 8)
    assert a.end and "slips" in a.why
    # the dart is silent, but line comes in at a small pull and the rover stands
    a, _ = run(PullGuide(tip_test_n=60), lambda t, a: 6.5, line=lambda t: .05 * t)
    assert a.end and "slips" in a.why


def test_old_news_means_stop():
    g = PullGuide()
    assert g.update(PullLook(0, 5, 0, 0, 0, False, age_s=2)).do == "stop"
    assert g.update(PullLook(1, None, 0, 0, 0, False)).end


def test_wheels_only_ever_slow_or_off():
    for s in range(20):
        c = Case.make(s)
        assert smart(c).seconds <= 126
    a, seen = run(PullGuide(), follow)
    assert {x.wheels for x in seen} <= {"slow", "off"}


def test_the_yard_tips_and_drags():
    c = Case(1, Rover(5), slope=0, dart_m=4, hold_n=500, drag=.7, push=-.5, wheels=False)
    y = Yard(c)
    while y.step(True, False) and y.t < 60:
        pass
    assert y.out.nose and y.out.top_pull == pytest.approx(27, abs=2)
    y = Yard(Case(1, Rover(15), hold_n=8, drag=.5, wheels=False))
    while y.step(True, False) and y.t < 60:
        pass
    assert y.out.anchor_out and y.out.top_pull < 9


def test_200_situations_smart_is_not_worse():
    R = [one(s) for s in range(60000, 60200)]
    n = lambda w, k: sum(r[w][k] for r in R)                               # noqa: E731
    assert n("smart", "harm") < .5 * n("simple", "harm")
    assert n("smart", "free") >= n("simple", "free")
    assert n("smart", "lifted") <= n("simple", "lifted") + 2
    assert n("smart", "nose") == 0
