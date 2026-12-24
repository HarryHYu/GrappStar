"""Do the parts bump into each other: over the whole way down and up, when the spindle lets the screw go, when it winds?  python check.py"""
import itertools, math, sys, numpy as np, trimesh, parts as P
rz = lambda m, a, d=0.: (lambda k: (k.apply_transform(trimesh.transformations.rotation_matrix(math.radians(a), (0, 0, 1))), k.apply_translation((0, 0, d)), k)[2])(m.copy())
def v(a, b):
    if (a.bounds[0] > b.bounds[1]).any() or (b.bounds[0] > a.bounds[1]).any(): return 0.
    return P.both(a, b)
def heads():
    """screw heads 3 high, 5.5 wide: tower and base, lid, finger, rollers, rover"""
    h = lambda a, d: P.hole(2.75, a, np.array(a, float)+np.array(d, float)*3); y = P.U_IN+P.UT; f = [h((x, s*y, P.B0+P.BT+6), (0, s, 0)) for s in (-1, 1) for x in (-7.5, 10)]+[h((P.U_X1, s*14.5, z), (-1, 0, 0)) for s in (-1, 1) for z in (P.T0+14, P.T0+27)]
    f += [h((P.RAX, 3.3-P.RL_W, P.DLINE-6), (0, -1, 0)), h((P.RBX+4, 5.1-P.RL_W, P.RBZ+3), (0, -1, 0))]; t = P.C0+P.O_MF+P.K.MB[2]+3.2
    return trimesh.util.concatenate(f), trimesh.util.concatenate([h((*p, t), (0, 0, 1)) for p in P.LID]+[h((-14.2-2, 0, P.C0+P.O_FL+3.4), (-1, 0, 0))])
def run():
    bad = []; G, SP, DR, B, T, C, L, FI, M = P.ground(), P.spindle(), P.drum(), P.base(), P.tower(), P.carriage(), P.lid(), P.finger(), P.motor(); RA, RB = P.rollers(); HF, HM = heads()
    def t(tag, A, B_, tol=.4):
        for (a, x), (b, y) in itertools.product(A.items(), B_.items()):
            q = v(x, y); bad.append((tag, a, b, round(q, 1))) if q > tol else None
    fix = dict(base=B, tower=T, roller_up=RA, roller_low=RB, heads=HF); [t("standing", {a: fix[a]}, {b: fix[b]}) for a, b in itertools.combinations(fix, 2)]
    ride = dict(carriage=C, lid=L, finger=FI, motor=M, heads2=HM); [t("carriage unit", {a: ride[a]}, {b: ride[b]}) for a, b in itertools.combinations(ride, 2) if (a, b) != ("finger", "heads2")]
    t("spindle in its unit", dict(spindle=SP), dict(drum=DR, carriage=C, finger=FI, motor=M)); t("drum lifted", dict(drum=P.up(DR, P.TEETH+.15)), dict(carriage=C, motor=M)); t("screw in spindle", dict(ground=G), dict(spindle=SP))
    for d in np.linspace(0, P.WAY, 12):
        a = d/P.PITCH*360; t(f"at {d:.0f} mm", dict(spindle=rz(SP, a, d), ground=rz(G, a, d), drum=P.up(DR, d)), fix); t(f"at {d:.0f} mm", {k: P.up(m, d) for k, m in ride.items()}, fix)
    for d in (P.WAY+P.LIFT,):
        for a in range(0, 360, 45): t(f"winding, {a} deg", dict(spindle=rz(SP, a, d), drum=rz(DR, a, d)), fix)
        t("winding", {k: P.up(m, d) for k, m in ride.items()}, fix)
    # letting go: the head leaves toward the open side, and only there
    out = [v(P.trimesh.Trimesh(G.vertices+[0, -s, 0], G.faces), SP) for s in np.arange(0, 26, 1.)]; other = {n: v(P.trimesh.Trimesh(G.vertices+np.array(k)*3, G.faces), SP) for n, k in (("back", (0, 1, 0)), ("left", (1, 0, 0)), ("right", (-1, 0, 0)), ("down", (0, 0, -1)), ("up", (0, 0, 1)))}
    print("head slides out through the open side, largest overlap", round(max(out), 2), "mm3; held toward", {k: round(q) for k, q in other.items()}); 
    if max(out) > .4 or min(other.values()) < 5: bad.append(("letting go", out, other))
    d = P.WAY-1; inn = v(P.trimesh.Trimesh(rz(G, d/8*360, d).vertices+np.array([math.sin(math.radians(d/8*360)), -math.cos(math.radians(d/8*360)), 0])*6, G.faces), B); print("at the start the nut keeps the head from sliding out:", inn > 5); bad.append(("falls out at the start",)) if inn <= 5 else None
    # crown: left turn pushes, right turn slips
    push, slip = v(rz(SP, 3), DR), v(rz(SP, -3), P.up(DR, .35)); free = min(v(rz(SP, -a), P.up(DR, P.TEETH+.15)) for a in range(45)); mx = max(v(rz(SP, -a), P.up(DR, P.TEETH+.15)) for a in range(45)); print(f"drum: spindle 3 deg to the left bites ({push:.1f} mm3), 3 deg to the right rides up ({slip:.2f}), lifted 2.15 mm it slips all round ({mx:.2f})"); bad.append(("crown", push, slip, mx)) if push < 1 or slip > .4 or mx > .4 else None
    gap = P.C0+P.WAY+P.LIFT+P.O_TH-(P.B0+P.NUT); print(f"winding: feed thread {gap:.1f} mm above the nut; nut holds {min(P.NUT, 999):.0f} mm of thread when the screw is in; teeth between"); bad.append(("thread not free", gap)) if gap < 2 else None
    return bad
if __name__ == "__main__":
    b = run(); print("NO CLASH" if not b else "CLASHES"); [print("  ", x) for x in b]; sys.exit(bool(b))
