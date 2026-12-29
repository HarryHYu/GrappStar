"""One CalculiX run for each unit load of each part; the results are kept and combined in report.py.   python units.py PART [h_factor]"""
import sys, os, json, numpy as np, fe
part = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; tag = "" if k == 1 else f"@{k:g}"
H = dict(frame=1.5, drill_leg_L=.9, drill_leg_L_auger=1.1, cap_L=.9, leg_carrier=.9, righting_leg=1.0, cover_top=1.1, cover_belly=1.1, tail_plate=1.0, hatch=.8)
if part == "drill_leg_L_auger" and k != 1: sys.exit("auger: make its mesh with augmesh.py")
m = fe.Model(part, round(H[part] * k, 3)); X = m.X; info = {"nodes": len(X), "elements": len(m.T), "h": round(H[part] * k, 3)}; print(part, info, flush=True)
def nodes(pred): return np.flatnonzero(pred(X[:, 0], X[:, 1], X[:, 2]))
def solve(name, P, fix, skip, mat="PPA-CF", radial=None):
    if os.environ.get("ONLY") and name not in os.environ["ONLY"].split(): return None
    mat = os.environ.get("MATERIAL", mat)
    r = m.solve(f"{part}{tag}_{name}", P, mat, fix, radial); fe.keep(f"{part}{tag}_{name}", r, skip); print(name, r.peak(skip), flush=True); return r
ALL = (1, 2, 3)

