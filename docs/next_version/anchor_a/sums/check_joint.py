"""Check of the joint scoop (docs/next_version/one_scoop, team C): is it carried over correctly, and what is left when the thin skin error is mended in both sums?
Needs their folders beside mine, or the variable NEXT = path of docs/next_version.   python check_joint.py carry | pred part | predskin part"""
import sys, os, types
ME = os.path.dirname(os.path.abspath(__file__)); NX = os.environ.get("NEXT", os.path.join(ME, "..", "..")); mode = sys.argv[1]; part = int(sys.argv[2]) if len(sys.argv) > 2 else 0
sys.argv = sys.argv[:1]; os.chdir(os.path.join(NX, "one_scoop")); sys.path.insert(0, os.getcwd())
if mode != "pred":                                                      # their simulation with a lid that needs 50 mm of cover for full strength
    src = open(os.path.join(NX, "anchor_c", "dragsim.py")).read(); old = "kc=5.-2.5*e"; assert src.count(old) == 1
    m = types.ModuleType("dragsim"); exec(compile(src.replace(old, "kc=(5.-2.5*e)*np.exp(e*np.log(max(.02,min(1.,z/.05))))").replace("cache=True", "cache=False"), "dragsim_mended", "exec"), m.__dict__)
import swap                                                             # loads my dragsim.py from ../anchor_a and theirs from ../anchor_c
if mode != "pred": swap.simC = m; sys.modules["dragsim"] = m; import importlib; importlib.reload(swap.design); swap.cad.SIZES
import shape; from shape import *
if mode != "pred": shape.simC = m; simC = m
if mode == "carry":
    import scoop_cad as sc; p = sc.par(); s, g, M, c, _ = sc.masses(p); b = np.radians(p["ang"]); h = p["hinge"]; u = np.array([np.cos(b), 0, np.sin(b)])
    print(f"joint, drawing: {M:.1f} g, balance point {(c[0]-h):.1f} mm ahead of the joint, {c[2]:.1f} mm above the blade")
    q = modC(); ms, xs, mf, xf = q.m; print(f"joint, their sum C: {1e3*(ms+mf):.1f} g, {1e3*(ms*xs+mf*xf)/(ms+mf):.1f} mm ahead")
    a = modA(); print(f"joint, in sum A: {1e3*(a.m+a.mt):.1f} g, {1e3*(a.m*a.xg*a.Ls*np.cos(b)+a.mt*(1-a.aft)*a.Lf)/(a.m+a.mt):.1f} mm ahead; blade {a.Lf*a.wf*1e4:.0f} cm2 (drawing {sc.outline(p).area/100:.0f})")
    sys.path.insert(0, ME); sys.modules["dragsim"] = swap.simA; import from_cad; w, t = from_cad.anchor(from_cad.head("wide")); o = from_cad.assemble(from_cad.head("wide")); cg = from_cad.mass and __import__("anchor_cad").cog(o)
    for n, a in (("wide head, my own", w), ("wide head, their wideA", swap.wideA())): bb = np.radians(37); print(f"{n}: {1e3*(a.m+a.mt):.1f} g, {1e3*(a.m*a.xg*a.Ls+a.mt*(1-a.aft)*a.Lf*np.cos(bb))/(a.m+a.mt):.1f} mm ahead along the arm (drawing {cg[0]:.1f}); dry sand {swap.txt(swap.A_(a))}")
    q = swap.wideC(); ms, xs, mf, xf = q.m; print(f"wide head, their wideC: {1e3*(ms+mf):.1f} g, balance {1e3*(ms*xs+mf*xf)/(ms+mf):.1f} mm ahead of the joint along the blade (drawing {cg[0]*np.cos(bb)-cg[2]*np.sin(bb):.1f}), area {sum(e[5] for e in q.e if e[0]==1 and e[7]==0)/2*1e4:.0f} cm2")
    sys.exit()
ALL = ("dry sand", "damp sand", "dug bed", "settled loam", "firm lawn")
J = [("C", dict(edge=.0005), 1.), ("C", dict(edge=.0002), 1.), ("C", dict(edge=.0003), 1.), ("A", {}, 1.)]; sim, k, h = J[part]; o = []
for nm in ALL:
    v = []
    for i in range(30 if sim == "C" else len(SOILA[nm])):
        if sim == "C": r = design.pull(modC(**k), soilC(nm, i, h), 1.2, start=simC.on_ground(modC(**k)), stop=150.); v.append(min(r["T"][r["pull"] >= .6].max(), 150))
        else: r = simA.run(modA(**k), SOILA[nm][i], 1.2, .002, line0=3.5, start=.002); v.append(min(r[300:, 1].max(), 150))
    v = np.array(v); o.append(f"{nm} {np.median(v):3.0f} N ({np.quantile(v,.1):3.0f}-{np.quantile(v,.9):3.0f}) digs in {np.mean(v>15)*100:3.0f} %")
print(("as published" if mode == "pred" else "MENDED      "), f"sum {sim} {('edge %.1f mm' % (k['edge']*1e3)) if k else '':12}", " | ".join(o), flush=True)
