"""Second, independent sum for the drill's sleeve over the paperclip groove (round 11). Not the reviewer's model: here the sleeve really touches the arm's
round neck (0.2 mm of play all round) and the neck only pushes, never pulls; where and how much comes out of the sum. Linear elastic, 27 node bricks, half of
sleeve and neck. The motor's shaft could carry a part too: left out (on the safe side). CALCULATED, nothing tested.
   kedge/.venv/bin/python kedge/round11/checks/sleeve_own.py      -> sleeve_own.json, a few minutes"""
import os, sys, json, itertools, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from multiprocessing import Pool
PLAY, END = .2, 26.17                                    # radial play on the neck, the neck's end (measured in out39)
XC = [8.7, 9.05, 9.4, 9.65, 9.925, 10.15, 10.65, 11.15, 11.375, 11.52, 11.82, 12.3, 13.2, 15, 18, 21, 23.5, 25, 26.17]
XF = [8.7, 9.05, 9.4, 9.65, 9.925, 10.15, 10.65, 11.15, 11.375, 11.52, 11.82, 12.3, 13.2, 15, 18, 21, 23.5, 24.6, 25.3, 25.8, 26.17]
TC = [0, 5, 10, 16, 23, 32, 42, 54, 66, 78, 90, 102, 114, 126, 138, 148, 157, 164, 170, 175, 180]; TF = [0, 3, 6, 10, 15, 21, 28, 36, 45, 55, 66, 78, 90, 102, 114, 125, 135, 144, 152, 159, 165, 170, 174, 177, 180]
G1, W1 = np.array([-np.sqrt(.6), 0, np.sqrt(.6)]), np.array([5, 8, 5]) / 9; half = lambda L: np.concatenate([np.linspace(a, b, 2, endpoint=False) for a, b in zip(L, L[1:])] + [L[-1:]])
N1 = lambda s: np.array([s * (s - 1) / 2, 1 - s * s, s * (s + 1) / 2]); D1 = lambda s: np.array([s - .5, -2 * s, s + .5])
def shape(a, b, c):
    A, B, C, dA, dB, dC = N1(a), N1(b), N1(c), D1(a), D1(b), D1(c); return np.einsum("i,j,k->ijk", A, B, C).ravel(), np.array([np.einsum("i,j,k->ijk", *q).ravel() for q in ((dA, B, C), (A, dB, C), (A, B, dC))])
class Tube:
    """half a tube of bricks; alive(x, r) says which bricks exist. Cut plane = the plane of the load, y = up at t 0"""
    def __init__(self, xl, rl, tl, alive, E, nu=.36):
        self.xl, self.rl, self.tl = xl, rl, np.radians(tl); self.X, self.R, self.T = half(xl), half(rl), half(self.tl); X, R, T = self.X, self.R, self.T; self.nr, self.nt = nr, nt = len(R), len(T)
        self.P = P = np.array([[x, r * np.cos(t), r * np.sin(t)] for x in X for r in R for t in T])
        self.el = el = np.array([[self.i(2 * i + a, 2 * j + b, 2 * m + c) for a in range(3) for b in range(3) for c in range(3)] for i in range(len(xl) - 1) for j in range(len(rl) - 1) if alive((xl[i] + xl[i + 1]) / 2, (rl[j] + rl[j + 1]) / 2) for m in range(len(tl) - 1)])
        lam, mu = E * nu / (1 + nu) / (1 - 2 * nu), E / 2 / (1 + nu); self.C = C = np.diag([2 * mu] * 3 + [mu] * 3); C[:3, :3] += lam; KE = np.zeros((len(el), 81, 81)); self.GP = []; xyz = P[el]
        for (a, wa), (b, wb), (c, wc) in itertools.product(zip(G1, W1), repeat=3):
            n0, dn = shape(a, b, c); J = np.einsum("an,enb->eab", dn, xyz); dt = np.abs(np.linalg.det(J)) * wa * wb * wc; g = np.einsum("eab,bn->ean", np.linalg.inv(J), dn); B = np.zeros((len(el), 6, 81))
            for q in range(3): B[:, q, q::3] = g[:, q]
            B[:, 3, 0::3], B[:, 3, 1::3] = g[:, 1], g[:, 0]; B[:, 4, 1::3], B[:, 4, 2::3] = g[:, 2], g[:, 1]; B[:, 5, 0::3], B[:, 5, 2::3] = g[:, 2], g[:, 0]
            KE += np.einsum("e,eip,ij,ejq->epq", dt, B, C, B, optimize=True); self.GP.append((B, dt, np.einsum("n,enb->eb", n0, xyz)))
        self.ed = ed = (el[:, :, None] * 3 + np.arange(3)).reshape(len(el), 81); self.n = n = len(P) * 3; self.K = sp.coo_matrix((KE.ravel(), (np.repeat(ed, 81, 1).ravel(), np.tile(ed, (1, 81)).ravel())), (n, n)).tocsr()
        self.used = np.zeros(n, bool); self.used[ed.ravel()] = True; ii = np.arange(len(P)); self.used[3 * ii[(ii % nt == 0) | (ii % nt == nt - 1)] + 2] = False
    def i(self, a, b, c): return (a * self.nr + b) * self.nt + c
    def solve(self, Q, fixed):
        fr = np.setdiff1d(np.flatnonzero(self.used), fixed); lu = sl.splu(self.K[fr][:, fr].tocsc(), permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0., options=dict(SymmetricMode=True)); U = np.zeros_like(Q); U[fr] = lu.solve(Q[fr]); return U
    def push(self, nodes, sign):
        t = self.T[nodes % self.nt]; G = np.zeros((self.n, len(nodes))); k = np.arange(len(nodes)); G[3 * nodes + 1, k] = sign * np.cos(t); G[3 * nodes + 2, k] = sign * np.sin(t) * self.used[3 * nodes + 2]; return G
