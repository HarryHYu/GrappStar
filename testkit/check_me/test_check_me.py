import random

import check as C
import sim


def test_honest_tables_are_rarely_asked_about():
    for k in sim.KINDS:
        assert sum(bool(C.check(t)[2]) for t in sim.tables(k, None, .15)) < 5, k


def test_typing_slips_are_found():
    for k in sim.KINDS:
        for how in ("ten", "unit"):
            assert all(C.check(t)[2] for t in sim.tables(k, how, .15)), (k, how)


def test_fresh_tables_too():
    for k in sim.KINDS:
        head_rows = (sim.make(k, random.Random(f"{k} {s} fresh"), .15) for s in range(300))
        assert sum(bool(C.check(sim.table(h, r))[2]) for h, r, _ in head_rows) < 15, k


def test_never_accuses():
    words = " ".join(C.report(t) for k in sim.KINDS for how in (None, "ten", "unit", "swapv", "swapl") for t in sim.tables(k, how, .25, 10)).lower()
    assert not any(w in words for w in ("cheat", "fake", "faked", "lie", "invented", "fraud", "wrong"))


def test_the_hour_page_table_is_quiet():
    t = "try,hole,h_cm,car_g,balance_cm,pull_g,note\n" + "".join(
        f"{i + 1},{h},{3 if h == 'low' else 12},300,,{g},{'axles 12 cm apart' if not i else ''}\n"
        for i, (h, g) in enumerate(zip("low high low high high low high high low low".split(), [640, 170, 610, 182, 158, 655, 166, 175, 590, 625])))
    assert C.check(t)[2] == []
