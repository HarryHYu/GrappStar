"""Small parts and marks of the test stages that a review once found wrong: the drill guide on the disc, the test arm on a shaft that
stops anywhere, the lines on the rail for the red bar, the check sheet's hole, the count of inserts."""
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]


def _P():
    """The D51 numbers, a copy of their own: spec.params is read once in a run, and the other test files need the archived one."""
    from tools.params import load_params
    old = os.environ.get("GRAPPSTAR_BUILD")
    os.environ["GRAPPSTAR_BUILD"] = "D51"
    kept = sys.modules.pop("spec.params", None)
    try:
        return load_params()
    finally:
        sys.modules.pop("spec.params", None)
        if kept is not None:
            sys.modules["spec.params"] = sys.modules["spec"].params = kept
        os.environ.pop("GRAPPSTAR_BUILD") if old is None else os.environ.update(GRAPPSTAR_BUILD=old)


def test_drill_guide_sits_on_the_disc():
    from cad.lib import prim, tf
    from cad.parts import motor as MO, rig as RG
    P = _P()
    z = MO.cfg(P)["z_disc"]
    disc, wheel = MO.disc_solid(P), MO.wheel_solid(P)
    for a in MO.SCREW_A:
        at = tf.mul(tf.Rz(a), tf.T(MO.SCREW_R, 0, z + RG.GUIDE_T), tf.Rx(180))          # head up here, it prints head down
        assert (prim.place(RG.drill_guide(), at) ^ disc).volume() < 0.01, a
        drill = prim.place(prim.cyl(1.25, RG.drill_mark(P)), at)                         # the tape touches the guide: the tip is 6 mm in the wheel
        lo, hi = prim.bbox(drill ^ wheel)
        assert abs((hi[2] - lo[2]) - RG.DRILL_DEEP) < 0.05, (a, lo, hi)
        assert (drill ^ disc).volume() < 0.01


def test_arm_goes_on_wherever_the_shaft_stops():
    from cad.lib import prim, tf
    from cad.parts import motor as MO, rig as RG
    arm, pins, shaft = RG.arm_solid(), MO.pins_solid(3), MO.shaft_solid(_P())
    for k in range(int(360 / RG.ARM_STEP)):
        a = prim.place(arm, tf.Rz(k * RG.ARM_STEP))
        assert (a ^ pins).volume() < 0.01 and (a ^ shaft).volume() < 0.01, k


def test_bar_fits_between_the_lines():
    from cad.lib import prim, tf
    from cad.parts import launch_d54 as D
    P = _P()
    n = D.L(P)
    fits_u, flies_u = D.bar_marks(P)
    yoke, bar, rail = D.yoke_solid(P), D.safety_bar_solid(P), D.rail_rear_solid(P)
    front = D.bar_in_front_window(P)
    assert (bar ^ rail).volume() < 0.01 and (front ^ rail).volume() < 0.01
    # the base stops a draw at 211 to 227 mm with 2 or 3 springs, at 171 to 198 with one (firmware/base/REPORT.md): one window is always free
    for lo, hi, b in ((211.0, 241.0, bar), (171.0, 241.0, front)):
        for i in range(8):
            u = n["u_c_home"] - lo - (min(hi, n["stroke"]) - lo) * i / 7
            assert (prim.place(yoke, tf.T(u, 0, 0)) ^ b).volume() < 0.01, (lo, i)
    for u in (fits_u, 0.5 * (fits_u + flies_u), flies_u):                               # the yoke's front edge is its u 0
        assert (prim.place(yoke, tf.T(u, 0, 0)) ^ bar).volume() < 0.01, u
    assert (prim.place(yoke, tf.T(fits_u + 3.0, 0, 0)) ^ bar).volume() > 10.0            # before the first line it does not go in
    assert abs((n["u_c_home"] - flies_u) - n["stroke"]) < 1e-6
    edge = yoke ^ prim.box(-1, 5, 28.5, 36, 60, 80)
    assert abs(prim.bbox(edge)[1][0]) < 0.01


def test_check_sheet_shows_the_wheel():
    from cad.parts import rig as RG
    P = _P()
    gap = RG.sheet_hole_r(P) - P.MOTOR["wheel_d"] / 2
    assert 0.7 <= gap <= 1.5


def test_inserts():
    from cad.parts import hardware as HW
    P = _P()
    assert HW.check(P) == []
    t = HW.totals(P)
    assert t["inserts_all_new"] == t["inserts"] + 7
    assert t["inserts_all_new"] + HW.DART_INSERTS + HW.DART_COUPON_INSERTS <= HW.HAVE_INSERTS
