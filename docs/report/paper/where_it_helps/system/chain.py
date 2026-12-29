"""The whole rescue as one chain: alarm, back out, anchor. Rules: RULES.md. CALCULATED FROM GUESSES, nothing was tested.  python chain.py -> chain.csv, grid.csv, parts.csv, numbers.txt"""
import csv, json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/.."); sys.dont_write_bytecode = True
from helps import span, grow, GROUND
_, S1, D1, PUSH, _ = GROUND["dry sand"]; G = 9.81
P = dict(alarm=.60, stop=(0., 1.), hold=1., on_top=5., rho=.35, new=.42, corr=.2, line=.9, whole=.9, arm=.85, person=.9, there=1., again=.6, least=.1, fooled=.05, down=.5, throw=3.0, throw_part=(.7, 1.1), drag=(.6, .3, 1.2), front=.5, way=.6, test=5., tries=3, back=(.6, 1.1), dead=.15, tipping=2/3, drag_turning=1., push=1., need=1., slope=1., sinks=True)
SITS = dict(A=.15, B1=.15, B2=.60, C=.60, D=.85, dart=1.); HOLD = dict(A=30., B1=30., B2=47., C=50., D=50., dart=6.); WHOLE = dict(B2=.8/.9)
LIGHT = (.95, 1.25)
M = {"today": dict(way="dart", mass=(6.26, 6.26), winch=40., rope=.55, test=False, alarm=False, back=False), "today + alarm + back out": dict(way="dart", mass=(6.26, 6.26), winch=40., rope=.55, test=False),
     "light launcher, cocks itself": dict(way="B2", mass=LIGHT, winch=80., rope=3, test=True), "light launcher, cocked by hand": dict(way="B2", mass=LIGHT, winch=80., rope=3, test=False), "light launcher, blade as our scoop": dict(way="B1", mass=LIGHT, winch=80., rope=3, test=True),
     "arm, sets every 4 m": dict(way="C", mass=(1.5, 1.9), winch=80., rope=3, test=True), "arm, camera chooses where": dict(way="C", mass=(1.5, 1.9), winch=80., rope=3, test=True, there=.35), "lever, sets every 4 m": dict(way="C", mass=(.9, 1.1), winch=80., rope=3, test=True), "person lays it": dict(way="D", mass=(.4, .7), winch=80., rope=3, test=True)}


# set 2, grain simulation: weight -> S, F, X at d = 0.4, 0.8, 1. Rows of 5 and 30 kg: the middle depth has the shape of 10 kg
T10 = np.array([[1.05, 1.45, 1.62], [.55, .79, 1.21], [.12, .49, .70]])
def _mid(a, c, r): return a+(c-a)*(r[1]-r[0])/(r[2]-r[0])
GRAIN = {5.: np.array([[a, _mid(a, c, r), c] for (a, c), r in zip(((1.13, 2.31), (.61, 1.36), (.26, .83)), T10)]), 10.: T10, 30.: np.array([[r[0]*c/r[2], r[1]*c/r[2], c] for c, r in zip((1.35, .87, .39), T10)])}


def grain(kg, d):
    """S, F, X in the middle of set 2"""
    kg, d = np.broadcast_arrays(np.asarray(kg, float), np.asarray(d, float)); at = {}
    for m, t in GRAIN.items(): at[m] = np.array([np.where(d <= 1, np.maximum(np.where(d < .8, r[0]+(r[1]-r[0])*(d-.4)/.4, r[1]+(r[2]-r[1])*(d-.8)/.2), 0), r[2]*(1+(d-1)/.5)) for r in t])
    lo, hi = np.log(kg/5)/np.log(2), np.log(kg/10)/np.log(3); return np.where(kg <= 10, at[5.]*(1-lo)+at[10.]*lo, at[10.]*(1-hi)+at[30.]*hi)


def ground(w, d):
    """S, D, T at depth d: set 1, or set 2 if the rovers were drawn for it"""
    if "zg" not in w: return np.maximum(grow(d, w["s0"], w["s1"], 2), w["s0"]), grow(d, w["d0"], w["d1"], 2), w["T"]
    S, F, X = grain(w["kg"], d); f = span((1., .7, 1.4), w["zg"]); B = w["belly"]*np.clip((d-.8)/.7, 0, None); return S*f+B, F*f*w["dt"]+B, (w["T"] if w.get("push_of_set_1") else (F-X+w["dT"])*w["push"])


