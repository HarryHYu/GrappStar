"""Round 10 question: which change to the drills or the arm angle really pays, WITH the motor limit in the sum?
For one soil and one design the drill goes in step by step (embedded length L, arm angle = asin(32 / (tip - L))) until one of three things happens:
  a) the arms reach their printed stops  -> the soil's full hold counts (dart_hold.py, the same balance as SOIL_CHECK.md)
  b) the drill's torque reaches the guard (67 % of the motor's stall)  -> the arms hang on the small arm motor's gear
  c) the thick part of the drill (neck and hub) pushes back harder than the thread can pull  -> the same as b
In b and c the pull is limited: 5 N by the rule in SOIL_CHECK 4.2, about 9 N by the gear (a guess of 0.6 N m, never measured).
Torque = skin of the soil plug (SOIL_CHECK 4.1, D squared) + the axial push of the thick part through the thread.
Run: python -W ignore reach_and_hold.py [n]      (one core, some minutes)  -> reach_and_hold.json"""
import json, math, os, sys, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath("../../soil"))      # the soil model of SOIL_CHECK.md, unchanged
from dart_hold import *
from ranges import force
PIV = 32.0; HUB_X, NECK_X, HUB_R = 36.47, 45.47, 9.35
def neck_r(x, r0): return HUB_R if x <= HUB_X else (r0 if x >= NECK_X else r0 + (HUB_R - r0) * (1 + math.cos(math.pi * (x - HUB_X) / (NECK_X - HUB_X))) / 2)
_AX = {}
def thick_area(th, r0=4.8):
    """mm2 square to the drill's axis: the part of neck and hub that is wider than the core and lies under the ground at arm angle th"""
    k = (round(th, 1), r0)
    if k in _AX: return _AX[k]
    s, c = math.sin(R(th)), math.cos(R(th)); A = 0.0; xs = np.linspace(HUB_X, NECK_X, 46); ph = np.linspace(0, 2 * math.pi, 73)[:-1]
    for a, b in zip(xs[:-1], xs[1:]):
        ra, rb = neck_r(a, r0), neck_r(b, r0); z = PIV - s * (a + b) / 2 + c * (ra + rb) / 2 * np.cos(ph); A += (ra - rb) * (ra + rb) / 2 * (ph[1] - ph[0]) * (z < 0).sum()
    _AX[k] = A; return A
def torque(L, th, so, D, rem, k_hub, pitch_mm, r0):
    """(N m) skin torque of the plug + the thick part's push through the thread; also that push and the most the thread can pull (N)"""
    w, c, ph, g = D["w"], so["c"], so["phi"], so["g"]; zm = L * math.sin(R(th)) / 2
    tau = rem * .8 * c + g * zm * math.tan(R(ph)); Le = max(0, L - .014) + .4 * min(L, .014)
    F = k_hub * (rem * c * NC(ph) * 1.2 + g * .004 * NQ(ph)) * thick_area(th, r0) * 1e-6
    pull = tau * math.pi * w * Le + 2.5 / 2 / math.sin(R(th))
    return tau * math.pi * w ** 2 * Le / 2 + F * (pitch_mm / 2 / math.pi + .4 * (r0 + w * 500) / 2) * 1e-3, F, pull
def go_in(so, D, th_max, guard, rem, k_hub, pitch_mm=12.0, r0=4.8):
    tip = D["tip"]; Lend = tip - PIV / math.sin(R(th_max)); L = 5.0; th = math.degrees(math.asin(PIV / (tip - L)))
    while True:
        T, F, pull = torque(L / 1e3, th, so, D, rem, k_hub, pitch_mm, r0)
        if T > guard: return L, th, "guard", T
        if F > pull: return L, th, "thick part", T
        if L >= Lend - 1e-6: return L, th_max, "stops", T
        L = min(L + .5, Lend); th = math.degrees(math.asin(min(1, PIV / (tip - L))))
CLS = {  # cohesion kPa, friction deg, unit weight: SOIL_CHECK's classes, the settled loam and the lawn cut into their softer and stiffer halves
 "dry firm sand": ((0, .3), (35, 40), (15.8, 17)), "damp sand": ((.5, 2), (32, 38), (16, 18)), "dug bed": ((1, 3), (25, 31), (11, 14)),
 "settled loam, soft half c 3-5": ((3, 5), (27, 33), (14, 18)), "settled loam, stiff half c 5-8": ((5, 8), (27, 33), (14, 18)), "firm lawn c 8-12": ((8, 12), (28, 35), (15, 18))}
