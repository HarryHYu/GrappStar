"""What makes the ground screw go deeper with the push a rover can give?  One change at a time, on paper only.  python deeper.py > deeper.txt
Soils, hardness, thread's pull: as in holds.py.  What turning leaves of the push: MEASURED by others, drill_bite/turning/TURNING.md.  Hold: checked formula, line at the neck.  Everything here is CALCULATED, soil values partly GUESSED."""
import math, numpy as np, holds as h
from multiprocessing import Pool
mo, G = h.mo, 9.81; N = 240; TOUGH = 40e6                                              # Pa, printed PLA lying flat, as in sums.py
#            core, outside, point length, step, hole made before (all mm), push share
BASE = dict(core=8.4, out=11.5, point=68., step=8., hole=0., share=1.)
V = [("as drawn", {}), ("core 7 mm", dict(core=7.)), ("core 6 mm", dict(core=6.)), ("core 5 mm", dict(core=5.)), ("point as long as the screw, 100 mm", dict(point=100.)), ("point only 48 mm", dict(point=48.)),
     ("thread 15 mm wide", dict(out=15.)), ("step 5 mm", dict(step=5.)), ("step 12 mm", dict(step=12.)),
     ("hole 4 mm made before", dict(hole=4.)), ("hole 6 mm made before", dict(hole=6.)), ("hole 8 mm made before", dict(hole=8.)),
     ("core 6 mm and point 100 mm", dict(core=6., point=100.)), ("core 7 mm, point 100 mm, hole 4 mm", dict(core=7., point=100., hole=4.)),
     ("two screws, turning against each other, each half the push", dict(share=.5))]
def go(a):
    nm, i, P0, way = a; v = {**BASE, **V[i][1]}; c1, o1 = v["core"]/2, v["out"]/2; f = lambda s: min(1, s*1e3/v["point"]); o = []; s = mo._s; lu = lambda b: math.exp(rg.uniform(math.log(b[0]), math.log(b[1])))
    sh = mo.shape(lambda s: 2e-3*(.7+(c1-.7)*f(s)), lambda s: 2e-3*(.7+(c1-.7)*f(s)+(o1-c1)*min(1, max(0, (s*1e3-6)/28))), 0, .1); rg = np.random.default_rng(11); hole = v["hole"]/1e3; st = v["step"]/1e3
    for so, _ in mo.soils(nm, rng_q=mo.BOOKS[nm], N=N):
        c0, k0, part = lu(h.LEFT[nm]), lu((.3, 1.1)), .15+.45*rg.uniform(); Rl = lambda d: c0+(1-c0)/(1+k0*math.pi*d/st); L = .002; tk = 0.; tau0 = .8*so["c"]*so["rem"]; tp = math.tan(math.radians(so["phi"])); P1 = P0*v["share"]
        while L < .1-1e-6:
            m = s <= L; z = L-s[m]; c, D = sh["core"][m], sh["out"][m]; q = mo.q_at(so, z); C = np.maximum(np.maximum.accumulate(c), hole); dA = np.diff(np.r_[hole, C])*math.pi/2; e = D > 0
            if way == 0:
                tau = tau0+so["g"]*z*tp*(.5 if so["sand"] else .6); need = (q*dA*c*Rl(c)).sum()+float(mo.q_at(so, float(np.mean(z[e]))))*float((D[e]-c[e]).max(initial=0))/2*.0012*Rl(v["out"]/1e3); T = (tau*math.pi*D**2/2*.5e-3).sum(); grip = (tau*math.pi*np.where(D > hole, D, 0)*.5e-3).sum()
            else: tau = tau0+so["g"]*z*tp*.6; need = (q*dA*C*Rl(c)).sum(); grip = (tau*math.pi*np.where(D > hole, D, 0)*np.clip(part+(1-part)*z/.05, part, 1)*.5e-3).sum(); T = (tau*math.pi*D**2/2*.5e-3).sum()
            if need-grip > P1 or T > .5: break
            tk = max(tk, T); L += .002
        H = h.FIT*float(h.stick(L, v["out"]/1e3, so["c"], so["phi"], so["g"], "hansen"))*h.lever(L)/v["share"]
        o.append((L*1e3, min(H, 49.), tk))
    return a, o
def blows(d, kg, drop, eff=.5):
    """a steel rod d mm knocked 10 cm deep: middle energy, J, and blows of a weight.  Force = hardness x area, one half more for rubbing (G), half of the blow is lost (G)"""
    E = [1.5*sum(float(mo.q_at(so, z)) for z in np.arange(.001, .1, .002))*.002*math.pi/4*(d/1e3)**2 for so, _ in mo.soils("settled loam", rng_q=mo.BOOKS["settled loam"], N=N)]; q = np.percentile(E, [10, 50, 90]); return q, q/(kg*G*drop*eff)
if __name__ == "__main__":
    for w in (0, 1): a, b = [np.array([x[0] for x in q]) for q in (h.go(("settled loam", 68, .9*G, .5, 0, .3, w))[1], go(("settled loam", 0, .9*G, w))[1])]; print(f"control, way {w}: same depth as holds.py in {100*np.mean(np.abs(a-b) < 2.1):.0f} of 100 cases")
    J = [(nm, i, round(p*G, 2), w) for nm in ("settled loam", "dug bed") for i in range(len(V)) for p in (.6, .9, 1.5) for w in (0, 1)]
    with Pool(4) as p: R = dict(p.map(go, J, chunksize=2))
    for nm in ("settled loam", "dug bed"):
        print(f"{h.NAMES[nm]}, {2*N} cases each.  Middle depth (half of the cases lie between), 7 cm or deeper, middle hold in kg, share that holds 1.5 kg; turning force; pull at the neck that breaks the core when it stands as deep as the middle case")
        for i, (n, x) in enumerate(V):
            print(f"  {n}")
            for p_ in (.6, .9, 1.5):
                q = np.array(sum([R[(nm, i, round(p_*G, 2), w)] for w in (0, 1)], [])); d = np.percentile(q[:, 0], [25, 50, 75]); co = {**BASE, **x}["core"]; arm = (112-d[1])/1e3
                print(f"     {p_:.1f} kg: {d[1]:3.0f} mm ({d[0]:.0f} to {d[2]:.0f}), 7 cm in {100*np.mean(q[:,0] >= 70):3.0f} %, {np.median(q[:,1])/G:4.1f} kg, 1.5 kg in {100*np.mean(q[:,1] >= 1.5*G):3.0f} %, {np.median(q[:,2]):.3f} N m, breaks at {TOUGH*math.pi*(co/1e3)**3/32/arm/G:4.1f} kg")
    print("MAKING THE HOLE in settled garden soil, 10 cm deep: energy, blows (10 / 50 / 90 of 100 soils)")
    for d in (6, 8):
        for w, (kg, dr) in {"hammer 0.5 kg from 30 cm": (.5, .3)}.items(): E, b = blows(d, kg, dr); print(f"  rod {d} mm, {w}: {E[0]:.1f} / {E[1]:.1f} / {E[2]:.1f} J, {b[0]:.0f} / {b[1]:.0f} / {b[2]:.0f} blows")