if part == "frame":
    post = m.faces(lambda C, N: (np.hypot(C[:, 0] - 156, C[:, 1]) < 3.3) & (C[:, 0] < 156) & (np.abs(C[:, 2] + 3) < 1.9))
    piv = nodes(lambda x, y, z: (np.hypot(x - 50, z - 11) < 5.2) & (np.abs(y) > 10)); scr = nodes(lambda x, y, z: (np.hypot(x - 38.5, z - 9.3) < 2.6) & (np.abs(y) > 12))
    sup = [(np.r_[piv, scr], ALL)]; sk = np.r_[m.nodes(post), piv, scr]
    solve("ropeX", m.load(post, [100, 0, 0], weight=lambda C, N: np.maximum(-N[:, 0], 0)), sup, sk)
    solve("ropeY", m.load(post, [0, 100, 0], weight=lambda C, N: np.maximum(-N[:, 1], 0)), sup, sk)
    # ---- the whole dart in a hit: the frame and what it carries push back by their inertia (inertia relief)
    vn = np.zeros(len(X)); np.add.at(vn, m.T[:, 4:].ravel(), np.repeat(m.vol / 6, 6)); mass = vn / vn.sum() * 48.6        # g
    def box(x=(-99, 999), y=(-99, 99), z=(-99, 99)): return nodes(lambda a, b, c: (a >= x[0]) & (a <= x[1]) & (b >= y[0]) & (b <= y[1]) & (c >= z[0]) & (c <= z[1]))
    for g, s in [(24.1, box((44, 56), (12, 27), (2, 18))), (24.1, box((44, 56), (-27, -12), (2, 18))), (18.2, box((22, 44), (-12, 12), (-10, 18))), (10.5, box((42, 58), (-13, 13), (-10, 14))),
                 (44.6, np.r_[box((69, 73), (-13.5, 13.5), (-18, -3)), box((90, 94), (-13.5, 13.5), (-18, -3)), box((108, 112), (-13.5, 13.5), (-18, -3)), box((129, 133), (-13.5, 13.5), (-18, -3))]),
                 (31., box((60, 152), (-13.3, 13.3), (0, 8))), (15.4, box((60, 156), (-13.5, 13.5), (8, 23))), (8., box((150, 156.1), (-21, 21))), (9., box((15, 21), (-21, 21)))]:
        assert len(s), g; np.add.at(mass, s, g / len(s))
    M = mass.sum() / 1000; cg = (mass[:, None] * X).sum(0) / mass.sum(); r_ = X - cg; I = np.einsum("i,ij->", mass, r_ ** 2) * np.eye(3) - np.einsum("i,ij,ik->jk", mass, r_, r_)
    fixn = [int(np.argmin(((X - p) ** 2).sum(1))) for p in ((40, -12, -15), (130, -12, -15), (40, 12, -15))]
    f321 = [([fixn[0]], ALL), ([fixn[1]], (2, 3)), ([fixn[2]], (3,))]
    def hit(name, faces, force, weight=None):
        P = m.load(faces, force, weight); F = P.sum(0); Mo = np.cross(r_, P).sum(0); a = F / mass.sum(); al = np.linalg.solve(I, Mo); P = P - mass[:, None] * (a + np.cross(al, r_))
        r = solve(name, P, f321, np.r_[m.nodes(faces), fixn])
        if r is None: return
        # give of the hit spot: its movement after the whole body's rigid movement is taken away
        W = mass; u = r.U; tm = (W[:, None] * u).sum(0) / W.sum(); rot = np.linalg.solve(I, (W[:, None] * np.cross(r_, u - tm)).sum(0)); d = u - tm - np.cross(rot, r_)
        sp = m.nodes(faces); give = float(d[sp].mean(0) @ (np.array(force) / np.linalg.norm(force))); c = X[sp].mean(0); e = np.array(force) / np.linalg.norm(force)
        arm = np.linalg.norm(np.cross(c - cg, e)); rho2 = e @ np.zeros(3) + 46.0 ** 2
        info[name] = dict(N=float(np.linalg.norm(force)), give_mm=give, at=np.round(c, 1).tolist(), lever_mm=float(arm), meff_kg=float(0.2576 / (1 + arm ** 2 / rho2)))
    front = m.faces(lambda C, N: (C[:, 0] < 21) & (N[:, 0] < -.7))
    hit("front", front, [100, 0, 0])
    hit("corner", m.faces(lambda C, N: (C[:, 0] < 21) & (N[:, 0] < -.7) & (C[:, 2] < -8)), [70.7, 0, 70.7])
    hit("side", m.faces(lambda C, N: (np.hypot(C[:, 0] - 90, C[:, 2] + 5) < 4) & (N[:, 1] < -.6) & (C[:, 1] > 10)) if False else m.faces(lambda C, N: (np.hypot(C[:, 0] - 90, C[:, 2] + 5) < 4) & (N[:, 1] > .6) & (C[:, 1] > 11)), [0, -100, 0])
    ymax = X[(X[:, 0] > 30) & (X[:, 0] < 56), 1].max()
    hit("lobe", m.faces(lambda C, N: (C[:, 0] > 30) & (C[:, 0] < 56) & (C[:, 1] > ymax - 1.5) & (N[:, 1] > .7)), [0, -100, 0])
    # ---- a shoe on it: 500 N
    bot = nodes(lambda x, y, z: z < -19.2); top = m.faces(lambda C, N: (N[:, 2] > .7) & (C[:, 2] > 12))
    solve("step_top", m.load(top, [0, 0, -500]), [(bot, (3,)), ([fixn[0]], (1, 2)), ([fixn[1]], (2,))], np.r_[bot, m.nodes(top)])
    lo = X[:, 1].min(); under = nodes(lambda x, y, z: y < lo + 6.5)
    up = m.faces(lambda C, N: (N[:, 1] > .7) & (C[:, 1] > X[:, 1].max() - 6.5))
    solve("step_side", m.load(up, [0, -500, 0]), [(under, (2,)), ([int(under[X[under, 0].argmin()])], (1, 3)), ([int(under[X[under, 0].argmax()])], (3,))], np.r_[under, m.nodes(up)])

