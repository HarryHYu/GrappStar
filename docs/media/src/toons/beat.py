"""The build part on the beat of the student's song (83.95 beats a minute). The parts were animated to click in on whole and half seconds; here time runs a touch faster or slower between two clicks, so that every click comes on the song's beat, half beat or quarter beat.
src(t): second on the clock of film_build.py that is shown at second t of that clock. film(s): the other way round. python beat.py prints the list."""
import json, os
import numpy as np
from scipy.interpolate import PchipInterpolator
BPM, DROP, END = 83.95, 1.5, 49.0; Q = 60 / BPM / 4                                     # Q: a quarter beat; the song's drop is the first click
BIG_, MID_ = 1.0, 0.45
def clicks():
    """second of each click -> how heavy it is, out of cues.json (its times there stay the animated ones)"""
    C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cues.json")))["shots"]; r = {}
    for k, t0 in (("bu1b_dart", 0.0), ("bu2b_launcher", 30.0)):
        for e in C[k]:
            if e[1] == "click": t = round(t0 + e[0], 3); r[t] = max(r.get(t, 0), BIG_ if e[2] >= 0.9 else MID_)
    return dict(sorted(r.items()))
def fit():
    K = clicks(); T = [t for t in K if t > DROP + 0.1]; best = {0: (0.0, [])}; last = DROP
    for t in T:                                                                          # the way with the smallest shifts and the straightest time, heavy clicks on the strong beats
        new = {}
        for n in range(int((t - DROP) / Q) - 2, int((t - DROP) / Q) + 4):
            x = DROP + n * Q; c = ((x - t) / 0.11) ** 2 + K[t] * (0.0 if n % 4 == 0 else 0.35 if n % 2 == 0 else 1.6)
            for m, (d, w) in best.items():
                if n <= m: continue
                v = (n - m) * Q / (t - last); e = c + d + 2.2 * np.log(v) ** 2 * min((t - last) / 0.5, 2)
                if n not in new or e < new[n][0]: new[n] = (e, w + [n])
        best, last = new, t
    return T, min(best.values(), key=lambda q: q[0])[1]
_T, _N = fit(); _S = np.array([-10.0, 0.0, DROP, *_T, 55.7, 56.0] if False else [-10.0, 0.0, DROP, *_T, END, END + 10]); _F = np.array([-10.0, 0.0, DROP, *[DROP + n * Q for n in _N], END, END + 10])
_a, _b = PchipInterpolator(_F, _S), PchipInterpolator(_S, _F)
def src(t): return float(_a(t))
def film(s): return float(_b(s))
if __name__ == "__main__":
    for t, n in zip(_T, _N): print("%6.2f -> %6.2f  %+.2f s  %s" % (t, DROP + n * Q, DROP + n * Q - t, "BEAT" if n % 4 == 0 else "half" if n % 2 == 0 else "quarter"))
    g = np.arange(DROP, END, 0.02); v = np.diff([src(q) for q in g]) / 0.02; print("time runs between %.2f and %.2f times as fast" % (v.min(), v.max()))
