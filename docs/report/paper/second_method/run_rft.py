"""Runs method (a) for the report: rft_hold.csv, rft_drill.csv"""
import csv, sys; from rft import *
KS = dict(sand=(.17, .30, .55), sticky=(.17, .25, .35)); B, H = drill("thread"), drill("hull"); part = sys.argv[1]
if part == "hold":
    w = csv.writer(open("rft_hold.csv", "w")); w.writerow("soil,c_kPa,phi_deg,gamma_kN_m3,rope_deg,scale,hold_N_soil_filled_thread,way".split(","))
    for nm, so in SOILS.items():
        for k in (*KS["sand" if so["c"] < 500 else "sticky"], 1.0):
            for a in (0, 6, 15, 30):
                if k not in (KS["sand"][1], KS["sticky"][1]) and a != 6: continue
                q = hold(H, dict(so, k=k), a, full=True); w.writerow([nm, so["c"] / 1e3, so["phi"], round(so["rho"] * g / 1e3, 2), a, k, round(q[0], 2), q[1]]); print(nm, k, a, q, flush=True)
else:
    w = csv.writer(open("rft_drill.csv", "w")); w.writerow("soil,hardness_MPa,push_N,angle_deg,scale,thread_grips_mm_along_drill,stopped_by,torque_Nm".split(","))
    P = lambda so: float(stress(np.array([[0, 0, -1.]]), np.array([[0, 0, -1.]]), np.array([.02]), so)[0, 2])
    for nm, so in SOILS.items():
        kk = KS["sand" if so["c"] < 500 else "sticky"][1]; V = [("strength only", kk)] + [(ci, ci * 1e6 / P(so)) for ci in {"dug bed": (.1, .3), "settled moist loam": (.4, .6, .9)}.get(nm, ())]
        for lab, k in V:
            for push in (.26, .46):
                for th in (27, 40, 49.75, 60, 75, 90): d = depth_in(B, dict(so, k=k), math.radians(th), push); w.writerow([nm, lab, push, th, round(k, 3), round(d[0] * 1e3), d[1], round(d[2], 4)])
            print(nm, lab, round(k, 3), d, flush=True)
