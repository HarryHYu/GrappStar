"""The drill's socket on the arm's neck, third sum: the true inside shape of the drill (roof cone over the gearbox, neck of the drill) and any neck of the arm. Same way as checks/sleeve_own.py
(27 node bricks, half model, the neck only pushes, 0.2 of play all round), but its square end at 36.5 is gone: that corner does not exist in the drill. Motor and shaft carry nothing (safe side).
CALCULATED, nothing tested.   kedge/.venv/bin/python kedge/round11/socket/socket_fe.py [case ...]"""
import os, sys, json, math, itertools, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../checks"); sys.dont_write_bytecode = True
from sleeve_own import half, shape, G1, W1, TC
PLAY, RN, END, FACE = .2, 7.95, 26.17, 35.47                                        # play, the neck's radius, its end in the first drawing, the gearbox's face
TL = [0, 5, 10, 16, 23, 32, 42, 52, 62, 75, 90, 105, 118, 128, 138, 148, 157, 164, 170, 175, 180]


class Body:
    """half a turned body: a grid (x, layer, angle) whose layers lie at radius(x, layer number); cut(x, r, angle) takes bricks away"""
    def __init__(s, xl, levels, radius, tl, E, cut, nu=.36):
        s.xl, s.tl = np.array(xl, float), np.radians(tl); s.X, s.L, s.T = half(list(xl)), half(list(levels)), half(list(s.tl)); s.nr, s.nt = len(s.L), len(s.T)
        s.P = P = np.array([[x, radius(x, q) * np.cos(t), radius(x, q) * np.sin(t)] for x in s.X for q in s.L for t in s.T]); el, at = [], []
        for i in range(len(xl) - 1):
            for j in range(len(levels) - 1):
                for m in range(len(tl) - 1):
                    x, t = (xl[i] + xl[i + 1]) / 2, (s.tl[m] + s.tl[m + 1]) / 2
                    if not cut(x, radius(x, (levels[j] + levels[j + 1]) / 2), t): el.append([s.i(2 * i + a, 2 * j + b, 2 * m + c) for a in range(3) for b in range(3) for c in range(3)]); at.append((i, j, m))
        s.el, s.at = el, at = np.array(el), np.array(at); lam, mu = E * nu / (1 + nu) / (1 - 2 * nu), E / 2 / (1 + nu); s.C = C = np.diag([2 * mu] * 3 + [mu] * 3); C[:3, :3] += lam; KE = np.zeros((len(el), 81, 81)); s.GP = []; xyz = P[el]
        for (a, wa), (b, wb), (c, wc) in itertools.product(zip(G1, W1), repeat=3):
            n0, dn = shape(a, b, c); J = np.einsum("an,enb->eab", dn, xyz); dt = np.abs(np.linalg.det(J)) * wa * wb * wc; g = np.einsum("eab,bn->ean", np.linalg.inv(J), dn); B = np.zeros((len(el), 6, 81))
            for q in range(3): B[:, q, q::3] = g[:, q]
            B[:, 3, 0::3], B[:, 3, 1::3] = g[:, 1], g[:, 0]; B[:, 4, 1::3], B[:, 4, 2::3] = g[:, 2], g[:, 1]; B[:, 5, 0::3], B[:, 5, 2::3] = g[:, 2], g[:, 0]
            KE += np.einsum("e,eip,ij,ejq->epq", dt, B, C, B, optimize=True); s.GP.append((B, dt, np.einsum("n,enb->eb", n0, xyz)))
        s.ed = ed = (el[:, :, None] * 3 + np.arange(3)).reshape(len(el), 81); s.n = n = len(P) * 3; s.K = sp.coo_matrix((KE.ravel(), (np.repeat(ed, 81, 1).ravel(), np.tile(ed, (1, 81)).ravel())), (n, n)).tocsr()
        s.used = np.zeros(n, bool); s.used[ed.ravel()] = True; ii = np.arange(len(P)); s.used[3 * ii[(ii % s.nt == 0) | (ii % s.nt == s.nt - 1)] + 2] = False; s.nodes = np.unique(el)
    def i(s, a, b, c): return (a * s.nr + b) * s.nt + c
    def solve(s, Q, fixed):
        fr = np.setdiff1d(np.flatnonzero(s.used), fixed); lu = sl.splu(s.K[fr][:, fr].tocsc(), permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0., options=dict(SymmetricMode=True)); U = np.zeros_like(Q); U[fr] = lu.solve(Q[fr]); return U
    def push(s, nodes, sign):
        t = s.T[nodes % s.nt]; G = np.zeros((s.n, len(nodes))); k = np.arange(len(nodes)); G[3 * nodes + 1, k] = sign * np.cos(t); G[3 * nodes + 2, k] = sign * np.sin(t) * s.used[3 * nodes + 2]; return G


