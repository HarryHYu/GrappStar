"""The key: a printed handle for the dart's ON plug that also fills and covers the charge socket. -> on_key.stl, key_check.json
Dart coordinates of round 10 (mm): x 160 = tail face (+x back), y + = the dart's left, z up. The ON plug (2 contacts, own wire loop) hangs on the
key's PEG by its loop and is glued in the corner. The TONGUE goes into the charge socket beside the pins; it is taller than the ON socket, so the
key cannot go in turned over. Sizes of the sockets and plugs: JST XH sheet (https://pcb.mit.edu/labs/lab_01_KiCAD/eXH.pdf); their wall 0.8 is read
off its drawing, not dimensioned there. PRINTED SIZE MUST BE TRIED on the real sockets, without cells.   python key.py"""
import json, os, itertools; from multiprocessing import Pool; import numpy as np, manifold3d as m3, trimesh
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(H + "/../../../../kedge/out38")
bx = lambda x0, x1, y0, y1, z0, z1: m3.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
hull = lambda *a: m3.Manifold.batch_hull(list(a)); vol = lambda a, b: (a ^ b).volume()
def ch(x0, x1, y0, y1, z0, z1, c):                       # box with its back (x1) edges chamfered
    return hull(bx(x0, x1 - c, y0, y1, z0, z1), bx(x0, x1, y0 + c, y1 - c, z0 + c, z1 - c))
RIM = 157.0; DEEP = 9.8 - 7.0                            # socket rims; a plug's back stands 2.8 behind the rim (JST: 9.8 mated, socket 7.0)
IN = 7.75 - DEEP                                         # so a plug goes 4.95 into the socket
TONGUE = 4.6                                             # 0.35 short of the socket's floor
def key(e=0.0):                                         # e: print error a side (+0.3 = everything too fat, -0.3 = too thin)
    g = lambda x0, x1, y0, y1, z0, z1: bx(x0 - e, x1 + e, y0 - e, y1 + e, z0 - e, z1 + e)
    block = g(RIM + 0.4, 159.5, -6.65, -0.90, -17.55, -8.40) + g(RIM + 0.4, 159.5, -1.0, 0.70, -17.55, -10.95)       # covers the charge socket, in the tail cover's opening
    b = [160.15, 166.0, -6.65, 3.30, -17.55, -13.95]; bar = g(159.2, 160.4, -6.65, 0.70, -17.55, -13.95) + ch(b[0] - e, b[1] + e, b[2] - e, b[3] + e, b[4] - e, b[5] + e, 0.8)   # you hold it here; the pusher's pocket is round it
    peg = g(161.65, 164.15, 3.2, 6.6, -15.70, -13.60)                                       # the plug's loop hangs on it
    tongue = hull(g(RIM - TONGUE + 0.6, RIM + 0.6, -3.62, -2.20, -16.05, -8.45), g(RIM - TONGUE, RIM, -3.35, -2.45, -15.5, -9.0))
    return block + bar + peg + tongue
def socket(n):                                           # the real socket, hollow, with pins
    y0, y1, z0, z1 = (1.05, 6.8, -17.2, -9.8) if n == 2 else (-6.8, -1.05, -17.2, -7.3); s = 1 if n == 2 else -1
    a, b = sorted((s * 6.0, s * 1.85)); m = bx(150, RIM, y0, y1, z0, z1) - bx(RIM - IN, 158, a, b, z0 + .8, z1 - .8)
    pins = [bx(151, RIM - 0.2, s * 4.45 - .32, s * 4.45 + .32, z0 + 2.45 + 2.5 * i - .32, z0 + 2.45 + 2.5 * i + .32) for i in range(n)]
    for p in pins: m = m + p
    return m
def plug():                                              # the ON plug seated: body, ribs side toward the middle, flange, loop
    b = bx(RIM - IN, 159.1, 1.9, 5.98, -16.35, -10.65) + bx(159.0, 159.8, 1.1, 6.78, -17.15, -9.85) + bx(RIM - 3.1, 159.8, 1.08, 1.9, -15.3, -11.7)
    r = .75; w = [(159.5, -14.75), (160.8, -14.9), (161.0, -16.6), (165.0, -16.6), (165.0, -12.7), (161.0, -12.7), (160.6, -12.25), (159.5, -12.25)]
    for (a, c), (d, e) in zip(w, w[1:]): b = b + hull(*(m3.Manifold.sphere(r, 16).translate((x, 4.45, z)) for x, z in ((a, c), (d, e))))
    return b
def mesh(n):
    z = np.load(f"{OUT}/{n}.npz"); t = trimesh.Trimesh(z["v"], z["f"], process=True)
    return m3.Manifold(m3.Mesh(t.vertices.astype(np.float32), t.faces.astype(np.uint32))) ^ bx(146, 178, -20, 20, -24, 3)      # only the tail
def launcher():
    z = np.load(H + "/launcher_tail.npz"); return {k[:-2]: m3.Manifold(m3.Mesh(z[k].astype(np.float32), z[k[:-1] + "f"].astype(np.uint32))) for k in z.files if k.endswith("|v")}
