#!/usr/bin/env python3
"""The parts for the three weekend tests: the big screw, the plough, the ground ring for the stick.
Change a number at the top, run it again, print again. Millimetres.

    cd <repo>; OMP_NUM_THREADS=1 nice -n 10 kedge/.venv/bin/python -B -W ignore docs/next_version/tests/parts.py

Writes one STL for each part, the one plate (3MF) and checks.json. Every part lies as it is printed. No supports from the slicer: the point of
the big screw lies on a small stand that is part of the file and breaks off. Only screws M3 x 8, 8 of them. They cut their own thread
into the plastic (hole 2.6): no brass inserts and no soldering iron, the dart and the launcher need 38 of the 40 inserts.

Why the big screw is one piece that lies on a flat side (sums in checks.py, "ways to print the screw"):
  standing, one piece       the layers lie across it: it snaps at 40 % of the bending the lying one takes
  lying, two halves         full round thread and a point without a stand, but at its screw holes it twists off near 2.7 N m, just what we expect to need
  lying, one flat side      strong in all directions. Costs: a third of the thread is missing on that side, and the point needs the stand
  over a broom handle       very strong, but the thread gets 42 mm wide and needs twice the turning force: another test"""
import json, math, os, sys
import numpy as np, trimesh, manifold3d as m3
from build123d import *
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "kedge"))
from cleanmesh import write_3mf, edges                  # read only: the project's 3MF writer

# ---- numbers to change -------------------------------------------------------------------------------------------------------------------
DEEP = 250.0                        # big screw: from the point to the ground line
CORE, THREAD, PITCH = 16.0, 30.0, 20.0                  # core, outside of the thread, step for each turn
CREST, ROOT = 2.4, 5.0              # thickness of the thread at its edge and at the core
CONE, GROW = 40.0, 52.0             # length of the pointed core, and where the thread reaches its full width
FLANGE = (12.0, 3.0)                # ring at the ground line: radius, thickness. The rope ring lies on it
FLAT = 6.6                          # the flat side lies this far from the middle
HEX, HEX_L = 2 * FLAT, 22.0         # six sided end, flat to flat (it fits into the 16 mm circle, so the ring goes over it)
STAND_GAP, STAND_RIB, STAND_STEP = 0.2, 0.8, 3.0        # break-off stand under the point: air under the screw, thickness and distance of its ribs
PLAY = 0.3                          # each side, parts that go into each other
RING_H, RING_WALL = 12.0, 8.0       # rope ring of the screw
HOOK = 14.0                         # hole for the hook of the scale
TAP, CLEAR, HEAD, UNDER = 2.6, 3.4, 6.2, 3.5            # M3: hole the screw cuts its thread into, free hole, hole for the head, plastic under the head
ARM_HOLE = 5.6                      # depth of the screw holes in the arm of the plough
SCREW_L = 8.0
ARM_HOOK = 102.0                    # handle: 1 kg on the scale here = 1 N m
STICK = (20.0, 28.0)                # broom handles that fit the ground ring
STICK_RING_H = 10.0
P_W, P_L, P_H, P_WALL = 100.0, 110.0, 34.0, 3.0         # plough: width, length, height, wall
P_EDGE_R, P_RISE = 0.8, 0.4         # rounding of its cutting edge, and how fast it gets thicker behind the edge
ANGLES = (15.0, 25.0, 35.0)         # between the flat bottom of the plough and the line of the pull
ARM_T, ARM_W, ARM_L = 14.0, 18.0, 200.0                 # arm of the plough: thick, wide, pivot to eye
PIV_BACK, LOCK_R = 14.0, 38.0       # pivot screw in front of the back end, second screw from the pivot
EAR, EAR_REC = 5.0, 1.5         # the two cheeks that hold the arm, and the groove for the screw heads
LID, HEEL = 3.6, 10.0               # lid on the back end. It reaches HEEL below the flat bottom, so the plough always rests on its point and digs at once
MARK, FONT = 0.6, "Liberation Sans"
BED, EDGE, GAP, FREE = 256.0, 6.0, 5.0, 30.0            # bed, free edge, room between parts, empty corner front left
# ------------------------------------------------------------------------------------------------------------------------------------------
C3 = (Align.CENTER, Align.CENTER, Align.MIN)
RC, RT = CORE / 2, THREAD / 2
X_NECK, X_HEX = DEEP + FLANGE[1], DEEP + FLANGE[1] + RING_H + 1.0
X_END = X_HEX + HEX_L


