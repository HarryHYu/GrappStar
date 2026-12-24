"""Flat landing with the dart free to turn while it digs in: what do the drill (behind the end of the arm's neck) and the arm feel?   python flank.py -> flank.txt, flank.json. CALCULATED
Bending limit of the drill's sleeve from checks/SLEEVE_OWN.md: 18 N at 78 mm from the hinge = 12 MPa, 29 N = 20, 42 N = 30, so 52 mm behind the neck's end: 940, 1510, 2180 N mm. The motor's steel shaft inside (2.84 mm, 600 MPa) can add up to 1350 N mm."""
import json, os, numpy as np, ground as g
H = g.H; I = 4.2e-4; CG = 81.7; MB, XB = .0125, 95.                       # part of drill + motor + shaft behind the neck's end: about 12.5 g, middle at x 95
LIM = {12: 18*52., 20: 29*52., 30: 42*52.}; STEEL = 1350.
def fall(h, q, v, tilt=0., dt=2e-5, T=.06):
    x = h["xy"][:, 0]; aug = np.array([n.endswith("auger") for n, _ in g.P])[h["part"]] & (x > g.NECK); pod = np.array([n.startswith("drill_leg") for n, _ in g.P])[h["part"]]; a2 = g.S**2
    th = np.radians(tilt); w = 0.; X = (x-CG)/1e3; z = (-h["d"]/1e3+th*X).copy(); u = -z.max(); V = v; deep = np.zeros(len(z)); m = dict(N=0., g=0., bend=0., drill_N=0., arm=0., mm=0.); u0 = u     # u = way into the ground; z+u > 0: under the surface
    for i in range(int(T/dt)):
        p = u-h["d"]/1e3+th*X; k = (p > deep); f = k*q*a2*np.minimum(1, (V+w*X)/.05).clip(0); deep = np.maximum(deep, p); N = f.sum(); a = -N/g.M+g.G; al = -(f*X).sum()/I
        b = (f[aug]*(x[aug]-g.NECK)).sum()+MB*(a+al*(XB-CG)/1e3-g.G)*(XB-g.NECK); hin = (f[pod]*(x[pod]-50.)).sum()+.024*(a-g.G+al*(82.-CG)/1e3)*32.
        m["N"] = max(m["N"], N); m["g"] = max(m["g"], -a/g.G); m["bend"] = max(m["bend"], abs(b)); m["drill_N"] = max(m["drill_N"], f[aug].sum()); m["arm"] = max(m["arm"], abs(hin)/1e3); m["mm"] = max(m["mm"], (deep.max())*1e3)
        V += a*dt; w += al*dt; u += V*dt; th += w*dt
        if V < 0 and N < 1: break
    return m
if __name__ == "__main__":
    out = []; say = lambda t="": (print(t), out.append(t)); R = {}
    say("tilt: + = tail first, - = nose first. bend: N mm on the drill's sleeve behind the neck's end; limits "+", ".join(f"{k} MPa {v:.0f}" for k, v in LIM.items())+f" N mm, the steel shaft inside adds up to {STEEL:.0f}")
    for w in ("flank", "belly", "back"):
        h = g.hmap(w)
        for s, q in list(g.SOIL.items())[:3]:
            for v in (3.1, 4.4, 5., 6.5):
                r = {t: fall(h, q, v, t) for t in (-20, 0, 20)}; R[f"{w}|{s}|{v}"] = r
                say(f"{w:6s}{s:13s}{v:4.1f} m/s  "+"  ".join(f"tilt {t:+3d}: {x['mm']:3.0f} mm {x['g']:4.0f} g bend {x['bend']:6.0f} arm {x['arm']:4.1f} N m" for t, x in r.items()))
    json.dump(R, open(H+"/flank.json", "w"), indent=0); open(H+"/flank.txt", "w").write("\n".join(out)+"\n")