if part == "drill_leg_L":
    bore = nodes(lambda x, y, z: (np.hypot(x, z) < 4.75) & (np.hypot(x, z) > 3.9)); horn = nodes(lambda x, y, z: z < -15.5)
    rad = (bore, (0, 0, 0), (0, 1, 0)); sup = [(horn, (1, 3))]; sk = np.r_[bore, horn]
    def band(x0, x1, d):
        """outer faces of the neck or tongues between x0 and x1 that look towards d"""
        d = np.array(d, float); return m.faces(lambda C, N: (C[:, 0] >= x0) & (C[:, 0] <= x1) & (N @ d > .35) & (np.hypot(C[:, 1] - .6, C[:, 2] - .6) > 6.2))
    for nm, d, end in (("z", (0, 0, 1), (30, 34.7)), ("y", (0, 1, 0), (22.5, 26.3))):
        for tagx, xs in (("", 80.0), ("60", 60.0)):
            if nm == "y" and tagx: continue
            F = 100.0; xm = 11.0; xe = (end[0] + end[1]) / 2; Re = F * (xs - xm) / (xe - xm); Rm = Re - F; dv = np.array(d, float)
            fe_ = band(*end, -dv); fm = band(9.0, 13.0, dv)
            P = m.load(fe_, Re * dv, weight=lambda C, N: np.maximum(-(N @ dv), 0)) + m.load(fm, -Rm * dv, weight=lambda C, N: np.maximum(N @ dv, 0))
            solve("side_" + nm + tagx, P, sup, np.r_[sk, m.nodes(fe_), m.nodes(fm)], radial=rad)
    # motor's own torque on the arm (drill held, motor at stall, 0.2 N m): a couple on the motor's two flats
    inner = lambda s: m.faces(lambda C, N: (C[:, 0] > 14) & (C[:, 0] < 24) & (np.hypot(C[:, 1] - .6, C[:, 2] - .6) < 8) & (N[:, 2] * s > .9))
    a_, b_ = inner(1), inner(-1); gap = abs(m.C[a_, 2].mean() - m.C[b_, 2].mean()); info["motor_flats"] = float(gap)
    P = m.load(a_, [0, 200 / 9.5, 0]) + m.load(b_, [0, -200 / 9.5, 0]); solve("torque", P, sup, np.r_[sk, m.nodes(a_), m.nodes(b_)], radial=rad)

