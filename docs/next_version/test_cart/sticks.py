"""Sticks for turning the wheels by hand: do they clear everything from 10 to 2 o'clock, and does the spoke hold?  python sticks.py"""
from cart import *
fixed = add(deck(), *[put_axle(a, b) for a in (-1, 1) for b in (-1, 1)]); worst = 0; low = 99
for thick in (8., 10., 12.):
    for ang in range(-60, 61, 10):
        for sx in (-1, 1):
            for sy in (-1, 1):
                y0 = sy*(HALF+.8+HUBH); s = box(10.5, 10.5+thick, *sorted((y0+sy*.2, y0+sy*(thick+.2))), -40, 280); s.apply_transform(trimesh.transformations.rotation_matrix(math.radians(ang), [0, 1, 0])); s.apply_translation((sx*XA, 0, R)); worst = max(worst, both(s, fixed)); low = min(low, s.bounds[0][2])
o = f"sticks 8 to 12 mm thick, 32 cm long, 28 cm above the axle, on the outer face beside the axle's head, 10 to 2 o'clock: overlap with deck and axles {worst:.2f} mm3; lowest point {low:.0f} mm above the bottom of the wheel\n"
M = 600.; o += f"0.6 N m on one wheel: a thin spoke alone {M/(9*4.6**2/6):.0f} MPa of 50, the thick spoke with the pin hole {M/(WW*9**2/6):.1f} MPa\n"
print(o); open(HERE+"/sticks.txt", "w").write(o)
