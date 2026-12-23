"""Do the parts bump into each other, over the whole draw and shot, with the scoop on board?  Do the locks lock?  python check.py
Closed meshes, exact cuts (manifold).  Bodies that touch on purpose (screwed faces) have 0 volume in common."""
import math, os, sys, itertools
import numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(1, H+"/../../one_scoop")
import parts as P, scoop_cad as SC
import cadquery as cq
def mesh(w):
    v, t = w.combine().val().tessellate(.05, .15); m = trimesh.Trimesh([q.toTuple() for q in v], t); m.merge_vertices(); assert m.is_volume, "open mesh"; return m
def mv(m, d): m = m.copy(); m.apply_translation(d); return m
def common(a, b):
    if (a.bounds[0] > b.bounds[1]).any() or (b.bounds[0] > a.bounds[1]).any(): return 0.
    return abs(trimesh.boolean.intersection([a, b], engine="manifold").volume)
OPEN = 14
def deck_inv():
    """deck frame -> rail frame"""
    t = P.T; R = trimesh.transformations.rotation_matrix(t, (0, 1, 0)); A = trimesh.transformations.translation_matrix
    return A((P.X0, 0, P.WZ))@R@A((0, 0, -P.ZR))
def scoop(s):
    m = SC.solid(SC.par(s, keelx=1.5));      # keel 1.5 x thicker: ../../one_scoop/NOSE.md
    T = np.array([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]); m.apply_transform(T); m.apply_translation((0, 0, P.FLOOR-m.bounds[0][2]+.05)); return m
def seat(sc, pu):
    """push the scoop back against the pusher until it touches"""
    lo, hi = 0., 260.
    for _ in range(18):
        c = (lo+hi)/2
        if common(mv(sc, (c, 0, 0)), pu) > .5: lo = c
        else: hi = c
    return hi+.05
def rail_set(red=None):
    o = dict(rail_rear=mesh(P.rail_rear()), rail_front=mesh(P.rail_front()), splL=mesh(P.splice(1)), splR=mesh(P.splice(-1)), block=mesh(P.hook_block()), hook_pin=mesh(P.hook_pin()), pin=mesh(P.spring_pin()), bumpL=mesh(P.bumper(1)), bumpR=mesh(P.bumper(-1)))
    for n in ("winch_box", "winch_cheek", "line_tray", "crank"): m = mesh(P.P[n][0]()); m.apply_translation((P.WX, 0, P.WZ0)); m.apply_transform(deck_inv()); o[n] = m
    o["heads"] = trimesh.util.concatenate([mesh(w) for w in P.screw_heads()[0]])
    m = mesh(P.box(-60, P.WX+P.BX-4.1, -150, 150, -8, -.1)); m.apply_transform(deck_inv()); o["deck"] = m
    for n, f in (("rear_foot", P.rear_foot), ("front_leg", P.front_leg)): m = mesh(f()); m.apply_transform(deck_inv()); o[n] = m
    return o