# ---- small helpers -----------------------------------------------------------------------------------------------------------------------
def solid(m):
    s = m3.Manifold(m3.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64)))
    assert s.status() == m3.Error.NoError, s.status()
    return s


def back(s, t=.003):
    q = s.simplify(t).to_mesh64()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)


def b3d(p):
    o = m3.Manifold()
    for q in p.solids():
        v, f = q.tessellate(0.02, 0.15)
        m = trimesh.Trimesh([tuple(k) for k in v], f, process=True); m.merge_vertices(); m.fix_normals(); o += solid(m)
    return o


def cyl(r, z0, z1, r2=None, seg=64): return m3.Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate((0, 0, z0))


def on_x(s): return s.rotate((0, 90, 0))                                    # a body along z now lies along x


def words(s, x, y, z, size, turn=0): return Pos(x, y, z - MARK) * Rot(0, 0, turn) * extrude(Text(s, font_size=size, font=FONT, font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER)), amount=MARK + 1)


def slab(sk, h, c):
    """flat piece of height h with a 45 degree edge c all round, top and bottom"""
    s = extrude(sk, amount=h); e = s.edges().group_by(Axis.Z)
    return chamfer(list(e[0]) + list(e[-1]), c)


def eye_cut(x, y, r, h, c=1.5):
    """hole with 45 degree edges, so that the hook and the rope are not cut"""
    return Pos(x, y, 0) * (extrude(Circle(r), amount=h) + Cone(r + c, r, c, align=C3) + Pos(0, 0, h - c) * Cone(r, r + c, c, align=C3))


# ---- the big screw -----------------------------------------------------------------------------------------------------------------------
def core_r(x): return min(.35 + (RC - .35) * x / CONE, RC)


def out_r(x):
    """outside of the thread: it starts right at the point"""
    up = .6 + (RT - .6) * min(x / GROW, 1) ** .85
    return max(core_r(x), min(up, RC + max(0., (DEEP - 1 - x)) * 1.0))       # ends in a 45 degree ramp under the flange


