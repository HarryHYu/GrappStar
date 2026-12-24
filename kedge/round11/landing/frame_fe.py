"""The black frame (48.6 g, printed belly down: layers flat, z up) in a landing: finite elements with everything it carries, nothing held: the ground pushes, the masses push back.
python frame_fe.py [h=0.8] [case ...] -> frame_fe_<h>.json     CALCULATED. Bricks with extra bending modes, one stiffness for all directions, E 6000 MPa. Stress = worst 0.1 % left out."""
import sys, os, json, time, numpy as np, scipy.sparse as sp, pypardiso, manifold3d as m3
from matplotlib.path import Path
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../leg_long"); import fold
h = float(sys.argv[1]) if len(sys.argv) > 1 else .8; ONLY = sys.argv[2:]; E, nu = 6000., .35; X0 = np.array([14.6, -26.8, -20.]); n = np.ceil((np.array([156.4, 26.8, 22.4])-X0)/h).astype(int)
fr = fold.load("frame"); xs, ys = [X0[i]+(np.arange(n[i])+.5)*h for i in (0, 1)]; gx, gy = np.meshgrid(xs, ys, indexing="ij"); V = np.zeros(n, bool); q_ = np.c_[gx.ravel(), gy.ravel()]
for k in range(n[2]):
    P = fr.slice(X0[2]+(k+.5)*h).to_polygons(); c = np.zeros(len(q_), int)
    for p in P: c += Path(p).contains_points(q_)
    V[:, :, k] = (c % 2 == 1).reshape(gx.shape)
