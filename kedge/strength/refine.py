"""Mesh check: the same load on finer meshes. arm: whole part h 0.9 -> 0.6; frame: finer near the spot; drill: finer and the cut moved away."""
import sys, os, json, numpy as np, fe
what = sys.argv[1]; out = []
def show(tag, m, r, skip):
    p = r.peak(skip); out.append(dict(mesh=tag, nodes=len(m.X), **{k: p[k] for k in ("along", "across", "along_peak", "across_peak")})); print(out[-1], flush=True)
if what == "arm":
    for h in (0.9, 0.65):
        src = open("units.py").read().replace("drill_leg_L=.9", f"drill_leg_L={h}")
        src = src.split('if part == "frame":')[0] + 'if part == "drill_leg_L":' + src.split('if part == "drill_leg_L":')[1].split('for nm, d, end in')[0] + '''for nm, d, end in (("z", (0, 0, 1), (30, 34.7)),):
        F = 100.0; xm = 11.0; xs = 80.0; xe = sum(end) / 2; Re = F * (xs - xm) / (xe - xm); Rm = Re - F; dv = np.array(d, float); fe_ = band(*end, -dv); fm = band(9.0, 13.0, dv)
        P = m.load(fe_, Re * dv, weight=lambda C, N: np.maximum(-(N @ dv), 0)) + m.load(fm, -Rm * dv, weight=lambda C, N: np.maximum(N @ dv, 0))
        sk2 = np.r_[sk, m.nodes(fe_), m.nodes(fm)]; r = m.solve("ref_arm", P, "PPA-CF", sup, rad); RES.append((m, r, sk2))
'''
        g = {"__name__": "x", "RES": []}; sys.argv = ["units.py", "drill_leg_L"]; exec(src, g); m, r, sk = g["RES"][0]; show(f"h {h}", m, r, sk)
json.dump(out, open(f"refine_{what}.json", "w"), indent=1)
if what == "drill":
    for h, cut in eval(os.environ.get("RUNS", "((1.1, 52), (1.1, 62), (0.8, 62))")):
        import subprocess, shutil, glob
        w = f"{fe.WORK}/ref{cut}_{h:g}"; os.makedirs(w, exist_ok=True)
        subprocess.run([sys.executable, "augmesh.py", str(h), str(cut)], env=dict(os.environ, WORK=w), check=True)
        fe.WORK = w; m = fe.Model("drill_leg_L_auger", h); X = m.X
        src = open("units.py").read(); body = src.split('if part == "drill_leg_L_auger":')[1].split('for nm, d, end in')[0]
        g = dict(np=np, fe=fe, m=m, X=X, info={}); exec("if 1:" + body, g)
        xs, xm, F = 80.0, 11.0, 100.0; dv = np.array((0, 0, 1.)); end = (30, 34.7); xe = sum(end) / 2; Re = F * (xs - xm) / (xe - xm); Rm = Re - F; rin = g["rin"]
        fe_ = g["band"](*end, -dv); fm = g["band"](9.3, 12.8, dv)
        P = g["cutload"](F * dv, xs - g["CUT"]) + m.load(fe_, -Re * dv, weight=lambda C, N: np.maximum(-(C @ dv) / rin(C), 0)) + m.load(fm, Rm * dv, weight=lambda C, N: np.maximum((C @ dv) / rin(C), 0))
        far = [int(np.argmin(((X - p) ** 2).sum(1))) for p in ((9.5, 0, -9.5), (9.5, 0, 9.5), (9.5, 9.5, 0))]; skip = np.r_[m.nodes(g["cut"]), m.nodes(fe_), m.nodes(fm), far]
        r = m.solve("ref_drill", P, "PPA-CF", [([far[0]], (1, 2, 3)), ([far[1]], (1, 2)), ([far[2]], (1,))]); show(f"h {h}, cut at {cut}", m, r, skip)
    json.dump(out, open(f"refine_{what}.json", "w"), indent=1)
if what == "frame":
    # side wall under the stone and the tail block under the 45 degree rope, finer where it matters
    for tag, fine in (("h 1.5, 0.8 at the spots", ((90, 12, -5, 7, .8), (62.5, -3.1, -18, 5, .7))),):
        m = fe.Model("frame", 1.5, fine); X = m.X
        src = open("units.py").read().split('if part == "frame":')[1].split('if part == "drill_leg_L":')[0]
        g = dict(np=np, fe=fe, m=m, X=X, info={}, part="frame", tag="_ref" if fine else "", ALL=(1, 2, 3))
        g["nodes"] = lambda pred: np.flatnonzero(pred(X[:, 0], X[:, 1], X[:, 2]))
        def solve(name, P, fix, skip, mat="PPA-CF", radial=None):
            if name not in ("side", "ropeX", "ropeY"): 
                raise SystemExit_()
            r = m.solve(f"frame_ref_{name}", P, mat, fix, radial); g["R"][name] = (r, skip); return r
        g["solve"] = solve; g["R"] = {}
        code = "if 1:" + src.split('    front = m.faces')[0]
        exec(code, g)
        side = "\n".join(l for l in src.split("\n") if l.strip().startswith('hit("side"'))
        exec("if 1:\n    front = None\n" + side, g)
        rs = g["R"]; show(tag + " side stone, per 100 N", m, rs["side"][0], rs["side"][1])
        show(tag + " rope 45 deg, per 100 N", m, fe.combine([rs["ropeX"][0], rs["ropeY"][0]], [.7071, .7071]), np.r_[rs["ropeX"][1], rs["ropeY"][1]])
    json.dump(out, open(f"refine_{what}.json", "w"), indent=1)