def whole_screw():
    """one body along +x, the point at x = 0, the flat side at z = -FLAT. Right hand thread, the last turn ends under the flange"""
    n = int(round(DEEP / PITCH * 72)); xs = np.r_[0, np.linspace(.4, DEEP, n)]
    phase0 = 4.0                                                             # there the thread crosses the top (+z)
    rows = []
    for x in xs:
        rc, ro = core_r(x), out_r(x); k = min(1., .25 + .75 * x / GROW); h = ro - rc
        cr, rt = CREST / 2 * k, ROOT / 2 * k; fil = min(1.2, h * .3)        # fil: 45 degree strip in the corner to the core
        a = [rt + fil, rt - (rt - cr) * fil / max(h, 1e-6), cr]
        s = np.r_[np.linspace(-PITCH / 2, -a[0], 17), -a[1], np.linspace(-a[2], a[2], 3), a[1], np.linspace(a[0], PITCH / 2, 17)[:-1]]
        r = np.r_[np.full(17, rc), rc + fil, np.full(3, ro), rc + fil, np.full(16, rc)]
        th = math.pi / 2 + (x - phase0 + s) / PITCH * 2 * math.pi            # angle round the axis, from +y towards +z
        rows.append(np.c_[np.full(len(s), x), r * np.cos(th), r * np.sin(th)])
    V = np.array(rows); nr, nc, _ = V.shape; F = []
    for i in range(nr - 1):
        a = np.arange(nc) + i * nc; b = np.roll(a, -1)
        F += [np.c_[a, b, b + nc], np.c_[a, b + nc, a + nc]]
    V = np.vstack([V.reshape(-1, 3), [(0, 0, 0), (DEEP, 0, 0)]]); q = nr * nc; a = np.arange(nc); b = np.roll(a, -1); e = (nr - 1) * nc
    F += [np.c_[np.full(nc, q), b, a], np.c_[np.full(nc, q + 1), a + e, b + e]]
    t = trimesh.Trimesh(V, np.vstack(F), process=False)
    if t.volume < 0: t.invert()
    s = solid(t)
    s += on_x(cyl(FLANGE[0], DEEP - .01, X_NECK)) + on_x(cyl(RC, DEEP - 5, X_HEX + .01, seg=128))
    k = RC * math.sqrt(2) - FLAT                                            # 45 degree corners from the round core down to the flat side: nothing hangs over
    s += on_x(m3.CrossSection([np.array([(FLAT, -k), (FLAT, k), (RC / math.sqrt(2), RC / math.sqrt(2)), (0, 0), (RC / math.sqrt(2), -RC / math.sqrt(2))])], m3.FillRule.NonZero).extrude(X_HEX - CONE - 1).translate((0, 0, CONE + 1)))
    r = HEX / math.sqrt(3); hx = m3.CrossSection.circle(r, 6).rotate(90).extrude(HEX_L + .5).translate((0, 0, X_HEX - .5))              # flats at +-z, corners at +-y
    s += on_x(hx) ^ on_x(cyl(r - .3, X_HEX - 1, X_END - 3) + cyl(r - .3, X_END - 3.001, X_END, r - 3.3))
    s = s.trim_by_plane((0, 0, 1), -FLAT)
    return s - cyl(TAP / 2, HEX / 2 - 6, 30, seg=48).translate((X_HEX + CROSS_Z, 0, 0)) - cyl(TAP / 2, HEX / 2 - .4, HEX / 2 + .01, TAP / 2 + .4, 48).translate((X_HEX + CROSS_Z, 0, 0))


CROSS_Z = 16.6                      # height of the handle's screw over the handle's lower face


def stand(s):
    """thin ribs under the point, about STAND_GAP away from it, on a common foot, braced by a wall along the middle. Break it off with your fingers.
    Worked out in flat cuts: a rib is what lies under the cut of the screw, grown by the gap"""
    x1 = CONE + 1; C = m3.CrossSection; J = m3.JoinType.Round; add = lambda q: C.batch_boolean(q, m3.OpType.Add); tip = s.trim_by_plane((-1, 0, 0), -x1 - 6).simplify(.02)
    box = lambda a0, a1, b0, b1: C.square((a1 - a0, b1 - b0)).translate((a0, b0)); up = lambda c: add([c.translate((0, q)) for q in np.arange(0, 2 * FLAT, .3)])
    shade = tip.slice(-.01).simplify(.02) ^ box(-1, x1, -20, 20); o = shade.offset(1.5, J) - add([tip.slice(z).simplify(.02) for z in np.linspace(-FLAT + .02, -FLAT + .9, 5)]).offset(.5, J)
    o = (o ^ box(-3, x1 - .5, -20, 20)).extrude(.6)                          # the foot, three layers
    yz = tip.transform(np.array([[0, 1, 0, 0], [0, 0, 1, FLAT], [1, 0, 0, 0]], float)); T = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)       # cuts square to the screw: (y, height over the bed)
    for x in np.arange(0, x1 - 1.5, STAND_STEP):
        cut = add([yz.slice(q).simplify(.02) for q in np.linspace(max(x - .5, .02), x + STAND_RIB + .5, 8)])
        b = shade ^ box(x - .5, x + STAND_RIB + .5, -20, 20); y = b.bounds()
        o += (box(y[1] - .4, y[3] + .4, 0, FLAT) - up(cut.offset(STAND_GAP + .02, J))).extrude(STAND_RIB).transform(T + np.array([[0, 0, 0, x], [0] * 4, [0] * 4]))
    xz = tip.transform(np.array([[1, 0, 0, 0], [0, 0, 1, FLAT], [0, -1, 0, 0]], float)); cut = add([xz.slice(q).simplify(.02) for q in np.linspace(-.6, .6, 5)])
    wall = (box(0, x1 - 4, 0, FLAT) - up(cut.offset(1.0, J))).extrude(STAND_RIB)
    o += wall.transform(np.array([[1, 0, 0, 0], [0, 0, -1, STAND_RIB / 2], [0, 1, 0, 0]], float))
    return max(o.decompose(), key=lambda d: d.volume()).translate((0, 0, -FLAT))


