import numpy as np

from smart_rover.sim.scene import rover_camera
from smart_rover.sim.slip_clips import Clip
from smart_rover.still import StillEye


def test_small_ways_are_seen():
    for cm in (0, 2, 4):
        c, e, r = Clip(cm + 3), StillEye(rover_camera(w=640, h=360)), np.random.default_rng(cm)
        e.remember([c.picture(1.0) for _ in range(3)])
        w = e.way([c.picture(1.0 - cm / 100, *r.normal(0, .8, 3)) for _ in range(3)])
        assert abs(-100 * w - cm) < .5


def test_dark_or_nothing_remembered():
    c, e = Clip(1), StillEye(rover_camera(w=640, h=360))
    assert e.way([c.picture(1.0)] * 3) is None
    e.remember([c.picture(1.0)] * 3)
    assert e.way([c.picture(1.0) // 30] * 3) is None
