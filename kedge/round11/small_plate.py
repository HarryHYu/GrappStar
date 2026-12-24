"""Round 11, the SMALL PLATE he can print today: makes the pieces, checks them against each other, his round 9 dart (out37) and the launcher.
CALCULATED on the drawings; nothing printed.   kedge/.venv/bin/python kedge/round11/small_plate.py        (about 1 minute)"""
import os, sys, json, itertools, numpy as np, trimesh, manifold3d as m3
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); sys.path.insert(0, K); os.chdir(K)
from round11 import shapes as S, marks as MK
NEW = len(sys.argv) > 1 and sys.argv[1].startswith("out") and sys.argv[1] != "out37"           # "out39": the same checks against the new dart itself, nothing written but the report
O9 = K + "/" + (sys.argv[1] if NEW else "out37"); OUT = O9 + "/key" if NEW else H + "/small"
def tm(s, n):
    from build123d import export_stl
    f = f"{OUT}/_{n}_{os.getpid()}.stl"; export_stl(s, f, tolerance=.02, angular_tolerance=.15); m = trimesh.load(f, process=True); os.remove(f); m.merge_vertices(); return m
def mf(m): return m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def back(M): q = M.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts))
def box(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def part(n, o=O9): z = np.load(f"{o}/{n}.npz"); return mf(trimesh.Trimesh(z["v"], z["f"], process=True))
vol = lambda a, b: round((a ^ b).volume(), 3)
def gap(a, b): return round(a.min_gap(b, 3.0), 2)
def sockets(n):
    """the real white sockets, hollow, with pins (JST's drawing, their wall 0.8 read off it, see docs/review/attack_wiring/plug_key/key.py)"""
    y0, y1, z0, z1 = (1.05, 6.8, -17.2, -9.8) if n == 2 else (-6.8, -1.05, -17.2, -7.3); s = 1 if n == 2 else -1; a, b = sorted((s * 6.0, s * 1.85))
    m = box(150, 157, y0, y1, z0, z1) - box(152.05, 158, a, b, z0 + .8, z1 - .8)
    for i in range(n): m = m + box(151, 156.8, s * 4.45 - .32, s * 4.45 + .32, z0 + 2.45 + 2.5 * i - .32, z0 + 2.45 + 2.5 * i + .32)
    return m
PLUG = lambda: box(152.05, 159.1, 1.9, 5.98, -16.35, -10.65) + box(159.0, 159.8, 1.1, 6.78, -17.15, -9.85) - box(151, 158.6, 3.85, 5.05, -15.35, -14.15) - box(151, 158.6, 3.85, 5.05, -12.85, -11.65)          # with its two pin holes (solid it would stop on the pins, and the check would prove nothing); the plug's body, as if a cheap copy had no ribs
def wrong(job):
    """the plug with its key at the charge socket: its two holes over pins 1-2 or 2-3, upright or turned over, tilted and shifted. How far out does it stop? It needs 4.95 to go in"""
    cover_on, turn = job; key, cov = (mf(trimesh.load(f"{OUT}/{f}.stl")) for f in ("_key_dart", "_cover_dart")); A = key + PLUG(); ob = part("frame") + sockets(2) + sockets(3)
    if cover_on: ob = ob + cov
    ob = ob ^ box(146, 175, -20, 20, -24, 2); w = 9.
    for up, tilt, yaw, dy, dz in itertools.product((0, 1), (-12, 0, 12), (-12, 0, 12), (-.6, 0, .6), (-.6, 0, .6)):
        q = A.translate((-157, -4.45, 13.5)); q = q.rotate((180, 0, 0)) if turn else q; q = q.rotate((0, tilt, yaw)).translate((157, -4.45 + dy, -13.5 + 2.5 * up + dz))
        w = min(w, next((float(d) for d in np.arange(0, 9, .25) if vol(q.translate((float(d), 0, 0)), ob) < .02), 9.))
    return w
def launcher(sh):
    f = K + "/round11/launcher_tail.npz"; z = np.load(f); VS = [k for k in z.files if k.endswith("|v")][sh::4]; key = mf(trimesh.load(f"{OUT}/_key_dart.stl")) + mf(trimesh.load(f"{OUT}/_loop_dart.stl")); r = {}
    for k in VS:
        o = m3.Manifold(m3.Mesh(z[k].astype(np.float32), z[k[:-1] + "f"].astype(np.uint32))); p = k.split("|")[1]; a = r.setdefault(p, [0., 9.]); a[0] = max(a[0], vol(key, o)); a[1] = min(a[1], gap(key, o))
    return r
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); R = {}
    bxs, q = S.test_box(); xf = q["xr"] + .8
    key = tm(S.key(), "k"); key.export(OUT + "/_key_dart.stl"); loop = back(m3.Manifold.batch_boolean([mf(tm(s, "l")) for s in S.plug_loop().solids()], m3.OpType.Add)); loop.export(OUT + "/_loop_dart.stl")
    cover = back(part("tail_plate") - mf(tm(S.cover_cut(155, 161), "c")) - m3.Manifold.batch_boolean([mf(tm(s, "t")) for s in S.test_mark(float(part("tail_plate").bounding_box()[3])).solids()], m3.OpType.Add)); cover.export(OUT + "/_cover_dart.stl")
    P = dict(battery_box=tm(bxs, "b"), soft_bridge=tm(S.bridge(xf), "br"), soft_ring=tm(S.disc(q["tip"] - S.BTN), "d"), camera_dummy=tm(S.lens_dummy(), "du"), spring_collar=tm(S.collar(q["xs"]), "co"), on_key=key, tail_cover=cover)
    # a printed cell for all tries: no bare battery near a meter or a probe. Stands on its flat end, both edges a little bevelled; 36.87 long over the button like the real one
    lat = [(0, 0), (8.9, 0), (9.3, .4), (9.3, 35.75), (8.9, 36.15), (3, 36.15), (3, 36.87), (0, 36.87)]; P["dummy_cell"] = back(MK.dummy(m3.Manifold.revolve(m3.CrossSection([lat]), 128)))
    for n, m in P.items(): assert m.is_watertight and m.body_count == 1, (n, m.is_watertight, m.body_count)
    # ---- in the box: cell, washer, plate, bridge as squeezed, spring
    cell = m3.Manifold.cylinder(36.15, 9.33, 9.33, 96).rotate((0, 90, 0)).translate((q["xs"], 0, S.ZC)) + m3.Manifold.cylinder(.72, 3, 3, 64).rotate((0, 90, 0)).translate((q["xs"] + 36.15, 0, S.ZC))
    xb = xf - (S.BR["leg"] - S.SQ + S.BR["leaf"] + S.BR["ridge"]); plate = m3.Manifold.cylinder(S.PLATE_T, 4.5, 4.5, 64).rotate((0, 90, 0)).translate((xb - S.PLATE_T, 0, S.ZC))
    dc = mf(P["dummy_cell"]).rotate((0, 90, 0)).translate((q["xs"], 0, S.ZC)); brs = mf(tm(S.bridge(xf, S.SQ), "bs")); wash = mf(P["soft_ring"]); B = mf(P["battery_box"]); I = dict(cell=cell, plate=plate, bridge=brs, washer=wash, box=B, collar=mf(P["spring_collar"]))
    R["battery box, overlaps mm3 (all 0 wanted)"] = {f"{a} | {b}": vol(I[a], I[b]) for a, b in itertools.combinations(I, 2) if vol(I[a], I[b]) > .01}
    R["printed cell in the box: overlap with box, plate, bridge, ring mm3"] = [vol(dc, o) for o in (B, plate, brs, wash)]; R["printed cell from above, pushed 0.4 to the tail"] = max(vol((dc + wash).translate((.4, 0, float(h))), B) for h in np.arange(0, 22, .5))
    # a cell put in backwards: everything metal of the spring stays behind the collar or inside its hole; how near can it come to the rim (minus, from 4.0 mm off the middle)? Cell and collar pushed apart as far as they go
    room = m3.Manifold.cylinder(S.SPRING_ROOM, 4.9, 4.9, 96).rotate((0, 90, 0)).translate((q["xs"] - S.SPRING_ROOM, 0, S.ZC)); col = I["collar"]; ways = [(0, 0), (-.27, 0), (.27, 0), (0, -.27), (0, .27)]
    rim = (m3.Manifold.cylinder(1, 9.33, 9.33, 96) - m3.Manifold.cylinder(3, 4.0, 4.0, 96).translate((0, 0, -1))).rotate((0, 90, 0)).translate((q["xs"], 0, S.ZC))
    thin = m3.Manifold.cylinder(1.2, 3, 3, 96).rotate((0, 90, 0)).translate((q["xs"] - 1.2, 0, S.ZC))                                  # the hole's whole width as if it were metal
    R["cell backwards: least way from metal in the collar's hole to the rim, mm"] = min(gap(thin.translate((0, a, b)), rim.translate((0, c, d))) for a, b in ways for c, d in ways)
    R["cell backwards WITHOUT the collar: spring 9 mm wide on the rim, overlap when it presses 0.1 mm, mm3"] = vol(room.translate((.1, 0, 0)), rim)
    R["collar from above into the box, overlap mm3"] = max(vol(col.translate((0, 0, float(h))), B) for h in np.arange(0, 22, .5)); R["collar in the box, least air mm"] = gap(col, B)
    R["least air mm: plate to the cell without its button"] = gap(plate, m3.Manifold.cylinder(36.15, 9.33, 9.33, 96).rotate((0, 90, 0)).translate((q["xs"], 0, S.ZC)))
    R["cell and washer from above, pushed 0.4 to the tail, box only"] = max(vol((cell + wash).translate((.4, 0, float(h))), B) for h in np.arange(0, 22, .5))
    # ---- key in the dart of round 9 with the new cover
    fr, S2, S3 = part("frame"), sockets(2), sockets(3); ke, lo, co = mf(key), mf(loop), mf(cover); O = dict(cover=co, frame=fr, belly=part("cover_belly"), rope=part("tow_line"), on_socket=S2, charge_socket=S3, plug_and_loop=lo)
    R["key seated: overlap mm3 / least air mm"] = {n: [vol(ke, o), gap(ke, o)] for n, o in O.items()}
    R["key + plug pulled straight out: worst overlap mm3"] = max(vol((ke + lo).translate((float(d), 0, 0)), co + fr + S3 + O["rope"]) for d in np.arange(.25, 14, .25))
    R["tail cover: overlaps with the dart mm3"] = {n: v for n in ("frame", "cover_belly", "cover_top", "deck", "deck2", "righting_leg", "tow_line") if (v := vol(co, part(n))) > .05}
    # ---- dummy in the nose and the body of round 9
    du = mf(P["camera_dummy"]); R["camera dummy: overlap mm3 / least air mm"] = {n: [vol(du, part(n)), gap(du, part(n))] for n in ("nose", "frame")}
    R["camera dummy: can move to the front / to the back mm"] = [next(float(d) for d in np.arange(0, 4, .05) if vol(du.translate((s * float(d), 0, 0)), part("nose") + part("frame")) > .3) for s in (-1, 1)]
    with Pool(4) as p:
        J = [(c, t) for c in (1, 0) for t in (0, 1)]; W = p.map(wrong, J, chunksize=1); LA = {}
        for r in p.map(launcher, range(4)):
            for k, v in r.items(): a = LA.setdefault(k, [0., 9.]); LA[k] = [max(a[0], v[0]), min(a[1], v[1])]
        R["key + plug against the launcher in all its positions: worst overlap mm3 / least air mm (0.2 = the plug itself, as before)"] = LA
    for (c, t), w in zip(J, W): R[f"wrong socket, {'turned over' if t else 'upright'}, tail cover {'on' if c else 'off'}: stops mm before it is in (4.95 = does not enter at all)"] = w
    if NEW: P = {}
    # ---- lay them down as they print
    T = trimesh.transformations.rotation_matrix; X, Y = [1, 0, 0], [0, 1, 0]
    TURN = dict(battery_box=None, dummy_cell=None, soft_bridge=None, soft_ring=T(np.pi / 2, Y), spring_collar=T(np.pi / 2, Y), camera_dummy=T(np.pi / 2, Y) @ np.eye(4), on_key=None, tail_cover=T(-np.pi / 2, Y))
    TURN["camera_dummy"] = T(-np.pi / 2, Y) @ np.diag([1, 1, 1, 1.]); TURN["camera_dummy"] = T(np.pi / 2, Y)
    for n, m in P.items():
        m = m.copy(); 
        if TURN[n] is not None: m.apply_transform(TURN[n])
        m.apply_translation(-m.bounds[0]); m.export(f"{OUT}/{n}.stl"); bed = float(m.area_faces[(m.face_normals[:, 2] < -.999) & (m.triangles_center[:, 2] < .02)].sum()); R.setdefault("pieces: size mm, volume cm3, area on the bed mm2", {})[n] = [m.extents.round(1).tolist(), round(m.volume / 1000, 2), round(bed)]
    json.dump(R, open(OUT + "/checks.json", "w"), indent=1); print(json.dumps(R, indent=1))
    bad = list(R["battery box, overlaps mm3 (all 0 wanted)"]) + [k for k, v in R["key seated: overlap mm3 / least air mm"].items() if v[0] > .02] + list(R["tail cover: overlaps with the dart mm3"]) + [k for k, v in R["camera dummy: overlap mm3 / least air mm"].items() if v[0] > .02]
    bad += [k for k, v in R.items() if k.startswith("wrong socket") and v < 4.5] + [k for v in [R[next(k for k in R if "against the launcher" in k)]] for k, q in v.items() if q[0] > .02 or q[1] < .15]
    bad += [k for k in R if k.startswith("collar from above") and R[k] > .02 or k.startswith("cell backwards: least") and R[k] < .3]; bad += [k for k in R if k.startswith("printed cell") and np.max(R[k]) > .02]
    print("KEY AND SMALL PIECES", "CLEAN" if not bad else "NOT CLEAN %s" % bad); sys.exit(1 if bad else 0)
