"""Do the drills turn the right way? Reads from the two drawings (kedge/out37/drill_leg_L_auger.stl and _R_) which hand each thread has, and compares it with the way the films
turn that drill between "drills0" and "anchored" (mission.py). A left-hand thread goes in when it turns anticlockwise, seen towards the tip, a right-hand one clockwise; the other
way round the thread would push the soil down and the drill out.
    python check_drill_hand.py          only numpy; ends with an error if something is wrong"""
import os, sys
import numpy as np
from mission import Mission
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "kedge", "out37"); PITCH = 12.0


def points(f):
    """corners of a binary STL, mm; x runs along the drill to its tip"""
    b = open(f, "rb").read(); n = int.from_bytes(b[80:84], "little")
    if len(b) != 84 + 50 * n: raise SystemExit(f"{f}: not a binary STL")
    return np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)["v"].reshape(-1, 3).astype(float)


def hand(v):
    """+1 right-hand, -1 left-hand, and how clear it is (1 = every point of the crest lies on such a screw line, 0 = none)"""
    x, r, a = v[:, 0], np.hypot(v[:, 1], v[:, 2]), np.arctan2(v[:, 2], v[:, 1]); tip = np.percentile(r[x > x.max() - 5], 95) < np.percentile(r[x < x.min() + 25], 95); k = (r > 7.7) & (x > 45) & (x < x.max() - 16)
    if not tip or k.sum() < 200: raise SystemExit("the drawing has changed: the drill's tip is not at the far end of x, or its thread is not where it was")
    fit = {h: abs(np.exp(2j * np.pi * (x[k] / PITCH - h * a[k] / (2 * np.pi))).mean()) for h in (1, -1)}; h = max(fit, key=fit.get); return h, fit[h], fit[-h]


def main():
    q = np.linspace(0, 6, 3000); a = 2 * np.pi * q; made = np.c_[45.5 + 7 * q, 8 * np.cos(a * 7 / PITCH), 8 * np.sin(a * 7 / PITCH)]; core = np.c_[np.linspace(0, 103, 400), np.linspace(6, 0.1, 400), np.zeros(400)]          # the test of the test: a right-hand screw line made here
    if hand(np.vstack([made, core]))[0] != 1: raise SystemExit("this check itself is wrong")
    m = Mission(); bad = 0
    for s in "LR":
        h, yes, no = hand(points(os.path.join(OUT, f"drill_leg_{s}_auger.stl"))); a, b = np.interp([m.ev["drills0"], m.ev["anchored"]], m.t, m.J["dart_auger_" + s]); ok = (b - a) * h > 0 and yes > 0.8 and no < 0.2; bad += not ok
        print(f"{s}: {'right' if h > 0 else 'left'}-hand thread in the drawing (fit {yes:.2f}, other hand {no:.2f}); going in the films turn it {(b - a) / 360:+.1f} turns: {'good' if ok else 'WRONG'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
