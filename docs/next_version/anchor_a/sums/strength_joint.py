"""Strength of the joint scoop (team C, one_scoop/scoop_cad.py) as a full solid body, 10 node tetrahedra. Second way beside their beam model strength.py.
What is different: the real shape with web, blade and corners; the blade lies on springy soil and may give way, nothing is clamped; a free falling body in the drops
(inertia); stress is split into pull ACROSS the layers and shear BETWEEN them, for the standing print. Stress is read at the surface. At a sharp inner corner it
has no true value and grows with a finer mesh, so look at two meshes. 11 mm round the hit or the line and 16 mm round a caught nose are left out.   NEXT=path of docs/next_version  python strength_joint.py case mesh_mm [soil N/mm3]"""
import sys, os, math, numpy as np, trimesh, scipy.sparse as sp
ME = os.path.dirname(os.path.abspath(__file__)); NX = os.environ.get("NEXT", os.path.join(ME, "..", "..")); sys.path.insert(0, os.path.join(NX, "one_scoop"))
from scoop_cad import *
from skfem import MeshTet, Basis, FacetBasis, ElementVector, ElementTetP2, BilinearForm, LinearForm; from skfem.helpers import sym_grad, trace, ddot; from scipy.spatial import cKDTree
E_, NU, F8 = 2300., .35, 78.5; LAM, MU = E_*NU/((1+NU)*(1-2*NU)), E_/(2*(1+NU))
RIB = float(os.environ.get("RIB", 0))                                          # trial: a rib this high (mm) carries the web of the arm on to the nose, 6 mm thick
if RIB:
    old_parts = parts
    def parts(p):
        b, a, h = old_parts(p); x0, x1 = p["hinge"]+p["web"]*.5, p["L"]-14; r = plane(Polygon([(x0, -1.5), (x0, RIB+9), (p["web"]+p["hinge"]*.4, RIB+4), (p["web"]+p["hinge"]*.4+14, RIB), (x1-3, 2.), (x1, -1.5)]), 6.); return b, a, list(h)+[r]
    import scoop_cad; scoop_cad.parts = parts
def tets(p, h):
    import gmsh; m = solid(p); m.merge_vertices(); f = f"/tmp/js_{os.getpid()}.stl"; m.export(f)
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 1); gmsh.merge(f); os.remove(f)
    gmsh.model.mesh.classifySurfaces(math.radians(25), True, True, math.radians(180)); gmsh.model.mesh.createGeometry(); s = gmsh.model.getEntities(2)
    gmsh.model.geo.addVolume([gmsh.model.geo.addSurfaceLoop([q[1] for q in s])]); gmsh.model.geo.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMin", h*.35); gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 8); gmsh.option.setNumber("Mesh.Algorithm3D", 10); gmsh.model.mesh.generate(3)
    n, x, _ = gmsh.model.mesh.getNodes(); ty, _, c = gmsh.model.mesh.getElements(3); T = c[list(ty).index(4)].reshape(-1, 4); gmsh.finalize()
    ix = np.zeros(int(n.max())+1, int); ix[n.astype(int)] = np.arange(len(n)); T = ix[T.astype(int)]; u, inv = np.unique(T, return_inverse=True); return MeshTet(x.reshape(-1, 3)[u].T, inv.reshape(-1, 4).T), m.volume
