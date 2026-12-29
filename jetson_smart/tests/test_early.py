import numpy as np

from smart_rover.camera_motion import Motion
from smart_rover.early import DigInWatch, EarlyConfig
from smart_rover.sim import early_trials as E


def drive(w, way, v=.2, hz=10, wheel=False, noise=.05, seed=0):
    """way: function of time, the part of the ordered way that the rover really comes"""
    r, out = np.random.default_rng(seed), []
    for i in range(int(20 * hz)):
        t = i / hz
        m = Motion(v * (way(t) + r.normal(0, noise)), 0.0, sigma_v=.01, ok=True)
        out.append((t, w.update(t, v, 0.0, m, *((v, 0.0) if wheel else ())).warn))
    return [t for t, x in out if x]


def test_slow_digging_in_is_seen_in_time():
    for wheel in (False, True):
        t = drive(DigInWatch(), lambda t: .8 * (1 - np.clip((t - 8) / 6, 0, 1)), wheel=wheel)
        assert t and 8 < t[0] < 12                                # the stop comes at 14 s


def test_grass_that_always_slips_is_no_alarm():
    for keeps in (1.0, .7, .5, 3.6):                              # 3.6: wheel speed in wrong units, as in a real recording
        assert not drive(DigInWatch(), lambda t: keeps)


def test_a_short_slip_is_no_alarm():
    assert not drive(DigInWatch(), lambda t: .8 * (.7 if 9 < t < 10 else 1))


def test_it_goes_off_when_the_rover_comes_again():
    w = DigInWatch()
    t = drive(w, lambda t: .15 if 8 < t < 10 else .9)
    assert t and not w.warn and t[-1] < 12


def test_a_new_push_after_being_stuck_is_not_digging_in():
    t = drive(DigInWatch(), lambda t: .9 if t < 7 else 0 if t < 12 else .5)
    assert t and max(t) < 12


def test_new_order_blind_and_standing():
    w, ok = DigInWatch(), Motion(.2, 0, sigma_v=.01, ok=True)
    for i in range(60):
        w.update(i / 10, .2, 0, ok)
    assert not w.update(6.0, .4, 0, ok).warn                      # faster order, the rover is still slow
    assert not w.update(6.1, 0, 0, Motion(0, 0, ok=True)).warn
    assert not w.update(6.2, .2, 0, None).warn


def test_no_false_alarm_on_the_real_drives():
    for alone in (False, True):
        for which in (E.TUNE, E.TEST):
            f = E.false_alarms(which, alone, EarlyConfig())
            assert sum(x["false"] for x in f.values()) == 0
        d = E.lead(E.TEST, alone, EarlyConfig(), 150, 10000)
        slow = d["4 to 8 s"]
        assert slow["warned before the stop"] >= .9 * slow["runs"] and slow["seconds before the stop, median"] >= 2
        assert d["runs with a warning before the digging began"] <= 2


def test_it_only_warns():
    e = DigInWatch().update(0, .2, 0, None)
    assert set(vars(e)) == {"warn", "lost", "why"}


def test_it_remembers_what_is_usual_after_a_new_speed():
    """found on real slipping wheels: after each change of speed it knew nothing for seconds, and just then the wheels dug in"""
    def run(memory):
        r, w, out = np.random.default_rng(3), DigInWatch(EarlyConfig(memory_s=memory)), []
        for i in range(230):
            t = i / 10
            v = .2 if t < 8 else 0.0 if t < 19 else .1                           # drives, stands 11 s, goes on more slowly, digs in after 1.5 s
            lost = float(np.clip((t - 20.5) / 1.5, 0, 1))
            if w.update(t, v, 0.0, Motion(v * (1 - lost) * (1 + .1 * r.normal()) + .003 * r.normal(), sigma_v=.01, ok=True)).warn:
                out.append(t)
        return out
    assert run(30.0) and 20.5 < run(30.0)[0] < 22.0
    assert not run(0.0)


def test_half_of_the_wheels_way_lost_is_seen_even_while_the_speed_keeps_changing():
    """the floor under the rest (EarlyConfig.half), only with a MEASURED wheel speed: on real wheels the speed jumps all the time"""
    def run(cfg, measured, keeps=.35):
        w, out = DigInWatch(cfg), []
        for i in range(200):
            t = i / 10
            v = .2 if t < 10 or int(t * 2) % 2 else .3                   # from 10 s on a new speed every half second
            way = .9 if t < 10 else keeps
            if w.update(t, v, 0.0, Motion(v * way, sigma_v=.01, ok=True), *((v, 0.0) if measured else ())).warn:
                out.append(t)
        return out
    on = EarlyConfig(half=.5)
    assert 10 < run(on, True)[0] < 11.5
    assert not run(EarlyConfig(), True)                                  # off unless asked for
    assert not run(on, False)                                            # only the order known: the floor is not used
    assert not run(on, True, keeps=.6)                                   # less than half lost
