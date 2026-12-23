"""tools/build_check.py on simple shapes: a check that cannot find a fault is worth nothing."""
import os

import numpy as np
import pytest

from cad.lib import prim
_OLD = os.environ.get("GRAPPSTAR_BUILD")
from tools import build_check as C                                     # noqa: E402  (its import asks for D51: taken back below, the other tests need the default)
if _OLD is None:
    os.environ.pop("GRAPPSTAR_BUILD", None)


@pytest.fixture(scope="module", autouse=True)
def d51():
    old = os.environ.get("GRAPPSTAR_BUILD"); os.environ["GRAPPSTAR_BUILD"] = "D51"
    yield
    os.environ.pop("GRAPPSTAR_BUILD") if old is None else os.environ.update(GRAPPSTAR_BUILD=old)


class Tiny:
    """Two parts, no rail."""
    def __init__(self, **solids):
        from cad.parts import launch_d54 as D
        self.D, self.sol, self.mat = D, dict(home=solids), {n: "PLA" for n in solids}

    def names(self, pats, no=()):
        return [n for n in self.sol["home"] if n in pats]


LEG = [((0, 0, 0), (0, 0, 1), 0.0, (0.0, 0.0, 40.0))]


def test_way_finds_a_lid_in_the_way():
    m = Tiny(pin=prim.cyl(5, 10), cup=prim.tube(9, 6, 20), lid=prim.cyl(9, 2, z=25))
    s = dict(st="home", new=[(["pin"], LEG)], dt=1.0)
    assert C.way(m, dict(s, there=["cup"]), 0)[0]
    ok, w = C.way(m, dict(s, there=["cup", "lid"]), 0)
    assert not ok and "pin hits lid" in w


def test_key_in_the_open_in_a_pipe_and_in_a_corner():
    m = Tiny(plate=prim.box(-40, 40, -40, 40, -5, 0), pipe=prim.tube(12, 9, 90), wall=prim.box(-40, 40, 4, 8, 0, 90))
    k = lambda *there: C.key(m, "home", list(there), (0.0, 0.0, 0.0), (0, 0, 1))
    assert k("plate")["long"][0] == 360 and k("plate")["short"][0] == 360
    assert max(v[0] for v in k("plate", "pipe").values()) == 0
    assert 150 <= k("plate", "wall")["long"][0] <= 220


def test_free_turn_goes_over_the_start():
    assert C._run([True] * 4 + [False] * 28 + [True] * 4) == 70
    assert C._run([False] * 36) == 0


def test_hold_two_loose_parts_are_a_third_hand():
    m = Tiny(top=prim.box(0, 50, 0, 50, 50, 55), a=prim.box(0, 10, 0, 10, 40, 49), b=prim.box(30, 40, 0, 10, 40, 49), leg=prim.box(0, 50, 60, 65, 0, 55))
    m.r = lambda *v: v
    s = dict(st="home", g=(0.0, 0.0, -1.0), held=["top", "leg"], there=["top", "leg"], floor=True, screws=[])
    assert not C.hold(m, dict(s, new=[(["a"], None), (["b"], None)]))[0]
    assert C.hold(m, dict(s, new=[(["a"], None)]))[0]


def test_tips():
    m = Tiny(foot=prim.box(0, 10, 0, 50, 0, 5), arm=prim.box(0, 100, 0, 50, 5, 10))
    assert C.tips(m, ["foot"], (0, 0, -1.0)) > 4.9
    assert C.tips(m, ["foot", "arm"], np.array((0, 0, -1.0))) < 0