class Sleeve:
    def __init__(self, E=3000., fine=False, neck="soft", groove=8.75, outer=9.35):
        xl, tl = (XF, TF) if fine else (XC, TC); h = (groove - 8.15) / 2
        def alive(x, r):
            if r < 8.15 and x < 36.5: return False
            return not (x < 9.4 and r < 8.15 + h or 9.925 < x < 11.52 and r < groove or 11.52 < x < 11.82 and r < 8.15 + h)          # the mouth's bevel, the groove, its sloping end in two steps
        S = self.S = Tube(np.r_[xl, 27.5, 30, 33.5, 36.5, 40], np.array([1.55, 4.5, 8.15, 8.15 + h, groove, (groove + outer) / 2, outer]), tl, alive, E); nx, nr, nt = len(S.X), S.nr, S.nt; n = S.n
        wt, wr = np.zeros(nt), np.zeros(nr)
        for w, L in ((wt, S.tl), (wr, S.rl)):
            for q in range(len(L) - 1): w[2 * q:2 * q + 3] += (L[q + 1] - L[q]) * np.array([1, 4, 1]) / 6
        e = np.array([S.i(nx - 1, b, m) for b in range(nr) for m in range(nt)]); a = np.array([S.R[q // nt % nr] * wr[q // nt % nr] * wt[q % nt] for q in e]); y = S.P[e, 1]; f = np.zeros((n, 2)); f[3 * e + 1, 0] = -a / a.sum(); f[3 * e, 1] = a * y / (a * y @ y)      # unit side force to -y at x 40, unit moment that stretches +y
        c = np.array([S.i(i, 4, m) for i in range(nx) for m in range(nt) if S.X[i] <= END + 1e-9]); c = np.intersect1d(c, np.unique(S.el)); c = c[np.abs(np.cos(S.T[c % nt])) > .5]; self.c = c; self.xi = S.X[c // nt // nr]; self.ny = np.cos(S.T[c % nt])
        G = S.push(c, 1); RB = np.zeros((n, 3)); RB[0::3, 0] = 1; RB[1::3, 1] = 1; RB[0::3, 2] = S.P[:, 1]; RB[1::3, 2] = -S.P[:, 0]; RB[~S.used] = 0; top, bot = S.i(nx - 1, nr - 1, 0), S.i(nx - 1, nr - 1, nt - 1)
        self.U = S.solve(np.c_[f, G], [3 * top, 3 * top + 1, 3 * bot]); self.G, self.RB, self.f = G, RB, f; A = G.T @ self.U[:, 2:]; self.A = (A + A.T) / 2
        if neck == "soft":              # the arm's neck as an empty tube, 1.75 thick, held where it leaves the arm's head. The motor in it makes the real one stiffer: truth lies between "soft" and "hard"
            K_ = Tube(np.r_[4., 6.5, xl], np.array([6.2, 7.45, 7.95]), tl, lambda x, r: not (10.05 < x < 11.25 and r > 7.45), E); d = 4; k = np.array([K_.i(q // nt // nr + d, 4, q % nt) for q in c]); live = np.isin(k, np.unique(K_.el)); Gk = K_.push(np.where(live, k, K_.i(d, 4, 0)), -1); Gk[:, ~live] = 0
            Uk = K_.solve(Gk, np.concatenate([np.arange(3) + 3 * K_.i(0, b, m) for b in range(K_.nr) for m in range(nt)])); Ak = Gk.T @ Uk; self.A = self.A + (Ak + Ak.T) / 2; self.live = live
        else: self.live = np.ones(len(c), bool)
    def load(self, N, xs, play=PLAY):
        """N = sideways force on one drill, xs = where the soil presses, mm from the hinge (half model: half the force)"""
        S, A, xi, ny = self.S, self.A, self.xi, self.ny; F = N / 2 * self.f[:, 0] + N / 2 * (xs - 40.) * self.f[:, 1]; u0 = N / 2 * self.U[:, 0] + N / 2 * (xs - 40.) * self.U[:, 1]; m = len(xi); b, H, r = self.G.T @ u0 + play, self.G.T @ self.RB, self.RB.T @ F
        act = self.live & ((xi == xi.max()) & (ny > .999) | (np.abs(xi - 9.65) < .3) & (ny < -.999))
        for it in range(600):           # gap = A l + b + H q >= 0, l >= 0, only one of the two; the rest balances the load
            k = np.flatnonzero(act); M = np.block([[A[np.ix_(k, k)], H[k]], [H[k].T, np.zeros((3, 3))]]); M[-3, -3] -= 1e-9; z = np.linalg.lstsq(M, np.r_[-b[k], -r], rcond=1e-13)[0]; l = np.zeros(m); l[k] = z[:-3]; q = z[-3:]; gap = A @ l + b + H @ q
            w1, w2 = np.where(act, l, np.inf), np.where(act | ~self.live, np.inf, gap)
            if w1.min() < -1e-7 * N: act[int(w1.argmin())] = False; continue
            if w2.min() < -1e-7: act[int(w2.argmin())] = True; continue
            break
        u = u0 + self.U[:, 2:] @ l + self.RB @ q; mo = xi < 14; self.s = np.array([np.einsum("ij,ejp,ep->ei", S.C, B, u[S.ed]) for B, _, _ in S.GP]); s = self.s; PT = np.array([p for _, _, p in S.GP]); W = np.array([w for _, w, _ in S.GP])
        rr = np.hypot(PT[..., 1], PT[..., 2]); co, si = PT[..., 1] / rr, PT[..., 2] / rr; x = PT[..., 0]; th = np.degrees(np.arctan2(si, co)); ax = s[..., 0]; hoop = s[..., 1] * si ** 2 + s[..., 2] * co ** 2 - 2 * s[..., 4] * si * co
        def patch(v, x0, x1):           # mean over a real little piece: 0.4 mm high (two printed layers) x 0.3 (half the wall) x 10 degrees (1.6 mm)
            best = (0,)
            for a in np.arange(x0, x1, .2):
                z_ = (x >= a) & (x < a + .4) & (rr > 8.1)
                if z_.sum() > 3:
                    key = (np.floor((rr[z_] - 8.15) / .3).clip(0) * 100 + np.floor(th[z_] / 10)).astype(int); q_ = np.bincount(key, weights=(v * W)[z_]); w_ = np.bincount(key, weights=W[z_]); g = np.where(w_ > 0, q_ / np.maximum(w_, 1e-12), 0); i = int(g.argmax())
                    if g[i] > best[0]: best = (round(float(g[i]), 1), round(a + .2, 1), round(8.3 + .3 * (i // 100), 1), i % 100 * 10 + 5)
            return best
        z_ = (x > 30.5) & (x < 33) & (rr > 9.1) & (th < 12); beam = (round(float((ax * W)[z_].sum() / W[z_].sum()), 2), round(N * (xs - 31.75) * 9.25 / (np.pi / 4 * (9.35 ** 4 - 8.15 ** 4)), 2))
        return dict(N=N, xs=xs, mouth_N=round(2 * float((l * -ny)[mo].sum())), neck_end_N=round(2 * float((l * ny)[~mo].sum())), mouth_touch=[float(v) for v in (xi[mo & (l > 0)].min().round(2), xi[mo & (l > 0)].max().round(2))], neck_touch_from=float(xi[~mo & (l > 0)].min().round(2)),
                    layers_at_groove=patch(ax, 9.2, 13), layers_at_neck_end=patch(ax, 20, 33), ring_at_mouth=patch(hoop, 8.7, 13), ring_at_neck_end=patch(hoop, 20, 33), beam_check_fe_and_textbook=beam)
def case(a): M = Sleeve(**a[0]); return a[0], [M.load(*q) for q in a[1]]
def textbook():
    """are the bricks right? a long clamped tube with a side force at its end, and a ring pressed by two opposite forces"""
    t = Tube(np.linspace(0, 100, 21), np.array([8.15, 8.75, 9.35]), TC, lambda x, r: True, 3000.); n, nt, nr = t.n, t.nt, t.nr; Q = np.zeros((n, 1)); e = [t.i(len(t.X) - 1, b, m) for b in range(nr) for m in range(nt)]
    w = np.zeros(nt); [w.__setitem__(slice(2 * q, 2 * q + 3), w[2 * q:2 * q + 3] + (t.tl[q + 1] - t.tl[q]) * np.array([1, 4, 1]) / 6) for q in range(len(t.tl) - 1)]; a = np.array([w[q % nt] for q in e]); Q[3 * np.array(e) + 1, 0] = -10 * a / a.sum()
    U = t.solve(Q, np.arange(3 * nr * nt)); I = np.pi / 4 * (9.35 ** 4 - 8.15 ** 4); s = np.array([np.einsum("ij,ejp,ep->ei", t.C, B, U[t.ed, 0]) for B, _, _ in t.GP]); PT = np.array([p for _, _, p in t.GP]); W = np.array([d for _, d, _ in t.GP]); z = (PT[..., 0] > 45) & (PT[..., 0] < 55) & (PT[..., 1] > 9.0)
    one = (float((s[..., 0] * W)[z].sum() / W[z].sum()), float((20 * (100 - PT[..., 0]) * PT[..., 1] / I * W)[z].sum() / W[z].sum()))
    r = Tube(np.array([0, 2., 4.]), np.array([8.15, 8.75, 9.35]), TC, lambda x, r: True, 3000., nu=0.); Q = np.zeros((r.n, 1)); k = [r.i(a, r.nr - 1, 0) for a in range(5)]; Q[3 * np.array(k) + 1, 0] = -5 * np.array([1, 4, 2, 4, 1]) / 12; k2 = [r.i(a, r.nr - 1, r.nt - 1) for a in range(5)]
    U = r.solve(Q, np.array([3 * q + 1 for q in k2] + [3 * r.i(2, 0, 0)])); d = -U[3 * k[2] + 1, 0]; Rm = 8.75; two = (float(d), float(.1488 * 10 * Rm ** 3 / (3000 * 4 * 1.2 ** 3 / 12)))
    return dict(tube_bending_MPa_sum_and_textbook=[round(v, 3) for v in one], ring_squeezed_mm_sum_and_textbook=[round(v, 4) for v in two])
NS, XS = (5, 10, 15, 20, 25, 30, 40, 50, 65), (74., 78., 85., 92.)
if __name__ == "__main__":
    print(textbook()); L = [(float(N), x) for x in XS for N in NS]; J = [(dict(neck="soft"), L), (dict(neck="hard"), [(float(N), 78.) for N in NS]), (dict(neck="soft", E=6000.), [(float(N), 78.) for N in NS]), (dict(neck="soft", outer=9.75), [(float(N), 78.) for N in NS]), (dict(neck="soft", groove=8.45), [(float(N), 78.) for N in NS])]
    with Pool(3) as p: R = p.map(case, J, chunksize=1)
    json.dump(dict(what=__doc__.split("\n")[0], textbook=textbook(), columns="N = side force on one drill; stresses: MPa, x from the hinge, radius, degrees from the pressed side", runs=[dict(case=c, loads=r) for c, r in R]), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sleeve_own.json"), "w"), indent=0)
    for c, r in R:
        print(c); [print("  xs %2.0f N %4.0f | groove %5.1f  neck end %5.1f | ring mouth %5.1f neck end %5.1f" % (q["xs"], q["N"], q["layers_at_groove"][0], q["layers_at_neck_end"][0], q["ring_at_mouth"][0], q["ring_at_neck_end"][0])) for q in r]