def spring(x): L = P.PIN_X-(P.TAB_X+x)-16; return mesh(cq.Workplane(obj=cq.Solid.makeCylinder(8, L, cq.Vector(P.TAB_X+x+8, 0, P.SP_Z), cq.Vector(1, 0, 0))))
def run():
    bad = []; F = rail_set(); hooks = {d: (mesh(P.hook(1, d)), mesh(P.hook(-1, d))) for d in (0, OPEN)}; sl, pu = mesh(P.sled()), mesh(P.pusher())
    def test(tag, A, B, tol=.5):
        for (a, m), (b, n) in itertools.product(A.items(), B.items()):
            v = common(m, n)
            if v > tol: bad.append((tag, a, b, round(v, 1)))
    names = list(F)
    for i, a in enumerate(names):
        for b in names[i+1:]:
            v = common(F[a], F[b]); 
            if v > .5: bad.append(("standing", a, b, round(v, 1)))
    test("hooks shut", dict(hL=hooks[0][0], hR=hooks[0][1]), {**F, "sled": sl, "pusher": pu}); test("hooks open", dict(hL=hooks[OPEN][0], hR=hooks[OPEN][1]), F)
    test("sled/pusher", dict(sled=sl), dict(pusher=pu))
    for s in (.60, .70):
        sc = scoop(s); x0 = seat(sc, pu); sc = mv(sc, (x0, 0, 0)); print(f"scoop {s}: leading edge at x {sc.bounds[1][0]:.0f}, line end at x {sc.bounds[0][0]:.0f}, z up to {sc.bounds[1][2]:.0f}, widest {np.ptp(sc.bounds[:,1]):.0f}")
        test(f"scoop {s} drawn", dict(scoop=sc), {**F, "sled": sl, "hL": hooks[0][0], "hR": hooks[0][1]})
        for d in [f*P.HOME for f in (.02, .08, .25, .5, .75, 1)]: test(f"scoop {s} at {d}", dict(scoop=mv(sc, (d, 0, 0))), F)
        for d in [P.HOME+e for e in (39, 89, 139, 209, 309)]: test(f"scoop {s} flies {d}", dict(scoop=mv(sc, (d, 0, 0))), {**F, "sled": mv(sl, (P.HOME, 0, 0)), "pusher": mv(pu, (P.HOME, 0, 0))})
        for d in range(10, 520, 30): test(f"scoop {s} falls while it leaves, {d}", dict(scoop=mv(sc, (P.HOME+d, 0, -.5*9810*math.cos(P.T)*(d/(5000 if P.D > 50 else 6000 if P.D else 7000))**2))), {**F, "pusher": mv(pu, (P.HOME, 0, 0)), **({"sled": mv(sl, (P.HOME, 0, 0))} if d > 60 else {})})      # up to 60 mm it still slides on the sled and cannot fall
        bar = mesh(P.red_bar()); test(f"bar in, scoop {s}", dict(bar=bar), {**F, "scoop": sc, "sled": sl})
        g = next((d for d in np.arange(0, 30, .5) if common(mv(sc, (d, 0, 0)), bar) > 1), None); print(f"   red bar stops the scoop after {g} mm"); 
        if g is None: bad.append(("bar does not stop the scoop", s))
    for d in [f*(P.HOME-.1) for f in (0, .02, .16, .37, .58, .79, .95, 1)]: test(f"sled at {d}", dict(sled=mv(sl, (d, 0, 0)), pusher=mv(pu, (d, 0, 0)), spring=spring(d)), F if d < 1000 else {})
    test("bar in, no scoop", dict(bar=mesh(P.red_bar())), {**F, "sled": sl, "pusher": pu})
    # the hooks snap in: sled and scoop come back, how far is the hook lifted, and is there room?
    H1 = {a: mesh(P.hook(1, a)) for a in np.arange(0, 15, .5)}; H1.update({a: H1[a] for a in ()}); lift = [next((a for a in H1 if common(mv(sl, (d, 0, 0)), H1[a]) < .02), 99) for d in np.arange(12, -1.5, -.5)]; print("sled coming back lifts the hook by at most", max(lift), "of 14 deg; at its place the hook is down again:", lift[-1] == 0 and lift[-3] == 0)
    P0 = np.array([P.HX, 0, 6.5]); side = 0
    if max(lift) > 12 or lift[-1] > 0: bad.append(("hooks do not snap in", lift))
    for s in (.60, .70):                                                                          # the scoop is put on in front and comes back with the sled
        sc = scoop(s); sc = mv(sc, (seat(sc, pu), 0, 0)); [test(f"scoop {s} drawn back, {d:.0f}", dict(scoop=mv(sc, (d, 0, 0))), {**F, "hL": hooks[OPEN][0], "hR": hooks[OPEN][1]}) for d in (P.HOME, P.HOME/2, 12, 0, -2)]
    g1 = [next((d for d in np.arange(0, 9, .25) if common(mv(sl, (d, 0, 0)), h) > .5), None) for h in hooks[0]]; free = [common(mv(sl, (d, 0, 0)), h) for d in (0, 2, 5, 12) for h in hooks[OPEN]]
    print("each hook stops the sled after", g1, "mm; hooks open let it pass:", max(free) < .5)
    if None in g1 or max(free) > .5: bad.append(("locks", g1, free))
    # the red bar comes in and goes out: lifted 21 mm, then to the left, under the line that hangs from the scoop's peak to the front end of the rail
    b0 = mesh(P.red_bar())
    for s in (.60, .70):
        sc = scoop(s); sc = mv(sc, (seat(sc, pu), 0, 0)); k = sc.vertices[sc.vertices[:, 0] > 20]; pk = k[k[:, 2].argmax()]; x = P.BAR_X[0]+8; z = pk[2]*(P.X1-x)/(P.X1-pk[0]); print(f"scoop {s}: line above the lifted bar {z-26-21:.0f} mm")
        for d in ((0, 0, 7), (0, 0, 14), (0, 0, 21), (0, 40, 21), (0, 100, 21), (0, 200, 21)): test(f"bar moves {d}, scoop {s}", dict(bar=mv(b0, d)), {**F, "scoop": sc, "sled": sl})
        if z-47 < 10: bad.append(("line too near the bar", s, z))
    for d in (-.5, -.9): test(f"sled pulled back {d}", dict(sled=mv(sl, (d, 0, 0)), pusher=mv(pu, (d, 0, 0))), F)
    # assembly: the sled must slide on at the joint, over the rear rail half alone
    on = {n: F[n] for n in ("rail_rear", "block", "rear_foot")}; [test(f"sled slides on at the joint, {d}", dict(sled=mv(sl, (d, 0, 0))), on) for d in (20, 80, 130, 160, 185, 200)]
    # winch
    W = dict(box=mesh(P.winch_box()), cheek=mesh(P.winch_cheek()), tray=mesh(P.tray()), heads=trimesh.util.concatenate([mesh(w) for w in P.screw_heads()[1]]))
    for a, b in itertools.combinations(W, 2):
        v = common(W[a], W[b]); 
        if v > .5: bad.append(("winch", a, b, round(v, 1)))
    cr, dr, pa = mesh(P.crank()), mesh(P.drum()), mesh(P.pawl()); test("winch", dict(crank=cr), {**W, "drum": dr})
    test("drum", dict(drum=dr), W); test("pawl", dict(pawl=pa), W)
    rot = lambda m, d: (lambda k: (k.apply_transform(trimesh.transformations.rotation_matrix(math.radians(d), (0, 1, 0))), k)[1])(m.copy())
    up = mesh(P.pawl(15)); gaps = {d: float(common(rot(dr, d), pa)) for d in range(0, 30)}; lifted = max(float(common(rot(dr, d), up)) for d in range(30)); free_at = [d for d in gaps if gaps[d] < .3]
    # push way: at the last free angle, 2 deg further, where does the tooth touch the pawl, and does it turn the pawl in or out?
    last = max((d for d in free_at if gaps[(d+1) % 30] >= .3), default=None); i = trimesh.boolean.intersection([rot(dr, last+2), pa], engine="manifold"); p = i.center_mass
    t = math.atan2(p[2], p[0]); push = np.array([math.sin(t), -math.cos(t)]); ry = np.array([p[0]-P.PX, p[2]-P.PZ]); turn = -(ry[0]*push[1]-ry[1]*push[0])
    print(f"pawl: drum free at {free_at} deg, stops at {last} deg by a tooth at x {p[0]:.1f} z {p[2]:.1f}; straight push turns the pawl {'IN' if turn < 0 else 'OUT'}, lever {abs(turn):.1f} mm; lifted 15 deg it clears every tooth: {lifted < .3}")
    test("pawl lifted", dict(pawl=up), W)
    if turn >= 0 or lifted > .3: bad.append(("pawl", gaps))
    # hooks: the spring pushes along the normal of the leaning edge; does that turn the hook shut?
    f = np.array([math.cos(math.radians(15)), -math.sin(math.radians(15))]); ry = np.array([6+.6-P.HX, 2.5-6.5]); m = ry[0]*f[1]-ry[1]*f[0]; print(f"hook: the spring turns it {'SHUT' if m < 0 else 'OPEN'}, lever {abs(m):.1f} mm")
    if m >= 0: bad.append(("hook opens itself", m))
    X = np.linalg.inv(deck_inv()); G = {}
    for n in ("deck", "front_leg"): G[n] = F[n].copy(); G[n].apply_transform(X); G[n].apply_translation((-P.WX, 0, -P.WZ0))
    for d in range(0, 360, 30): test(f"crank {d}", dict(crank=rot(cr, d)), {**W, **G})
    return bad
if __name__ == "__main__":
    b = run(); print("NO CLASH" if not b else "CLASHES"); [print("  ", x) for x in b]; sys.exit(bool(b))
