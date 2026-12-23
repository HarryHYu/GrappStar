"""Attack: the drill's thin hub (PLA, 1.2 wall, 0.61 over the wire groove) rides on the arm's tube with 0.2 play a side.
A side pull on the drill becomes a force pair on two short arcs of that thin ring. Linear elastic FE (8 node bricks in a
cylinder grid, B-bar), one sided contact without friction on a rigid tube. Sizes read from kedge/out38/drill_leg_L_auger.stl.
Left out (all would make it worse): the hole and slot for the wire, print error, layer bond, turning, shocks. python hub_ring.py [fine]"""
import sys, json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
E, nu = 3000., .35                       # PLA, MPa
RI, RO, RG = 8.15, 9.35, 8.74            # bore, outside, groove bottom
X0, X1, G0, G1, XT = 8.7, 36., 9.925, 11.375, 26.17   # hub mouth, solid end, groove, end of the arm's tube
def run(F, xs, rt=7.95, nth=48, nr=4, groove=True, scale=1):
    """F side force (N) at xs mm from the axle; half model (mirror plane), th 0 = side the force pushes to"""
    x = np.unique(np.r_[np.linspace(X0, G0, 1+2*scale), np.linspace(G0, G1, 1+2*scale), np.linspace(G1, XT, 1+10*scale), np.linspace(XT, X1, 1+5*scale)])
    r = np.unique(np.r_[np.linspace(RI, RG, nr//2+1), np.linspace(RG, RO, nr//2+1)]); t = np.linspace(0, np.pi, nth+1)
    nx, nR, nt = len(x), len(r), len(t); ID = np.arange(nx*nR*nt).reshape(nx, nR, nt)
    X = np.array([(a, b*np.cos(c), b*np.sin(c)) for a in x for b in r for c in t])
    el = [];pos=[]
    for i in range(nx-1):
        for j in range(nR-1):
            if groove and G0-1e-6 < (x[i]+x[i+1])/2 < G1 and (r[j]+r[j+1])/2 < RG: continue
            for k in range(nt-1):
                el.append([ID[i,j,k],ID[i+1,j,k],ID[i+1,j+1,k],ID[i,j+1,k],ID[i,j,k+1],ID[i+1,j,k+1],ID[i+1,j+1,k+1],ID[i,j+1,k+1]]); pos.append((i,j,k))
    el = np.array(el); ne = len(el); la, mu = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu)
    C = np.zeros((6,6)); C[:3,:3] = la; C[range(3),range(3)] += 2*mu; C[range(3,6),range(3,6)] = mu
    s = np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]], float); xe = X[el]
    def Bmat(g):
        p = 1+s*g; dN = np.stack([s[:,0]*p[:,1]*p[:,2], p[:,0]*s[:,1]*p[:,2], p[:,0]*p[:,1]*s[:,2]])/8
        J = np.einsum('an,enb->eab', dN, xe); d = np.linalg.det(J); return np.linalg.solve(J, np.broadcast_to(dN, (ne,3,8))), d
    # incompatible modes (Wilson/Taylor) so that thin bricks bend properly
    def B6(g):
        B = np.zeros((ne,6,3*g.shape[2]))
        for n in range(g.shape[2]):
            a,b,c = g[:,0,n],g[:,1,n],g[:,2,n]
            B[:,0,3*n]=a;B[:,1,3*n+1]=b;B[:,2,3*n+2]=c;B[:,3,3*n]=b;B[:,3,3*n+1]=a;B[:,4,3*n+1]=c;B[:,4,3*n+2]=b;B[:,5,3*n]=c;B[:,5,3*n+2]=a
        return B
    p0 = np.array([[0.,0,0]]); dN0 = s.T/8; J0 = np.einsum('an,enb->eab', dN0, xe); d0 = np.linalg.det(J0); J0i = np.linalg.inv(J0)
    K = np.zeros((ne,24,24)); L = np.zeros((ne,9,24)); H = np.zeros((ne,9,9)); q = 1/np.sqrt(3); GP = [np.array([a,b,c]) for a in (-q,q) for b in (-q,q) for c in (-q,q)]; keep=[]
    for g in GP:
        dN, d = Bmat(g); B = B6(dN); m = np.einsum('eab,b->ea', J0i, np.zeros(3)); W = np.zeros((ne,3,3))
        for k in range(3): W[:,:,k] = J0i[:,:,k]*(-2*g[k])
        A = B6(W)*(d0/d)[:,None,None]; keep.append((B,A,d))
        K += np.einsum('eia,ij,ejb,e->eab', B, C, B, d, optimize=True); L += np.einsum('eia,ij,ejb,e->eab', A, C, B, d, optimize=True); H += np.einsum('eia,ij,ejb,e->eab', A, C, A, d, optimize=True)
    Hi = np.linalg.solve(H, L); K -= np.einsum('eka,ekb->eab', L, Hi)
    dof = (3*el[:,:,None]+np.arange(3)).reshape(ne,24); N = 3*len(X)
    KK = sp.coo_matrix((K.ravel(), (np.repeat(dof,24,1).ravel(), np.tile(dof,(1,24)).ravel())), (N,N)).tocsr()
    # the far end is a stiff disc (the hub closes into the solid drill there): tie by a stiff penalty to rigid motion (ux, uy, rot z)
    endn = ID[-1].ravel(); kp = 1e6; T = sp.lil_matrix((N, 3)); 
    fix = np.zeros(N, bool); sym = np.unique(np.r_[ID[:,:,0].ravel(), ID[:,:,-1].ravel()]); fix[3*sym+2] = True
    M = sp.eye(N, format='lil'); used = np.zeros(N, bool); used[dof.ravel()] = True
    for n in endn:
        yy = X[n,1]
        for a in range(3): M[3*n+a,3*n+a] = 0; fix[3*n+a] = True
        T[3*n,0] = 1; T[3*n,2] = -yy; T[3*n+1,1] = 1
    free = np.where(used & ~fix)[0]; Tr = sp.hstack([M.tocsc()[:,free], T.tocsc()]).tocsr()
    f = np.zeros(Tr.shape[1]); f[-2] = F/2; f[-1] = F/2*(xs-X1)                     # half model carries half the force; + rot about z moves +x points to +y
    Kr = (Tr.T@KK@Tr).tocsr(); f_ = f
    con = []
    for i in range(nx):
        if x[i] > XT+1e-6 or (G0+1e-6 < x[i] < G1-1e-6): continue
        dx = (x[min(i+1,nx-1)]-x[max(i-1,0)])/2
        for k in range(nt): con.append((ID[i,0,k], np.cos(t[k]), np.sin(t[k]), dx*RI*(t[1]-t[0])*(.5 if k in (0,nt-1) else 1), x[i]))
    n_ = np.array([c[0] for c in con]); cy = np.array([c[1] for c in con]); cz = np.array([c[2] for c in con]); ar = np.array([c[3] for c in con]); cx=np.array([c[4] for c in con])
    Nc = sp.coo_matrix((np.r_[cy,cz], (np.tile(np.arange(len(con)),2), np.r_[3*n_+1,3*n_+2])), (len(con), N)).tocsr()@Tr
    gap = RI-rt; act = np.zeros(len(con), bool); act[(cy<-.9)&(cx>XT-3)] = True; act[(cy>.9)&(cx<X0+1.5)] = True; kc = 4000*ar            # N/mm per node: 4000 MPa per mm
    Kr = Kr + sp.diags(np.r_[np.zeros(Kr.shape[0]-3), 0, 0, 0]); weak = sp.diags(np.full(Kr.shape[0], 1e-6)); hist=[]
    # which side touches: force to +y, so near the tube's end the hub's inner wall at -y touches? the hub moves to +y there: wall at th = pi touches
    for it in range(12):
        D = sp.diags(np.where(act, kc, 0)); A = (Kr + Nc.T@D@Nc + weak).tocsc(); u = sl.spsolve(A, f_ - Nc.T@(np.where(act, kc, 0)*gap)*1.0)
        pen = -(Nc@u) - gap; new = pen > 0
        if (new == act).all(): break
        act = new
    U = Tr@u; ue = U[dof]; ae = -np.einsum('eab,eb->ea', Hi, ue)
    pr = np.where(act, kc*pen, 0); hoop=[];ax=[]
    th = np.array([(t[k]+t[k+1])/2 for _,_,k in pos])
    for (B,A,d) in keep:
        sg = np.einsum('ij,ejb,eb->ei', C, B, ue)+np.einsum('ij,ejb,eb->ei', C, A, ae); c_,s_ = np.cos(th),np.sin(th)
        hoop.append(sg[:,1]*s_*s_+sg[:,2]*c_*c_-2*sg[:,4]*s_*c_); ax.append(sg[:,0])
    hoop = np.array(hoop).max(0); ax = np.array(ax).max(0); vol = keep[0][2]; xc = np.array([(x[i]+x[i+1])/2 for i,_,_ in pos])
    ok = xc < X1-2; hoop = np.where(ok, hoop, 0); ax = np.where(ok, ax, 0); ja = ax.argmax(); j = hoop.argmax(); q99 = np.sort(hoop)[-max(4,ne//500)]
    print(f"F {F:4.0f} N at {xs:.0f}, tube r {rt}, nth {nth}: contact {2*pr[(cx<17)].sum():5.0f} N mouth / {2*pr[cx>=17].sum():5.0f} N tube end; round-hoop tension max {hoop.max():5.1f} MPa (0.2 % of the volume above {q99:5.1f}) at x {xc[j]:.1f}, {np.degrees(th[j]):.0f} deg from the push side; across layers max {ax.max():5.1f} at x {xc[ja]:.1f}, {np.degrees(th[ja]):.0f} deg; tilt {np.degrees(u[-1]):.2f} deg; it {it}", flush=True)
    return dict(F=F, hoop=float(hoop.max()), hoop998=float(q99), across=float(ax.max()), x=float(xc[j]), mouth_N=float(2*pr[cx<17].sum()), end_N=float(2*pr[cx>=17].sum()), iters=it, hoop_el=hoop, xc=xc, th=th)
if __name__ == '__main__':
    k = json.load(open('kedge/phys38/calc37.json'))['pod_moment_Nm']; print(k)
    # moment about the axle per arm at pull P: 2.89 N m at 75 N (calc37); soil force centred about 78 mm from the axle
    from multiprocessing import Pool
    J = {P: dict(F=2.89e3*P/75/78, xs=78.) for P in (20, 40, 50, 75)}; F50 = J[50]
    J.update({'50, no groove': dict(F50, groove=False), '50, finer round': dict(F50, nth=72), '50, finer wall': dict(F50, nr=6), '50, play 0.1': dict(F50, rt=8.05), '50, play 0.35': dict(F50, rt=7.80)})
    with Pool(3) as po: r = {k: po.apply_async(run, (), v) for k, v in J.items()}; r = {k: v.get() for k, v in r.items()}
    for k, v in r.items(): print('pull N', k, {a: round(b, 1) for a, b in v.items() if a not in ('hoop_el', 'xc', 'th')})
    json.dump({str(k): {a: b for a, b in v.items() if a not in ('hoop_el', 'xc', 'th')} for k, v in r.items()}, open('docs/review/attack_dart/evidence/hub_ring.json', 'w'), indent=1)
