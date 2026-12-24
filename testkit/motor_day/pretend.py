"""Two pretended wiper motors for the rehearsal, as three phone photos each. NOTHING HERE IS THE STUDENT'S MOTOR.

    python3 pretend.py A OUTFOLDER        a motor that is not the one we guessed, but fits
    python3 pretend.py B OUTFOLDER        a motor that can not fit

Needs numpy, Pillow, OpenCV. The sizes have the names of MOTOR in base/spec/params.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "photo_sizes"))

# what base/spec/params.py guesses today (24 Dec 2026), written out: the rehearsal must not change when the guess does
GUESS = dict(rim_d=71.4, rim_dx=-2.8, rim_dy=-1.5, ears=[(-40.0, -3.1, 3.2), (23.1, -28.3, 3.2), (5.6, 34.8, 3.2)], wheel_d=55.0, wheel_below_rim=7.0, rim_in_d=66.6,
             pin_d=6.0, pin_below_rim=3.0, crank=True, crank_d=5.5, crank_r=13.7, crank_below_rim=-1.6, can_d=38.0, can_dir_deg=-117.1, can_offset=24.7, can_len=100.0)


def mirror(m):
    """the same motor made for the other side of the car"""
    return dict(m, ears=[(-x, y, d) for x, y, d in m["ears"]], rim_dx=-m["rim_dx"], can_dir_deg=180.0 - m["can_dir_deg"], can_offset=-m["can_offset"])


def motor_a():
    """white wheel 2 mm larger, its steel pin 3 mm longer, one screw hole 4 mm elsewhere, everything mirrored"""
    m = mirror(dict(GUESS, wheel_d=57.0, pin_below_rim=0.0))
    x, y, d = m["ears"][2]
    m["ears"][2] = (x - 4.0, y, d)
    return m


def motor_b():
    """the same outside, but thick walls: the opening is only 52 mm wide, with a white wheel of 44 mm in it"""
    return dict(GUESS, rim_in_d=52.0, wheel_d=44.0)


MOTORS = dict(A=motor_a, B=motor_b)
VIEWS = (("top", 3.0, 40.0, 0.0), ("left", 38.0, 184.0, 4.0), ("front", 41.0, 266.0, -3.0))      # name, tilt, leaning to, turned in the hand


def photos(which, out, dist=600.0, zoom=2, seed=24):
    """three .jpg as a phone gives them. Returns {photo: {part: true edge pixels}}"""
    import numpy as np
    import fake as F
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng([seed, ord(which)])
    P, _ = F.MP.pattern()
    dots, px = rng.normal(0, 0.05, P.shape), {}
    for i, (n, tilt, turn, roll) in enumerate(VIEWS):
        s = F.Shot((104 + rng.normal(0, 4), 100 + rng.normal(0, 4)), dist * rng.uniform(.97, 1.05), tilt, turn, zoom, k1=0.012, seed=seed * 10 + i, roll=roll)
        px[n] = F.motor_photo(os.path.join(out, n + ".jpg"), s, 0.998, dots, motor=F.lay(MOTORS[which]()), blur=1.3, noise=4.0, quality=86)
    return px


if __name__ == "__main__":
    photos(sys.argv[1], sys.argv[2])
    print("three pretended photos in", sys.argv[2])
