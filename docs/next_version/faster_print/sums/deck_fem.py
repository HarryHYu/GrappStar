"""Small-cube check of one deck tile: solid as now against light inside with solid islands (6 walls, 30 % cubic, 1 mm closed skins).
   python deck_fem.py 1|2 solid|light|plain [brick mm [case 0, 1, 2]]      (tile; needs numpy scipy trimesh pypardiso, run from anywhere in the repository)
"factor" is the lowest of all, the soft inside too; near a screw without a solid block the bricks are too coarse for the 2.4 mm of walls,
so for "plain" use only along / across / shear (walls).
Bricks 3 x 3 x 1 mm (big tile 4 x 4 x 1) (the skin is exactly one brick). Infill counts with a tenth of the stiffness and strength of solid PLA.
The tile lies on a stiff plate (pushes only) and is held by its rover screws. Loads: see CASES. Everything CALCULATED."""
import sys, os, json, math
import numpy as np, trimesh, scipy.sparse as sp
from scipy.ndimage import distance_transform_edt, binary_dilation
from shapely import contains_xy
import pypardiso
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from islands import islands, WORLD_X0, world_y0
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
TILE = int(sys.argv[1]) if len(sys.argv) > 1 else 1
LIGHT = len(sys.argv) > 2 and sys.argv[2] != "solid"
PLAIN = len(sys.argv) > 2 and sys.argv[2] == "plain"          # light without any solid block, as START_HERE allows it today
HX, HZ, F = float(sys.argv[3]) if len(sys.argv) > 3 else (4.0 if TILE == 1 else 3.0), 1.0, 8                      # brick, fine pixels per brick side
E0, NU, CORE, WALL = 3000.0, 0.35, 0.10, 2.4
KS = 15000.0                                 # N/mm of one screw
KD = 1.0e3                                   # N/mm3 of the plate below (plywood or plastic, about 3 mm of it); it can only push
Y0 = None