def handle():
    """T handle: six sided hole below, cup for the neck of a water bottle on top. x along the bar, z = up along the screw"""
    T, wide = 12.0, 26.0; h1 = HEX_L + 4.0; cup_r, cup_h, r2 = 17.25, 24.0, 22.0
    long = ARM_HOOK + 14
    bar = slab(Pos((long - 80) / 2, 0) * SlotOverall(long + 80, wide), T, 2.5)
    z2 = h1 + 2 + (r2 - 14)                                                 # hub, then 45 degrees out to the cup
    hub = Cylinder(14, z2, align=C3) + Pos(0, 0, h1 + 2) * Cone(14, r2, r2 - 14, align=C3) + Pos(0, 0, z2) * Cylinder(r2, cup_h - (r2 - 14) + 2, align=C3)
    top = z2 + cup_h - (r2 - 14) + 2
    s = b3d(bar + hub - eye_cut(ARM_HOOK, 0, 6, T) - words("1 kg = 1 N m", 58, 0, T, 7))
    af = HEX + 2 * PLAY; hexh = m3.CrossSection.circle(af / math.sqrt(3), 6).rotate(90)              # flats square to the bar: the screw goes in along the bar
    s -= hexh.extrude(HEX_L + 1).translate((0, 0, -1))
    s -= (cyl(af / math.sqrt(3), HEX_L - .01, HEX_L + 4, af / math.sqrt(3) - 4) ^ hexh.extrude(60)) + cyl(4, 0, top)                 # the end of the screw pushes here
    s -= cyl(cup_r - (z2 - h1 - 2), h1 + 2, z2 + .01, cup_r, 96) + cyl(cup_r, z2, top + 1, seg=96) + cyl(cup_r, top - 1.5, top + .01, cup_r + 1.5, 96)
    s -= m3.Manifold.batch_hull([hexh.offset(.5, m3.JoinType.Miter).extrude(.01).translate((0, 0, -.01)), hexh.extrude(.01).translate((0, 0, .5))])   # the first layers squash
    face = HEX / 2 + PLAY                                                   # its screw goes in along the bar, over the long arm
    s -= (cyl(CLEAR / 2, 0, 40, seg=48) + cyl(HEAD / 2, face + UNDER, 60, seg=48)).rotate((0, 90, 0)).translate((0, 0, CROSS_Z))
    return s


def rope_ring():
    """lies on the flange at the ground line. The rope pulls on it, the screw turns in it"""
    ri = RC + .5; ro = ri + RING_WALL; x = ro + HOOK / 2
    sk = make_hull(Circle(ro).edges() + (Pos(x, 0) * Circle(HOOK / 2 + 8)).edges())
    return b3d(slab(sk, RING_H, 1.5) - eye_cut(0, 0, ri, RING_H, .8) - eye_cut(x, 0, HOOK / 2, RING_H))


