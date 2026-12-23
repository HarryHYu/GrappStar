#!/usr/bin/env python3
"""The parts of the class pack, drawn with build123d. Change a number at the top, run it again, print again.

    cd <repo>; OMP_NUM_THREADS=1 nice -n 10 kedge/.venv/bin/python -B -W ignore docs/classpack/print/anchors.py

Writes one STL for each part, the plates (3MF) and checks.json. Every part lies on the bed the way it is printed: the layers run along the stick,
so a pull bends the plastic in its strong direction. No supports, no screws. Millimetres."""
import json, math, os, sys
import numpy as np, trimesh, manifold3d as m3
from build123d import *
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "kedge"))
from cleanmesh import write_3mf, edges                  # read only: the project's 3MF writer

# ---- numbers to change -------------------------------------------------------------------------------------------------------------------
THICK = 10.0                        # stick, flat to flat. It has eight sides so that it prints lying down without supports
DEEP, SHORT = 50.0, 30.0            # how deep the anchors go, and the short stick. Never more than 50
ABOVE = 50.0                        # what stays above the ground, handle included
HANDLE = (36.0, 10.0)               # bar on top: blunt and wide, so that it cannot hurt a palm or an eye
EYE_H, EYE_R, EYE_WALL = 7.5, 3.0, 3.0                  # middle of the eye above the ground, radius of the hole, plastic round it
SCREW = dict(d=20.0, pitch=12.0, root=4.5, crest=1.8)   # thread: outside, step for each turn, thickness at the stick and at the edge
BLADE_W, BLADE_T = 30.0, 3.0        # plough blade
PLOUGH_LEAN, FOOT = 30.0, 40.0      # plough: lean from upright, how far the eye is in front of the blade
FOOT_W = THICK                      # as wide as the stick, so nothing hangs over
LEAN = 30.0                         # angle guide, degrees from upright
GUIDE = (54.0, 24.0, 20.0)          # length at the bottom, height (more than 25 and the handle hits it), width
PLAY = 0.3                          # groove of the guide wider than the stick
MARK, FONT = 0.6, "Liberation Sans" # depth of the engraved lines and letters
BED, MARGIN, GAP = 256.0, 6.0, 4.0
CH = THICK / (2 + math.sqrt(2))     # leg of the 45 degree edge that turns a square bar into one with eight equal sides
R_EYE = EYE_R + EYE_WALL
# ------------------------------------------------------------------------------------------------------------------------------------------


def bar8(length, nose=0.0):
    """eight sided bar along +y, lying on z = 0, tip at y = 0. The tip is rounded and stays 4 mm wide or more: nothing pointed"""
    t = THICK / 2
    prof = Polygon((-t, CH), (-t + CH, 0), (t - CH, 0), (t, CH), (t, THICK - CH), (t - CH, THICK), (-t + CH, THICK), (-t, THICK - CH), align=None)
    b = extrude(Plane.XZ * prof, amount=-length)
    n = t - nose
    flat = Polygon((-n, 0), (n, 0), (t, max(nose * 3, .01)), (t, length), (-t, length), (-t, max(nose * 3, .01)), align=None) if nose else Pos(0, length / 2) * Rectangle(THICK, length)
    flat = fillet(flat.vertices().sort_by(Axis.Y)[:2], 1.8 if nose else 3.0)
    return b & extrude(flat, amount=THICK)


def slab(sk, h, c):
    """flat piece of height h with a 45 degree edge c all round, top and bottom"""
    s = extrude(sk, amount=h)
    e = s.edges().group_by(Axis.Z)
    return chamfer(list(e[0]) + list(e[-1]), c)


def words(s, x, y, z, size):
    return Pos(x, y, z - MARK) * extrude(Text(s, font_size=size, font=FONT, font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER)), amount=MARK + 1)


def lines(deep):
    """a line every centimetre on both flat sides, a wide one where the ground must be (its upper edge)"""
    o = []
    for k in range(1, int(round(deep / 10)) + 1):
        w = 2.0 if abs(k * 10 - deep) < .1 else 0.9
        y = k * 10 if w < 1 else deep - w / 2
        o += [Pos(0, y, z + MARK / 2) * Box(THICK, w, MARK) for z in (THICK - MARK, 0.0)]
    return o


