"""The life of the drill hole: depth of each drill against time, current, battery, hold, slide. Printed dart (kedge/out37), arms on their stops, standing on nose and points.
Every step: push of the pose + thread's pull against what the core still needs when it turns. Too little push does not stop the drill, it slows it; slower = more turns for each mm = less push needed,
down to a floor of half (careful), or without a floor as measured in sand (kind). Which is true in soil: NOT KNOWN. CAREFUL and KIND = bite.py's four sums with half and with all of the sand gain; SECOND = the second team's sum (half gain), carried on below 20 mm by me.
Run: python life.py  -> life.json, life.txt (about a minute); then python fig.py"""
import os, sys, math, json; sys.dont_write_bytecode = True; os.environ["DART"] = "out37"; os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../tricks"), os.path.join(HERE, "..")]
import numpy as np, sit
from sit import levers, STOP, W
from bite import S, D_, thread_area, soils, BOOKS, q_at, R
from ranges import force, draw
from multiprocessing import Pool
GR = ("dug bed", "settled loam", "damp sand"); CLASS = {"dug bed": "dug loose bed", "settled loam": "settled moist loam", "damp sand": "damp sand"}
D9 = D_(np.interp(S, [0, 14, 57, 200], [.6, 5.8, 9.6, 9.6]), np.where(S < 1.2, 0, np.minimum(16., np.interp(S, [1.2, 14], [3.2, 16.]))))
PITCH, OD, LEND = .012, .016, 60.7; TS, N0 = .156 * 7.4 / 8, 60 / 60.          # stall N m (0.13 to 0.18 at 8 V) and turns a second at 7.4 V
ISTALL, IFREE, GUARD, VOLT = 700., 65., .67, 7.4                                # pair, mA at 8 V, bench
T_TOUCH, T_DOWN = 1.1, 3.4; DT = .25; LG = np.arange(0, 62., 1.)                # s from the start of the arms: points touch, arms on the stops (motor time of the program, loaded part at 45 % speed)
# --- pose: push along one drill, angle and tilt as the drills go in
def table(p):
    o = []
    for s in np.arange(0, 45, 2.):
        q = levers(STOP, False, p, sink=s)
        if q: o.append((s / math.sin(R(q["drill_deg"])), q["along"], q["drill_deg"], -q["nose_up"], W * q["cg_to_tip"] / (q["rope_h"] * math.cos(R(8)))))
    o = np.array(o); return [np.interp(LG, o[:, 0], o[:, k]) for k in range(1, 5)]
POSE = {p: table(p) for p in (0., 1., 1.5, 2.)}; ANG, TILT, TIPN = POSE[0.][1], POSE[0.][2], POSE[0.][3]
def prep(so, kind, second, rng):
    """on the grid of depths: force of the core without any help of turning, force of the thread's edge, pull of the thread, skin torque, side hold of one drill"""
    core = math.pi / 4 * D9["c"] ** 2; ta = thread_area(D9); Fc, Fe, G, T, H = (np.zeros(len(LG)) for _ in range(5)); part = rng.uniform(.15, .6); kp = math.tan(R(45 + so["phi"] / 2)) ** 2
    for i, L in enumerate(LG):
        m = S <= L; sl = math.sin(R(ANG[i])); z = (L - S[m]) / 1e3 * sl; q = q_at(so, z) / 1e6; cm = np.maximum.accumulate(core[m]) if m.any() else core[m]; dA = np.diff(np.concatenate([[0], cm]))
        tau = so["rem"] * .8 * so["c"] + so["g"] * z * math.tan(R(so["phi"])) * .6; out = D9["o"][m] / 1e3
        if kind and not second: dA = np.where(cm <= 12.6, dA, 0)
        Fc[i] = (q * dA).sum(); Fe[i] = 0 if second else (q * np.diff(np.concatenate([[0], np.maximum.accumulate(ta[m])]) if m.any() else np.zeros(1))).sum() if m.any() else 0
        G[i] = (tau * math.pi * out * .5e-3).sum() * (part / so["rem"] if second else 1); T[i] = (tau * math.pi * np.where(out > 0, out, .001) ** 2 / 2 * .5e-3).sum(); w = np.maximum(out, D9["c"][m] / 1e3); H[i] = .5 * ((3 * kp * so["g"] * z + 3 * so["c"]) * w * .5e-3).sum()
    return Fc, Fe, G, T, H