def min_gap(a, b, top=3.0): return round(a.min_gap(b, top), 2)
def wrong_all(job):
    """the plug's two holes over two charge pins (1-2 or 2-3), key upright or turned over, tilted up to 12 deg, 0.6 off: how far the plug stays away.
    With the plug's body, but WITHOUT its two ribs: as if a cheap copy had none"""
    nm, turn, e = job; K = key(e) + bx(RIM - IN, 159.1, 1.9, 5.98, -16.35, -10.65) + bx(159.0, 159.8, 1.1, 6.78, -17.15, -9.85); ob = mesh("frame") + socket(2) + socket(3); ob = ob + mesh("tail_plate") if nm.endswith("on") else ob; w = []
    for up, tilt, yaw, dy, dz in itertools.product((0, 1), (-12, -6, 0, 6, 12), (-12, 0, 12), (-.6, 0, .6), (-.6, 0, .6)):
        q = K.translate((-RIM, -4.45, 13.5))
        if turn: q = q.rotate((180, 0, 0))
        q = q.rotate((0, tilt, yaw)).translate((RIM, -4.45 + dy, -13.5 + 2.5 * up + dz))
        w.append(next((float(d) for d in np.arange(0, 9, .25) if vol(q.translate((float(d), 0, 0)), ob) < .02), 9.))
    return min(w)
if __name__ == "__main__":
    K = key(); P2 = plug(); S2, S3 = socket(2), socket(3); cover, frame, belly, rope = (mesh(n) for n in ("tail_plate", "frame", "cover_belly", "tow_line")); R = {}
    m = K.to_mesh(); t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)); t.export(H + "/on_key_in_place.stl")
    v = t.copy(); v.apply_transform(np.array([[1., 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])); v.apply_translation(-v.bounds[0]); v.export(H + "/on_key.stl")   # lies on its right side
    R["one closed piece"] = bool(t.is_watertight and len(t.split()) == 1); R["size mm"] = (t.bounds[1] - t.bounds[0]).round(2).tolist(); R["mass g (PLA 1.24)"] = round(K.volume() * 1.24e-3, 2)
    for n, o in dict(cover=cover, frame=frame, belly=belly, rope=rope, on_socket=S2, charge_socket=S3, on_plug=P2).items(): R[f"seated: overlap mm3 / least air mm, {n}"] = [round(vol(K, o), 3), min_gap(K, o)]
    pinbox = bx(151, 156.8, -4.77, -4.13, -15.1, -9.4); R["seated: air to the live charge pins mm"] = min_gap(K, pinbox)
    L = launcher(); both = K + P2; g = {}
    for k, o in L.items():
        p = k.split("|")[1]; a = g.setdefault(p, [0., 9.]); a[0] = max(a[0], round(vol(both, o), 3)); a[1] = min(a[1], min_gap(both, o))
    R["launcher, key + plug: worst overlap mm3 / least air mm, by state"] = g
    F_ = key(.3); R["printed 0.3 a side too fat: overlap mm3 with cover, frame, belly, rope, both sockets, launcher"] = [round(vol(F_, o), 3) for o in (cover, frame, belly, rope, S2, S3)] + [round(max(vol(F_, o) for o in L.values()), 3)]
    R["... and least air to the live pins mm"] = min_gap(F_, pinbox)
    ex = {}                                              # slides out straight to the back
    for d in np.arange(0, 9, .25): q = K.translate((float(d), 0, 0)); ex[float(d)] = sum(vol(q, o) for o in (cover, frame, S2, S3, rope))
    R["pulled straight out: worst overlap mm3"] = round(max(ex.values()), 3)
    # the wrong ways: the plug's two holes over two charge pins (1-2 or 2-3), key upright or turned over, tilted up to 12 deg, 0.6 off. How far does the plug stay away?
    jobs = [(nm, turn, e) for nm in ("tail cover on", "tail cover off") for turn in (0, 1) for e in (0., -.3)]
    with Pool(4) as p: W = p.map(wrong_all, jobs)
    for (nm, turn, e), w in zip(jobs, W): R[f"printed {-e:.1f} a side too thin, wrong socket, {'turned over' if turn else 'upright'}, {nm}: plug kept back at least mm ({IN:.2f} = cannot enter at all)"] = w
    c3 = bx(RIM - IN, 159.1, -5.98, -1.9, -16.35, -8.15) + bx(159.0, 159.8, -6.78, -1.1, -17.15, -7.35)
    R["charge lead in: overlap with the key mm3 (must be large)"] = round(vol(K, c3), 1)
    json.dump(R, open(H + "/key_check.json", "w"), indent=1); print(json.dumps(R, indent=1))
    from trimesh import Scene                                # three keys on one plate, on their flat side
    sc = Scene()
    for i in range(3): c = v.copy(); c.apply_translation((118 + 22 * i - 11, 120, 0)); sc.add_geometry(c, node_name=f"on_key_{i + 1}", geom_name=f"on_key_{i + 1}")
    sc.export(H + "/on_key_x3_PLA.3mf"); q = trimesh.load(H + "/on_key_x3_PLA.3mf"); print("3mf:", len(q.geometry), "parts, box", q.bounds.round(1).tolist(), "closed", all(g.is_watertight for g in q.geometry.values()))
    lay = v.section([0, 0, 1], [0, 0, .05]); print("flat on the bed mm2:", round(lay.to_2D()[0].area, 1))
