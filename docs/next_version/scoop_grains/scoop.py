"""The 140 g scoop pulled over sand, grain by grain. Real shape from ../one_scoop/scoop_cad.py. python scoop.py NAME key=value ...
keys: d (grain, mm), mu, mur, mub (plastic on sand), solid, mu0 (settling friction: small = firm, large = loose), edge (mm), keel (1 = as drawn), pose (nose = on nose and line end as on the test sheet, flat = blade flat), v (m/s), way (m), s (size, .8125 = 140 g)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../one_scoop"))
from run import *
import scoop_cad as SC
def body(s, edge, keel):
    p = SC.par(s, edge=edge, keelx=keel); m, g, M, c, W = SC.masses(p); I = m.moment_inertia * SC.RHO * 1e-3 * 1e-6                     # kg m2 about its own middle (mesh mm, density 1 inside trimesh)
    J = np.zeros((3, 3))
    for w, r in W:
        q = (np.array(r) - c) * 1e-3; J += w * 1e-3 * (q @ q * np.eye(3) - np.outer(q, q))
    J += I; f = f"{DEM}/scoop_{s}_{edge}_{keel}.stl"; k = m.copy(); k.apply_translation(-c); k.export(f); e = SC.eye(p); return f, M * 1e-3, J, (e - c) * 1e-3, np.array(k.vertices) * 1e-3, p, c
def main(name, d=6., mu=.5, mur=.1, mub=.35, solid=.6, mu0=.3, edge=.3, keel=1., pose="nose", v=.2, way=.68, s=.8125, k=4e6, line=.05, rho=2650, seed=1, H=.09, Ly=.30, snap=0):
    d *= 1e-3; f, M, J, eye, V, p, c = body(s, edge, keel); n = int(np.ceil((way + .50) / .12)); tag = f"s{d*1e3:g}_{solid}_{mu0}_{Ly}_{H}_{seed}"; b = bed(tag, d, .12, Ly, H, solid, mu0, k=k, rho=rho, seed=seed); long = tile(b, tag + f"_x{n}.txt", n, .12, Ly); a = grains(b); top = float(np.percentile(a[:, 2], 99) + d / 2)
    nose = (np.array([p["L"], 0, 0]) - c) * 1e-3; ang = 0. if pose == "flat" else float(np.arctan2(eye[2] - nose[2], eye[0] - nose[0])); R = lambda q: np.stack([q[..., 0] * np.cos(ang) + q[..., 2] * np.sin(ang), q[..., 1], -q[..., 0] * np.sin(ang) + q[..., 2] * np.cos(ang)], -1); low = R(V)[:, 2].min(); bz = top - low + .0005; bx = .17
    e = R(eye); r = go(name, **{"in": long}, Lx=.12 * n, Ly=Ly, perx=0, pery=1, mu=mu, mur=mur, mu_body=mub, k=k, rho=rho, dt=step(d * .9, k, rho), T=way / v + .35, stl=f, free=1, mass=M, inertia=",".join(f"{x:.6g}" for x in J.ravel()), ex=eye[0], ey=eye[1], ez=eye[2], bx=bx, bz=bz, pitch=np.degrees(ang), hv=v, hx=bx + e[0] + 1.5, hz=top + line, wait=.15, travel=way, ahead=.30, behind=.20, every=.02, snap=snap, out=name)
    pose_nose = lambda i: r["z"][i] + nose[0] * np.sin(np.radians(r["pitch"][i])) + nose[2] * np.cos(np.radians(r["pitch"][i])); x = (r["x"] - r["x"][0]) * 100; o = dict(name=name, top=top)
    for w in (5, 10, 20, 40, 66):
        q = (x > w - 4) & (x <= w); q2 = x <= w
        if x.max() >= w - .5 and q.any(): i = np.argmin(abs(x - w)); o[w] = dict(pull=float(np.median(r["line"][q])), best=float(np.convolve(r["line"][q2], np.ones(5) / 5, "same").max()), nose=float((top - pose_nose(i)) * 1000), pitch=float(r["pitch"][i])); print(f"{name} {w} cm: pull {o[w]['pull']:.1f} N, highest so far {o[w]['best']:.1f}, nose {o[w]['nose']:.0f} mm deep, blade {o[w]['pitch']:+.0f} degrees", flush=True)
    return o
if __name__ == "__main__": main(sys.argv[1], **{a.split("=")[0]: (a.split("=")[1] if a.startswith("pose") else float(a.split("=")[1])) for a in sys.argv[2:]})
