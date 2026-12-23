"""Push one drill needs on its way in, mm by mm, for five ways to start the hole. Hardness and stickiness from ../soil_hardness (books).
s = distance from the point. Only the last 40 mm differ; the steel motor shaft ends 14.7 mm before the point, so the core can only be thinner than 4.9 mm in front of that.
strict = the soil of the core must be pressed aside, whatever the shape of the tip. kind = the thread carries it up (it does when the drill advances slower than its pitch).
Run: python bite.py (about 20 seconds)"""
import os, sys, math, json; sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../soil_hardness"))
from model import *
from model import _s
from multiprocessing import Pool
TIP, PIVH, STOP, LIM, PITCH = 106.63, 32., 49.75, .087, 12.
LMAX = TIP - PIVH / math.sin(R(STOP)); S = np.arange(400) * .5 + .25          # 64.7 mm in the soil on the stops; S in mm
tod_c = np.interp(S, [0, 14, 60, 200], [.6, 6.0, 9.6, 9.6]); tod_o = np.where(S < 1.2, 0, np.minimum(13., np.interp(S, [1.2, 14], [1.06 + 2.4, 13.])))
def after40(new, old): return np.where(S < 34, new, np.where(S < 40, new + (old - new) * (S - 34) / 6, old))
thin_c = after40(np.interp(S, [0, 11, 14.4, 34], [.8, 3.2, 4.9, 4.9]), tod_c); thin_o = np.where(S < .8, 0, np.maximum(np.interp(S, [.8, 28], [2.4, 13.]), thin_c + .8))
none = np.zeros_like(S)
def D_(core, out, land=.6, load=1.0, lead=.577, cut=None, wire=0., wr=0., wl=0.): return dict(c=core, o=out, land=land, load=load, lead=lead, cut=cut, wire=wire, wr=wr, wl=wl)
DES = {
 "a today": D_(tod_c, tod_o),
 "b printed corkscrew, 14 mm without core": D_(np.where(S < 14, 0, thin_c), np.where(S < 1, 0, 13. * np.ones_like(S)), cut=None, wire=2.6 * 3.2, wr=4.9, wl=14),
 "c thin core, thread from the tip": D_(thin_c, thin_o, .5, 1., .18),
 "d two cutting lips, open thread": D_(after40(np.full_like(S, 4.9), tod_c), np.where(S < 2, 0, np.interp(S, [1.5, 28], [5.8, 13.])), .5, 1., .18, cut=(1.5, .5)),
 "e steel wire, double corkscrew, 10 mm": D_(after40(np.where(S < 10.2, 0, np.interp(S, [10.2, 13, 34], [2.6, 4.9, 4.9])), tod_c), np.where(S < 13.2, 0, np.interp(S, [13.2, 28], [5.4, 13.])), .5, 1., .18, wire=2 * .785, wr=4.0, wl=10.2),
}
def thread_area(d):
    """cross section of the thread x share that points along the drill (it moves along its own spiral)"""
    h = np.maximum(0, (d["o"] - np.maximum(d["c"], 0)) / 2); r = np.maximum((d["o"] + d["c"]) / 4, 1.); lam = np.arctan(PITCH / (2 * math.pi * r)); a = (d["land"] * h + (d["load"] + d["lead"]) / 2 * h * h) * np.sin(lam); a[(S < d["wl"])] = 0; return a