GAIN = dict(careful=.5, kind=.999, second=.5)      # share of the gain measured in sand that is counted: .5 = down to half of the push, 1 = like sand, without a floor
def left(s, ref, sref, GN): r = lambda x: 1 / (1 + x / 1.34); return ref * (1 - GN + GN * r(s) / r(sref))
def ratio(need1, have, ref, sref, GN):
    """turning ratio (rim / advance) at which core and thread edge together (need1 at full push) come down to what is there; inf = never. The measured screw had its thread on, so the edge gains too"""
    x = (have / need1 - (1 - GN)) / GN; x = x / (1 + sref / 1.34)
    return np.inf if x <= 0 else max(0., 1.34 * (1 / x - 1))
def one(a):
    """one soil, one case. case = (end of drilling after the arms are down, rope plan)"""
    P5, ref, sref, mu, GN, k = a; tend, rope = k[:2]; pmax, sink = (k + (2., 2.))[2:4]; Fc, Fe, G, T, H = P5; L = 0.; t = T_TOUCH; tr = [(0., 0., IFREE, 0.)]; why = "time is up"; slid = None; lowt = 0; E = 0.; p = 0.
    f = lambda A, x: float(np.interp(x, LG, A))
    while t < T_DOWN + tend:
        if rope and t >= 4.: p = pmax if f(TILT, 0) - f(TILT, L) >= sink else 1.      # the plan: 1 N first, 2 N only when the tail has sunk by 5 degrees (about 18 mm in), see plan.py
        lim = (mu * W + 2 * f(H, L)) / (math.cos(R(8)) + mu * math.sin(R(8)))                      # plain rubbing + side hold of both drills
        if p > lim and slid is None: slid = (t, L, p)
        pe = 0. if slid else p; P = f(POSE[0.][0], L) if pe == 0 else f(POSE[pe][0], L)
        Fcx, tq = f(Fc, L), f(T, L); nd = ref * Fcx + f(Fe, L); s = ratio(max(nd, 1e-9), P + f(G, L), ref, sref, GN); n = N0 * max(0, 1 - tq / TS); v = 0. if s == np.inf else min(PITCH * n, math.pi * OD * n / max(s, 1e-6))
        tt = tq + max(0, left(max(s, 4.2) if s < 1e9 else 1e9, 1., sref, GN) * nd) * PITCH / 2 / math.pi; I = (IFREE + (ISTALL - IFREE) * min(1, tt / TS)) * VOLT / 8
        E += I / 1e3 * VOLT * DT / 3600
        if tt > GUARD * TS: why = "turning force"; break
        L = min(LEND, L + v * DT * 1e3); t += DT; tr.append((t, L, I, p))
        lowt = lowt + DT if f(TILT, L) < 5 else 0
        if (lowt >= .5 and t >= T_DOWN + 5) or L >= LEND: why = "in"; break
    return dict(tr=tr, why=why, slid=slid, E=E)
CASES = {"4.8 today": (25., False), "90 s": (90., False), "90 s and rope": (90., True, 2., 5.)}
def job(a):
    g, who = a; rng = np.random.default_rng(11); out = {c: [] for c in CASES}; sets = [(0, k, tie) for k in (0, 1) for tie in (True, False)] if who != "second" else [(1, 0, True), (1, 0, False)]; N = 40 if who != "second" else 80      # second team: book hardness and sticky, or their own softer soils
    for sec, kind, tie in sets:
        for so, _ in soils(g, rng_q=BOOKS[g], tie=tie, N=N, seed=5):
            if sec:
                so = dict(so)
                if tie: so["c"] = so["q"] / rng.uniform(25, 50) if g != "damp sand" else so["c"]
                else: ph = R(so["phi"]); Nq = math.exp(math.pi * math.tan(ph)) * math.tan(math.pi / 4 + ph / 2) ** 2; k_ = rng.uniform(1.3, 2); so["zs"], so["qs"] = np.array([0., .1]), np.array([so["c"] * (Nq - 1) / math.tan(ph) * k_, so["c"] * (Nq - 1) / math.tan(ph) * k_ + so["g"] * .1 * Nq * 1.5])
                ref, sref = math.exp(rng.uniform(math.log(.06 if g == "damp sand" else .1), math.log(.3 if g == "damp sand" else .5))), 13.
            else: ref, sref = so["turn"], 4.2
            P5 = prep(so, kind, sec, rng); mu = rng.uniform(.4, .8)
            for c, k in CASES.items(): out[c].append(one((P5, ref, sref, mu, GAIN[who], k)))
    return a, out
