"""KEDGE v37 sharp-edge scan (Harry 20 Dec: nothing sharp to cut hands or snag): python3 edges37.py OUT [ANGLE]
Every printed part's mesh edges whose two faces turn more than ANGLE (60 deg: 45 deg chamfers, the 129 deg cover edges and
r >= 0.8 fillets pass; a tessellated r 0.8 round turns about 9 deg a facet) are SHARP. A sharp edge is EXPOSED when it can be
touched from outside the folded dart: the point 0.4 mm out along the outward bisector of its two faces lies in air that a 4 mm
ball reaches from outside (the whole folded assembly voxelised at 0.25 mm, line included; the air opened by the ball and flood-filled
from the outside), so edges inside the bay or behind a 0.3 slide gap do not count.
Edges on a part's print bed face are allowed (listed separately). Writes OUT/edges37.json: per part the exposed sharp length (mm)
and the clusters (where to look)."""
import sys, json, math, numpy as np, trimesh
from scipy import ndimage as ndi
import manifold3d as m3
from matplotlib.path import Path as MPath
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
OUT = sys.argv[1]; ANGLE = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0; PITCH = 0.25
J = json.load(open(f"{OUT}/parts.json")); PP = {p["name"]: p for p in J["parts"]}
X, Y = [1, 0, 0], [0, 1, 0]
ORI = {"tail_plate": RM(-math.pi / 2, Y), "cover_top": RM(math.pi / 2, Y), "cover_belly": RM(math.pi / 2, Y), "nose": RM(-math.pi / 2, Y),
       "cap_L": RM(-math.pi / 2, X), "cap_R": RM(math.pi / 2, X), "drill_leg_L": RM(-math.pi / 2, X), "drill_leg_R": RM(math.pi / 2, X),
       "drill_leg_L_auger": RM(-math.pi / 2, Y), "drill_leg_R_auger": RM(-math.pi / 2, Y), "coupler_L": RM(math.pi, X), "coupler_R": RM(math.pi, X),
       "leg_coupler_L": RM(math.pi, X), "leg_coupler_R": RM(math.pi, X), "leg_plug_L": RM(math.pi / 2, X), "leg_plug_R": RM(-math.pi / 2, X),
       "righting_leg": RM(math.pi, X), "cell_pad_1": RM(-math.pi / 2, X), "cell_pad_2": RM(math.pi / 2, X)}
def T_world(n):
    chain = []; q = PP[n]
    while True:
        chain.append(q)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    T = np.eye(4)
    for q in chain[::-1]:
        T = T @ TM(q.get("pos", [0, 0, 0]))                       # folded: every joint at 0
    return T
MW = {}
for n, p in PP.items():
    z = np.load(f"{OUT}/{n}.npz"); m = trimesh.Trimesh(z["v"], z["f"], process=True); m.apply_transform(T_world(n)); MW[n] = m
lo = np.min([m.bounds[0] for m in MW.values()], axis=0) - 2.0; hi = np.max([m.bounds[1] for m in MW.values()], axis=0) + 2.0
nx, ny, nz = np.ceil((hi - lo) / PITCH).astype(int) + 1
xs = lo[0] + (np.arange(nx) + 0.5) * PITCH; ys = lo[1] + (np.arange(ny) + 0.5) * PITCH
XX, YY = np.meshgrid(xs, ys); PTS = np.c_[XX.ravel(), YY.ravel()]
SOLID = np.zeros((nz, ny, nx), bool)
for n, m in MW.items():
    try:
        M = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
    except Exception:
        continue
    k0 = max(int((m.bounds[0][2] - lo[2]) / PITCH) - 1, 0); k1 = min(int((m.bounds[1][2] - lo[2]) / PITCH) + 2, nz)
    selx = (PTS[:, 0] >= m.bounds[0][0] - PITCH) & (PTS[:, 0] <= m.bounds[1][0] + PITCH) & (PTS[:, 1] >= m.bounds[0][1] - PITCH) & (PTS[:, 1] <= m.bounds[1][1] + PITCH)
    idx = np.flatnonzero(selx); P2 = PTS[idx]
    for k in range(k0, k1):
        polys = M.slice(lo[2] + (k + 0.5) * PITCH).to_polygons()
        if not polys: continue
        acc = np.zeros(len(P2), bool)
        for ring in polys:
            ring = np.asarray(ring)
            if len(ring) >= 3: acc ^= MPath(ring).contains_points(P2)
        flat = SOLID[k].ravel(); flat[idx[acc]] = True; SOLID[k] = flat.reshape(ny, nx)
