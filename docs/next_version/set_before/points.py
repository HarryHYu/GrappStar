"""Which point? For each core shape: depth reached and pull held AT THAT DEPTH, 60 soils a kind with the measured hardness, strict and kind; and bending along the screw.
python points.py"""
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "soil_hardness")); import model as mo; from stick import stick, press
from multiprocessing import Pool
OUT, FLAT, PUSH, RUB = 11.5, 3.7, 15.8, .010
SH = {"short point (first kit)": ((0, 14, 48, 100), (.7, 2.5, 4.2, 4.2), (6, 34)), "medium, slow thread": ((0, 14, 60, 100), (.7, 2.3, 4.2, 4.2), (6, 46)), "long point": ((0, 16, 68, 100), (.7, 2.1, 4.2, 4.2), (6, 46)),
      "long A": ((0, 20, 70, 100), (.7, 2.0, 4.2, 4.2), (6, 34)), "very long, too weak": ((0, 25, 65, 85, 100), (.7, 1.8, 3.4, 4.2, 4.2), (6, 34))}
def shape(k): x, r, (a, b) = SH[k]; c = lambda s: float(np.interp(s*1e3, x, r)); return mo.shape(lambda s: 2e-3*c(s), lambda s: 2e-3*(c(s)+(OUT/2-c(s))*min(1, max(0, (s*1e3-a)/(b-a)))), 0, .1)
def modulus(r):                                                     # mm3, core with the flat side cut off at 3.7
    f = min(FLAT, r); y = np.linspace(-f, r, 2001); w = 2*np.sqrt(np.maximum(r*r-y*y, 0)); A = np.trapezoid(w, y); c = np.trapezoid(w*y, y)/A; return min(np.trapezoid(w*(y-c)**2, y)/max(r-c, c+f), np.trapezoid(w**3/12, y)/r)
def bend(k, F, L=.1, c=5000, ph=30, g=16e3):
    """largest stress for a level pull F at the ground, soil pressure as in stick.py (settled soil), free stiff stick"""
    z = np.linspace(0, L, 801); p = np.array([press(q, OUT/1e3, c, ph, g, "hansen") for q in z]); p = np.asarray(p, float).reshape(len(z), -1)[:, 0]; best = 0; best_z = 0
    lo, hi = 0., L                                                  # turning point t so that the moments about the ground cancel
    for _ in range(50): t = (lo+hi)/2; m = np.trapezoid(np.where(z < t, p, -p)*z, z); lo, hi = (t, hi) if m < 0 else (lo, t)
    q = np.where(z < t, p, -p); H = np.trapezoid(q, z); q = q*F/H; V = F-np.concatenate([[0], np.cumsum((q[1:]+q[:-1])/2*np.diff(z))]); M = np.concatenate([[0], np.cumsum((V[1:]+V[:-1])/2*np.diff(z))])*1e3
    x, r, _ = SH[k]; s = np.array([M[i]/modulus(float(np.interp((L-z[i])*1e3, x, r))) for i in range(0, 761, 10)]); i = int(np.nanargmax(np.abs(s))); return abs(s[i]), z[i*10]*1e3, float(np.max(np.abs(M)))
def bend70(k, F, L=.07):
    """same, screw only 7 cm deep: the thick part stands out of the ground"""
    return bend(k, F, L)[0]
def job(a):
    k, nm, kind, T, P = a; S = shape(k); o = []
    for so, _ in mo.soils(nm, rng_q=mo.BOOKS[nm]):
        d = mo.run(so, S, .002, .1, P, T-RUB, 1., kind)[0]; d = max(d, .003); h = [float(stick(d, OUT/1e3, so["c"], so["phi"], so["g"], f)) for f in ("hansen", "broms")]; o.append((d*1e3, h[0], h[1]))
    return np.array(o)
if __name__ == "__main__":
    J = [(k, nm, kd, T, PUSH) for k in SH for nm in ("settled loam", "dug bed") for kd in (False, True) for T in (.087, .13)]+[(k, "settled loam", kd, .5, PUSH) for k in SH for kd in (False, True)]
    with Pool(4) as p: R = dict(zip(J, p.map(job, J, chunksize=2)))
    for k in SH:
        b = bend(k, 24.5); d = bend(k, 24.5, .07); print(f"\n{k}: bending at 2.5 kg, all the way in {b[0]:.0f} MPa ({b[1]:.0f} mm under the ground), 7 cm deep {bend70(k, 24.5):.0f}; at 5 kg {2*b[0]:.0f}")
        for nm in ("settled loam", "dug bed"):
            for T in (.087, .13, .5):
                if (k, nm, True, T, PUSH) not in R: continue
                s = []
                for kd in (False, True): r = R[k, nm, kd, T, PUSH]; s.append(f"{np.median(r[:,0]):3.0f} mm ({np.quantile(r[:,0],.1):3.0f}-{np.quantile(r[:,0],.9):3.0f}), all in {np.mean(r[:,0]>99)*100:3.0f} %, holds {np.median(r[:,1]):3.0f} / {np.median(r[:,2]):3.0f} N, 25 N in {np.mean(r[:,1]>=25)*100:3.0f} / {np.mean(r[:,2]>=25)*100:3.0f} %")
                print(f"  {nm:13s} {'by hand' if T == .5 else f'{T} N m':9s} strict {s[0]} | kind {s[1]}")
