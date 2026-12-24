"""Does the pulled scoop turn upright in sand, or does it stay tipped?  Rigid body in 3D (3 ways to move, 3 to turn), pulled at 20 cm/s: at every step weight, line, sand and the piece's own mass are in balance (Newton, implicit).   CALCULATED
Sand on every small patch of the real shape (scoop_cad.py):
  a patch that moves INTO the sand gets a pressure  depth x K:  K = 1 pressing down, 0.37 pushing level, 0.25 lifting (ratios MEASURED by others in dry grains: Li, Zhang and Goldman 2013, arXiv 1303.7065, table S2), times one strength number per sand.
  a patch that only glides gets the rest pressure (half of depth x weight); friction against the gliding in both cases. Not their full formula: its smooth fit lifts a digging blade, which cannot be with normal pressure and friction.
  front edges: thickness x length x hardness, hardness and sands as in ../scoop_checked/with_wedge.py ("dry sand"), counted with `cut` (0.4 = what the measured plough speaks for, 1 = strict).
Left out: heap, furrow, one patch in the shadow of another, stones, the line cutting into the sand."""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../one_scoop"); sys.dont_write_bytecode = True; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, trimesh, scoop_cad as SC; from numba import njit
G = 9.81
@njit(cache=True, fastmath=True)
def soil(V, C, N, A, E, EN, X, R, k, g, K0, mu, q0, q1, cut, shape, F, lam=0.):
    """force and moment (about X) of the sand on the body that moves with V = (v, w)"""
    F[:] = 0.
    for i in range(len(C)+len(E)):
        edge = i >= len(C); c = E[i-len(C)] if edge else C[i]
        r0 = R[0,0]*c[0]+R[0,1]*c[1]+R[0,2]*c[2]; r1 = R[1,0]*c[0]+R[1,1]*c[1]+R[1,2]*c[2]; r2 = R[2,0]*c[0]+R[2,1]*c[1]+R[2,2]*c[2]; z = -(X[2]+r2)
        if z <= 0: continue
        n = EN[i-len(C)] if edge else N[i]
        n0 = R[0,0]*n[0]+R[0,1]*n[1]+R[0,2]*n[2]; n1 = R[1,0]*n[0]+R[1,1]*n[1]+R[1,2]*n[2]; n2 = R[2,0]*n[0]+R[2,1]*n[1]+R[2,2]*n[2]
        v0 = V[0]+V[4]*r2-V[5]*r1; v1 = V[1]+V[5]*r0-V[3]*r2; v2 = V[2]+V[3]*r1-V[4]*r0; s = math.sqrt(v0*v0+v1*v1+v2*v2+1e-5); vn = (v0*n0+v1*n1+v2*n2)
        if edge:
            if vn <= 0: continue
            p = cut*(q0+(q1-q0)*min(z/.1, 1.5))*n[3]*min(1., vn/s/.1)*min(1., z/.001); f0 = -p*n0; f1 = -p*n1; f2 = -p*n2          # n[3] = thickness x length
        else:
            a = vn/s/.1; Kn = (.37+(.25-.37)*n2 if n2 > 0 else .37+(1-.37)*(-n2)**shape)*k
            p = z*(K0*g+(Kn-K0*g)*min(1., a)) if a > 0 else z*K0*g*max(0., 1+a)
            if vn > 0: p += lam*g/G*vn*vn*min(1., z/.005)          # sand that must be pushed out of the way fast: only for a landing
            p *= A[i]; t0 = v0-vn*n0; t1 = v1-vn*n1; t2 = v2-vn*n2; q = mu*p/math.sqrt(t0*t0+t1*t1+t2*t2+1e-5)
            f0 = -p*n0-q*t0; f1 = -p*n1-q*t1; f2 = -p*n2-q*t2
        F[0] += f0; F[1] += f1; F[2] += f2; F[3] += r1*f2-r2*f1; F[4] += r2*f0-r0*f2; F[5] += r0*f1-r1*f0
