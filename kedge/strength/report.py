"""Combines the unit solves into the load cases, safety factors and pictures.  python report.py [--pictures]  -> results.json, table.md, img/"""
import json, math, os, sys, numpy as np, fe
W = fe.WORK; M = 0.2576; V = 7.0; G = 9.81
H = dict(frame=1.5, drill_leg_L=.9, drill_leg_L_auger=1.1, cap_L=.9, leg_carrier=.9, righting_leg=1.0, cover_top=1.1, cover_belly=1.1, tail_plate=1.0, hatch=.8)
NAME = dict(frame="frame with rope post", drill_leg_L="arm (holds the drill motor)", drill_leg_L_auger="drill", cap_L="hinge cap", leg_carrier="leg motor holder", righting_leg="leg", cover_top="top cover", cover_belly="belly cover", tail_plate="tail cover", hatch="hatch")
STUFF = {p: "PETG" if p in ("cover_top", "cover_belly", "hatch") else "PPA-CF" for p in H}
models = {}; info = {}
for p, h in H.items():
    f = f"{W}/info_{p}.json"
    if os.path.exists(f): info[p] = json.load(open(f)); models[p] = fe.Model(p, h)
def U(part, name): return fe.get(f"{part}_{name}", models[part])
def spring(k_Nmm, m=M): return V * math.sqrt(k_Nmm * 1000 * m)          # peak force of a mass on a spring hitting at V
rows = []; store = {}; SKIP = {}
def add(part, load, force, terms, note="", signs=False):
    """terms: list of (unit name, factor). signs: a load that can act both ways, the worse is kept"""
    got = [U(part, n) for n, _ in terms]; rs = [g[0] for g in got]; skip = np.unique(np.concatenate([g[1] for g in got])); best = None
    for sg in ((1, -1) if signs else (1,)):
        r = fe.combine(rs, [sg * w for _, w in terms]); pk = r.peak(skip); mat = STUFF[part]; sfa = MAT(mat)[2] / max(pk["along"], 1e-6); sfx = MAT(mat)[3] / max(pk["across"], 1e-6)
        if best is None or min(sfa, sfx) < min(best[0], best[1]): best = (sfa, sfx, pk, r)
    sfa, sfx, pk, r = best; key = f"{part}|{load}"; store[key] = (r, pk); SKIP[key] = skip
    rows.append(dict(part=part, load=load, force=force, material=STUFF[part], along=pk["along"], across=pk["across"], along_peak=pk["along_peak"], across_peak=pk["across_peak"], along_at=pk["along_at"], across_at=pk["across_at"],
                     sf_along=sfa, sf_across=sfx, pla_along=39 / max(pk["along"], 1e-6), pla_across=35 / max(pk["across"], 1e-6), note=note))
MAT = lambda m: fe.MAT[m]
impact = {}
if "frame" in info:
    I = info["frame"]; kn = M * V ** 2 / 0.004 ** 2 / 1000                    # nose: 7 m/s taken up in 4 mm of soft nose, N/mm
    for c in ("front", "corner", "side", "lobe"):
        e = I[c]; kf = e["N"] / abs(e["give_mm"]); k = 1 / (1 / kf + 1 / kn) if c in ("front", "corner") else kf; m = e["meff_kg"]; F = spring(k, m); impact[c] = dict(k_frame=kf, k=k, meff=m, F=F)
    for n, a, F in (("rope 80 N straight", 0, 80), ("rope 120 N straight", 0, 120)): add("frame", n, F, [("ropeX", F / 100)])
    for F in (80, 120): add("frame", f"rope {F} N, 45 deg sideways", F, [("ropeX", F / 100 * .7071), ("ropeY", F / 100 * .7071)], "frame held rigid at the arm hinges", signs=False)
    for c, t in (("front", "stone, nose first"), ("corner", "stone, nose corner 45 deg"), ("side", "stone, side wall"), ("lobe", "stone, side at the hinge")): add("frame", t, impact[c]["F"], [(c, impact[c]["F"] / 100)])
    add("frame", "stepped on, lying on its belly", 500, [("step_top", 1)]); add("frame", "stepped on, lying on its side", 500, [("step_side", 1)])