class Socket:
    """the drill's inside: bore(x), outside: outer(x); the arm's neck: ends at `reach`; behind the can (26.17) two tongues above and below the gearbox, `gap` away from it, `half_w` wide to each side.
    ease: the neck gets thinner by this much (radius) from ease_from to its end. turn 90: the soil pushes sideways"""
    def __init__(s, E=4300., EN=8000., reach=END, ease=0., ease_from=None, turn=0, gap=.3, half_w=5.07, bore=8.15, roof=None, outer=9.35, shrink=36.47, fillet=0., neck_len=9., groove=True, mouth=0.):
        roof = 35.52 + 8.15 - bore if roof is None else roof; xe = 42.; s.xe = xe; s.reach = reach; s.kw = (reach, roof, fillet)
        tl = fillet * math.tan(math.pi / 8)            # the roof's 45 degree cone starts at `roof`, its corner rounded with radius `fillet`
        rin = lambda x: bore if x <= roof - tl else bore - fillet + math.sqrt(max(fillet ** 2 - (x - roof + tl) ** 2, 0)) if x < roof + tl * math.sqrt(.5) else max(bore - (x - roof), 1.6); rout_ = lambda x: outer if x <= shrink else 4.8 + (outer - 4.8) * (1 + math.cos(math.pi * (x - shrink) / neck_len)) / 2
        rout = lambda x: rout_(x) - mouth * float(np.clip((13.2 - x) / .9, 0, 1))                # mouth: the open end is this much thinner (radius) up to x 12.3
        h = (8.75 - bore) / (outer - bore); lv = [0, h / 2, h, (1 + h) / 2, 1]; base = [8.7, 9.05, 9.4, 9.65, 9.925, 10.15, 10.65, 11.15, 11.375, 11.52, 11.82, 12.3, 13.2, 15, 18, 21, 23.5, 25, END]
        more = sorted({q for q in ((reach, roof, shrink) if not fillet else (reach, roof - fillet * .4142, roof + fillet * .29, shrink)) if q > END + .4} | {q for q in (28, 30, 32, 33.6, 34.4, 35.1, 36, 37.3, 38.6, 40) if all(abs(q - z) > .55 for z in (reach, roof, shrink, roof - fillet * .4142, roof + fillet * .29))}); xl = base + more + [xe]
        cut = lambda x, r, t: groove and (x < 9.4 and r < bore + .3 or 9.925 < x < 11.375 and r < 8.75 or 11.375 < x < 11.82 and r < bore + h * (outer - bore) / 2)
        S = s.S = Body(xl, lv, lambda x, q: rin(x) + q * (rout(x) - rin(x)), TL, E, cut); nx, nr, nt = len(S.X), S.nr, S.nt; n = S.n
        wt, wr = np.zeros(nt), np.zeros(nr)
        for w, L in ((wt, S.tl), (wr, np.array(lv))):
            for q in range(len(L) - 1): w[2 * q:2 * q + 3] += (L[q + 1] - L[q]) * np.array([1, 4, 1]) / 6
        e = np.array([S.i(nx - 1, b, m) for b in range(nr) for m in range(nt)]); rad = np.hypot(S.P[e, 1], S.P[e, 2]); a = np.array([wr[q // nt % nr] * wt[q % nt] for q in e]) * rad; y = S.P[e, 1]; f = np.zeros((n, 2)); f[3 * e + 1, 0] = -a / a.sum(); f[3 * e, 1] = a * y / (a * y @ y)
        c = np.array([S.i(i, 0, m) for i in range(nx) for m in range(nt) if S.X[i] <= reach + 1e-9]); c = np.intersect1d(c, S.nodes); c = c[np.abs(np.cos(S.T[c % nt])) > .4]; s.c = c; s.xi = S.X[c // nt // nr]; s.ny = np.cos(S.T[c % nt])
        G = S.push(c, 1); RB = np.zeros((n, 3)); RB[0::3, 0] = 1; RB[1::3, 1] = 1; RB[0::3, 2] = S.P[:, 1]; RB[1::3, 2] = -S.P[:, 0]; RB[~S.used] = 0; top, bot = S.i(nx - 1, nr - 1, 0), S.i(nx - 1, nr - 1, nt - 1)
        s.U = S.solve(np.c_[f, G], [3 * top, 3 * top + 1, 3 * bot]); s.G, s.RB, s.f = G, RB, f; A = G.T @ s.U[:, 2:]; s.A = (A + A.T) / 2
        C_ = lambda t: abs(math.cos(t - math.radians(turn))); S_ = lambda t: abs(math.sin(t - math.radians(turn)))         # C_ = 1 where the can and the gearbox are flat
        kx = [4., 6.5] + [x for x in xl if x <= reach + 1e-9]; can = lambda x, r, t: 10.05 < x < 11.25 and r > 7.45 or (r < 6.2 and r * C_(t) < 5.2 if x < END else r * C_(t) < 5 + gap or r * S_(t) > half_w)
        lk = [5.2, 5.7, 6.2, 6.8, 7.45, RN]; K = s.N = Body(kx, lk, lambda x, q: q, TL, EN, can); k = np.array([K.i(q // nt // nr + 4, 2 * len(lk) - 2, q % nt) for q in c]); s.live = np.isin(k, K.nodes); Gk = K.push(np.where(s.live, k, K.nodes[0]), -1); Gk[:, ~s.live] = 0
        s.Uk = K.solve(Gk, np.concatenate([np.arange(3) + 3 * K.i(0, b, m) for b in range(K.nr) for m in range(nt)])); Ak = Gk.T @ s.Uk; s.A = s.A + (Ak + Ak.T) / 2
        ef = (END if ease_from is None else ease_from); s.gap0 = PLAY + ease * np.clip((s.xi - ef) / max(reach - ef, 1e-9), 0, 1)
    def load(s, N, xs):
        """N = sideways force on one drill, xs = where the soil presses, mm from the hinge"""
        S, A, xi, ny = s.S, s.A, s.xi, s.ny; F = N / 2 * s.f[:, 0] + N / 2 * (xs - s.xe) * s.f[:, 1]; u0 = N / 2 * s.U[:, 0] + N / 2 * (xs - s.xe) * s.U[:, 1]; m = len(xi); b, Hh, r = s.G.T @ u0 + s.gap0, s.G.T @ s.RB, s.RB.T @ F
        act = s.live & ((xi == END) & (ny > .999) | (np.abs(xi - 9.65) < .3) & (ny < -.999)); ok = False
        for it in range(900):
            k = np.flatnonzero(act); M = np.block([[A[np.ix_(k, k)], Hh[k]], [Hh[k].T, np.zeros((3, 3))]]); M[-3, -3] -= 1e-9; z = np.linalg.lstsq(M, np.r_[-b[k], -r], rcond=1e-13)[0]; l = np.zeros(m); l[k] = z[:-3]; q = z[-3:]; gap = A @ l + b + Hh @ q
            w1, w2 = np.where(act, l, np.inf), np.where(act | ~s.live, np.inf, gap)
            if w1.min() < -1e-7 * N: act[int(w1.argmin())] = False; continue
            if w2.min() < -1e-7: act[int(w2.argmin())] = True; continue
            ok = True; break
        mo = xi < 14; tn = xi > END + .1; out = dict(N=N, xs=xs, solved=ok, mouth_N=round(2 * float((l * -ny)[mo].sum())), neck_N=round(2 * float((l * ny)[~mo & ~tn].sum())), tongues_N=round(2 * float((l * ny)[tn].sum())))
        u = u0 + s.U[:, 2:] @ l + s.RB @ q; s.see(S, u); out.update(layers_groove=s.patch(S, "ax", 9.2, 13), layers=s.patch(S, "ax", 14, 41), layers_out=s.patch(S, "ax", 14, 41, inside=False), ring_mouth=s.patch(S, "hoop", 8.7, 13), ring=s.patch(S, "hoop", 14, 41))
        s.see(s.N, s.Uk @ l); out.update(neck_along=s.patch(s.N, "ax", 4, 50), tongue_along=s.patch(s.N, "ax", END - 1, 50) if tn.any() else None, tongue_bends=round(float(-(s.Uk @ l)[3 * s.N.i(len(s.N.X) - 1, 2 * 5, 0) + 1]), 2) if tn.any() else None); return out
    def see(s, B, u):
        t = np.array([np.einsum("ij,ejp,ep->ei", B.C, b, u[B.ed]) for b, _, _ in B.GP]); B.pt = p = np.array([q for _, _, q in B.GP]); B.w = np.array([w for _, w, _ in B.GP]); r = np.hypot(p[..., 1], p[..., 2]); co, si = p[..., 1] / r, p[..., 2] / r; B.r = r; B.th = np.degrees(np.arctan2(si, co))
        B.ax = t[..., 0]; B.hoop = t[..., 1] * si ** 2 + t[..., 2] * co ** 2 - 2 * t[..., 4] * si * co; B.lay = np.broadcast_to(B.at[:, 1], r.shape)
    def patch(s, B, v, x0, x1, inside=True):
        """largest mean over a real little piece: two printed layers high (0.4), one brick layer thick (0.3), 10 degrees (1.5 mm) wide. -> MPa, x, radius, degrees from the pressed side"""
        v, x, best = getattr(B, v), B.pt[..., 0], (-1e9,)
        for a in np.arange(x0, x1, .2):
            z = (x >= a) & (x < a + .4) & (inside | (B.lay == B.lay.max()))
            if z.sum() > 3:
                key = B.lay[z] * 100 + np.floor(B.th[z] / 10).astype(int); w = np.bincount(key, weights=B.w[z]); g = np.where(w > 0, np.bincount(key, weights=(v * B.w)[z]) / np.maximum(w, 1e-12), -1e9); i = int(g.argmax())
                if g[i] > best[0]: best = (round(float(g[i]), 1), round(float(a) + .2, 1), round(float(B.r[z][key == i].mean()), 1), i % 100 * 10 + 5)
        return best


T = dict(reach=34.8)
NEW = dict(reach=34.6, gap=.2, roof=36.3, fillet=2.5, shrink=41.07, neck_len=5., ease=.1, ease_from=27., outer=9.95, mouth=.4)     # as it is drawn now in kedge_v37.py: tongues, round roof, thick outside up to 41, wall 1.8
CASES = {"first drawing": {}, "first drawing, sideways": dict(turn=90), "new": NEW, "new, 30 deg off": dict(NEW, turn=30), "new, sideways": dict(NEW, turn=90), "new, stiffer drill": dict(NEW, E=8000.), "new, softer neck": dict(NEW, EN=5000.), "only thicker, no tongues": dict(NEW, reach=END, ease=0.), "only tongues": T}
LOADS = ((20., 78.), (26.2, 85.), (40., 78.), (52.4, 78.), (52.4, 85.))                # both drills at 40 N of rope: 20 to 26 N each; one alone: 40 to 52


def show(n, R):
    print(n)
    for r in R: print("   side %4.1f N at %2.0f | mouth %3d, neck %3d, tongues %3d N | between layers: groove %4.1f, else %4.1f at x %.1f r %.1f %d deg, outside %4.1f at x %.1f | ring: mouth %4.1f, else %4.1f | neck %4.1f, tongue %s MPa, bends %s mm%s" % (
        r["N"], r["xs"], r["mouth_N"], r["neck_N"], r["tongues_N"], r["layers_groove"][0], *r["layers"], r["layers_out"][0], r["layers_out"][1], r["ring_mouth"][0], r["ring"][0], r["neck_along"][0], r["tongue_along"] and r["tongue_along"][0], r["tongue_bends"], "" if r["solved"] else "  NOT SOLVED"), flush=True)
def go(a): n, kw = a; M = Socket(**kw); return n, [M.load(*q) for q in LOADS[::2]]


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(3) as p:
        for n, R in p.imap(go, [(n, CASES[n]) for n in (sys.argv[1:] or CASES)]): show(n, R)