from scipy import ndimage as nd
lab, m = nd.label(V); V = lab == (1+np.argmax(np.bincount(lab.ravel())[1:])); I, J, K = np.nonzero(V); nel = len(I)
nid = lambda i, j, k: (i*(n[1]+1)+j)*(n[2]+1)+k; C = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
used, EN = np.unique(np.stack([nid(I+c[0], J+c[1], K+c[2]) for c in C], 1), return_inverse=True); EN = EN.reshape(nel, 8); nn = len(used); r = used % ((n[1]+1)*(n[2]+1)); XN = X0+h*np.c_[used//((n[1]+1)*(n[2]+1)), r//(n[2]+1), r % (n[2]+1)]
la = E*nu/((1+nu)*(1-2*nu)); mu = E/(2*(1+nu)); D = np.zeros((6, 6)); D[:3, :3] = la; D[range(3), range(3)] += 2*mu; D[range(3, 6), range(3, 6)] = mu; S8 = 2*np.array(C)-1.
def Bm(x):                                                            # 8 corners + 3 inner bending modes (1-x^2): 24 + 9
    dN = np.array([[s[0]*(1+x[1]*s[1])*(1+x[2]*s[2]), s[1]*(1+x[0]*s[0])*(1+x[2]*s[2]), s[2]*(1+x[0]*s[0])*(1+x[1]*s[1])] for s in S8])/8*2/h; dN = np.vstack([dN, np.diag(-2*np.array(x))*2/h]); B = np.zeros((6, 33))
    for a, (dx, dy, dz) in enumerate(dN): B[0, 3*a] = dx; B[1, 3*a+1] = dy; B[2, 3*a+2] = dz; B[3, 3*a:3*a+2] = dy, dx; B[4, 3*a+1:3*a+3] = dz, dy; B[5, 3*a] = dz; B[5, 3*a+2] = dx
    return B
gp = 1/3**.5; GP = [(a, b, c) for a in (-gp, gp) for b in (-gp, gp) for c in (-gp, gp)]; Kf = sum(Bm(x).T@D@Bm(x) for x in GP)*(h/2)**3; T = np.vstack([np.eye(24), -np.linalg.solve(Kf[24:, 24:], Kf[24:, :24])]); Ke = T.T@Kf@T
dof = (3*EN[:, :, None]+np.arange(3)).reshape(nel, 24); KK = sp.csr_matrix((np.tile(Ke.ravel(), nel), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(3*nn, 3*nn)); RHO = 48.6/nel; mn = np.bincount(EN.ravel(), minlength=nn)*RHO/8          # g at each node
def box(x=(-99, 999), y=(-99, 99), z=(-99, 99)): return np.flatnonzero((XN >= [x[0]-1e-6, y[0]-1e-6, z[0]-1e-6]).all(1) & (XN <= [x[1]+1e-6, y[1]+1e-6, z[1]+1e-6]).all(1))
face = lambda ax, s: np.setdiff1d(np.arange(nn), [])
def surf(sel, ax, s):                                                 # nodes of sel on faces that look towards s along ax
    A = np.zeros(3, int); A[ax] = s; pad = np.pad(V, 1); nb = pad[1+A[0]:1+A[0]+n[0], 1+A[1]:1+A[1]+n[1], 1+A[2]:1+A[2]+n[2]]; e = np.flatnonzero(~nb[I, J, K]); cc = [i for i, c in enumerate(C) if c[ax] == (s > 0)]; return np.intersect1d(sel, np.unique(EN[np.ix_(e, cc)]))
SY = 13.15
# what the frame carries: name, grams, middle, where it presses for each way the ground pushes (ax, sign of the push on the dart)
pods = lambda s: box((44, 56), sorted((s*12, s*27)), (2, 18)); CELLX = box((60, 62), (-9, 9), (-18.5, 0)); CELLT = box((136, 141), (-9, 9), (-18.5, 0)); CELLB = np.concatenate([box((a, a+3), (7, 13.3) if s > 0 else (-13.3, -7), (-17, -4)) for a in (69.3, 90.2, 108.2, 129.2) for s in (-1, 1)])
def masses(way):
    rail = lambda s: box((62, 136), sorted((s*11, s*13.3)), (-14, 0)); dk = box((60, 152), (-13.3, 13.3), (0, 8)); o = [("pod L", 24.1, (82, 23, 11), pods(1)), ("pod R", 24.1, (82, -23, 11), pods(-1)), ("leg, its motor and holder", 18.2, (46, 0, 4.6), box((22, 44), (-12, 12), (-10, 18))), ("arm motor", 10.5, (50, 0, -1), box((42, 58), (-13, 13), (-10, 14)))]
    o.append(("cells", 44.6, (97.7, 0, -9), {"nose": CELLX, "tail": CELLT, "belly": CELLB, "back": dk}.get(way, rail(-1)))); o.append(("trays and boards", 31., (107, 0, 6), {"nose": box((60, 70), (-13.3, 13.3), (0, 10)), "tail": box((146, 156), (-13.3, 13.3), (0, 10))}.get(way, dk)))
    o.append(("covers", 15.4, (97, 0, -2), box((40, 156), (-13.3, 13.3)))); o.append(("tail cover, sockets", 8., (157, 0, -3), box((150, 156), (-21, 21)))); o.append(("nose", 9., (9, 0, -1), box((15, 21), (-21, 21)))); return o
def solve(name, way, push):
    """push: list of (nodes, force vector N in total)"""
    F = np.zeros((nn, 3)); M = masses(way); mt = 48.6+sum(m[1] for m in M); cg = ((mn[:, None]*XN).sum(0)+sum(m[1]*np.array(m[2]) for m in M))/mt
    for s, f in push: assert len(s), name; F[s] += np.array(f, float)/len(s)
    Ft, Mt = F.sum(0), np.cross(XN-cg, F).sum(0); G = lambda m, x: m*(x@x*np.eye(3)-np.outer(x, x)); IN = sum(G(m[1], np.array(m[2])-cg) for m in M)+np.einsum("i,ijk->jk", mn, np.array([(x@x)*np.eye(3)-np.outer(x, x) for x in XN-cg])); a = Ft/mt; al = np.linalg.solve(IN, Mt); acc = lambda x: a+np.cross(al, x-cg)
    F -= mn[:, None]*acc(XN)
    for nm, m, c, s in M:
        assert len(s), nm; f = -m*acc(np.array(c, float)); F[s] += f/len(s); x = XN[s]-XN[s].mean(0); mo = np.cross(np.array(c)-XN[s].mean(0), f); w = np.linalg.solve(G(1, np.zeros(3))+sum((q@q)*np.eye(3)-np.outer(q, q) for q in x), mo); F[s] += np.cross(w, x)
    c0 = XN.mean(0); fix = [int(np.argmin(((XN-p)**2).sum(1))) for p in ((40, -12, -15), (130, -12, -15), (40, 12, -15))]; fd = [3*fix[0], 3*fix[0]+1, 3*fix[0]+2, 3*fix[1]+1, 3*fix[1]+2, 3*fix[2]+2]; return F, fd, float(np.abs(a).max()/9.81*1000*1000/1000)
def brace():                                                        # the two trays hold the side walls apart: stiff bars across, node to node, z 0 and 8.6 (one tray plate each)
    a = []
    for z in (0., 8.6):
        k0 = int((z-X0[2])/h); 
        for i in range(int((62-X0[0])/h), int((152-X0[0])/h)):
            j = np.flatnonzero(V[i, :, k0]); L, R_ = j[ys[j] < 0], j[ys[j] > 0]
            if len(L) and len(R_): a.append((np.searchsorted(used, nid(i, L.max()+1, k0)), np.searchsorted(used, nid(i, R_.min(), k0))))
    a = np.array(a); p, q = 3*a[:, 0]+1, 3*a[:, 1]+1; kk = 6000*1.2*h/22.3; o = np.full(len(a), kk); return sp.csr_matrix((np.r_[o, o, -o, -o], (np.r_[p, q, p, q], np.r_[p, q, q, p])), shape=(3*nn, 3*nn))
def run(cases, KK=KK):
    fd = None; LS = []; 
    for nm, way, push in cases: F, fd, g = solve(nm, way, push); LS.append((nm, F, g))
    free = np.setdiff1d(np.arange(3*nn), fd); A = sp.triu(KK[free][:, free]).tocsr(); ps = pypardiso.PyPardisoSolver(mtype=2); B = np.stack([f.ravel()[free] for _, f, _ in LS], 1); U = np.zeros((3*nn, len(LS))); t = time.time(); U[free] = ps.solve(A, np.asfortranarray(B)); print(f"solved {len(free)} unknowns in {time.time()-t:.0f} s", flush=True); R = {}
    for i, (nm, F, g) in enumerate(LS):
        ue = U[dof, i]@T.T; szz = np.zeros(nel); sh = np.zeros(nel); p1 = np.zeros(nel)
        for x in [(0, 0, 0)]+[(0, 0, z) for z in (-1, 1)]+[(0, y, 0) for y in (-1, 1)]+[(x, 0, 0) for x in (-1, 1)]:
            s = ue@(D@Bm(x)).T; szz = np.maximum(szz, s[:, 2]); sh = np.maximum(sh, np.hypot(s[:, 4], s[:, 5])); q = np.zeros((nel, 3, 3)); q[:, 0, 0], q[:, 1, 1], q[:, 2, 2] = s[:, :3].T; q[:, 0, 1] = q[:, 1, 0] = s[:, 3]; q[:, 1, 2] = q[:, 2, 1] = s[:, 4]; q[:, 0, 2] = q[:, 2, 0] = s[:, 5]; p1 = np.maximum(p1, np.linalg.eigvalsh(q)[:, 2])
        xc = X0+h*(np.c_[I, J, K]+.5); worst = lambda v, p=99.9: float(np.percentile(v, p)); k = np.argsort(-szz)[:int(nel*.0015)]; cl = []
        for e in k:
            if not cl or min(np.linalg.norm(xc[e]-np.array(c[1])) for c in cl) > 8: cl.append((float(szz[e]), xc[e].round(1).tolist()))
            if len(cl) > 5: break
        cl = [(round(float(np.percentile(szz[np.linalg.norm(xc-np.array(c[1]), axis=1) < 5], 98)), 2), c[1]) for c in cl]; res = np.abs(F.sum(0)).max()
        R[nm] = dict(layers_pull=worst(szz), layers_shear=worst(sh), any=worst(p1), spots=cl, rest_force=float(res), g=float(g), move=float(np.abs(U[:, i]).max())); print(nm, json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in R[nm].items()}), flush=True); np.savez_compressed(f"/tmp/fr_{nm}_{h:g}.npz", szz=szz.astype(np.float32), xc=xc.astype(np.float32))
    return R