def brick():
    h = np.array([HX, HX, HZ])
    S = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]) * 2 - 1.0
    lam, mu = E0 * NU / ((1 + NU) * (1 - 2 * NU)), E0 / (2 * (1 + NU))
    C = np.zeros((6, 6)); C[:3, :3] = lam; C[[0,1,2],[0,1,2]] += 2 * mu; C[[3,4,5],[3,4,5]] = mu
    def Bm(r):
        d = np.array([[s[0]*(1+s[1]*r[1])*(1+s[2]*r[2]), s[1]*(1+s[0]*r[0])*(1+s[2]*r[2]), s[2]*(1+s[0]*r[0])*(1+s[1]*r[1])] for s in S]) / 8
        d = np.vstack([d, np.diag(-2 * r)]) * (2 / h)
        B = np.zeros((6, 33))
        for a, (x, y, z) in enumerate(d):
            B[:, 3*a:3*a+3] = [[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
        return B
    K = sum(Bm(r).T @ C @ Bm(r) for r in S / math.sqrt(3)) * h.prod() / 8
    R = -np.linalg.solve(K[24:, 24:], K[24:, :24])
    B0 = Bm(np.zeros(3))
    return K[:24, :24] + K[:24, 24:] @ R, C @ (B0[:, :24] + B0[:, 24:] @ R)

def model(light):
    m = trimesh.load(f"{ROOT}/base/out/d51/pack/stl/frame_deck_{TILE}.stl")
    n = np.ceil(m.bounds[1] / [HX, HX, HZ] - 1e-6).astype(int)
    p = HX / F; xs, ys = (np.arange(n[0]*F) + .5) * p, (np.arange(n[1]*F) + .5) * p
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    A = np.zeros((n[2], *X.shape), bool)
    for k in range(n[2]):
        s = m.section([0,0,1], [0,0,(k + .5) * HZ])
        if s is None: continue
        q, T = s.to_2D(to_2D=np.eye(4)) if hasattr(s, "to_2D") else s.to_planar(to_2D=np.eye(4))
        for g in q.polygons_full: A[k] |= contains_xy(g, X, Y)
    full = np.ones_like(A)
    if light:
        for k in range(n[2]):
            up = A[k+1] if k + 1 < n[2] else np.zeros_like(A[k]); dn = A[k-1] if k else np.zeros_like(A[k])
            full[k] = (distance_transform_edt(np.pad(A[k], 1))[1:-1, 1:-1] * p <= WALL) | ~up | ~dn
        for (x0, x1, y0, y1) in ([] if PLAIN else islands(TILE)): full[:, (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)] = True
    mean = lambda a: a.reshape(n[2], n[0], F, n[1], F).mean(axis=(2, 4)).transpose(1, 2, 0)
    occ, sol = mean(A.astype(float)), mean((A & full).astype(float))
    fill = np.where(occ > .5, (sol + CORE * (occ - sol)) / np.maximum(occ, 1e-9), 0.0)
    return occ > .5, fill, float(sum((A & full).ravel()) * p * p * HZ), float(A.sum() * p * p * HZ)

def solve(occ, fill, cases, screws):
    KE, SE = brick()
    ijk = np.argwhere(occ); nn = np.array(occ.shape) + 1
    cor = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
    con = np.stack([np.ravel_multi_index((ijk + c).T, nn) for c in cor], 1)
    u, inv = np.unique(con, return_inverse=True); con = inv.reshape(con.shape)
    xyz = np.stack(np.unravel_index(u, nn), 1) * [HX, HX, HZ]
    dof = (con[:, :, None] * 3 + np.arange(3)).reshape(len(ijk), 24); f = fill[tuple(ijk.T)]
    N = 3 * len(u)
    PD = pypardiso.PyPardisoSolver(mtype=2)         # symmetric: only the upper half is needed
    K = sp.csr_matrix(((f[:, None] * KE.ravel()[None]).ravel(), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(N, N))
    foot = np.where(xyz[:, 2] < 1e-6)[0]; cen = (ijk + .5) * [HX, HX, HZ]; out = {}
    fix = np.zeros(N)
    for x, y in screws:                       # the head sits in its recess about 3 mm above the bed face
        s = np.where((np.hypot(xyz[:,0]-x, xyz[:,1]-y) < 6) & (np.abs(xyz[:,2]-3) < .1))[0]
        assert len(s) >= 4, (x, y, len(s))
        for k in range(3): np.add.at(fix, 3*s+k, KS/len(s))
    for name, loads in cases.items():
        P = np.zeros(N); near = np.zeros(len(cen), bool)
        for x0, x1, y0, y1, z, Fz in loads:
            s = np.where((xyz[:,0]>=x0-.1)&(xyz[:,0]<=x1+.1)&(xyz[:,1]>=y0-.1)&(xyz[:,1]<=y1+.1)&(np.abs(xyz[:,2]-z)<.6))[0]
            assert len(s) > 3, (name, x0, y0, z, len(s)); P[3*s+2] += Fz / len(s)
            near |= (cen[:,0]>x0-3)&(cen[:,0]<x1+3)&(cen[:,1]>y0-3)&(cen[:,1]<y1+3)&(np.abs(cen[:,2]-z)<2)
        for x, y in screws: near |= np.hypot(cen[:,0]-x, cen[:,1]-y) < 7
        # the plate below only pushes: the energy is convex, so Newton steps with a line search must arrive
        K0, kc, U = K + sp.diags(fix), KD * HX * HX, np.zeros(N); fz = 3*foot+2; down = np.ones(len(foot), bool)
        def rest(u):
            g = K0 @ u - P; g[fz] += kc * np.minimum(u[fz], 0); return g
        for it in range(40):
            d = np.zeros(N); d[fz[down]] = kc
            du = PD.solve(sp.triu(K0 + sp.diags(d), format="csr"), -rest(U))
            lo, hi = 0.0, 1.0                              # smallest energy along the step
            if rest(U + du) @ du > 0:
                for _ in range(25):
                    m = 0.5 * (lo + hi)
                    if rest(U + m * du) @ du > 0: hi = m
                    else: lo = m
            U = U + hi * du; down = U[fz] < 0
            left = float(np.abs(rest(U)).max())            # N out of balance at the worst corner
            if os.environ.get("SHOW"): print(name[:12], it, round(hi, 3), "%.3g" % left, int(down.sum()), flush=True)
            if left < 0.5: break
        s = U[dof] @ SE.T                     # stress of solid plastic at this strain, MPa
        T = np.zeros((len(s), 3, 3)); T[:,0,0],T[:,1,1],T[:,2,2] = s[:,0],s[:,1],s[:,2]
        T[:,0,1]=T[:,1,0]=s[:,3]; T[:,1,2]=T[:,2,1]=s[:,4]; T[:,0,2]=T[:,2,0]=s[:,5]
        lay = 0.5*(s[:,0]+s[:,1]) + np.sqrt((0.5*(s[:,0]-s[:,1]))**2 + s[:,3]**2)      # biggest pull along the layers
        ok = ~near; walls = ok & (f > .5); core = ok & (f <= .5)
        shear = np.hypot(s[:,4], s[:,5])
        hot = np.argmax(np.where(walls, np.maximum(lay/35, s[:,2]/15), -1))
        r = dict(along=float(np.where(walls, lay, 0).max()), across=float(np.where(walls, s[:,2], 0).max()), shear=float(np.where(walls, shear, 0).max()),
                 hot=[round(float(q)) for q in cen[hot]], move=float(U[2::3].max()), passes=it+1, out_of_balance_N=left, plate_lifts_mm2=float((~down).sum()*HX*HX))
        if core.any():                        # the infill as a whole: a tenth of the strength for a tenth of the stiffness, so the same numbers count
            q = np.argmax(np.where(core, np.maximum(s[:,2]/15, shear/7.5), -1)); r["infill_hot"] = [round(float(v)) for v in cen[q]]
            r["infill_across"] = float(s[core, 2].max()); r["infill_shear"] = float(shear[core].max())
        r["factor"] = min(35/r["along"], 15/r["across"], 7.5/r["shear"], 15/max(r.get("infill_across",1e-9),1e-9), 7.5/max(r.get("infill_shear",1e-9),1e-9))
        out[name] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}
    return out
if __name__ == "__main__":
    from islands import loads, rover
    occ, fill, solid, vol = model(LIGHT)
    w = "plain" if PLAIN else "light" if LIGHT else "solid"
    L = list(loads(TILE).items()); L = dict(L[int(sys.argv[4]):][:1] if len(sys.argv) > 4 else L)
    r = dict(share_of_plastic_solid=round(solid/vol, 3), brick_mm=HX, bricks=int(occ.sum()), cases=solve(occ, fill, L, rover(TILE)))
    fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"deck_fem_{TILE}_{w}{'_' + sys.argv[4] if len(sys.argv) > 4 else ''}.json")
    json.dump(r, open(fn, "w"), indent=1)
    print(w, TILE, r["share_of_plastic_solid"], r["bricks"])
    for k, v in r["cases"].items(): print("  ", k, v)
