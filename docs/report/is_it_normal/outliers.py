"""Which single assumption makes damp sand so weak and the firm lawn so strong?   python outliers.py   (CALCULATED, nothing measured by us)
The thick stick, 25 mm wide and 80 mm deep, in the middle soil of each class. One thing is changed at a time. Same formula as the garden sheet."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../.."); sys.path[:0] = [ROOT + "/docs/next_version/anchor_tests", ROOT + "/kedge/soil"]
import predict as G, stick as ST, pieces as Q
from scipy.optimize import brentq
MID = {"damp sand": (1.25, 35, 17), "firm lawn": (13, 31.5, 16.5), "settled soil": (5.5, 30, 16), "dug bed": (2, 28, 12.5)}                   # stickiness kPa, friction degrees, weight kN/m3: the middles of kedge/soil/stick.py
def kg(c, ph, g, f="hansen", top=0.):
    """level pull on the thick stick. top: this much of the ground, in m, holds nothing"""
    o = Q.outline("thick_stick"); w = lambda z: 2e-3 * o(z * 1e3); press = ST.press
    ST.press = lambda z, *a: 0. if z < top else press(z, *a)
    try: return G.balance(Q.UP["thick_stick"]["deep"] / 1e3, w, (c * 1e3, ph, g * 1e3), f, 40)[0] / 9.81
    finally: ST.press = press
CHANGE = [("as in our guess", {}), ("stickiness gone", dict(c=0)), ("stickiness half", dict(c=.5)), ("stickiness double", dict(c=2.)), ("friction 5 degrees more", dict(ph=5)), ("friction 5 degrees less", dict(ph=-5)), ("soil 10 % heavier", dict(g=1.1)), ("top 2 cm hold nothing", dict(top=.02)), ("smooth wedge in front, no more", dict(f="wedge")), ("friction does not help stickiness (our low sum)", dict(f="broms"))]
def table():
    o = []
    for n, d in CHANGE: o.append((n, *(kg(c * d.get("c", 1), p + d.get("ph", 0), g * d.get("g", 1), d.get("f", "hansen"), d.get("top", 0.)) for c, p, g in (MID["damp sand"], MID["firm lawn"]))))
    return o
SPIKE = ((21, 465, 224), (34, 352, 224), (42, 294, 221), (49, 271, 203), (12, 370, 180))                                                     # width, depth in dry sand, depth in damp sand at the same pull, mm: pulls_of_others.csv, the spike anchor
def spike():
    """the same spike, the same pull, dry and damp: how sticky must the damp sand be for our formula to give both? kPa. The helper spike and the lean cancel out"""
    F = lambda L, w, c, ph, g: ST.shove(L / 1e3, w / 1e3, c * 1e3, ph, g * 1e3, "hansen"); o = []
    for w, dry, damp in SPIKE:
        for a in (30, 34):
            for b in (30, 35, 40): h = lambda c: F(damp, w, c, b, 17.56) - F(dry, w, 0, a, 16.87); o.append(0. if h(0) > 0 else brentq(h, 0, 60))
    return sorted(o)
FIELDS = {"Tylstrup": (9.7, .91, 1.41), "Borris": (15.3, .70, 1.53), "Tystofte": (10.7, .89, 1.54), "Arslev": (11.2, .83, 1.54), "Roskilde": (12.3, .90, 1.60), "Ronhave": (16.5, .67, 1.49), "Silstrup": (16.8, 1.04, 1.52)}   # Schjonning 1991, table 4: stickiness kPa, tan of friction, dry density; with 15 % for the water
def fields(): import math; return {n: kg(c, math.degrees(math.atan(t)), d * 9.81 * 1.15) for n, (c, t, d) in FIELDS.items()}
if __name__ == "__main__":
    print(f"{'one thing changed':50s} damp sand   firm lawn   (kg)")
    for n, a, b in table(): print(f"{n:50s} {a:6.1f} {b:11.1f}")
    s = spike(); print(f"\nspike, dry against damp: stickiness {s[0]:.1f} to {s[-1]:.1f} kPa, middle {s[len(s)//2]:.1f}. Our class: 0.5 to 2")
    print("lab sands of the 2026 paper:", {f"{c} kPa, {p} deg": round(kg(c, p, 17), 1) for c, p in ((1.4, 29), (3.9, 32), (4.9, 32))}, "kg"); v = fields(); print("seven fields:", {k: round(x) for k, x in v.items()}, "kg")
    print("firm lawn with the stickiness of the test soil of 1984 (2.2 kPa):", round(kg(2.2, 31.5, 16.5), 1), "kg, on the common scale", round(kg(2.2, 31.5, 16.5) * 9.81 / (16500 * .08 ** 2 * .025), 1))