BASE = dict(DART)
def D(**k): d = dict(BASE); d.update(k); return d
DES = {  # name: (dart, arm stop angle, thread pitch, core radius)
 "today: 50 deg, 16 thick": (D(), 49.75, 12, 4.8),
 "60 deg": (D(), 60, 12, 4.8),
 "7 mm longer": (D(tip=109.63), 49.75, 12, 4.8),
 "60 deg and 7 longer": (D(tip=109.63), 60, 12, 4.8),
 "14 thick": (D(w=.014), 49.75, 12, 4.8),
 "14 thick, 7 longer": (D(w=.014, tip=109.63), 49.75, 12, 4.8),
 "14 thick, 55 deg": (D(w=.014), 55, 12, 4.8),
 "14 thick, 60 deg": (D(w=.014), 60, 12, 4.8),
 "14 thick, 55 deg, 7 longer": (D(w=.014, tip=109.63), 55, 12, 4.8),
 "14 thick, 60 deg, 7 longer": (D(w=.014, tip=109.63), 60, 12, 4.8),
 "13 thick": (D(w=.013), 49.75, 12, 4.8),
 "13 thick, 4 longer": (D(w=.013, tip=106.63), 49.75, 12, 4.8),
 "13 thick, 55 deg": (D(w=.013), 55, 12, 4.8),
 "13 thick, 60 deg": (D(w=.013), 60, 12, 4.8),
 "13 thick, 55 deg, 7 longer": (D(w=.013, tip=109.63), 55, 12, 4.8),
 "13 thick, 60 deg, 7 longer": (D(w=.013, tip=109.63), 60, 12, 4.8),
 "13 thick, 7 longer": (D(w=.013, tip=109.63), 49.75, 12, 4.8),
 "12 thick, 7 longer": (D(w=.012, tip=109.63), 49.75, 12, 4.3),
}
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60; out = {}
    pick = sys.argv[2].split("|") if len(sys.argv) > 2 else list(DES)
    for cl, (rc, rp, rg) in CLS.items():
        rng = np.random.default_rng(11); S_ = []
        for _ in range(n):
            u = lambda r: rng.uniform(*r); ph = u(rp); so = S(u(rc), ph, u(rg), u((.4, .65)), d=ph * u((0, .67)))
            S_.append((so, dict(pitch=u((0, 10)), rope_up=u((3, 8))), u((0, 8)), .67 * u((.13, .182)), u((.5, 1)), u((.1, .5))))
        print(f"\n{cl}   (share of tries on the stops | depth of the tip mm | pull the soil holds, on the stops only | usable pull: 10 % / middle / 90 %, mean | torque at the end, share of the guard)")
        out[cl] = {}
        for nm in pick:
            d, tm, p, r0 = DES[nm]; on, dep, hs, us, tq, why = [], [], [], [], [], []
            for so, kw, loss, guard, rem, kh in S_:
                L, th, w, T = go_in(so, d, tm, guard, rem, kh, p, r0); dd = dict(d, theta=th); H = force(so, kw, dd, loss)
                on.append(w == "stops"); why.append(w); dep.append(d["tip"] * math.sin(R(th)) - PIV); tq.append(T / guard)
                if w == "stops": hs.append(H)
                us.append(H if w == "stops" else min(H, 5.0))
            r = dict(on_stops=round(100 * np.mean(on)), thick_part=round(100 * np.mean([w == "thick part" for w in why])), depth=round(float(np.mean(dep)), 1), hold_on_stops=round(float(np.median(hs)), 1) if hs else None,
                     usable=[round(float(np.percentile(us, q)), 1) for q in (10, 50, 90)], mean=round(float(np.mean(us)), 1), torque_share=round(float(np.median(tq)), 2))
            out[cl][nm] = r; print(f"  {nm:28s} {r['on_stops']:3d} % ({r['thick_part']:2d} % thick) | {r['depth']:5.1f} | {str(r['hold_on_stops']):>5s} | {r['usable'][0]:5.1f} / {r['usable'][1]:5.1f} / {r['usable'][2]:5.1f}, mean {r['mean']:5.1f} | {r['torque_share']:.2f}", flush=True)
    f = "reach_and_hold_%d.json" % n
    if n >= 40:
        try: old = json.load(open(f))
        except Exception: old = {}
        for cl in out: old.setdefault(cl, {}).update(out[cl])
        json.dump(old, open(f, "w"), indent=0)
