#!/usr/bin/env python3
"""Numbers of ../DRILL_CHECK.md: how often the bench drill check (keys C, c) is right, in a MODEL of two motors on one sensor.
Assumed, not measured: one free motor 33 mA, blocked 350 mA at 8 V, 20 % between motors, battery 7.0 to 8.4 V, noise 2 mA.
"drift" = what changes between storing and checking (cold, grease, wear). python3 drill_check_model.py  (needs numpy)"""
import numpy as np

r, N, LO, HI = np.random.default_rng(1), 400000, 0.70, 1.5
for drift in (0.1, 0.2, 0.3):
    for vshare in (0, 1):                             # does free current follow the voltage: not at all / fully
        s = r.uniform(.8, 1.2, (N, 2))
        v0, v1 = r.uniform(7, 8.4, N), r.uniform(7, 8.4, N)
        free = lambda v: 33 * s * ((1 - vshare) + vshare * v / 8)[:, None]
        noise = lambda: r.normal(0, 2, N)
        good = (free(v0).sum(1) + noise()) / (v0 / 8)
        now = free(v1) * r.uniform(1 - drift, 1 + drift, (N, 1)) * r.uniform(.95, 1.05, (N, 2))
        ratio = lambda ma: (ma + noise()) / (v1 / 8) / good
        both, dead, block = ratio(now.sum(1)), ratio(now[:, 0]), ratio(now[:, 0] + 350 * s[:, 1] * v1 / 8)
        print(f"drift {drift:.0%}, follows voltage {vshare}: false {np.mean((both < LO) | (both > HI)):.2%}  "
              f"dead found {np.mean(dead < LO):.2%}  blocked found {np.mean(block > HI):.2%}")
