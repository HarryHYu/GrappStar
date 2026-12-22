"""KEDGE v37 sharp-edge scan (Harry 20 Dec: nothing sharp to cut hands or snag): python3 edges37.py OUT [ANGLE]
Every printed part's mesh edges whose two faces turn more than ANGLE (judged over 0.3 mm: the area-weighted normals of the faces
within 0.3 mm on each side (round 4: any point of a face within 0.3 mm, its weight its area up to the 0.3 ball's section; it used the
faces' centres, so next to a long facet a 0.001 mm2 sliver decided), so the 0.02 mm facet steps a mesh boolean leaves along a chamfer do not count) (60 deg: 45 deg chamfers, the 129 deg cover edges and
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
       "cap_L": RM(-math.pi / 2, X), "cap_R": RM(math.pi / 2, X), "drill_leg_L": RM(math.pi / 2, X), "drill_leg_R": RM(-math.pi / 2, X),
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
# outer shape: the assembly with its joint gaps closed (r 0.5: the 0.15 to 0.3 slide gaps between parts); an edge that is sharp on its
# own part but continues flush into the next part (a joint line) is not an edge of the dart's shape
CLOSED = ndi.binary_closing(np.pad(SOLID, 3), structure=ndi.generate_binary_structure(3, 1), iterations=2)[3:-3, 3:-3, 3:-3]
KR = 4; _g = np.arange(-KR, KR + 1); _kz, _ky, _kx = np.meshgrid(_g, _g, _g, indexing="ij"); _ball = (_kx ** 2 + _ky ** 2 + _kz ** 2) <= KR * KR
KOFF = np.c_[_kz[_ball], _ky[_ball], _kx[_ball]]
def solid_frac(p):
    """share of a r 1.0 ball round each point that is solid in the closed assembly: about 0.25 at a 90 deg corner of the outer shape,
    0.5 on a flush surface or a joint line, more in a re-entrant corner"""
    ijk = np.floor((p - lo) / PITCH).astype(int)[:, ::-1]
    out = np.empty(len(p))
    for i0 in range(0, len(p), 4000):
        q = ijk[i0:i0 + 4000, None, :] + KOFF[None]
        q = np.clip(q, 0, np.array([nz, ny, nx]) - 1)
        out[i0:i0 + 4000] = CLOSED[q[..., 0], q[..., 1], q[..., 2]].mean(1)
    return out
FRAC_MAX = 0.40
KNIFE = 120.0
air = ~SOLID
RF = 2.0                                                        # a fingertip / soil grain: only air a 4 mm ball reaches from outside counts
core = ndi.distance_transform_edt(air) * PITCH > RF
del air
lab, nlab = ndi.label(core)
edge_labels = set(np.unique(np.r_[lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()])) - {0}
core_out = np.isin(lab, list(edge_labels)); del lab, core
OUTSIDE = ndi.distance_transform_edt(~core_out) * PITCH <= RF + PITCH; del core_out
import os
if os.environ.get("EDGES_DUMP"):                                # diagnosis: the reachable air and the solid, packed
    np.savez_compressed(os.environ["EDGES_DUMP"], out=np.packbits(OUTSIDE), solid=np.packbits(SOLID), shape=OUTSIDE.shape, lo=lo, pitch=PITCH)
def outside(p):
    ijk = np.floor((p - lo) / PITCH).astype(int)
    ok = (ijk >= 0).all(1) & (ijk < np.array([nx, ny, nz])).all(1)
    r = np.ones(len(p), bool); r[ok] = OUTSIDE[ijk[ok, 2], ijk[ok, 1], ijk[ok, 0]]
    return r
res = {}; EXPOSED = {}                                          # exposed sharp segments per part, in the part's own frame (edges_fix37.json)
for n, p in PP.items():
    if not p["printable"]: continue
    m = MW[n]
    ang = m.face_adjacency_angles; conv = m.face_adjacency_convex
    sharp = (ang > math.radians(ANGLE)) & conv
    if sharp.any():                                                     # judged over 0.3 mm: the faces' area-weighted normals on each side
        from scipy.spatial import cKDTree                               # (a mesh boolean leaves 0.02 mm facet steps along a chamfer: a printer
        si = np.flatnonzero(sharp); fa = m.face_adjacency[si]           # cannot make them and a finger cannot feel them; a real corner keeps its angle)
        ev_ = m.face_adjacency_edges[si]; md = (m.vertices[ev_[:, 0]] + m.vertices[ev_[:, 1]]) / 2
        FN = m.face_normals; FA = m.area_faces
        # round 4: the faces within 0.3 mm of the edge (any point of the triangle, not its centre: a long facet's centre can lie mm away,
        # and then a 0.001 mm2 sliver step decided the turn), each weighted by its area up to the 0.3 ball's section (0.28 mm2)
        RT = m.triangles_tree; TRI = m.triangles
        keep = np.ones(len(si), bool)
        for k_, (f1, f2) in enumerate(fa):
            q = md[k_]
            cand = np.array(list(RT.intersection(np.r_[q - 0.3, q + 0.3])), int)
            if len(cand) <= 2: continue
            cp = trimesh.triangles.closest_point(TRI[cand], np.repeat(q[None], len(cand), 0))
            near = cand[np.linalg.norm(cp - q, axis=1) <= 0.3]
            if len(near) <= 2: continue
            nn = FN[near]; aa = np.minimum(FA[near], math.pi * 0.3 ** 2)
            g1 = np.einsum("ij,j->i", nn, FN[f1]) >= np.einsum("ij,j->i", nn, FN[f2])
            N1 = (nn[g1] * aa[g1, None]).sum(0); N2 = (nn[~g1] * aa[~g1, None]).sum(0)
            if min(aa[g1].sum(), aa[~g1].sum()) < 0.3 * 0.05:                  # round 4: one side is a face under 0.05 wide over the 0.3:
                keep[k_] = False; continue                                     # a micro step a boolean left, not a corner
            if np.linalg.norm(N1) < 1e-9 or np.linalg.norm(N2) < 1e-9: continue
            c_ = float(np.dot(N1, N2) / np.linalg.norm(N1) / np.linalg.norm(N2))
            keep[k_] = math.degrees(math.acos(max(-1.0, min(1.0, c_)))) > ANGLE
        sharp[si[~keep]] = False
    if not sharp.any():
        res[n] = dict(exposed_mm=0.0, knife_mm=0.0, joint_line_mm=0.0, bed_mm=0.0, clusters=[], knife_clusters=[]); print("%-20s none" % n); continue
    adj = m.face_adjacency[sharp]; ev = m.face_adjacency_edges[sharp]; a = m.vertices[ev[:, 0]]; b = m.vertices[ev[:, 1]]
    L = np.linalg.norm(b - a, axis=1); mid = (a + b) / 2
    nb = m.face_normals[adj[:, 0]] + m.face_normals[adj[:, 1]]; nb /= np.maximum(np.linalg.norm(nb, axis=1)[:, None], 1e-9)
    Tl = ORI.get(n, np.eye(4)) @ np.linalg.inv(T_world(n))
    ml = (np.c_[mid, np.ones(len(mid))] @ Tl.T)[:, 2]; zmin = (np.c_[m.vertices, np.ones(len(m.vertices))] @ Tl.T)[:, 2].min()
    on_bed = ml < zmin + 0.05
    touch = outside(mid + nb * 0.4) & outside(mid + nb * 0.8) & ~on_bed
    fr = np.ones(len(mid)); fr[touch] = solid_frac(mid[touch])
    exposed = touch & (fr < FRAC_MAX)                                     # a corner of the dart's outer shape
    joint_mm = float(L[touch & ~exposed].sum())                           # sharp on its part, flush with the next part (joint lines)
    if exposed.any():
        Ti = np.linalg.inv(T_world(n))
        loc = lambda q: (np.c_[q, np.ones(len(q))] @ Ti.T)[:, :3]
        EXPOSED[n] = np.round(np.stack([loc(a[exposed]), loc(b[exposed])], 1), 4).tolist()
    pts = mid[exposed]; ln = L[exposed]; an = ang[sharp][exposed]
    cl = []
    if len(pts):
        key = np.round(pts / 5.0).astype(int)
        ks, inv = np.unique(key, axis=0, return_inverse=True)
        for k in range(len(ks)):
            s_ = inv == k
            cl.append(dict(mm=round(float(ln[s_].sum()), 1), at=[round(float(v), 1) for v in pts[s_].mean(0)], max_turn_deg=round(float(np.degrees(an[s_].max())), 0)))
        cl.sort(key=lambda c: -c["mm"])
    kn = an >= math.radians(KNIFE)                                        # knife edges (the faces turn 120 deg or more: a wedge of 60 or less)
    kcl = []
    if kn.any():
        key = np.round(pts[kn] / 3.0).astype(int); ks, inv = np.unique(key, axis=0, return_inverse=True)
        for k in range(len(ks)):
            s_ = inv == k
            kcl.append(dict(mm=round(float(ln[kn][s_].sum()), 1), at=[round(float(v), 1) for v in pts[kn][s_].mean(0)], max_turn_deg=round(float(np.degrees(an[kn][s_].max())), 0)))
        kcl.sort(key=lambda c: -c["mm"])
    res[n] = dict(exposed_mm=round(float(ln.sum()), 1), knife_mm=round(float(ln[kn].sum()), 1), joint_line_mm=round(joint_mm, 1), bed_mm=round(float(L[on_bed].sum()), 1),
                  clusters=cl[:30], knife_clusters=kcl)
    print("%-20s exposed sharp %7.1f mm, knife %6.1f  (flush joint lines %6.1f, bed %6.1f)  top: %s" % (n, ln.sum(), ln[kn].sum(), joint_mm, L[on_bed].sum(), [(c["mm"], c["at"], c["max_turn_deg"]) for c in cl[:5]]), flush=True)
json.dump(dict(angle_deg=ANGLE, pitch_mm=PITCH, rule=__doc__.split("\n")[1], parts=res), open(f"{OUT}/edges37.json", "w"), indent=1)
json.dump(dict(what="exposed sharp edge segments [[a, b], ...] per part in the part's own frame (kedge_v37.py chamfers the CAD edges on them, EDGES_FIX)",
               parts=EXPOSED), open(f"{OUT}/edges37_exposed.json", "w"))