def rovers(n, seed, q, weights=(5., 7., 10.), two=False):
    """n rovers that would be stuck for good going forward"""
    r = np.random.default_rng(seed); keep = []; have = 0
    while have < n:
        k = 2*n; kg = r.choice(weights, k); d = r.uniform(.3, 1.5, k); b = np.radians(np.where(r.random(k) < .5, r.uniform(0, 2, k), r.uniform(2, 20, k)))*q["slope"]*np.where(r.random(k) < q["down"], -1, 1); zs = r.standard_normal(k); s0 = span((.72, .5, .97), zs); s1 = (5/kg)**.15*span(S1, zs)
        d0 = r.uniform(.05, .2, k); d1 = q["drag_turning"]*span(D1, r.standard_normal(k)); T = q["push"]*r.uniform(*PUSH, k); dead = r.random(k) < q["dead"]; w = dict(kg=kg, d=d, b=b, s0=s0, s1=s1, d0=d0, d1=d1, T=T, dead=dead)
        if two: w.update(zg=r.standard_normal(k), dT=r.uniform(-.13, .13, k), belly=r.uniform(.1, .4, k), dt=np.full(k, q["drag_turning"]), push=np.full(k, q["push"]))
        w.update(push_of_set_1=True) if two == "T1" else None; _, D, T = ground(w, d); i = np.flatnonzero(dead | ((D-T)*np.cos(b)+np.sin(b) > 0)); keep.append({a: v[i] for a, v in w.items() if a != "push_of_set_1"}); have += len(i)
    w = {a: np.concatenate([p[a] for p in keep])[:n] for a in keep[0]}
    if two == "T1": w["push_of_set_1"] = True
    w.update(ua=r.random(n), ustop=r.uniform(0, 1, n), k=r.uniform(*q["back"], n), um=r.random(n), z1=r.standard_normal(n), z2=r.standard_normal((n, 3)), zp=r.standard_normal(n), us=r.random((n, 3)), ul=r.random((n, 3)), uw=r.random((n, 3)), ut=r.uniform(*q["throw_part"], (n, 3)), zd=r.standard_normal((n, 3)), ux=r.random(n), uthere=r.random(n), ul1=r.random(n), guess=r.uniform(.7, 1.4, n), uf=r.random((n, 3)), ua2=r.random((n, 3)))
    return w


def play(w, q, way, mass, winch, rope, test, alarm=True, back=True, wheels=True, anchor=True, there=.9):
    """-> dict of masks, every rover in exactly one"""
    n = len(w["kg"]); kg, b = w["kg"], w["b"]; c, s = np.cos(b), np.sin(b); L = .3*(kg/5)**(1/3); R = .06*(kg/5)**.29
    intime = (w["ua"] < q["alarm"]) & ~w["dead"] if alarm else np.zeros(n, bool); u = q["stop"][0]+(q["stop"][1]-q["stop"][0])*w["ustop"]
    d = np.where(intime, .3+(w["d"]-.3)*u, w["d"]); S, D, Tw = ground(w, d); _, Dl, Tl = ground(w, w["d"]); f = lambda D, T: ~w["dead"] & ((w["k"]*D-T)*c-s <= 0); late = f(Dl, Tl) & back; out1 = f(D, Tw) & back
    W = (kg+mass[0]+(mass[1]-mass[0])*w["um"])*G; rear = way in "CD"
    off = W*(S*c-s if rear else S*c+s)*q["need"]; turn = W*((w["k"]*D-Tw)*c-s if rear else (D-Tw)*c+s)*q["need"]; N = np.maximum(np.where(w["dead"] | (not wheels), off, np.minimum(off, turn)), q["least"]*W)
    deck = .15*(kg/5)**(1/3); lever = L/3 if rope == "third" else rope if rope < 1 else deck+rope/100; lever = (np.maximum(lever-d*R, 0) if q["sinks"] else lever)+.6*d*R; tip = W*(.5*L*c-.35*L*s if rear else .5*L*c+.35*L*s)/lever*q["tipping"]
    slope = 1-np.tan(np.maximum(-b if rear else b, 0))/np.tan(np.radians(35)); p = np.clip(SITS[way]+q["corr"]*w["zp"], .02, .98) if way != "dart" else np.ones(n)
    H_ = np.zeros(n); sat = np.zeros(n, bool); done = np.zeros(n, bool); broken = np.zeros(n, bool); passed = np.zeros(n, bool); short = np.zeros(n, bool); mid = HOLD[way]*(q["hold"] if way != "dart" else 1)
    need = np.minimum(.75*W if rear else 1.5*N*w["guess"], np.minimum(np.minimum(winch, tip), W*((ground(w, np.full(n, .3))[0] if rear else S)*c+(-s if rear else s)))) if test == "hard" else q["test"]*kg
    if way == "C": broken |= (w["ux"] > q["arm"]) | (w["ul1"] > q["line"])
    for t in range(q["tries"] if test else 1):
        go = ~done & ~broken; sits = w["us"][:, t] < p; h = np.where(sits, mid*np.exp(q["rho"]*w["z1"]+q["new"]*w["z2"][:, t]), min(q["on_top"], mid))*slope
        if not rear: ran = (w["ul"][:, t] < q["line"]) & ((t == 0) | (w["ua2"][:, t] < q["again"])); left = q["throw"]*w["ut"][:, t]-(span(q["drag"], w["zd"][:, t]) if way != "dart" else 0)-q["front"]; sh = left < q["way"]; h = np.where(ran & ~sh, h, 0)
        elif way == "D": ran = w["ul"][:, t] < q["person"]; h = np.where(ran, h, 0); sh = np.zeros(n, bool)
        else: ran = np.ones(n, bool); sh = np.zeros(n, bool)
        H_ = np.where(go, h, H_); sat = np.where(go, sits & ran & ~sh, sat); short = np.where(go, sh | ~ran, short)
        if not rear: br = go & (w["uw"][:, t] > q["whole"]*WHOLE.get(way, 1.)); broken |= br; H_ = np.where(br, 0, H_)
        ok = go & ~broken & ((H_ >= need) | ((H_ > 0) & (w["uf"][:, t] < q["fooled"]))) if test else go; passed |= ok; done |= ok
    given_up = ~passed & ~broken if test == "hard" and not rear else np.zeros(n, bool); miss = (w["uthere"] > there*q["there"]) if rear else np.zeros(n, bool); H_ = np.where(miss | broken | given_up | (not anchor), 0, H_); stay = rear & bool(test) & ~passed & ~miss & ~broken if rear else np.zeros(n, bool)
    if way == "C": stay = bool(test) & ~passed & ~miss & ~broken
    if rear and test: H_ = np.where(stay, 0, H_)
    F = np.minimum(np.minimum(H_, winch), tip); free = F >= N; free &= (H_ > 0) if anchor else False; left = ~out1 & ~stay if anchor else ~out1; o = {}
    if anchor and rear and test: o["stays out, safe"] = stay; out1 = out1 & ~stay; late = late & ~stay
    o["backs out, also without the alarm"] = out1 & late; o["backs out because of the alarm"] = out1 & ~late; o["anchor"] = left & free; left = left & ~free
    for nm, m in (("no anchor there", miss), ("breaks or line jams", broken | (short & ~sat)), ("would tip over", tip < N), ("gives up, no anchor passed the test", given_up), ("anchor does not sit", ~sat), ("pull too weak", np.ones(n, bool))): m = m if anchor else np.ones(n, bool); o[nm if anchor else "stuck"] = o.get(nm if anchor else "stuck", np.zeros(n, bool)) | (left & m); left = left & ~m
    return o


