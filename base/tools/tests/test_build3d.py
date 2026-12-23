"""The 3D building page (tools.build3d): every screw and every insert of the bill of materials appears as a new part, the lists at the start of
each chapter say the same numbers, and the motion of every new part ends in its place."""
import json
import os
import re
import subprocess
import sys

import pytest

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

STAGE = dict(winch=3, launcher=4, motor=2, motorside=5)
# screws that the text names but the page does not draw: the second contact screw of each of the three levers and the third lever's own (4), the
# three inside the electronics box
NOT_DRAWN = dict(motorside=7)
# the four screws of the motor's drive disc: only when the wheel's second pin is loose, so not in the list at the start
ONLY_IF = dict(motor=4)


# in a program of its own: a program reads spec/params.py once and keeps it, and in a run of all tests the ones before this file have already read it
# for the archived launcher (without GRAPPSTAR_BUILD), which has no winch
MAKE = """
import json, sys
from tools import build3d
from tools.params import load_params
from cad.parts import hardware
P = load_params()
assert P.BUILD == "D51", P.BUILD
json.dump(dict(ch=build3d.build()[0]["ch"], bom=list(hardware.by_stage(P).items())), open(sys.argv[1], "w"))
"""


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    out = str(tmp_path_factory.mktemp("build3d") / "data.json")
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", MAKE, out], cwd=BASE, env=dict(os.environ, GRAPPSTAR_BUILD="D51"), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-3000:]
    return json.load(open(out))


@pytest.fixture(scope="module")
def data(made):
    return dict(ch=made["ch"])


@pytest.fixture(scope="module")
def bom(made):
    return dict(made["bom"])


def new(ch):                                       # once each: a finished group (the drills, the launcher) comes in a second time as a whole
    ids = {i for s in ch["steps"] for g in s.get("new", []) for i in g["i"]}
    return {i.split(":", 1)[1] if i[:2] in ("d:", "w:") else i for i in ids}


def kinds(ids):
    return sum(t.startswith(("s:", "screw")) for t in ids), sum(t.startswith(("i:", "insert")) for t in ids)


def need(ch, word):
    m = re.search(r"(\d+) " + word, " ".join(ch["need"]))
    return int(m.group(1)) if m else 0


def test_launcher_screws_and_inserts(data, bom):
    before = set()                                 # the winch comes back in the launcher's chapter as a finished group, the motor in the next one
    for ch in data["ch"]:
        if ch["id"] in STAGE:
            want = bom[STAGE[ch["id"]]]
            screws = want["screws"] - ONLY_IF.get(ch["id"], 0)
            assert kinds(new(ch) - before) == (screws - NOT_DRAWN.get(ch["id"], 0), want["inserts"]), ch["id"]
            before |= new(ch)
            assert need(ch, "screws? M3 x 8") == screws, ch["id"]
            assert need(ch, "brass inserts?") == want["inserts"], ch["id"]


def test_dart_list(data):
    ch = next(c for c in data["ch"] if c["id"] == "dart")
    assert (need(ch, "screws M3 x 8"), need(ch, "brass inserts")) == (5, 7)
    assert kinds(new(ch)) == (5, 5)                # the other two sit unseen on the drill motors' threads (step "The drills, on the table")


def test_steps_are_complete(data):
    for ch in data["ch"]:
        for s in ch["steps"]:
            assert s["t"] and s["x"], (ch["id"], s)
            for g in s.get("new", []):
                assert g["i"] and g["p"][-1] == [0, 0, 0], (ch["id"], s["t"])
            text = s["t"] + s["x"]
            assert "\u2014" not in text and "\u2013" not in text, s["t"]                # no long dashes in texts for people
