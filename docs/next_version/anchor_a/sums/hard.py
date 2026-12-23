"""The heads again with the MEASURED hardness of garden soil (branch helper/anchor-b, soil_hardness/HARDNESS.md), three hardnesses per soil.
kind: only a 0.4 mm sharp edge pushes. strict: the full thickness pushes (nose 3 + 2.2 mm, blade 2.2 mm).
stick: cohesion as before / as high as the hardness asks (hardness / 25). Start: as deep as the weight on the nose presses it. python hard.py part"""
import sys; from from_cad import *; from folding import fold
Q = {"dry sand": (.05, .24, 1.0), "damp sand": (.12, .37, 1.6), "dug bed": (.2, .4, 1.0), "settled loam": (.6, 1.05, 2.2), "firm lawn": (.9, 1.5, 3.0)}      # MPa
def start(q, tn, nw, W):
    d = np.linspace(1e-4, .02, 400); F = q*(.5+.5*d/.05)*tn*np.minimum(nw, .0016+d*(nw-.0016)/.018); return float(np.interp(W, F, d))
def table(a, W, mode, stick, closed=False, D=.6):
    a = replace(a, te=4e-4 if mode == "kind" else 2.2e-3, tn=4e-4 if mode == "kind" else 5.2e-3); out = []
    for n, L in S.items():
        f, st = [], []
        for s in L[::2]:
            for q in Q[n]:
                s2 = replace(s, c=max(s.c, q*1e6/25)) if stick and s.c > 0 else s; d0 = start(q*1e6, a.tn, a.nw, W); st.append(d0)
                f.append(run(replace(a, q=q*1e6), s2, D, .002, line0=3.5, start=d0, closed=closed)[:, 1].max())
        f = np.array(f); g = NEED.get(n, 75); out.append(f"{n[:7]} {np.mean(f>=g)*100:3.0f}% {np.median(f):4.0f}({np.quantile(f,.1):3.0f}-{np.quantile(f,.9):3.0f}) nose {np.median(st)*1e3:.0f}mm")
    return " | ".join(out)
if __name__ == "__main__":
    J = []
    for h in ("wide", "firm", "folding"):
        for m in ("kind", "strict"):
            for s in (0, 1): J.append((h, m, s))
    for i, (h, m, s) in enumerate(J):
        if i % 4 != int(sys.argv[1]): continue
        if h == "folding": a = replace(fold(.018, .06), nw=.012, w0=.03, w1=.11); W = .3
        else: p = head(h); a, t = anchor(p); a = replace(a, nw=p.steel_w/1e3, w0=p.tipw/1e3, w1=p.root/1e3); W = .6*t*9.81
        print(f"{h:8}{m:7}{'sticky' if s else 'c as before':12}", table(a, W, m, s, h == "folding"), flush=True)
