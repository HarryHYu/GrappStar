"""The two chosen heads in the drag simulation: both resting poses, line angles, blunt edge, more or less weight. python heads.py part"""
import sys, numpy as np
from dragsim import *; from soils import soils
S = soils(); NEED = {"dug bed": 50}
WIDE = Anchor("wide head", .144, .144, .0022, .230, .013, .005, 37, .108, .15, .08, .6e-3, .22, .18, hp=0, wp=0, mt=.036)
FIRM = Anchor("firm head", .125, .100, .0022, .290, .013, .004, 35, .080, .15, .08, .6e-3, .22, .18, hp=0, wp=0, mt=.030)
def cases(a, D=.6, line0=3.5, pose="point", at=None):
    """share that reaches the goal, middle, lowest tenth of the best pull within D"""
    o = {}
    for n, L in S.items():
        f = []
        for s in L:
            for st in (.0005, .002):
                if pose == "point": r = run(a, s, D, .002, line0=line0, start=st)
                else: b = np.radians(a.beta); r = run(a, s, D, .002, line0=line0, psi0=b, bury=.001 - a.Ls*np.sin(b) + st)   # fluke flat on the ground, eye in the air
                f.append(r[:, 1].max() if at is None else r[int(at/.002)-1, 1])
        f = np.array(f); o[n] = (np.mean(f >= NEED.get(n, 75)), np.median(f), np.quantile(f, .1), np.quantile(f, .9))
    return o
def txt(r): return " | ".join(f"{n[:7]} {v[0]*100:3.0f}% {v[1]:4.0f}({v[2]:3.0f}-{v[3]:3.0f})" for n, v in r.items())
if __name__ == "__main__":
    J = []
    for h in (WIDE, FIRM):
        J += [(h.name+" point+eye", h, {}), (h.name+" fluke flat", h, dict(pose="flat")), (h.name+" 100 cm", h, dict(D=1.0)), (h.name+" line 10 deg", h, dict(line0=10)), (h.name+" line 20 deg", h, dict(line0=20)),
              (h.name+" blunt 0.9 mm", replace(h, edge=.4), {}), (h.name+" no tip weight", replace(h, mt=.003), {}), (h.name+" tip 55 g", replace(h, mt=.055), {}), (h.name+" thick line 1 mm", replace(h, line=1e-3), {}), (h.name+" stop 4 deg less", replace(h, beta=h.beta-4), {}), (h.name+" shank 15% longer", replace(h, Ls=h.Ls*1.15), {}), (h.name+" shank 15% shorter", replace(h, Ls=h.Ls*.85), {})]
    p = int(sys.argv[1])
    for i, (n, a, k) in enumerate(J):
        if i % 4 == p: print(f"{n:28}", txt(cases(a, **k)), flush=True)
