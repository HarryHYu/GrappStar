"""Can the finger of the key be thicker? Room in the final body, cover and sockets (kedge/out39).  /tmp/v2/bin/python key_repair.py > out/key_repair.txt"""
import key as K, numpy as np
o = (K.part("frame") + K.part("tail_plate") + K.socket(2) + K.socket(3)) ^ K.box(140, 175, -20, 20, -24, 2)
for y0 in (8.35, 7.9, 7.6, 7.3, 7.1):
    for y1 in (9.55, 9.9, 10.3):
        f = K.KEY + K.box(150.9, 157.6, y0, y1, -15.9, -12.95); v = max((f.translate((float(d), 0, 0)) ^ o).volume() for d in np.arange(0, 12, .5)); c = y1-y0
        print(f"finger y {y0:.2f} to {y1:.2f}, {c:.2f} thick: overlap on its way {v:.2f} mm3, least air {(f.min_gap(o, 1.0)):.2f} mm, breaks at {50*2.95*c*c/6/7:.0f} N sideways")
print("\nthicker only at the root, from x0 to the plate:")
for x0 in (152.5, 153.5, 154.5, 155.5, 156.5, 157.05):
    for y0 in (7.1, 7.6, 8.0):
        f = K.KEY + K.box(x0, 157.6, y0, 9.55, -15.9, -12.95); v = max((f.translate((float(d), 0, 0)) ^ o).volume() for d in np.arange(0, 12, .5)); print(f"   x0 {x0:.2f}, y0 {y0:.2f}: overlap {v:.2f}, air {f.min_gap(o, 1.0):.2f}")