def pc(o): return {k: 100*float(v.mean()) for k, v in o.items()}
def good(o, stay=False): return sum(v for k, v in o.items() if k in ("backs out, also without the alarm", "backs out because of the alarm", "anchor") or (stay and k == "stays out, safe"))
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40000; w = rovers(n, 1, P); o = ["CALCULATED FROM GUESSES. "+f"{n} rovers of 5, 7, 10 kg in dry sand that would be stuck for good. Of 100:"]; T = {}
    for nm, m in M.items(): T[nm] = pc(play(w, P, **m)); o.append(f"\n{nm}: out {good(T[nm]):.0f}"+(f", stays out {T[nm]['stays out, safe']:.0f}" if "stays out, safe" in T[nm] else "")); o += [f"   {v:5.1f}  {k}" for k, v in T[nm].items()]
    keys = list(dict.fromkeys(k for t in T.values() for k in t)); f = open(H+"/chain.csv", "w", newline=""); c = csv.writer(f); c.writerow(["machine"]+keys); [c.writerow([nm]+[round(t.get(k, 0), 1) for k in keys]) for nm, t in T.items()]; f.close()
    o.append("\nALL WAYS, weight of the light set, winch 80 N. Out in all (by the anchor); + s = stays out. Columns: rope 3 / 9 cm over the deck / 55 cm over the ground"); g = []
    for way in SITS:
        if way == "dart": continue
        for test in (True, False):
            for wh in (True, False):
                row = []
                for rope in (3, 9, .55): t = pc(play(w, P, way, LIGHT, 80., rope, test, wheels=wh)); g.append([way, 55 if rope == .55 else rope, test, "turning" if wh else "off", round(good(t), 1), round(t["anchor"], 1), round(t.get("stays out, safe", 0), 1)]); row.append(f"{good(t):3.0f} ({t['anchor']:2.0f})"+(f" +{t['stays out, safe']:.0f}" if t.get("stays out, safe") else ""))
                o.append(f"  {way:3s} {'test' if test else 'no test':8s} wheels {'turning' if wh else 'off':8s} "+"  /  ".join(row))
    f = open(H+"/grid.csv", "w", newline=""); c = csv.writer(f); c.writerow("way,rope_cm,pull_test,wheels,out_all,out_by_anchor,stays_out".split(",")); c.writerows(g); f.close()
    open(H+"/numbers.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
