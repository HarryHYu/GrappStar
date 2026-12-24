"""Round 11: does the front wall stand the landing? 3D elastic sum on little cubes (0.45 mm) of the real body mesh, x 50 to 70, held at both cut ends.
Load: the cells push forward with 250 N (peak of cells_compare.py, 54 g at up to 391 g, 60 ms landings). Round 11: on the hard seat. Round 10: on the floor
of the spring's pocket (there the spring was squeezed flat). Stress top 0.5 % of the volume left out (steps of the cubes). CALCULATED.
kedge/.venv/bin/python kedge/round11/checks/seat_fe.py       (from the top folder; about 1 minute)"""
import sys, numpy as np, trimesh, manifold3d as m3, scipy.sparse as sp, scipy.sparse.linalg as sl
from multiprocessing import Pool
E, nu, h, F = 5000., .35, .45, 250.
def run(a):
    out, xf, r0, r1 = a; z = np.load(f"kedge/{out}/frame.npz"); M = m3.Manifold(m3.Mesh(z["v"].astype(np.float32), z["f"].astype(np.uint32))); lo = np.array([50., -13.5, -20.]); n = np.array([20., 27., 23.]) / h; n = n.astype(int)
    S = np.zeros(n, bool)                                      # slices along z: exact polygons, sampled at the cubes' centres
    from matplotlib.path import Path
    gx, gy = np.meshgrid(lo[0] + (np.arange(n[0]) + .5) * h, lo[1] + (np.arange(n[1]) + .5) * h, indexing="ij"); pt = np.c_[gx.ravel(), gy.ravel()]
    for k in range(n[2]):
        c = np.zeros(len(pt), int)
        for p in M.slice(lo[2] + (k + .5) * h).to_polygons(): c += Path(np.vstack([p, p[:1]])).contains_points(pt)
        S[:, :, k] = (c % 2 == 1).reshape(n[0], n[1])
    from scipy import ndimage; L, m = ndimage.label(S); S = L == np.argmax(np.bincount(L.ravel())[1:]) + 1
    N = n + 1; idx = lambda i, j, k: (i * N[1] + j) * N[2] + k; e = np.argwhere(S); C8 = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]); el = np.stack([idx(*(e + c).T) for c in C8], 1)
    la, mu = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu); D = np.zeros((6,6)); D[:3,:3] = la; D[range(3),range(3)] += 2*mu; D[range(3,6),range(3,6)] = mu; s = C8*2-1.; K = np.zeros((24,24)); q = 1/3**.5
    def Bm(g):
        p = 1+s*g; dN = np.stack([s[:,0]*p[:,1]*p[:,2], p[:,0]*s[:,1]*p[:,2], p[:,0]*p[:,1]*s[:,2]])/8*2/h; B = np.zeros((6,24)); a_,b_,c_ = dN
        B[0,::3]=a_;B[1,1::3]=b_;B[2,2::3]=c_;B[3,::3]=b_;B[3,1::3]=a_;B[4,1::3]=c_;B[4,2::3]=b_;B[5,::3]=c_;B[5,2::3]=a_; return B
    for g in [np.array([a_,b_,c_])*q for a_ in (-1,1) for b_ in (-1,1) for c_ in (-1,1)]: B = Bm(g); K += B.T@D@B*h**3/8
    dof = (3*el[:,:,None]+np.arange(3)).reshape(len(el),24); T = 3*int(np.prod(N)); A = sp.coo_matrix((np.tile(K.ravel(),len(el)),(np.repeat(dof,24,1).ravel(),np.tile(dof,(1,24)).ravel())),(T,T)).tocsr()
    use = np.zeros(T,bool); use[dof.ravel()] = True; nd = np.array(np.unravel_index(np.arange(T//3), N)); fx = np.repeat((nd[0]==0)|(nd[0]==n[0]),3); fr = np.flatnonzero(use & ~fx)
    ix = int(round((xf-lo[0])/h)); yy, zz = lo[1]+(np.arange(n[1])+.5)*h, lo[2]+(np.arange(n[2])+.5)*h; R = np.hypot(yy[:,None], zz[None,:]+9.); 
    for w in (0,-1,1,-2,2):
        face = S[ix+w-1]&~S[ix+w]&(R>r0)&(R<r1)
        if face.sum()*h*h > 25: break
    f = np.zeros(T); jk = np.argwhere(face)
    for dj,dk in ((0,0),(1,0),(0,1),(1,1)): np.add.at(f, 3*idx(ix+w, jk[:,0]+dj, jk[:,1]+dk), -F/len(jk)/4)
    Af = A[fr][:,fr]; d = 1/Af.diagonal(); u = np.zeros(T); u[fr], inf = sl.cg(Af, f[fr], rtol=1e-5, maxiter=4000, M=sp.diags(d))
    sg = u[dof]@(D@Bm(np.zeros(3))).T; cx = lo[0]+(e[:,0]+.5)*h; ok = (cx>53)&(cx<67); sg = sg[ok]; t = np.zeros((len(sg),3,3)); t[:,0,0],t[:,1,1],t[:,2,2],t[:,0,1],t[:,1,2],t[:,0,2] = sg.T; t += np.triu(t,1).transpose(0,2,1)
    p1 = np.linalg.eigvalsh(t)[:,2]; return out, face.sum()*h*h, np.percentile(p1,99.5), np.percentile(sg[:,2],99.5), np.abs(u[::3]).max(), inf
if __name__ == "__main__":
    with Pool(2) as p: R = p.map(run, [("out39", 61.0, 4.9, 9.33), ("out38", 57.8, 0., 4.9)])
    print("250 N, 4 to 5 ms: body   | pressed area mm2 | largest pull MPa (80 allowed in the layers) | across the layers MPa (20 allowed) | wall moves mm")
    for o, a, s1, s3, u, inf in R: print("%-23s | %6.0f           | %5.1f | %5.1f | %.3f %s" % ({"out39": "round 11, hard seat", "out38": "round 10, pocket floor"}[o], a, s1, s3, u, "" if inf == 0 else "NOT SOLVED"))