FL = impact.get("lobe", {}).get("F", 1500)
if "drill_leg_L" in info and "drill_leg_L_auger" in info:
    ma, mg = models["drill_leg_L"], models["drill_leg_L_auger"]
    # how far the drill's tip gives under 100 N at 80 mm from the hinge: the arm's neck turns, the drill itself bends
    r, _ = U("drill_leg_L", "side_z"); sel = (ma.X[:, 0] > 27) & (ma.X[:, 0] < 34); A = np.c_[np.ones(sel.sum()), ma.X[sel, 0] - 31]; c = np.linalg.lstsq(A, r.U[sel, 2], rcond=None)[0]; d_arm = c[0] + c[1] * (80 - 31)
    r, _ = U("drill_leg_L_auger", "side_z"); X = mg.X; ring = lambda a, b: (X[:, 0] > a) & (X[:, 0] < b)
    u = lambda a, b: r.U[ring(a, b), 2].mean(); xm, um, xe, ue = 11, u(9.5, 12.5), 32, u(30, 34); at = lambda x: um + (ue - um) * (x - xm) / (xe - xm)
    xs_ = X[X[:, 0] > 44, 0]; A = np.c_[np.ones_like(xs_), xs_ - 50]; c = np.linalg.lstsq(A, r.U[X[:, 0] > 44, 2], rcond=None)[0]
    d_drill = (c[0] + c[1] * 30) - at(80) + 100 * 28 ** 3 / (3 * 4300 * math.pi * 7.5 ** 4 / 64)
    d_tot = abs(d_arm) + abs(d_drill); kd = 100 / d_tot; Fd = spring(kd, 0.15); impact["drill"] = dict(give_per_100N=d_tot, k=kd, meff=0.15, F=Fd)
    for part in ("drill_leg_L_auger", "drill_leg_L"):
        for T in (80, 120):
            f = T / 2 * 1.31; add(part, f"rope {T} N straight (both drills)", round(f), [("side_z", f / 100)], "side force on one drill", signs=True)
            add(part, f"rope {T} N, 45 deg (both drills)", round(f), [("side_z", f * .7071 / 100), ("side_y", f * .7071 / 100)], "side force on one drill", signs=True)
        add(part, "stone against the drill, side (arm out)", Fd, [("side_z", Fd / 100)], signs=True)
        add(part, "stepped on, arm out, at 60 mm", 500, [("side_z60", 5)], signs=True)
    add("drill_leg_L_auger", "drill held by a stone, motor stalled", "0.2 N m + 52 N", [("blocked", 1)], signs=True)
    add("drill_leg_L", "drill held by a stone, motor stalled", "0.2 N m", [("torque", 1)], signs=True)
if "cap_L" in info:
    add("cap_L", "stone, side on the cap", FL, [("side", FL / 100)], "force from the frame's give at the hinge"); add("cap_L", "stepped on the cap", 500, [("side", 5)])
if "leg_carrier" in info:
    a = impact.get("front", {}).get("F", 2000) / M; Fm = 0.0102 * a
    add("leg_carrier", "leg motor stalled", "0.21 N m", [("torque", 1)], signs=True); add("leg_carrier", "landing: the motor's own weight", Fm, [("g_y", Fm / 120)], f"10 g at {a/G:.0f} g", signs=True)
if "righting_leg" in info:
    kl = 100 / abs(info["righting_leg"]["padY_give_mm"]); Fl = spring(kl, 0.15); impact["leg"] = dict(k=kl, meff=0.15, F=Fl)
    add("righting_leg", "motor stalled or held (0.61 N m at the hinge)", 5.0, [("padZ", .05)], signs=True)
    add("righting_leg", "stone against the foot, side (leg out)", Fl, [("padY", Fl / 100)], signs=True)
    add("righting_leg", "stepped on, leg out, foot unsupported underneath", 500, [("padZ", 5)], signs=True)
for p in ("cover_top", "cover_belly", "hatch"):
    if p not in info: continue
    add(p, "stepped on (heel, 30 x 17 mm)", 500, [("shoe", 1)], signs=False)
    k = 100 / max(abs(info[p]["stone_give_mm"]), 1e-3); F = spring(k); impact[p] = dict(k=k, meff=M, F=F); add(p, "stone under it at 7 m/s", F, [("stone", F / 100)], "upper bound: all the dart's weight on one spot, nothing behind the cover")
if "tail_plate" in info:
    kf = impact.get("front", {}).get("k_frame", 3000); F = spring(1 / (1 / kf + 1 / kf)); add("tail_plate", "stone, tail first", F, [("stone", F / 100)])
json.dump(dict(rows=rows, impact=impact, meshes=info), open("results.json", "w"), indent=1, default=float)
def fmt(x): return ">20" if x > 20 else f"{x:.2f}" if x < 3 else f"{x:.1f}"
lines = ["| part (material) | load | force N | along MPa | across MPa | SF along | SF across | PLA along / across |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    f = r["force"] if isinstance(r["force"], str) else f"{r['force']:.0f}"
    lines.append(f"| {NAME[r['part']]} ({r['material']}) | {r['load']} | {f} | {r['along']:.0f} | {r['across']:.0f} | {fmt(r['sf_along'])} | {fmt(r['sf_across'])} | {fmt(r['pla_along'])} / {fmt(r['pla_across'])} |")
open("table.md", "w").write("\n".join(lines) + "\n"); print("\n".join(lines)); print(json.dumps(impact, default=float))
if "--pictures" in sys.argv:
    os.makedirs("img", exist_ok=True)
    for p in {r["part"] for r in rows}:
        bad = sorted([r for r in rows if r["part"] == p], key=lambda r: min(r["sf_along"], r["sf_across"]))
        for i, r in enumerate(bad[:2]):
            if i and min(r["sf_along"], r["sf_across"]) >= 2: break
            res, pk = store[f"{p}|{r['load']}"]; which = "along" if r["sf_along"] < r["sf_across"] else "across"
            res.picture(f"img/{p}_{i+1}.png", pk[which + "_at"], which, f"{NAME[p]}: {r['load']} - {pk[which]:.0f} MPa {which} the layers (red ring: the worst spot)")
            r["picture"] = f"img/{p}_{i+1}.png"
    json.dump(dict(rows=rows, impact=impact, meshes=info), open("results.json", "w"), indent=1, default=float)