def needs(so, d, sl, kind, Ls):
    """N push needed at each depth (mm along the drill), and N m to turn it. sl: sine of the lean, or a function of L"""
    P, T = [], []; ta = thread_area(d); core = math.pi / 4 * d["c"] ** 2
    for L in Ls:
        m = S <= L; s = sl(L) if callable(sl) else sl; z = (L - S[m]) / 1e3 * s; q = q_at(so, z) / 1e6; tau = so["rem"] * .8 * so["c"] + so["g"] * z * math.tan(R(so["phi"])) * (.5 if so["sand"] else .6)
        cm = np.maximum.accumulate(core[m]); dA = np.diff(np.concatenate([[0], cm]))
        if kind:                                                              # carried up: only what the point itself presses aside
            dA = np.where(cm <= 12.6, dA, 0)
            if d["cut"]: dA = np.zeros_like(dA)
        F = float((q * dA).sum()) * so["turn"]
        if d["cut"] and kind: F += q[0] * (math.pi / 4 * d["cut"][0] ** 2 + d["cut"][1] * (4.9 - d["cut"][0]))      # small blunt middle + the two edges
        dt = np.diff(np.concatenate([[0], np.maximum.accumulate(ta[m])])); F += float((q * dt).sum())
        out = np.where((S[m] < d["wl"]) & (d["wire"] > 0), 2 * d["wr"] + (1 if d["wire"] < 2 else 3.2), d["o"][m]) / 1e3
        g_ = float((tau * math.pi * out * .5e-3).sum()); t = float((tau * math.pi * np.where(out > 0, out, .5 * d["c"][m] / 1e3) ** 2 / 2 * .5e-3).sum())
        if d["wire"]:
            lam = math.atan(PITCH / (2 * math.pi * d["wr"])); path = min(L, d["wl"]) / math.sin(lam); per = 6.3 if d["wire"] < 2 else 11.6; Fp = q[0] * d["wire"] + float(np.mean(tau)) * per * path * 1e-6
            F += Fp * math.sin(lam); t += Fp * math.cos(lam) * d["wr"] / 1e3
        P.append(F - g_); T.append(t + F * PITCH / 2 / math.pi / 1e3)
    return np.array(P), np.array(T)
LS = np.arange(1., 65., 2.); SL45 = math.sin(R(45)); arm = lambda L: PIVH / (TIP - L)
def job(a):
    nm, soil, kind, tie = a; d = DES[nm]; P, T = [], []
    for so, _ in soils(soil, rng_q=BOOKS[soil], tie=tie, N=60): p, t = needs(so, d, SL45, kind, LS); P.append(p); T.append(t)
    return a, np.array(P), np.array(T)
def share_in(P, T, push, upto):
    k = LS <= upto; return 100 * float(np.mean((P[:, k].max(1) <= push) & (T[:, k].max(1) <= LIM)))
if __name__ == "__main__":
    jobs = [(n, s, k, t) for n in DES for s in ("dug bed", "settled loam", "damp sand") for k in (0, 1) for t in (True, False)]
    with Pool() as p: r = {a: (P, T) for a, P, T in p.map(job, jobs, chunksize=2)}
    out = {}
    for soil in ("dug bed", "settled loam", "damp sand"):
        print(f"\n== {soil}: push one drill needs, N, middle soil: smallest to largest of the four sums. Then share of soils (%) in which it gets 40 mm in by itself, motor limit counted")
        for n in DES:
            c = [r[n, soil, k, t] for k in (0, 1) for t in (True, False)]; row = []
            for L in (3, 5, 9, 15, 21, 31, 39): v = [np.median(P[:, LS == L]) for P, _ in c]; row.append(f"{max(0,min(v)):.1f}-{max(0,max(v)):.1f}")
            sh = {g: [share_in(P, T, g * .00981, 40) for P, T in c] for g in (20, 150, 300, 500, 1000)}; full = [share_in(P, T, 300 * .00981, 65) for P, T in c]; nolim = [100 * np.mean(P[:, LS <= 65].max(1) <= 2.94) for P, _ in c]; t = [np.median(T[:, LS == 39]) for _, T in c]
            out[f"{soil}|{n}"] = dict(share={str(k): [round(x) for x in v] for k, v in sh.items()})
            print(f"  {n:42s} at 3,5,9,15,21,31,39 mm: " + "  ".join(row) + " | " + " ".join(f"{g}g {min(v):.0f}-{max(v):.0f}" for g, v in sh.items()) + f" | all 65 mm at 300 g {min(full):.0f}-{max(full):.0f} (motor not counted {min(nolim):.0f}-{max(nolim):.0f}) | N m at 39 mm {min(t):.2f}-{max(t):.2f}")
            print("       four sums at 300 g (strict sticky, strict as before, kind sticky, kind as before): " + " ".join(f"{x:.0f}" for x in sh[300]) + "; at 150 g " + " ".join(f"{x:.0f}" for x in sh[150]))
    json.dump(out, open(os.path.join(HERE, "../drill_bite/bite.json"), "w"), indent=0)