def handle(top):
    return Pos(0, top - HANDLE[1] / 2, 0) * slab(SlotOverall(HANDLE[0], HANDLE[1]), THICK, 1.5)


def eye(deep, side=1):
    """ring beside the stick, and the hole in it (45 degree edges, so the cord is not cut)"""
    y, x = deep + EYE_H, side * (THICK / 2 + 1.5 + EYE_R)
    ring = slab(Pos(x, y) * Circle(R_EYE) + Pos(x / 2, y) * Rectangle(abs(x), 2 * R_EYE), THICK, 1.5)
    c = (Align.CENTER, Align.CENTER, Align.MIN)
    hole = Pos(x, y, 0) * extrude(Circle(EYE_R), amount=THICK) + Pos(x, y, 0) * Cone(EYE_R + 1, EYE_R, 1, align=c) + Pos(x, y, THICK - 1) * Cone(EYE_R, EYE_R + 1, 1, align=c)
    return ring, hole


def stick(deep, eyes=(1,), nose=0.0):
    s = bar8(deep + ABOVE - HANDLE[1] / 2, nose) + handle(deep + ABOVE)
    for e in eyes:
        s += eye(deep, e)[0]
    for e in eyes:
        s -= eye(deep, e)[1]
    for c in lines(deep):
        s -= c
    return s - words(f"{deep / 10:.0f} cm", 0, deep + ABOVE - HANDLE[1] / 2, THICK, 5.6)


def plough():
    """a broad blade that goes in slanting, its tip toward the puller. A flat foot at ground level reaches forward and carries the eye.
    Print frame: y up along the blade, z = the front. up() = height over the lowest point when it stands in the ground, fw() = forward"""
    b = math.radians(PLOUGH_LEAN); sb, cb = math.sin(b), math.cos(b)
    yz = lambda f, h: (h * cb - f * sb, h * sb + f * cb)                     # forward, height -> print frame
    y_g = DEEP / cb                                                          # where the back of the blade crosses the ground
    top = y_g + ABOVE - 2
    s = bar8(top - HANDLE[1] / 2) + handle(top)
    bl = extrude(Pos(0, y_g / 2) * RectangleRounded(BLADE_W, y_g, 4), amount=BLADE_T)
    s += chamfer(bl.edges().group_by(Axis.Z)[-1], .6)
    f0 = -DEEP * sb / cb; f1 = f0 + BLADE_T / cb + FOOT                      # back of the blade at the ground, and the eye
    fe, h_eye, h_top = f1 + R_EYE + .5, DEEP + EYE_H, DEEP + 14
    P = [yz((CH - DEEP * sb) / cb, DEEP), yz(fe - 4, DEEP), yz(fe, DEEP + 4), yz(fe, h_top - 3), yz(fe - 3, h_top), yz(f0 + 26, h_top), yz((CH - (h_top + 13) * sb) / cb, h_top + 13)]      # the last corner lies in the side of the stick
    foot = extrude(Plane.YZ * Polygon(*P, align=None), amount=FOOT_W / 2, both=True)
    foot = chamfer(foot.edges().filter_by(lambda e: abs(abs(e.center().X) - FOOT_W / 2) < .01 and e.center().Z > 9), 1.0)
    a = EYE_R / math.sqrt(2); c = yz(f1, h_eye)
    drop = Circle(EYE_R) + Polygon((-a, a), (a, a), (0, EYE_R * math.sqrt(2)), align=None)                   # the roof of the hole is a gable: no supports
    hole = extrude(Plane.YZ * (Pos(*c) * drop), amount=20, both=True)
    s = s + foot - hole
    return s - words(f"{DEEP / 10:.0f} cm", 0, top - HANDLE[1] / 2, THICK, 5.6)


