"""One rule on every paper: the cable plans. The places stand in rules.py."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _one as O


def test_all_places_say_the_same():
    O.check("cables")


def test_it_notices_every_place(monkeypatch):
    O.notices("cables", monkeypatch)


def test_it_notices_the_old_words(monkeypatch):
    monkeypatch.setitem(O.C._seen, O.C.THIN, O.C.text(O.C.THIN) + " Not where cables or pipes lie.")
    assert O.C.wrong("cables")