if part == "drill_leg_L_auger":
    CUT = X[:, 0].max()
    cut = m.faces(lambda C, N: (C[:, 0] > CUT - .01) & (N[:, 0] > .9)); cc = (m.C[cut] * m.A[cut][:, None]).sum(0) / m.A[cut].sum(); info["cut"] = float(CUT)
    def cutload(F, dx):
        """a sideways force F that really acts dx mm beyond the cut face: the force and its bending moment on the face"""
        F = np.array(F, float); mag = np.linalg.norm(F); d = F / mag; P = m.load(cut, F); proj = lambda C: (C - cc) @ d
        I = (m.A[cut] * proj(m.C[cut]) ** 2).sum()
        for q in (3, 4, 5): pass
        ax = -dx * mag * m.A[cut] * proj(m.C[cut]) / I
        for q in (3, 4, 5): np.add.at(P, (m.F[cut, q], 0), ax / 3)
        return P
    rin = lambda C: np.hypot(C[:, 1], C[:, 2])
    def band(x0, x1, d):
        d = np.array(d, float); return m.faces(lambda C, N: (C[:, 0] >= x0) & (C[:, 0] <= x1) & (rin(C) > 7.3) & (rin(C) < 8.75) & (np.einsum("ij,ij->i", N, C * [0, 1, 1]) < -.5 * rin(C)) & (C @ d > .35 * rin(C)))
    far = [int(np.argmin(((X - p) ** 2).sum(1))) for p in ((9.5, 0, -9.5), (9.5, 0, 9.5), (9.5, 9.5, 0))]
    for nm, d, end in (("z", (0, 0, 1), (30, 34.7)), ("y", (0, 1, 0), (23, 26.5))):
        for tagx, xs in (("", 80.0), ("60", 60.0)):
            if nm == "y" and tagx: continue
            F = 100.0; xm = 11.0; xe = (end[0] + end[1]) / 2; Re = F * (xs - xm) / (xe - xm); Rm = Re - F; dv = np.array(d, float)
            fe_ = band(*end, -dv); fm = band(9.3, 12.8, dv)
            # on the drill: the soil F along d at xs, the neck's end -Re d (it presses the wall on the -d side outwards), the mouth +Rm d
            P = cutload(F * dv, xs - CUT) + m.load(fe_, -Re * dv, weight=lambda C, N: np.maximum(-(C @ dv) / rin(C), 0)) + m.load(fm, Rm * dv, weight=lambda C, N: np.maximum((C @ dv) / rin(C), 0))
            sup = [([far[0]], (1, 2, 3)), ([far[1]], (1, 2)), ([far[2]], (1,))] if nm == "y" else [([far[0]], (1, 2, 3)), ([far[1]], (1, 2)), ([far[2]], (1,))]
            solve("side_" + nm + tagx, P, sup, np.r_[m.nodes(cut), m.nodes(fe_), m.nodes(fm), far])
    # the thread held by a stone: 0.2 N m on the outer part, and the thread's pull 52 N; the nut's hex pocket holds it
    hexf = nodes(lambda x, y, z: (x > 41) & (x < 50) & (np.hypot(y, z) < 3.6) & (np.hypot(y, z) > 2.5))
    P = m.load(cut, [52.0, 0, 0]); C = m.C[cut] - cc; J = (m.A[cut] * (C[:, 1] ** 2 + C[:, 2] ** 2)).sum(); tf = 200.0 * m.A[cut][:, None] * np.c_[0 * C[:, 0], -C[:, 2], C[:, 1]] / J
    for q in (3, 4, 5): np.add.at(P, m.F[cut, q], tf / 3)
    solve("blocked", P, [(hexf, ALL)], np.r_[m.nodes(cut), hexf])

if part == "cap_L":
    scr = nodes(lambda x, y, z: (np.hypot(x - 38.5, z - 9.4) < 2.5) & (np.ones_like(x) > 0)); coup = nodes(lambda x, y, z: (np.hypot(x - 50, z - 11) < 4.5) & (np.hypot(x - 50, z - 11) > 3.8))
    ymax = X[:, 1].max(); outer = m.faces(lambda C, N: (N[:, 1] > .8) & (C[:, 1] > ymax - .3) & (np.hypot(C[:, 0] - 43, C[:, 2] - 11) < 6))
    flange = nodes(lambda x, y, z: (y > ymax - 3.6) & (y < ymax - 2.0)); back = m.faces(lambda C, N: (N[:, 1] < -.9) & (C[:, 1] > ymax - 3.6)); bn = m.nodes(back)
    P = m.load(outer, [0, -100, 0]); solve("side", P, [(scr, ALL), (coup, (1, 3)), (bn, (2,))], np.r_[scr, coup, bn, m.nodes(outer)])
    info["ymax"] = float(ymax)
    r, _ = fe.get(f"{part}{tag}_side", m); info["side_give_mm"] = float(-r.U[m.nodes(outer), 1].mean())

if part == "leg_carrier":
    base = nodes(lambda x, y, z: z < -17.6)
    def wall(ax, s, lim=None): return np.flatnonzero((lambda C, N: (N[:, ax] * s > .9) & (C[:, 0] > 27.2) & (C[:, 0] < 39) & (np.abs(C[:, 1]) < 6.4) & (C[:, 2] > -15) & (N[:, ax] * (C[:, ax] - (33 if ax == 0 else 0)) < 0))(m.C, m.N))
    yp, ym = wall(1, -1), wall(1, 1); xp, xm = wall(0, -1), wall(0, 1)
    top = lambda f: f[m.C[f, 2] > 0]; low = lambda f: f[m.C[f, 2] < -6]
    info["walls"] = [len(yp), len(ym), len(xp), len(xm)]
    back = nodes(lambda x, y, z: (np.abs(y) > 7.35) & (z > -14)); held = [(base, ALL), (back, (2,))]
    def some(f, pred): g = f[pred(m.C[f])]; return g if len(g) else f
    print("walls", info["walls"])
    if len(yp) and len(ym): solve("torque", m.load(some(yp, lambda C: C[:, 0] > 33), [0, 19, 0]) + m.load(some(ym, lambda C: C[:, 0] < 33), [0, -19, 0]), held, np.r_[base])
    if len(yp): solve("g_y", m.load(yp, [0, 120, 0]), held, np.r_[base, m.nodes(yp)])
    if len(xp): solve("g_x", m.load(xp, [120, 0, 0]), held, np.r_[base, m.nodes(xp)])