if __name__ == "__main__":
    print("bricks", nel, "volume cm3", nel*h**3/1e3, "drawn", fr.volume()/1e3, "nodes", nn, flush=True); fnt = surf(box((15, 21), (-21, 21)), 0, -1); aft = surf(box((155, 157), (-21, 21)), 0, 1)
    capN = lambda s: box((28, 56), sorted((s*17, s*27)), (2, 18)); hub = surf(box((60, 86), (11, 13.8), (3, 19)), 1, 1); bel = surf(box((22, 156), (-14, 14), (-21, -14.5)), 2, -1); bel = bel[~((XN[bel, 0] > 60) & (XN[bel, 0] < 136) & (np.abs(XN[bel, 1]) < 6))]; top = surf(box((22, 44), (-14, 14), (10, 23)), 2, 1); Q = 100.
    CS = [("nose_along", "nose", [(fnt, (Q, 0, 0))]), ("nose_up", "belly", [(fnt, (0, 0, Q))]), ("tail_along", "tail", [(aft, (-Q, 0, 0))]), ("tail_up", "belly", [(aft, (0, 0, Q))]), ("flank_cap", "flank", [(capN(1), (0, -Q, 0))]), ("flank_drill", "flank", [(hub, (0, -Q, 0))]), ("belly", "belly", [(bel, (0, 0, Q))]), ("back", "back", [(top, (0, 0, -Q))])]
    CS = [c for c in CS if not ONLY or c[0] in ONLY]; R = run(CS); R.update({k+"_trays": v for k, v in run([c for c in CS if c[0].startswith("flank")] or CS[:1], KK+brace()).items()}); json.dump(R, open(H+f"/frame_fe_{h:g}.json", "w"), indent=0)
