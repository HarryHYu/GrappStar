"""Attack: ten hard landings. Plane model: body, two arms on the arm motor's shaft (spring, slip limit), two cells between the front spring
and the rear plate. Ground: every outline piece that moves into it feels the pressure q (soil hardness) on its face + friction 0.5, no spring back.
q (MPa) is a guess: dug bed 0.15, lawn 0.5, firm lawn 1.5, dry hard 4. python landing.py"""
import numpy as np, json, math, itertools
M, I, CG = .2517-.054, 4.19e-4-.054*.034**2, np.array([82.0, 1.24])/1e3      # body without the arms (their own inertia is below)
mp, rp, zp, Ip = .027, .0325, .0, 7.9e-5/2+.027*.0325**2/2                      # one arm: guess for the motor 13 g, printed parts and shaft 14 g; balance point behind the axle
PIV = np.array([50., 11.])/1e3
mc, KS, FR = .027, .8e3, 5.0        # cell 27 g (usual for this size, not weighed); front spring N/m; clamp friction a cell N: 6 N clamp + 6 N saddle, x 0.4
SPR = (3., 8.)                       # front spring preload N, weak and strong: GUESSED, nobody has measured the spring
KT = 40.                                                                      # N m/rad arm on the frame (coupler and socket)
def outline(n=60):
    P = [(0, 8), (0, -10), (20, -21), (156, -21), (160, -18), (160, 19), (150, 21), (20, 21), (0, 8)]; e = []
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        L = math.hypot(x1-x0, z1-z0); k = max(3, int(L/3))
        nx, nz = -(z1-z0)/L, (x1-x0)/L; nx, nz = -nx, -nz                       # outward
        for i in range(k):
            u = (i+.5)/k; e.append((x0+(x1-x0)*u, z0+(z1-z0)*u, nx, nz, L/k))
    return np.array(e)