if part == "righting_leg":
    bore = nodes(lambda x, y, z: (np.hypot(x, z) < 3.55) & (np.abs(y) > 6))
    pad = m.faces(lambda C, N: (C[:, 0] > 120) & (N[:, 2] > .8)); pads = m.faces(lambda C, N: (C[:, 0] > 120) & (C[:, 1] > 0) & (N[:, 1] > .5))
    sup = [(bore, ALL)]
    solve("padZ", m.load(pad, [0, 0, -100]), sup, np.r_[bore, m.nodes(pad)])
    solve("padY", m.load(pads, [0, -100, 0]), sup, np.r_[bore, m.nodes(pads)])
    for nm, f, ax in (("padZ", pad, 2), ("padY", pads, 1)):
        r, _ = fe.get(f"{part}{tag}_{nm}", m); info[nm + "_give_mm"] = float(-r.U[m.nodes(f), ax].mean())

if part in ("cover_top", "cover_belly", "hatch", "tail_plate"):
    lo, hi = X.min(0), X.max(0)
    if part == "tail_plate":
        rim = m.faces(lambda C, N: (N[:, 0] < -.9) & (C[:, 0] < lo[0] + .3) & ((np.abs(C[:, 1]) > 11) | (C[:, 2] < -12) | (C[:, 2] > 12))); rn = m.nodes(rim)
        face = m.faces(lambda C, N: (N[:, 0] > .9) & (C[:, 0] > hi[0] - .6))
        solve("stone", m.load(face, [-100, 0, 0]), [(rn, (1,)), ([int(rn[0])], (2, 3)), ([int(rn[-1])], (2, 3))], np.r_[rn, m.nodes(face)], mat="PPA-CF")
    else:
        s = -1 if part == "cover_belly" else 1                                                   # which way is outside
        edge = nodes(lambda x, y, z: (z < lo[2] + 1.3) if s > 0 else (z > hi[2] - 1.3))
        cx = (lo[0] + hi[0]) / 2
        def outside(pred): return m.faces(lambda C, N: (N[:, 2] * s > .5) & pred(C))
        heel = outside(lambda C: (np.abs(C[:, 0] - cx) < min(15, (hi[0] - lo[0]) / 2)) & (np.abs(C[:, 1]) < 8.5)); dot = outside(lambda C: np.hypot(C[:, 0] - cx, np.abs(C[:, 1]) - (0 if part != "cover_top" else 7)) < 3.5)
        sup = [(edge, (3,)), ([int(edge[X[edge, 0].argmin()])], (1, 2)), ([int(edge[X[edge, 0].argmax()])], (2,))]
        solve("shoe", m.load(heel, [0, 0, -500 * s]), sup, np.r_[edge, m.nodes(heel)], mat="PETG")
        solve("stone", m.load(dot, [0, 0, -100 * s]), sup, np.r_[edge, m.nodes(dot)], mat="PETG")
        if not os.environ.get("ONLY"): r, _ = fe.get(f"{part}{tag}_stone", m); info["stone_give_mm"] = float(-s * r.U[m.nodes(dot), 2].mean())
json.dump(info, open(f"{fe.WORK}/info_{part}{tag}.json", "w")); print("INFO", json.dumps(info))