air = ~SOLID
RF = 2.0                                                        # a fingertip / soil grain: only air a 4 mm ball reaches from outside counts
core = ndi.distance_transform_edt(air) * PITCH > RF
del air
lab, nlab = ndi.label(core)
edge_labels = set(np.unique(np.r_[lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()])) - {0}
core_out = np.isin(lab, list(edge_labels)); del lab, core
OUTSIDE = ndi.distance_transform_edt(~core_out) * PITCH <= RF + PITCH; del core_out
def outside(p):
    ijk = np.floor((p - lo) / PITCH).astype(int)
    ok = (ijk >= 0).all(1) & (ijk < np.array([nx, ny, nz])).all(1)
    r = np.ones(len(p), bool); r[ok] = OUTSIDE[ijk[ok, 2], ijk[ok, 1], ijk[ok, 0]]
    return r
res = {}
for n, p in PP.items():
    if not p["printable"]: continue
    m = MW[n]
    ang = m.face_adjacency_angles; conv = m.face_adjacency_convex
    sharp = (ang > math.radians(ANGLE)) & conv
    if not sharp.any():
        res[n] = dict(exposed_mm=0.0, bed_mm=0.0, clusters=[]); print("%-20s none" % n); continue
    adj = m.face_adjacency[sharp]; ev = m.face_adjacency_edges[sharp]; a = m.vertices[ev[:, 0]]; b = m.vertices[ev[:, 1]]
    L = np.linalg.norm(b - a, axis=1); mid = (a + b) / 2
    nb = m.face_normals[adj[:, 0]] + m.face_normals[adj[:, 1]]; nb /= np.maximum(np.linalg.norm(nb, axis=1)[:, None], 1e-9)
    Tl = ORI.get(n, np.eye(4)) @ np.linalg.inv(T_world(n))
    ml = (np.c_[mid, np.ones(len(mid))] @ Tl.T)[:, 2]; zmin = (np.c_[m.vertices, np.ones(len(m.vertices))] @ Tl.T)[:, 2].min()
    on_bed = ml < zmin + 0.05
    exposed = outside(mid + nb * 0.4) & outside(mid + nb * 0.8) & ~on_bed
    pts = mid[exposed]; ln = L[exposed]; an = ang[sharp][exposed]
    cl = []
    if len(pts):
        key = np.round(pts / 5.0).astype(int)
        ks, inv = np.unique(key, axis=0, return_inverse=True)
        for k in range(len(ks)):
            s_ = inv == k
            cl.append(dict(mm=round(float(ln[s_].sum()), 1), at=[round(float(v), 1) for v in pts[s_].mean(0)], max_turn_deg=round(float(np.degrees(an[s_].max())), 0)))
        cl.sort(key=lambda c: -c["mm"])
    res[n] = dict(exposed_mm=round(float(ln.sum()), 1), bed_mm=round(float(L[on_bed].sum()), 1), clusters=cl[:30])
    print("%-20s exposed sharp %7.1f mm  (bed %6.1f)  top: %s" % (n, ln.sum(), L[on_bed].sum(), [(c["mm"], c["at"], c["max_turn_deg"]) for c in cl[:5]]), flush=True)
json.dump(dict(angle_deg=ANGLE, pitch_mm=PITCH, rule=__doc__.split("\n")[1], parts=res), open(f"{OUT}/edges37.json", "w"), indent=1)
