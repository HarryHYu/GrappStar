"""docs/report/free_with_programs/slip_back.py, the small module for a rover club: made up rovers, plain inputs."""
import math, os, sys
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "report", "free_with_programs"))
import cases as C
import slip_back as S


def words(o): return [w for _, w, _ in C.pieces(o)]


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("amps", [True, False])
def test_the_five_cases(seed, amps):
    o = {c: C.play(c, seed=seed, amps=amps) for c in C.NAMES}
    assert words(o[1]) == words(o[4]) == [S.GO]
    assert words(o[2])[:3] == [S.GO, S.STOP, S.CREEP] and "one rover length" in o[2][-1][1].why
    assert words(o[3]) == [S.GO, S.STOP, S.CREEP, S.STOP, S.CREEP, S.STOP, S.GIVE_UP] and o[3][-1][1].speed == 0
    assert 8 < next(t for t, a in o[5] if a.word == S.STOP) < 8.5              # the false alarm that we admit
    assert all(a.speed == 0 for x in o.values() for _, a in x if a.word in (S.STOP, S.GIVE_UP))
    assert all(-.05 <= a.speed < 0 for x in o.values() for _, a in x if a.word == S.CREEP)


def test_without_a_yes_it_never_goes_back():
    o = C.play(2, yes=False); assert S.CREEP not in words(o) and o[-1][1].word == S.STOP and "say yes" in o[-1][1].why


def test_nothing_measured_is_said_and_never_pushed_blind():
    s = S.SlipBack(); a = [s.update(i/10, .15, None) for i in range(60)][-1]; assert a.word == S.GO and "can not see" in a.why
    s = S.SlipBack(); v = 0.; o = []
    for i in range(300):                                                      # the measuring wheel breaks when it has stopped
        p, _ = C.part(3, i/10, v); a = s.update(i/10, .15, v*p/10 if not o or o[-1].word == S.GO else math.nan, None, True); v = a.speed; o.append(a)
    assert o[-1].word == S.GIVE_UP and not any(a.word == S.CREEP for a in o)


def test_stuck_from_the_start_is_found_too():
    s = S.SlipBack(); o = [s.update(i/10, .15, 0., None) for i in range(100)]; assert o[-1].word == S.STOP


def test_current_alone_is_no_alarm_and_a_steady_current_waits_for_the_slow_judge():
    s = S.SlipBack(); assert all(s.update(i/10, .15, .0135 if i else 0., 3. if i > 80 else 1.).word == S.GO for i in range(200))
    s = S.SlipBack(); o = [s.update(i/10, .15, .0135 if i < 80 else 0., 1.) for i in range(200)]; n = [a.word for a in o].index(S.STOP); assert 85 < n < 130


def test_a_person_stops_it_and_lets_it_go_on_and_the_clock_must_run():
    s = S.SlipBack(); s.update(0, .15, 0.); s.stop(); assert s.update(.1, .15, .015).word == S.GIVE_UP
    s.again(); assert s.update(.2, .15, .015).word == S.GO
    with pytest.raises(ValueError): s.update(.2, .15, .015)


def test_standing_still_on_purpose_is_no_alarm():
    s = S.SlipBack(); assert all(s.update(i/10, 0., 0., .1).word == S.GO for i in range(100))
