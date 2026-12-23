"""D69: what goes into the slots of the two one-way bearings fits every kind of slot they may have, also when it prints 0.2 mm too fat on each face,
and the backstop's path carries the drawn springs."""
import os
import sys

import pytest

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]

from test_stage_parts import _P                             # noqa: E402
from cad.lib import bearings as BR, prim, tf                # noqa: E402

P = _P()


def _fat(poly, e=BR.PRINT_ERR):
    return poly.offset(e)


@pytest.mark.parametrize("slot", (0, 1))
def test_fat_nose_fits_its_slot_only(slot):
    """The section of a key printed 0.2 too fat goes into the slot it is made for, pushed back by what the pocket's ridges give way."""
    import launch_d54 as D
    fat = _fat(BR.csk20_key(slot == 0).slice(7.0)).translate((BR.KEY_BACK - BR.PRINT_ERR - 0.05, 0.0))
    steel = D.sprag_solid(P, slot).slice(7.0)
    assert (fat ^ steel).area() < 1e-6
    if slot == 1:                                            # the wide nose does not go into the narrow slot: it cannot be put in wrong
        assert (BR.csk20_key(False).slice(7.0) ^ D.sprag_solid(P, 0).slice(7.0)).area() > 2.0


@pytest.mark.parametrize("slot", BR.CSK20_ISLOTS)
def test_fat_rib_fits_the_bore(slot):
    import launch_d54 as D
    w, d = slot
    ring = prim.tube(15.0, 10.0, 14.0) - prim.box(5.0, 10.0 + d, -w / 2, w / 2, -1.0, 15.0)
    for s, y in ((D.sleeve_solid(P), D.SPR1_Y), (D.gear_stub_solid(P), D.SPR2_Y)):
        sec = s.slice(sum(y) / 2)
        rib = sec ^ prim.box(8.0, 13.0, -4.0, 4.0, 0.0, 1.0).slice(0.5)
        fat = _fat(rib) ^ prim.box(10.02, 14.0, -5.0, 5.0, 0.0, 1.0).slice(0.5)
        assert (fat ^ ring.slice(7.0)).area() < 0.02         # nothing but the sliver where the bore is round


def test_key_goes_in_from_inside_and_the_bearing_keeps_it():
    import launch_d54 as D
    for g, y in ((D.big_gear_solid(P), D.SPR2_Y), (D.drive_gear_solid(P), D.SPR1_Y)):
        for slot in (0, 1):
            k = D.bearing_key_solid(P, slot == 0).translate((0, 0, y[1] - 0.3 - BR.KEY_L))
            b = D.sprag_solid(P, slot).translate((0, 0, y[0]))
            assert (k ^ b).volume() < 1e-6 and (g ^ b).volume() < 1e-3
            assert 0.2 < (k ^ g).volume() < 2.0                                     # only the two ridges
            assert all((k.translate((-t, 0, 0)) ^ g).volume() < 1e-3 for t in (1.0, 2.0, 4.0, 8.0))     # radially in and out
            assert (k.translate((0, 0, -1.5)) ^ g).volume() > 5.0                   # it cannot walk out along the axle
            assert (k.translate((-2.0, 0, 0)) ^ b).volume() > 1.0                   # nor inwards while the bearing is there
            for sg in (1, -1):                                                      # it stops the ring within 1.2 degrees
                assert (k.rotate((0, 0, sg * 1.2)) ^ b).volume() > 1e-3


def test_backstop_holds():
    from physics import backstop as B
    r = B.rows(P)
    assert len(r) == 17
    for q in r:
        assert q["sf"] >= B.MIN_SF and q["careful"] >= B.MIN_CAREFUL and q["sf_hour"] >= 1.0, q


def test_key_and_rings_print_without_support():
    from cad.parts import coupon_base as C
    from tools import stage_kit as K
    for nm, s in (("key", C.key_solid()), ("rings", C.seats_solid()), ("stub", C.stub_solid())):
        assert not K.print_checks(K.Item(nm, s, tf.I4))["fails"], nm