class Body:
    def __init__(s, p, h):
        s.p = p; s.m, vol = tets(p, h); s.b = Basis(s.m, ElementVector(ElementTetP2()), intorder=2); s.vol = vol
        @BilinearForm
        def k(u, v, w): e, f = sym_grad(u), sym_grad(v); return LAM*trace(e)*trace(f)+2*MU*ddot(e, f)
        s.K = k.assemble(s.b); a = math.radians(p["ang"]); s.d = np.array([math.cos(a), 0, math.sin(a)]); s.n = np.array([-s.d[2], 0, s.d[0]]); s.eye = eye(p)
        f = math.radians(p["hoop"]+p["lean"]); H = p["hoopz"]/math.cos(math.radians(p["hoop"])); s.peak = np.array([H*math.cos(f), 0, H*math.sin(f)]); s.tip = np.array([p["L"], 0, 0.])
        s.lay = to_print(p)[:3, :3].T@np.array([0, 0, 1.])                          # square to the layers, in the body's frame
        s.X = s.b.doflocs[:, ::3].T; s.N = s.X.shape[0]                             # dof 3i+j belongs to point i, direction j
        assert np.allclose(s.b.doflocs[:, 0], s.b.doflocs[:, 1])
    def near(s, x, r): d = np.linalg.norm(s.X-x, axis=1); return np.nonzero(d < max(r, np.sort(d)[8]))[0]
    def point(s, x, F, r=4.): i = s.near(x, r); f = np.zeros(3*s.N); [f.__setitem__(3*i+j, F[j]/len(i)) for j in range(3)]; return f
    def soil(s, kn):
        """springs on the upper blade face (soil pushes there) and the lower one, square to the blade; a tenth of it along the blade"""
        p = s.p; fc = s.m.facets_satisfying(lambda x: ((x[2] > -.3) | (x[2] < .0)) & (x[2] < .4) & (x[0] > 4), boundaries_only=True); fb = FacetBasis(s.m, s.b.elem, facets=fc, intorder=4)
        @BilinearForm
        def g(u, v, w): return .5*kn*(u[2]*v[2]+.1*(u[0]*v[0]+u[1]*v[1]))
        return g.assemble(fb)
    def solve(s, f, extra=None, fix=None):
        import pypardiso; A = (s.K+(extra if extra is not None else 0)).tocsr(); u = np.zeros(3*s.N); D = np.array([], int) if fix is None else fix; I = np.setdiff1d(np.arange(3*s.N), D); u[I] = pypardiso.spsolve(A[I][:, I], f[I]); return u
    def stress(s, u):
        """stress at the element corners, mean over all elements that meet there (surface values, so bending of thin parts is seen)"""
        if not hasattr(s, "bv"): s.bv = Basis(s.m, s.b.elem, quadrature=(np.array([[0, 1., 0, 0], [0, 0, 1., 0], [0, 0, 0, 1.]]), np.ones(4)/24))
        e = sym_grad(s.bv.interpolate(u)); S = np.array(2*MU*e); tr = trace(e)
        for i in range(3): S[i, i] = S[i, i]+LAM*tr
        n = s.m.p.shape[1]; idx = s.m.t.T.ravel(); vol = np.repeat(s.b.dx.sum(1), 4); w = np.bincount(idx, vol, n); A = np.zeros((n, 3, 3))
        for i in range(3):
            for k in range(3): A[:, i, k] = np.bincount(idx, S[i, k].ravel()*vol, n)/w
        t = A@s.lay; nn = t@s.lay; sh = np.sqrt(np.maximum((t**2).sum(1)-nn**2, 0)); return s.m.p.T, np.stack([nn, sh, np.linalg.eigvalsh(A)[:, 2]], 1), getattr(s, "hit", None)
    def skip(s, c): return (np.linalg.norm(c-s.eye, axis=1) < 11) | (np.linalg.norm(c-s.tip, axis=1) < 16)
    def where(s, x):
        p = s.p; z = (x-np.array([p["hinge"], 0, 0]))@s.n; a = (x-np.array([p["hinge"], 0, 0]))@s.d
        if np.linalg.norm(x-s.peak) < 14: return "hoop peak"
        on = abs(x[1]) < p["ts"]/2+.6 and -p["h0"] < z < p["h0"]*.7 and x[2] > 1.5
        if on: return f"arm {a:.0f} mm from its foot" if a < p["Ls"]-15 else "line hole"
        if x[2] < 1.5: return "arm foot on blade" if abs(x[1]) < p["ts"]/2+4 and x[0] < p["web"]*1.05+p["hinge"] else ("hoop foot" if abs(x[1]) > p["W"]/2-12 and x[0] < 12 else ("rear bar" if x[0] < 6 else f"blade {x[0]:.0f} mm from the rear"))
        return "strut" if abs(x[1]) < p["strut"] else ("hoop foot" if x[2] < 16 else "hoop leg")
    def report(s, name, u, scale=1., ex=""):
        c, o, _ = s.stress(u); o = o*scale; o[s.skip(c)] = 0; i, j, k = o.argmax(0); print(f"{name:34} across the layers {o[i,0]:5.1f} MPa ({s.where(c[i])}) | shear between them {o[j,1]:5.1f} ({s.where(c[j])}) | largest pull any way {o[k,2]:5.1f} ({s.where(c[k])}) {ex}", flush=True); return o
    def drop(s, name, x, v, gives=(15., 5., 2.)):
        """free body, hit at x in direction v (unit). Inertia of print and coins balances the hit."""
        p = s.p; RH = RHO*1e-6*1.0; one = np.ones(s.N)                                # tonne/mm3 -> N, mm, s
        @LinearForm
        def l(v_, w): return v_
        P2 = Basis(s.m, ElementTetP2(), intorder=2); mn = l.assemble(P2)*RH; o = np.empty(s.N, int); o[cKDTree(P2.doflocs.T).query(s.X)[0].argsort()*0+np.arange(s.N)] = cKDTree(P2.doflocs.T).query(s.X)[1]; mn = mn[o]
        for g, y in ((p["eye_g"], s.eye-np.array([8*p["s"], 0, 0])), (p["nose_g"], np.array([p["L"]-22*p["s"], 0, 1.]))): i = s.near(y, 7.); mn[i] += g*1e-6/len(i)
        M = mn.sum(); c = (mn[:, None]*s.X).sum(0)/M; r = s.X-c; I = (mn*(r*r).sum(1)).sum()*np.eye(3)-np.einsum("i,ij,ik->jk", mn, r, r)
        q = s.X[s.near(x, 4.)].mean(0); a = v/M; al = np.linalg.solve(I, np.cross(q-c, v)); f = s.point(x, v); f -= (mn[:, None]*(a+np.cross(al, r))).ravel()
        k = np.array([np.argmax(r@w) for w in (np.array([1, 0, 0]), np.array([-1, 0, 0]), np.array([0, 1., 0]))]); u = s.solve(f, extra=sp.identity(3*s.N)*1e-4)        # a trace of springs holds the balanced body
        B = np.zeros((3*s.N, 6)); [B.__setitem__((slice(j, None, 3), j), 1.) for j in range(3)]
        for j in range(3): w = np.zeros(3); w[j] = 1; B[:, 3+j] = np.cross(w, r).ravel()
        W = np.repeat(mn, 3); u -= B@np.linalg.solve(B.T@(W[:, None]*B), B.T@(W*u)); i = s.near(x, 4.); dl = float(np.mean(u.reshape(-1, 3)[i], 0)@v); me = 1/(1/M+np.cross(q-c, v)@np.linalg.solve(I, np.cross(q-c, v))); En = me*9810.*1000.
        c_, o_, _ = s.stress(u); o_[np.linalg.norm(c_-x, axis=1) < 11] = 0
        for g in gives: Fd = (-g+math.sqrt(g*g+2*dl*En))/dl; s.report_o(f"{name}, gives {g:.0f} mm", c_, o_*Fd, f"| hit {Fd:.0f} N, weight behind it {me*1e6:.0f} g")
    def report_o(s, name, c, o, ex): i, j, k = o.argmax(0); print(f"{name:34} across the layers {o[i,0]:5.1f} MPa ({s.where(c[i])}) | shear between them {o[j,1]:5.1f} ({s.where(c[j])}) | largest pull any way {o[k,2]:5.1f} ({s.where(c[k])}) {ex}", flush=True)