# ---- the ground ring for the stick --------------------------------------------------------------------------------------------------------
def ground_ring():
    """lies on the ground round the broom handle. The V at the back (away from the pull) fits every handle from 20 to 28 mm"""
    r = STICK[1] / 2 + .7; w = 9.0; x = r + w + HOOK / 2
    pt = lambda q: m3.CrossSection.hull_points(np.vstack([np.c_[q * np.cos(t), q * np.sin(t)] for t in [np.radians(np.arange(0, 360, 3))]] + [[(-q * math.sqrt(2), 0)]]))
    out = make_hull(Circle(r + w).edges() + (Pos(-r * math.sqrt(2) + 3, 0) * Circle(w + 1.5)).edges() + (Pos(x, 0) * Circle(HOOK / 2 + 8)).edges())
    h = STICK_RING_H; hole = pt(r).extrude(h + 2).translate((0, 0, -1))
    for z, up in ((0, 1), (h, -1)):                                          # 45 degree edges, top and bottom
        hole += m3.Manifold.batch_hull([pt(r + 1).extrude(.01).translate((0, 0, z - .005)), pt(r).extrude(.01).translate((0, 0, z + up - .005))])
    return b3d(slab(out, h, 1.5) - eye_cut(x, 0, HOOK / 2, h)) - hole


# ---- the plough --------------------------------------------------------------------------------------------------------------------------
# own frame: x across, y = height over the flat bottom, z = up = towards the point (the way it is printed: it stands on its back end).
# u = distance behind the point, so z = P_L - u
def hull_of(H, r=0.0):
    """convex body from its flat sides a.x <= b, all edges rounded with r"""
    from scipy.spatial import HalfspaceIntersection
    H = np.array(H, float); nn = np.linalg.norm(H[:, :3], axis=1); inner = np.array([0, 9., 30.])
    P = np.unique(np.round(HalfspaceIntersection(np.c_[H[:, :3], -(H[:, 3] - r * nn)], inner).intersections, 5), axis=0)
    if r:
        ball = m3.Manifold.sphere(r, 24); P = np.vstack([np.asarray(ball.to_mesh64().vert_properties)[:, :3] + p for p in P])
    return m3.Manifold.hull_points(P)


def plough_sides(t=0.0, bottom=-20.0):
    """flat sides of the plough, moved in by t (t = 0: outside)"""
    k = P_RISE; e = 2 * P_EDGE_R; q = math.sqrt(1 + 2 * k * k); L = P_L
    H = [(0, -1, 0, -t), (0, 1, 0, P_H - t), (1, 0, 0, P_W / 2 - t), (-1, 0, 0, P_W / 2 - t), (0, 0, -1, -bottom)]
    for s in (1, -1):
        H.append((s * k, 1, k, e + k * L - t * q))                           # height <= e + k (u - |x|)
        H.append((s, 0, 1, L - t * math.sqrt(2)))                            # |x| <= u : the two cutting edges run back at 45 degrees
    return H


def plough_cop():
    """middle of the working (top) side: there the push of the soil acts. (u, height)"""
    n = 200; X, U = np.meshgrid((np.arange(n) + .5) / n * P_W - P_W / 2, (np.arange(n) + .5) / n * P_L); ok = U > abs(X)
    Y = np.minimum(P_H, 2 * P_EDGE_R + P_RISE * (U - abs(X)))
    return float(U[ok].mean()), float(Y[ok].mean())


PIV = (P_L - PIV_BACK, P_H + ARM_W / 2 + 1.0)                                # pivot: u, height


def arm_angle(a):
    """angle of the arm to the flat bottom, so that the line from the eye to the middle of the working side has the angle a"""
    cu, ch = plough_cop(); lo, hi = -20., 60.
    f = lambda t: math.degrees(math.atan2(PIV[1] + ARM_L * math.sin(math.radians(t)) - ch, cu - PIV[0] + ARM_L * math.cos(math.radians(t))))
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < a else (lo, m)
    return lo


def lock_at(a): t = math.radians(arm_angle(a)); return PIV[0] - LOCK_R * math.cos(t), PIV[1] + LOCK_R * math.sin(t)


LID_SCREWS = [(-P_W / 2 + 8.5, 8.0), (P_W / 2 - 8.5, 8.0), (0.0, P_H - 7.5)]


