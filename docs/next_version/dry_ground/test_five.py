"""The dry ground rule must stand in the same words in all five places. Nothing here was measured: it only compares texts and door sums."""
import os, sys
import pytest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_five as C
C.RT = os.path.join(HERE, "../../..")  # not the folder that was given to pytest


def test_all_five_say_the_same():
    m = C.missing()
    assert not m, "\n".join(m)


@pytest.mark.parametrize("place", list(C.PLACES))
def test_it_notices_a_changed_word(monkeypatch, place):
    get, words = C.PLACES[place]
    changed = C.flat(get()).replace("one can, two evenings", "one can, one evening")
    monkeypatch.setitem(C.PLACES, place, (lambda: changed, words))
    assert any(m.startswith(place) for m in C.missing())
