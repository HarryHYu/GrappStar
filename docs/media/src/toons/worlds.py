"""Places that more than one helper films in. Do not change them: the pictures of two scenes have to fit together."""
from anim import *
import scenes as Q

ROVER = (-0.66, -0.003)                                             # the empty rover of the Moon scenes: middle at x = -0.66, deck about 0.139 high, wheels on the ground, front = +x
HAND = ((0.42, -2.30, 0.40), (0.05, 0, 0.36), 34)                      # camera at the end of mo4_empty = at the beginning of bu1_dart (place, looks at, lens)


def moon_day(rover=True, sun=5.6):
    """the Moon of mo1 to mo4 and of bu1 to bu3. Gives (field, floor): floor(x, y) = height of the ground, quick, single numbers or rows"""
    m = Q.Moon(5, tracks=((0.104, 0.030, 0.009, -0.45), (-0.104, 0.030, 0.009, -0.45)), craters=((2.2, 2.7, 0.75, 0.14), (0.3, 2.1, 0.4, 0.08), (0.95, -0.55, 0.14, 0.03))); m.build(); m.rocks()
    if rover: Q.rover0(*ROVER)
    Q.space(-66, 27, sun, (113, 9.0, 2.3)); return m, ground(m, -1.8, 1.8, -0.9, 0.9)
