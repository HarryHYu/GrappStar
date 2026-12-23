"""Is the rule 'balance point at least 12 cm ahead of the rear axle' enough? Shot with 3 springs, level and nose 20 deg uphill, deck 15 cm up."""
import json, numpy as np, recoil_run as R
from model import *
ROWS = rows(); mb, cb, Ib = total(ROWS); L, info = [], {}
for wb in (250., 300., 350.):
    for mr in (3, 5, 10):
        for want in (90., 105., 120., 135.):
            m_ = mb + mr; xf = cb[0] - (want - wb + mr * wb / (2 * m_)) * m_ / mb; mx, my = xf - wb/2, (FP[2] + FP[3]) / 2; zg = DECK_BOT - 150.; s = np.array([wb + 60, 240., 80.]) / 1000
            Ir = mr / 12 * np.diag([s[1]**2 + s[2]**2, s[0]**2 + s[2]**2, s[0]**2 + s[1]**2]); m, c, I = total([("rover", mr, np.array([mx, my, zg + 100]), Ir * 1e6)] + ROWS); assert abs(c[0] - (xf - wb) - want) < .5
            W = [(xf - wb, my - 150, zg), (xf - wb, my + 150, zg), (xf, my - 150, zg), (xf, my + 150, zg)]
            for sl in (0, 20): i = f"wb{wb:.0f}_{mr}kg_{want:.0f}_slope{sl}"; L.append(R.case(i, m, c, I, W, 3, slope=sl)); info[i] = xf - FP[1]
r = R.run(L); json.dump({k: dict(front=info[k], **q) for k, q in r.items()}, open(H + "/rule12.json", "w"), indent=1)
for k, q in r.items():
    if "slope20" in k: print(f"{k:28s} front contact {info[k]:4.0f} ahead of the deck edge | nose up {q['nose_up']:5.2f} deg, front hops {max(q['hop_fr'], q['hop_fl']):5.1f} mm" + ("  FALLS BACK" if q['nose_up'] > 30 else "") + f" | level: up {r[k.replace('slope20','slope0')]['nose_up']:.2f}")