@njit(cache=True)
def rot(w):
    a = math.sqrt(w[0]**2+w[1]**2+w[2]**2)+1e-15; x, y, z = w[0]/a, w[1]/a, w[2]/a; c, s = math.cos(a), math.sin(a); d = 1-c
    return np.array([[c+x*x*d, x*y*d-z*s, x*z*d+y*s], [y*x*d+z*s, c+y*y*d, y*z*d-x*s], [z*x*d-y*s, z*y*d+x*s, c+z*z*d]])
KL = 2000.          # N/m, the line
@njit(cache=True)
def res(y, C, N, A, E, EN, X, R, eye, M, IB, hand, dt, sp, F, o, V0):
    """y = v, w at the end of the step. Weight + sand + line - mass x change of speed = 0. Line: spring, it can only pull"""
    X2 = X+y[:3]*dt; R2 = rot(y[3:6]*dt)@R; soil(y, C, N, A, E, EN, X2, R2, sp[0], sp[1], sp[2], sp[3], sp[4], sp[5], sp[6], sp[7], F, sp[8])
    r = R2@eye; l = hand[:3]-X2-r; L = math.sqrt(l[0]**2+l[1]**2+l[2]**2); u = l/L; s = L-hand[3]; T = KL*.5*(s+math.sqrt(s*s+1e-8))
    F[0] += T*u[0]; F[1] += T*u[1]; F[2] += T*u[2]-M*G; F[3] += T*(r[1]*u[2]-r[2]*u[1]); F[4] += T*(r[2]*u[0]-r[0]*u[2]); F[5] += T*(r[0]*u[1]-r[1]*u[0])
    o[:3] = F[:3]-M*(y[:3]-V0[:3])/dt; o[3:6] = (F[3:6]-R2@(IB@(R2.T@(y[3:6]-V0[3:6])))/dt)/.05; return T
@njit(cache=True)
def pull(C, N, A, E, EN, X, R, eye, M, IB, sp, dt, U, n0, n, dist, tip, y0=np.zeros(6)):
    """n0 steps of coming to rest, then the hand walks. -> way of the hand, T, roll, nose depth, eye height, balance error"""
    log = np.zeros((n0+n, 6)); y = y0.copy(); F = np.zeros(6); o = np.zeros(6); o2 = np.zeros(6); J = np.zeros((6, 6)); e = X+R@eye; hand = np.array([e[0]+dist, e[1], .01, 9.])
    for i in range(n0+n):
        if i == n0: e = X+R@eye; hand[0] = e[0]+dist; hand[1] = e[1]; hand[3] = math.sqrt(dist**2+(e[2]-.01)**2)
        if i >= n0: hand[0] += U*dt
        V0 = y.copy(); T = res(y, C, N, A, E, EN, X, R, eye, M, IB, hand, dt, sp, F, o, V0); b = np.sqrt((o**2).sum())
        for it in range(30):
            for j in range(6):
                h = 1e-6 if j < 3 else 1e-5; y2 = y.copy(); y2[j] += h; res(y2, C, N, A, E, EN, X, R, eye, M, IB, hand, dt, sp, F, o2, V0); J[:, j] = (o2-o)/h
            d = -np.linalg.solve(J+1e-9*np.eye(6), o); q = 1.; ok = False; imp = 0.
            for t in range(9):
                y2 = y+q*d; T2 = res(y2, C, N, A, E, EN, X, R, eye, M, IB, hand, dt, sp, F, o2, V0); c = np.sqrt((o2**2).sum())
                if c < b: y = y2; o[:] = o2; imp = b-c; b = c; T = T2; ok = True; break
                q *= .4
            if b < 1e-3 or not ok or imp < 1e-4*b: break
        X = X+y[:3]*dt; R = rot(y[3:6]*dt)@R; q3 = X+R@tip; e = X+R@eye
        log[i, 0] = max(0, i-n0+1)*dt*U; log[i, 1] = T; log[i, 2] = math.degrees(math.atan2(R[2, 1], R[2, 2])); log[i, 3] = -q3[2]; log[i, 4] = e[2]; log[i, 5] = b
    return log, X, R
