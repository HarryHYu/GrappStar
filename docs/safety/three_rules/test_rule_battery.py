"""One rule on every paper: a battery that swells, hisses, smells or smokes. The places stand in rules.py."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _one as O


def test_all_places_say_the_same():
    O.check("battery")


def test_it_notices_every_place(monkeypatch):
    O.notices("battery", monkeypatch)


def test_it_notices_the_old_words(monkeypatch):
    monkeypatch.setitem(O.C._seen, O.C.THIN, O.C.text(O.C.THIN) + " Warm, a dent, a smell: thick glove.")
    assert O.C.wrong("battery")
