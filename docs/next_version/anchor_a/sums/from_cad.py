"""Takes area, weights and balance straight from the drawing and runs the drag simulation. python from_cad.py part"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cad"))
from anchor_cad import head, assemble, mass, fluke_poly
from heads import *
def anchor(p):
    o = assemble(p); m = mass(o, p); Lf = (p.L+p.aft)/1e3; A = fluke_poly(p).area/1e6; tot = sum(m.values())/1e3
    b = np.radians(p.beta); mx = sum(q.center_mass*q.volume*r for q, r in o.values()); w = sum(q.volume*r for q, r in o.values())
    ns = o["steel nose"][0]; u = ns.center_mass[0]*np.cos(b) - ns.center_mass[2]*np.sin(b); mt = m["steel nose"]/1e3*u/p.L         # moved to the point with the same lever
    rest = tot - mt; xg = (mx[0]/w*tot - mt*p.L*np.cos(b))/rest/p.S                                                             # along the shank line
    return Anchor(p.name, Lf, A/Lf, p.t/1e3, (p.S-7)/1e3, .012, p.st/1e3, p.beta, rest, float(xg), p.aft/(p.L+p.aft), .6e-3, p.tipw/p.root, .18, hp=0, wp=0, mt=mt), tot
J = [("wide", dict(eye_g=12, **k)) for k in (dict(), dict(root=220), dict(root=220, S=215), dict(root=220, S=245), dict(root=220, beta=35), dict(L=145, root=200), dict(L=145, root=200, S=250), dict(L=145, root=220, S=250, steel_l=95))] + \
    [("firm", dict(eye_g=12, **k)) for k in (dict(), dict(S=250), dict(root=150), dict(L=122, root=150, S=280))]
if __name__ == "__main__":
    pt = int(sys.argv[1])
    for i, (h, k) in enumerate(J):
        if i % 4 == pt: a, t = anchor(head(h, **k)); print(f"{h} {k} {t*1000:.0f}g area {a.Lf*a.wf*1e4:.0f} xg{a.xg:.2f} mt{a.mt*1000:.0f}\n     ", txt(cases(a)), flush=True)