def body(p, extra=(), size=9.):
    """patches of the real shape, SI, about the centre of mass. extra: (grams, place) taped on"""
    m = mesh(p); g = m.volume*SC.RHO; W = [(g, m.center_mass), (p["eye_g"], SC.eye(p)-[8*p["s"], 0, 0]), (p["nose_g"], np.array([p["L"]-22*p["s"], 0, 1.])), *extra]; M = sum(w for w, _ in W); c = sum(w*np.array(x) for w, x in W)/M
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, size*p["s"]/.8125, max_iter=12); q = trimesh.Trimesh(v, f, process=False); ar = q.area_faces; u = 11*p["s"]/.8125; key = np.concatenate([np.round(q.triangles_center/u*[1, 1, 1]+[0, .5, 0]), np.round(q.face_normals*1.5)], 1)
    _, k_ = np.unique(key, axis=0, return_inverse=True); k_ = k_.ravel(); S = lambda x: np.stack([np.bincount(k_, ar*x[:, i]) for i in range(3)], 1); aa = np.bincount(k_, ar); cc = S(q.triangles_center)/aa[:, None]; nn_ = S(q.face_normals); ln = np.linalg.norm(nn_, axis=1); ok = ln > 1e-3; cc, nn_, aa = cc[ok], nn_[ok]/ln[ok, None], ln[ok]      # small patches side by side that look the same way become one
    L, w, r, t = p["L"], p["W"]/2, p["rear"]*p["L"], p["nose"]/2; e, en = [], []; dz = p.get("vee", 0.)
    for s in (1, -1):
        a, b = np.array([r, s*w, 0.]), np.array([L, s*t, 0.]); d = b-a; l = np.linalg.norm(d); nn = np.array([abs(d[1]), s*d[0], 0])/l
        for i in range(24): x = a+d*(i+.5)/24; x[2] = -p["edge"]/2+math.tan(dz)*abs(x[1]); e.append((x-c)/1e3); en.append([*nn, p["edge"]*l/24*1e-6])
    e.append((np.array([L, 0, -p["edge"]/2])-c)/1e3); en.append([1, 0, 0, p["edge"]*p["nose"]*1e-6])
    q2 = m.copy(); q2.density = SC.RHO; d = q2.center_mass-c; I = q2.moment_inertia+g*((d@d)*np.eye(3)-np.outer(d, d))
    for w_, x in W[1:]: d = np.array(x)-c; I = I+w_*((d@d)*np.eye(3)-np.outer(d, d))
    if p.get("two"): e += list((mirror(p, np.array(e)*1e3+c)-c)/1e3); en += [[*mirror(p, [q_[:3]], 0.)[0], q_[3]] for q_ in en]
    o = lambda a: np.ascontiguousarray(np.array(a, float))
    return dict(C=o((cc-c)/1e3), N=o(nn_), A=o(aa*1e-6), E=o(e), EN=o(en), eye=o((SC.eye(p)-c)/1e3), tip=o((np.array([L, 0, 0])-c)/1e3), tip2=o((mirror(p, [[L, 0, 0]])[0]-c)/1e3), M=M/1e3, IB=o(I*1e-9), com=c, verts=o((m.vertices-c)/1e3), h1=p["h1"]/1e3, L=L/1e3)
def start(b, roll, sink=.002):
    """nose and line end on the ground, turned by `roll` degrees round that line, then `sink` deep at its deepest point"""
    th = lambda t: trimesh.transformations.rotation_matrix(t, [0, 1, 0])[:3, :3]; t = math.atan2((b["eye"]-b["tip"])[2]-b["h1"]/2, (b["eye"]-b["tip"])[0]); R = trimesh.transformations.rotation_matrix(math.radians(roll), [1, 0, 0])[:3, :3]@th(t)
    X = np.array([0, 0, -sink-(b["verts"]@R.T)[:, 2].min()]); return X, R
def go(b, so, roll, way=.8, cut=.4, k=None, mu=.45, dt=.002, U=.2, shape=1., sink=.001, dist=2., rest=.2):
    ga, phi, c, q0, q1, x = so; k = STR if k is None else k; X, R = start(b, roll, sink); sp = np.array([k, ga, .5, mu, q0, q1, cut, shape, 0.])
    return pull(b["C"], b["N"], b["A"], b["E"], b["EN"], X, R, b["eye"], b["M"], b["IB"], sp, dt, U, int(rest/dt), int(way/U/dt), dist, b["tip"])