def guide():
    """wedge that stands on the ground BEHIND the stick: upright end on one side, leaning end on the other. Lies on its side for printing"""
    L, H, B = GUIDE
    k = math.tan(math.radians(LEAN))
    g = extrude(Polygon((0, 0), (L, 0), (L - H * k, H), (0, H), align=None), amount=B)
    e = g.edges().group_by(Axis.Z)
    g = chamfer(list(e[0]) + list(e[-1]), .8)
    f = (THICK - 2 * CH) / 2 + PLAY / 2; d = CH
    gro = Polygon((0, B / 2 - f), (0, B / 2 + f), (-d - 2, B / 2 + f + d + 2), (-d - 2, B / 2 - f - d - 2), align=None)   # floor of the groove at x = 0
    up = extrude(Plane.XZ * gro, amount=-200, both=True)
    g -= Pos(d, 0, 0) * up
    g -= Pos(L, 0, 0) * Rot(0, 0, LEAN) * Pos(-d, 0, 0) * Rot(0, 0, 180) * up
    g -= Pos(17, 9.5, 0) * extrude(SlotOverall(16, 9), amount=B)
    g -= words("UPRIGHT", 19.5, 19.2, B, 4.4)
    return g - words(f"LEAN {LEAN:.0f}", 38.0, 4.6, B, 4.4)


def mesh(p):
    ss = p.solids()
    assert len(ss) == 1, len(ss)
    v, f = ss[0].tessellate(0.02, 0.15)
    m = trimesh.Trimesh([tuple(q) for q in v], f, process=True); m.merge_vertices(); m.fix_normals()
    return m


def solid(m):
    s = m3.Manifold(m3.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64)))
    assert s.status() == m3.Error.NoError, s.status()
    return s


def back(s):
    q = s.simplify(.002).to_mesh64()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)


def screw():
    """the stick with a thread round it, cut flat at the top and the bottom so that it prints lying down. Two eyes: half a turn is always enough"""
    S, t = SCREW, THICK / 2
    pts = []
    for a in np.linspace(0, 2 * math.pi, 181)[:-1]:                          # cut square to the axis: how far the thread sticks out at each angle
        z = abs((a + math.pi) % (2 * math.pi) - math.pi) / (2 * math.pi) * S["pitch"]
        k = (S["root"] / 2 - z) / ((S["root"] - S["crest"]) / 2)
        r = 4.5 + min(max(k, 0), 1) * (S["d"] / 2 - 4.5)
        pts.append((r * math.cos(a), r * math.sin(a)))
    long = DEEP - 3
    th = m3.CrossSection([np.array(pts)]).extrude(long, int(long / S["pitch"] * 72), 360 * long / S["pitch"])         # right hand thread: turn clockwise to go in
    grow = m3.Manifold.cylinder(12, 5.2, S["d"] / 2 + .01, 96) + m3.Manifold.cylinder(long - 12, S["d"] / 2 + .01, S["d"] / 2 + .01, 96).translate((0, 0, 12))
    th = (th ^ grow).rotate((-90, 0, 0)).translate((0, 1, t))                # axis along +y, middle of the bar
    flat = m3.Manifold.cube((60, 400, THICK - .02), True).translate((0, 100, t))
    return back(solid(mesh(stick(DEEP, (1, -1), nose=2.0))) + (th ^ flat))


PARTS = {"stick": lambda: mesh(stick(DEEP)), "screw": screw, "plough": lambda: mesh(plough()), "short_stick": lambda: mesh(stick(SHORT)), "angle_guide": lambda: mesh(guide())}


def cut(m, z):
    from shapely.geometry import MultiPolygon
    from shapely.ops import unary_union
    s = m.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
    return MultiPolygon() if s is None else unary_union(s.to_2D(to_2D=np.eye(4))[0].polygons_full)