def plough():
    s = hull_of(plough_sides(), P_EDGE_R).trim_by_plane((0, 0, 1), 0)
    hole = hull_of(plough_sides(P_WALL)) ^ m3.Manifold.cube((300, 300, P_L), True).translate((0, 0, P_L / 2 - .5))
    boss = m3.Manifold()
    for x, y in LID_SCREWS:                                                  # thick corners for the screws of the lid; they fade into the wall going up
        far = np.array([np.sign(x) * 12, -12 if y < P_H / 2 else 12, 21.])
        boss += m3.Manifold.batch_hull([m3.Manifold.cube((9.5, 9.5, 8), True).translate((0, 0, 4)), m3.Manifold.cube((9.5, 9.5, .1), True).translate(tuple(far))]).translate((x, y, 0))
    # the two cheeks, drawn in the plane (z, height)
    g = ARM_T / 2 + PLAY; lk = [lock_at(a) for a in ANGLES]; at = lambda q, r: m3.CrossSection.circle(r, 48).translate((P_L - q[0], q[1]))
    front = P_L - min(u for u, _ in lk) + 15.0                               # room for the numbers in front of the holes
    foot = m3.CrossSection([np.array([(0, P_H - 10), (front, 6), (front, P_H - 6), (0, PIV[1] + 6)])], m3.FillRule.NonZero)
    prof = m3.CrossSection.batch_hull([at(PIV, 8), foot] + [at(q, 7) for q in lk] + [at((q[0] - 9.5, q[1]), 5.5) for q in lk])
    prof ^= m3.CrossSection.square((400, 400))                               # stands on the bed
    for sg in (1, -1):
        e = m3.Manifold.batch_hull([prof.extrude(EAR - 1.2), prof.offset(-1.2, m3.JoinType.Round).extrude(EAR)])      # 45 degree outer edges
        groove = [cyl(HEAD / 2 + .2, EAR - EAR_REC, 20, seg=40).translate((P_L - u, h, 0)) for u, h in [PIV] + lk]
        e -= groove[0] + m3.Manifold.batch_hull(groove[1:3]) + m3.Manifold.batch_hull(groove[2:])
        for u, h in [PIV] + lk: e -= cyl(CLEAR / 2, -1, 20, seg=40).translate((P_L - u, h, 0))
        for a, (u, h) in zip(ANGLES, lk):                                    # upright and readable when the plough lies on its flat bottom
            w = b3d(words(f"{a:.0f}", 0, 0, 0, 4.6)); w = w if sg < 0 else w.scale((-1, 1, 1))
            e -= w.translate((P_L - u + 9.6, h, EAR))
        s += e.transform(np.array([[0, 0, sg, sg * g], [0, 1, 0, 0], [1, 0, 0, 0]], float))         # (z, height, across) -> (across, height, z)
    s -= hole - boss
    for x, y in LID_SCREWS: s -= (cyl(TAP / 2, -1, 6.2, seg=40) + cyl(TAP / 2 + .5, -.01, .5, TAP / 2, 40)).translate((x, y, 0))
    return s


def lid():
    o = hull_of(plough_sides(), P_EDGE_R).slice(1.0).offset(-.4, m3.JoinType.Round) + m3.CrossSection([np.array([(-P_W / 2 + .4, 3), (-P_W / 2 + .4, 1), (-P_W / 2 + 11, -HEEL), (P_W / 2 - 11, -HEEL), (P_W / 2 - .4, 1), (P_W / 2 - .4, 3)])], m3.FillRule.NonZero)
    s = o.extrude(LID - .8) + m3.Manifold.batch_boolean([o.offset(-q, m3.JoinType.Round).extrude(LID - .8 + q) for q in (.2, .4, .6, .8)], m3.OpType.Add)
    for x, y in LID_SCREWS: s -= cyl(CLEAR / 2, -1, 20, seg=40).translate((x, y, 0))
    return s


