"""The shot with the launcher moved back on the rover (front wheels touch 90 mm ahead of the deck's front edge): does it tip backward?"""
import json, numpy as np, inspect, recoil_run as R
from model import *
def rover(mr, wb, front, tr=300., H=150., hr=100.):
    xf = FP[1] + front; mx, my = xf - wb/2, (FP[2] + FP[3]) / 2; zg = DECK_BOT - H; cr = np.array([mx, my, zg + hr]); s = np.array([wb + 60, tr - 60, 80.]) / 1000
    Ir = mr / 12 * np.diag([s[1]**2 + s[2]**2, s[0]**2 + s[2]**2, s[0]**2 + s[1]**2])
    return total([("rover", mr, cr, Ir * 1e6)] + rows()), [(mx - wb/2, my - tr/2, zg), (mx - wb/2, my + tr/2, zg), (mx + wb/2, my - tr/2, zg), (mx + wb/2, my + tr/2, zg)]
L, info = [], {}
for wb in (200., 250., 300.):
    for mr in (3, 5, 10):
        (m, c, I), W = rover(mr, wb, 90.)
        for sl in (0, 20):
            for k in (1, 3): i = f"wb{wb:.0f}_{mr}kg_{k}spr_slope{sl}"; L.append(R.case(i, m, c, I, W, k, slope=sl)); info[i] = c[0] - W[0][0]
r = R.run(L)
for k, q in r.items(): print(f"{k:28s} centre {info[k]:4.0f} mm ahead of the rear wheels | hop front {q['hop_fr']:5.1f} {q['hop_fl']:5.1f} rear {q['hop_rr']:4.1f} | back {q['back']:5.1f} | nose up {q['nose_up']:5.2f} deg")
json.dump(r, open(H + "/recoil_back.json", "w"), indent=1)