def checks(m, layer=.2):
    """closed? one body? what hangs over more than 45 degrees, layer by layer? does anything start in the air?"""
    n, c = m.face_normals, m.triangles_center
    down = (n[:, 2] < -math.cos(math.radians(44.0))) & (c[:, 2] > .05)
    prev, over, isl = None, [], 0
    for k in range(int(m.bounds[1][2] / layer + .5)):
        p = cut(m, (k + .5) * layer)
        if prev is not None:
            o = p.difference(prev.buffer(layer * 1.05)); w = max((2 * g.area / g.length for g in getattr(o, "geoms", [o]) if g.length), default=0)
            if o.area > .3 and w > .1: over.append(dict(z=round((k + .5) * layer, 1), mm2=round(o.area, 1), about_wide_mm=round(w, 1)))
            isl += sum(1 for g in getattr(p, "geoms", [p]) if g.area > .1 and not g.intersects(prev))
        prev = p
    pts, fi = trimesh.sample.sample_surface_even(m, 1500, seed=1)                                           # how thick is the plastic behind 1500 points of the skin?
    hit, ray, _ = m.ray.intersects_location(pts - n[fi] * 1e-3, -n[fi], multiple_hits=False)
    thick = np.linalg.norm(hit - pts[ray], axis=1)
    return dict(closed=bool(m.is_watertight) and edges(m.faces) == (0, 0), bodies=int(m.body_count), size=[round(float(x), 1) for x in m.extents], cm3=round(float(m.volume) / 1000, 2),
                on_the_bed_mm2=round(cut(m, .1).area), steeper_than_45_mm2=round(float(m.area_faces[down].sum()), 1), layers_that_hang_over=len(over), worst=max(over, key=lambda q: q["mm2"], default=None), starts_in_the_air=isl, thinnest_1_percent_mm=round(float(np.percentile(thick, 1)), 1))


def nest(names, M):
    """biggest first, lowest free place, four directions; 1 mm grid. Returns [(name, mesh in place)] and what did not fit"""
    from scipy.signal import fftconvolve
    from shapely import contains_xy
    from shapely.ops import unary_union
    N = int(BED - 2 * MARGIN); used = np.zeros((N, N), bool); done, rest, shape = [], [], {}
    for nm in sorted(names, key=lambda q: -M[q].extents[0] * M[q].extents[1]):
        if nm not in shape:
            shape[nm] = []
            for rot in (0, 180, 90, 270):
                m = M[nm].copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(rot), (0, 0, 1))); m.apply_translation((-m.bounds[0][0], -m.bounds[0][1], -m.bounds[0][2]))
                f = unary_union([cut(m, z) for z in np.arange(.1, m.extents[2], .9)]).buffer(GAP / 2 + .5)
                w, h = int(m.extents[0] + GAP + 2), int(m.extents[1] + GAP + 2)
                X, Y = np.meshgrid(np.arange(w) - GAP / 2, np.arange(h) - GAP / 2)
                shape[nm].append((m, contains_xy(f, X, Y)))
        best = None
        for m, k in shape[nm]:
            if k.shape[0] > N or k.shape[1] > N: continue
            free = fftconvolve(used.astype(float), k[::-1, ::-1].astype(float), "valid") < .5
            if free.any():
                y, x = np.argwhere(free)[0]
                sc = (y + k.shape[0], x)
                if best is None or sc < best[0]: best = (sc, m, k, x, y)
        if best is None: rest.append(nm); continue
        _, m, k, x, y = best; used[y:y + k.shape[0], x:x + k.shape[1]] |= k
        q = m.copy(); q.apply_translation((x + MARGIN + GAP / 2, y + MARGIN + GAP / 2, 0)); done.append((nm, q))
    return done, rest


def plate(names, M, fn):
    done, rest = nest(names, M); P, c = {}, {}
    for nm, m in done: c[nm] = c.get(nm, 0) + 1; P[f"{nm}_{c[nm]}"] = m
    b = np.array([m.bounds for m in P.values()]); lo, hi = b[:, 0].min(0), b[:, 1].max(0)
    for m in P.values(): m.apply_translation(((BED - lo[0] - hi[0]) / 2, (BED - lo[1] - hi[1]) / 2, 0))                                   # to the middle of the bed
    write_3mf(P, os.path.join(HERE, fn)); print(fn, len(P), "parts, does not fit:", rest, flush=True)
    return rest


if __name__ == "__main__":
    o, M = {}, {}
    for n, f in PARTS.items():
        M[n] = m = f(); m.export(os.path.join(HERE, n + ".stl")); o[n] = checks(m); print(n, o[n], flush=True)
    json.dump(o, open(os.path.join(HERE, "checks.json"), "w"), indent=1, default=float)
    kit = list(PARTS)
    plate(kit, M, "plate_one_kit.3mf")
    rest, k = kit * 5, 0                                                     # a class: five kits, as many plates as it takes
    while rest:
        k += 1; rest = plate(rest, M, f"plate_class_{k}.3mf")