def arm():
    """arm of the plough: pivot at x = 0, eye at x = ARM_L. Centimetre marks from the outer end: a ruler that also shows how deep it went"""
    re = 14.0; w = ARM_W / 2
    sk = Circle(w) + Pos(ARM_L / 2, 0) * Rectangle(ARM_L, ARM_W) + Pos(ARM_L, 0) * Circle(re)
    sk = fillet([v for v in sk.vertices() if 150 < v.X < ARM_L and abs(abs(v.Y) - w) < .01], 12)
    s = slab(sk, ARM_T, 1.5) - eye_cut(ARM_L, 0, 6, ARM_T, 2)
    end = ARM_L + re
    for c in range(3, 17):
        big = c % 5 == 0; s -= Pos(end - 10 * c, -w + (6 if big else 4) / 2 + 1.5, ARM_T - MARK / 2) * Box(1.0, 6 if big else 4, MARK)
        if big: s -= words(str(c), end - 10 * c, 3.4, ARM_T, 6.5)
    s = b3d(s)
    for x in (0, LOCK_R):
        s -= (cyl(TAP / 2, -1, ARM_HOLE, seg=48) + cyl(TAP / 2, ARM_T - ARM_HOLE, ARM_T + 1, seg=48)
              + cyl(TAP / 2 + .4, -.01, .4, TAP / 2, 48) + cyl(TAP / 2, ARM_T - .4, ARM_T + .01, TAP / 2 + .4, 48)).translate((x, 0, 0))
    return s


def bolt():
    """M3 x 8 with a round head, for the pictures and the checks: head up, underside of the head at 0"""
    return cyl(1.5, -SCREW_L, .01, seg=32) + cyl(2.75, 0, 3, seg=32) - m3.CrossSection.circle(1.45, 6).extrude(5).translate((0, 0, 1.4))


# pictures and fit checks: everything in its place. World: x = the way of the pull, z = up, ground at 0
def screw_together():
    """[(name, body, kind)]"""
    o = [("screw", whole_screw().transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -DEEP]], float)))]
    z0 = X_HEX - DEEP
    H = lambda s: s.rotate((0, 0, 90)).translate((0, 0, z0))               # the bar lies along y, its long arm to +y
    o.append(("handle", H(handle())))
    o.append(("bolt", H(bolt().rotate((0, 90, 0)).translate((HEX / 2 + PLAY + UNDER, 0, CROSS_Z)))))
    o.append(("ring", rope_ring().translate((0, 0, FLANGE[1] + .3))))
    return o


def plough_together(a=25.0):
    """flat bottom on z = 0, point at x = 0, looking to +x"""
    T = np.array([[0, 0, 1, -P_L], [1, 0, 0, 0], [0, 1, 0, 0]], float); t = math.radians(arm_angle(a)); c, q = math.cos(t), math.sin(t)
    o = [("body", plough().transform(T)), ("lid", lid().rotate((0, 180, 0)).transform(T))]
    for x, y in LID_SCREWS: o.append(("bolt", bolt().rotate((180, 0, 0)).translate((x, y, -LID)).transform(T)))
    P = np.array([[c, -q, 0, -PIV[0]], [0, 0, -1, ARM_T / 2], [q, c, 0, PIV[1]]], float); o.append(("arm", arm().transform(P)))
    off = ARM_T / 2 + PLAY + EAR - EAR_REC
    for u, h in (PIV, lock_at(a)):
        for sg in (1, -1): o.append(("bolt", bolt().rotate((-90 * sg, 0, 0)).translate((-u, sg * off, h))))
    return o


def make():
    """{name: body the way it is printed, lowest point at 0}"""
    w = whole_screw()
    P = dict(big_screw=w + stand(w), handle=handle(), rope_ring_for_screw=rope_ring(),
             ground_ring_for_stick=ground_ring(), plough=plough(), plough_lid=lid(), plough_arm=arm())
    return {k: s.translate((0, 0, -s.bounding_box()[2])) for k, s in P.items()}


if __name__ == "__main__":
    import checks
    checks.main(make())