def holds(g):
    """N, middle and 10 / 90 % of the soils of SOIL_CHECK.md, both drills L mm in, dart lying flat (when it still stands tail up it holds less: not worked out)"""
    Ls = np.arange(10, 61, 5.); r = np.random.default_rng(1); D = [draw(r, CLASS[g]) for _ in range(24)]; return g, Ls.tolist(), [[float(x) for x in np.percentile([force(so, kw, sit_dart, 60.7 - L) for so, kw in D], (10, 50, 90))] for L in Ls]
import dart_hold; from stake import fast_wedge; dart_hold.wedge = lambda d, w, a, ph, de, c, g, *k: (fast_wedge(d, w, a, ph, de, c, g),); sit_dart = dart_hold.DART
if __name__ == "__main__":
    with Pool() as p: h = p.map_async(holds, GR, chunksize=1); res = dict(p.map(job, [(g, w) for g in GR for w in GAIN], chunksize=1)); HO = {g: (L, v) for g, L, v in h.get()}
    tg = np.arange(0, 95, .5); J = dict(t=tg.tolist(), hold=HO, tilt=[LG.tolist(), TILT.tolist()], data={}); 
    print(f"push now {POSE[0.][0][0]:.2f} N, rope 1 N {POSE[1.][0][0]:.2f}, 2 N {POSE[2.][0][0]:.2f}; tilt 0 / 10 / 20 / 35 / 50 mm in: " + ", ".join(f"{np.interp(x, LG, TILT):.0f}" for x in (0, 10, 20, 35, 50)) + "; pull that tips it back: " + ", ".join(f"{np.interp(x, LG, TIPN):.1f}" for x in (0, 10, 20, 35, 50)) + " N")
    for g in GR:
        Ls, v = HO[g]; mid = [x[1] for x in v]; need = {F: (round(float(np.interp(F, mid, Ls))) if max(mid) >= F else None) for F in (10, 20, 38)}; print(f"\n== {g}: hold middle at 20/30/40/50/60 mm: " + " ".join(f"{np.interp(x, Ls, mid):.0f}" for x in (20, 30, 40, 50, 60)) + f"; depth for 10 / 20 / 38 N: {need}")
        for who in GAIN:
            for c in CASES:
                O = res[g, who][c]; M = np.array([np.interp(tg, [x[0] for x in o["tr"]], [x[1] for x in o["tr"]]) for o in O]); I = np.array([np.interp(tg, [x[0] for x in o["tr"]], [x[2] for x in o["tr"]], right=0) for o in O]); q = np.percentile(M, (10, 50, 90), axis=0); end = M[:, -1]
                on = np.array([o["tr"][-1][0] for o in O]); Ia = np.where(tg[None] <= on[:, None], I, np.nan); mI = np.nanpercentile(Ia, (10, 50, 90), axis=0) if len(O) else None
                sl = [o["slid"] for o in O if o["slid"]]; tm = {F: (None if L is None or q[1][-1] < L else float(tg[np.argmax(q[1] >= L)])) for F, L in need.items()}
                J["data"][f"{g}|{who}|{c}"] = dict(q=q.round(1).tolist(), I=np.nan_to_num(mI).round(0).tolist(), on=[float(x) for x in np.percentile(on, (10, 50, 90))], hold_t=tm, slid=len(sl) / len(O), E=[float(x) for x in np.percentile([o["E"] for o in O], (50, 100))], full=float(np.mean(end >= 55)), guard=float(np.mean([o["why"] == "turning force" for o in O])), past20=float(np.mean(end >= 20)), Imean=float(np.median([np.mean([x[2] for x in o["tr"]]) for o in O])), hot=[[x[0], x[2]] for x in max(O, key=lambda o: sum(y[2] ** 2 for y in o["tr"]))["tr"]])
                k = J["data"][f"{g}|{who}|{c}"]; print(f"  {who:7s} {c:14s} end depth {q[1][-1]:4.0f} ({q[0][-1]:.0f} to {q[2][-1]:.0f}) mm, past 20 mm {100*k['past20']:3.0f} %, in {100*k['full']:3.0f} %, stopped by turning force {100*k['guard']:3.0f} %, slides {100*k['slid']:3.0f} %; motors on {k['on'][1]:.0f} s, middle current {k['Imean']:.0f} mA, {1000*k['E'][0]:.0f} mWh (most {1000*k['E'][1]:.0f}); hold 10/20/38 N after " + " / ".join("never" if x is None else f"{x:.0f} s" for x in tm.values()))
    json.dump(J, open(os.path.join(HERE, "life.json"), "w"))