unit = lambda v: v/np.linalg.norm(v)
if __name__ == "__main__":
    if sys.argv[1] == "bar":                                                    # known answer: bar 60 x 10 x 3 mm, held at one end, 5 N at the other: 20 MPa 0 mm from the end
        m = MeshTet.init_tensor(np.linspace(0, 60, 13), np.linspace(0, 10, 4), np.linspace(0, 3, 2)); b = Body.__new__(Body); b.m = m; b.b = Basis(m, ElementVector(ElementTetP2()), intorder=2); b.lay = np.array([1., 0, 0])
        @BilinearForm
        def k(u, v, w): e, f = sym_grad(u), sym_grad(v); return LAM*trace(e)*trace(f)+2*MU*ddot(e, f)
        b.K = k.assemble(b.b); b.X = b.b.doflocs[:, ::3].T; b.N = len(b.X); f = np.zeros(3*b.N); e = np.nonzero(b.X[:, 0] > 59.99)[0]; f[3*e+2] = 5/len(e); z = np.nonzero(b.X[:, 0] < .01)[0]
        c, o, _ = b.stress(b.solve(f, fix=np.concatenate([3*z+j for j in range(3)]))); q = np.abs(c[:, 0]-30) < .1; print(f"test bar, one element thick: {o[q,0].max():.1f} MPa in the middle, by hand {5*30/(10*9/6):.1f}"); sys.exit()
    case, h = sys.argv[1], float(sys.argv[2]); kn = float(sys.argv[3]) if len(sys.argv) > 3 else .03; b = Body(par(float(os.environ.get("SIZE", .8125))), h); y = np.array([0, 1., 0]); side = lambda v, g: v*math.cos(math.radians(g))+y*math.sin(math.radians(g))
    st = unit(b.eye-b.tip); dig = unit(b.d*math.cos(math.radians(20))-b.n*math.sin(math.radians(20))); eh = b.eye
    if case == "mesh": print(b.m.p.shape, b.m.t.shape, "volume", b.m.volume() if hasattr(b.m, 'volume') else '', b.vol)
    if case == "pull":
        G = b.soil(kn); nose = b.near(b.tip-np.array([5, 0, .5]), 6.); pin = np.concatenate([3*nose+j for j in range(3)])
        for n, F, fx in (("digging, 8 kg", dig, None), ("nose caught, 8 kg", st, pin), ("nose caught, 15 deg side", side(st, 15), pin), ("buried, 15 deg side", side(dig, 15), None)): b.report(f"{n} (soil {kn})", b.solve(b.point(eh, F8*F, 6.), G, fx))
    if case == "drop":
        for n, x, v in (("drop on line end, sideways", eh, y), ("drop on line end, flat", eh, b.n), ("drop on hoop peak, top", b.peak, np.array([0, 0, -1.])), ("drop on hoop peak, front", b.peak, np.array([-1., 0, 0]))): b.drop(n, x, v)
    if case == "nose": b.drop(f"nose lands flat{f', rib {RIB:.0f} mm' if RIB else ''}", b.tip-np.array([6., 0, 0]), np.array([0, 0, 1.])); print(f"print {b.vol*RHO:.0f} g")
    if case == "top": b.drop("drop on hoop peak, top", b.peak, np.array([0, 0, -1.]))
    if case == "corner":
        for g in (-1, 1): b.drop(f"drop on rear corner {'+' if g > 0 else '-'}", np.array([2., g*(b.p['W']/2-4), 0]), unit(np.array([1., -g*1., .3])))
        b.drop("drop on the nose", b.tip-np.array([6., 0, 0]), np.array([-1., 0, 0])); b.drop("drop on the nose, flat", b.tip-np.array([6., 0, 0]), np.array([0, 0, 1.]))
