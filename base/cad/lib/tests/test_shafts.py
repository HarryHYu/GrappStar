"""Tests for cad.lib.shafts: valid solids, keyed and D fits, torque helper."""
import math
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))

import manifold3d as m3
import pytest

from cad.lib import shafts as S, bearings as B, fits, prim, tf


def ok(s):
    assert s.status() == m3.Error.NoError
    assert s.volume() > 0
    assert prim.shells(s) == 1


@pytest.mark.parametrize("s", [
    lambda: S.keyed_shaft(40),
    lambda: S.keyed_shaft(40, end_lo=(8, 9), end_hi=[(12, 3), (8, 9)]),
    lambda: S.keyed_bore(15),
    lambda: S.d_shaft(20, 5, 0.5), lambda: S.d_bore(10, 5, 0.5),
    lambda: S.journal_608(), lambda: S.journal(12, 10),
    lambda: S.hex_shaft(20, 8), lambda: S.hex_bore(10, 8),
])
def test_valid(s):
    ok(s())


def test_key_dims():
    lo, hi = prim.bbox(S.keyed_shaft(30))
    assert abs(hi[0] - (10 + S.KEY20_H)) < 1e-6
    assert abs(hi[1] - (20 - S.SHAFT_PRINT_UNDERSIZE) / 2) < 0.01
    lo, hi = prim.bbox(S.keyed_shaft(30, fit=0))
    assert abs(hi[1] - 10) < 0.01 and abs(hi[0] - (10 + S.KEY20_H)) < 1e-6


def test_keyed_fit():
    host = prim.cbox(50, 50, 10, z=-10) - S.keyed_bore(10)
    sh = S.keyed_shaft(30).translate((0, 0, -25))
    assert (host ^ sh).volume() < 1e-9
    assert (host ^ prim.place(sh, tf.Rz(3))).volume() > 1.0
    assert (host ^ prim.place(sh, tf.Rz(-3))).volume() > 1.0


def test_keyed_shaft_in_csk20_inner():
    sh = S.keyed_shaft(30).translate((0, 0, -22))
    brg = B.bearing_csk20()
    assert (brg ^ sh).volume() < 1e-6     # body printed 0.1 under: clear, key free in the keyway
    assert (brg ^ prim.place(sh, tf.Rz(3))).volume() > 2.0


def test_journal_in_608():
    sh = S.keyed_shaft(30, end_lo=(8, 9)).translate((0, 0, 0.5))
    assert (B.bearing_608() ^ sh).volume() < 1e-6  # journal 7.9: clear of the race
    assert S.SHAFT_PRINT_UNDERSIZE == 0.1
    lo, hi = prim.bbox(S.keyed_shaft(30, end_lo=(8, 9)) ^ prim.cyl(10, 8, z=-9))
    assert abs(hi[1] - 3.95) < 0.01


def test_d_and_hex_fit():
    """Goes in without touching, turns freely only through the play of the fit table (SLIDE and RUN a side), then the hub is held. D53 opened
    the fits on purpose after the first real print, so the angle where the hub is held follows from cad.lib.fits. It must stay under 10 degrees."""
    d_free = math.acos((2.5 - 0.5) / 2.5) - math.acos((2.5 - 0.5 + fits.HOLE_SLIDE / 2) / 2.5)          # the corner of the flat meets the flat
    hex_free = math.pi / 6 - math.acos((8 + fits.SHAFT_IN_BORE) / 2 / (8 / math.sqrt(3)))               # the shaft's edge meets the flat
    for bore, sh, free in [(S.d_bore(10, 5, 0.5), S.d_shaft(20, 5, 0.5), d_free), (S.hex_bore(10, 8), S.hex_shaft(20, 8), hex_free)]:
        host = prim.cbox(20, 20, 10, z=-10) - bore
        sh = sh.translate((0, 0, -15))
        free = math.degrees(free)
        assert 0 < free < 10
        for a in (0.0, free - 0.5, 0.5 - free):
            assert (host ^ prim.place(sh, tf.Rz(a))).volume() < 1e-9, a
        for a in (10.0, -10.0):
            assert (host ^ prim.place(sh, tf.Rz(a))).volume() > 1e-3, a                                  # touches within 10 degrees
        for a in (free + 5.0, -free - 5.0):
            assert (host ^ prim.place(sh, tf.Rz(a))).volume() > 0.05, a                                  # and is held firmly 5 degrees on


def test_torque():
    assert 12.0 < S.shaft_torque_capacity(20) < 13.0
    assert S.shaft_torque_capacity(20, d_in=8) < S.shaft_torque_capacity(20)
    assert 3 < S.key_torque_capacity(20, 14) < 10
