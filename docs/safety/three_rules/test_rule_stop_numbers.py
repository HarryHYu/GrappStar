"""One rule on every paper: the stop numbers. The places stand in rules.py."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _one as O


def test_all_places_say_the_same():
    O.check("stops")


def test_it_notices_every_place(monkeypatch):
    O.notices("stops", monkeypatch)


def test_it_notices_the_old_words(monkeypatch):
    monkeypatch.setitem(O.C._seen, O.C.THIN, O.C.text(O.C.THIN) + " Never push harder than 2 kg.")
    assert O.C.wrong("stops")