STR = 3e5         # N/m3, pressing down, loose to firm dry grains of others 2 to 5e5 (same paper)
def sands(n=24, seed=1):
    """as ../scoop_checked/with_wedge.py (weight, hardness), and the strength number 1.2e5 to 5e5, firmer = heavier"""
    u = np.random.default_rng(seed).random((n, 3)); f = lambda a, b, x: a+(b-a)*x
    return [((f(14.5, 17, x[0])*1e3, 0, 0., .05e6*f(.6, 1.4, x[0]), .25e6*f(.6, 1.4, x[0]), x[2]), 1.2e5*(5/1.2)**x[0], f(.35, .55, x[1])) for x in u]
def mm(s): return s/.8125
def mirror(p, v, way=1.):
    """points (or directions, way=0) mirrored at the plane of the arm's axis"""
    t = math.radians(p["ang"]); n = np.array([-math.sin(t), 0, math.cos(t)]); v = np.asarray(v, float); h = np.array([p["hinge"], 0, 0])*way; return v-2*((v-h)@n)[:, None]*n
def union(a): return trimesh.boolean.union(a, engine="manifold")
def mesh(p):
    """scoop_cad's piece with the changes: vee (degrees, + = both sides higher than the middle), fin (mm down at the rear corners), wing (mm wider at the rear)"""
    s = mm(p["s"]); v = p.get("vee", 0.)
    if v:
        b, A, h = SC.parts(p); o = SC.outline(p); a = math.tan(v); w = p["W"]/2; back = math.tan(math.radians(p["lean"])); H = []      # the rear edge follows the printer's plate: piece leans back 14 degrees
        q = [(x-(back*a*abs(y)+1.5*s if x < 1 else 0), y) for x, y in o.exterior.coords[:-1]]
        for k in (1, -1): V = [(x, y) for x, y in q if k*y > 0]+[(-1.5*s, 0), (p["L"], 0)]; H.append(SC.hull([(x, y, z+a*abs(y)) for x, y in V for z in (0, -p["edge"])]+[(x, k*c, z) for x in (-1.5*s, p["L"]-26*p["s"]) for c in (0, 4) for z in (-p["keel"]*p["keelx"], 0)]))
        f = math.radians(p["hoop"]+p["lean"]); hz = p["hoopz"]/math.cos(math.radians(p["hoop"])); ap = np.array([hz*math.cos(f), 0, hz*math.sin(f)]); r_ = p["bar"]/2; c_ = w-r_-.5
        hoop = [SC.bar((-back*a*c_-3*math.cos(f), k*c_, a*c_+.5), ap+np.array([0, -k, 0]), r_) for k in (1, -1)]+([h[2]] if p["strut"] else [])
        m_ = p["rim"]; rim = [SC.hull([(x-back*a*abs(y), k*y, z+a*abs(y)) for y in (0, w-1) for x, z in ((-2, -.5), (-2, m_*.8), (m_*.6, m_*.8), (m_*1.6, -.2))]) for k in (1, -1)]; m = union([*H, A, *hoop, *rim])
    elif p.get("two"):          # a second blade, mirrored at the line of the arm; no hoop, no wrong side
        b, A, h = SC.parts(p); m = union([b, A, h[-1], SC.hull(mirror(p, b.vertices)), SC.hull(mirror(p, h[-1].vertices))])
    else: m = SC.solid(p)
    X = []
    for k in (1, -1):
        y = k*(p["W"]/2-1.2*s)
        if p.get("fin"): X.append(SC.hull([(x, y+w, z) for w in (-.8*s, .8*s) for x, z in ((0, 1.5), (30*s, 1.5), (0, -p["fin"]), (8*s, -p["fin"]))]))
        if p.get("wing"): X.append(SC.hull([(x, w, z) for z in (-1*s, 1*s) for x, w in ((0, k*(p["W"]/2-3)), (18*s, k*(p["W"]/2-3)), (0, k*(p["W"]/2+p["wing"])), (6*s, k*(p["W"]/2+p["wing"])))]))
    return union([m, *X]) if X else m