E_ = outline(); pts = E_[:, :2]/1e3-CG; nrm = E_[:, 2:4]; ln = E_[:, 4]/1e3
if (np.einsum('ij,ij->i', nrm, pts-np.array([0, 0])) < 0).mean() > .5: nrm = -nrm
def land(v, path, aoa, q, slip=1e9, dt=1e-5, T=.09, Fs=None, trace=False):
    """path = degrees down, body nose down by path+aoa. x of the body points from nose to tail, the ground is z = 0"""
    th = math.radians(path+aoa)
    pos = np.array([0., 0.]); V = np.array([v*math.cos(math.radians(path)), -v*math.sin(math.radians(path))]); w = 0.
    def rot(a): ca, sa = math.cos(a), math.sin(a); return np.array([[-ca, sa], [sa, ca]])     # body (x aft, z up) -> world (X forward, Z up), nose down by a
    A = rot(th); pos[1] = -(pts@A.T)[:, 1].min(); a = th; phi = np.zeros(1); om = 0.; slipd = 0.; TT = []; xs = [0., 0.]; vs = [0., 0.]; opn = [0., 0.]; mx = [0., 0.]; gx = []; relmax = 0; tr = []
    pen = 0; r_p = PIV-CG; tslap = 0
    for i in range(int(T/dt)):
        A = rot(a); r = pts@A.T; z = pos[1]+r[:, 1]; dA = np.array([[math.sin(a), math.cos(a)], [math.cos(a), -math.sin(a)]]); vel = V+w*(pts@dA.T); n = nrm@A.T
        inn = np.einsum('ij,ij->i', vel, n); k = (z < 0)&(inn > 0); F = np.zeros(2); Mo = 0.
        d = -z[k]
        if k.any():
            hw = np.where(E_[k, 0] < 20, .010+E_[k, 0]*.0003, np.sqrt(np.maximum(2*.021*np.minimum(d, .015)-np.minimum(d, .015)**2, 1e-9))); hw = np.where((E_[k, 0] >= 158)|(E_[k,1]>15), .015, hw)
            N = q*1e6*2*hw*ln[k]*np.minimum(1, inn[k]/.05); f = -N[:, None]*n[k]; tv = vel[k]-inn[k][:, None]*n[k]; tn = np.linalg.norm(tv, axis=1)+1e-9
            f -= (.5*N*np.minimum(1, tn/.05)/tn)[:, None]*tv; F = f.sum(0); rr = r[k]; fa = np.einsum('ij,ij->i', f, rr@np.linalg.solve(A, np.eye(2)).T@dA.T); Mo = fa.sum()   # generalised force on the angle
        # arms: relative angle phi > 0 = swinging down/out, held by KT up to slip, fold stop at 0
        t_ = KT*(phi[0]-slipd)+.02*om; t_ = t_ if abs(t_) < slip else math.copysign(slip, t_)
        if phi[0]-slipd > slip/KT: slipd = phi[0]-slip/KT
        if phi[0] < 0: t_ = 2000*phi[0]+.05*om
        W = np.array([0, -9.81]); acc = F/(M+2*mp)+W; al = Mo/I if True else 0
        # arm: J (al_arm) = -t + force from the moving axle; arm angle turns the same way as nose-up of the arm's far end (down) = -a sense
        ap = acc+al*(dA@r_p)-w*w*(A@r_p); g_ = A@np.array([rp, zp]); dg = -(dA@np.array([rp, zp]))
        aarm = (-t_-mp*np.dot(ap-W, dg))/(Ip)                                                    # absolute angle rate of the arm (down positive)
        al = (Mo-2*(-t_)*1.-0)/I if False else (Mo-2*t_)/I
        om_abs_acc = aarm; om += (om_abs_acc+al)*dt; phi[0] += om*dt; relmax = max(relmax, phi[0]-0)
        TT.append(t_)
        # cells (both as one, 2 mc): rear plate at xc = 0, move to the nose = +, front spring solid after 2.1 mm
        gfor = A[:, 0]@(acc-W)+w*w*(98.9/1e3-CG[0])
        for q_, FS in enumerate(SPR):
            if xs[q_] > 0 or 2*mc*gfor > FS+2*FR:
                dr = 2*mc*gfor-(FS+KS*xs[q_])
                if abs(vs[q_]) < 2e-3 and abs(dr) < 2*FR: vs[q_] = 0.
                else:
                    sg = np.sign(vs[q_]) if abs(vs[q_]) >= 2e-3 else np.sign(dr); vs[q_] += (dr-sg*2*FR)/(2*mc)*dt; xs[q_] += vs[q_]*dt
                if xs[q_] <= 0: xs[q_] = 0.; vs[q_] = 0.
                if xs[q_] > .0021: xs[q_] = .0021; vs[q_] = min(vs[q_], 0)
            if xs[q_] > 2e-5: opn[q_] += dt; mx[q_] = max(mx[q_], xs[q_])
        if trace: tr.append((i*dt*1e3, math.degrees(a), t_, gfor/9.81, xs[0]*1e3, w))
        gx.append(gfor/9.81); V = V+acc*dt; w += al*dt; pos = pos+V*dt; a += w*dt
        if z.min() > .002 and i*dt > .05 and abs(w) < 5: break
    TT = np.array(TT); gx = np.array(gx); w5 = int(.001/dt); g1 = np.convolve(gx, np.ones(w5)/w5, 'same').max()
    r = dict(T_arm=float(TT.max()), g_cells=float(g1), slip_deg=math.degrees(slipd), end=math.degrees(a))
    for n, k in (('weak', 0), ('strong', 1)): r['open_ms_'+n] = opn[k]*1e3; r['gap_'+n] = mx[k]*1e3; r['stays_'+n] = xs[k]*1e3
    return (r, tr) if trace else r
CASES = [(p, a) for p in (42, 50) for a in (-15, 0, 15)]
SOIL = (('dug bed', .15), ('lawn', .5), ('firm lawn', 1.5), ('dry hard', 4.))
def job(j): nm, q, v, p, a = j; return dict(soil=nm, v=v, path=p, aoa=a, **land(v, p, a, q))
if __name__ == '__main__':
    from multiprocessing import Pool
    J = [(nm, q, v, p, a) for nm, q in SOIL for v in (3.9, 6.1, 7.3) for p, a in CASES]
    with Pool(4) as po: R = po.map(job, J, chunksize=1)
    json.dump(R, open('docs/review/attack_dart/evidence/landing.json', 'w'), indent=0)
    md = lambda k, S: '%5.2f /%5.2f /%5.2f' % (min(x[k] for x in S), np.median([x[k] for x in S]), max(x[k] for x in S))
    print('min / median / max of 6 attitudes. socket holds 0.47 N m a side without friction, 0.98 with')
    for nm, q in SOIL:
        for v in (3.9, 6.1, 7.3):
            S = [x for x in R if x['soil'] == nm and x['v'] == v]
            print(f"{nm:9s} {v} | arm N m {md('T_arm', S)} | g {md('g_cells', S)} | weak spring: opens {sum(x['gap_weak']>.05 for x in S)}/6, stays open {sum(x['stays_weak']>.05 for x in S)}/6 by {md('stays_weak', S)} mm | strong: opens {sum(x['gap_strong']>.05 for x in S)}/6, stays {sum(x['stays_strong']>.05 for x in S)}/6")
    for x in R:
        if x['soil'] == 'lawn' and x['v'] == 7.3: print({k: (round(b, 2) if isinstance(b, float) else b) for k, b in x.items()})
