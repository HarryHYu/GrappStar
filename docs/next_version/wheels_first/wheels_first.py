"""Attack on jetson_smart/WHICH_WHEEL.md: does "good wheels first" stand?   python wheels_first.py > wheels_first.txt   (about 1 minute)
Uses the first sum as it was (old_rule.py, a frozen copy; the smart rover team has since taken the new rule into its own file) and changes one thing at a time. Nothing here was tested by us."""
import json, math, os, sys, types
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import old_rule as W
SRC = open(W.__file__, encoding="utf-8").read()
A = "need = np.abs(np.tan(np.radians(r.normal(0, slope, n))))"; assert SRC.count(A) == 1
ONE = types.ModuleType("one"); ONE.__dict__["__name__"] = "one"      # the same sum, but every crossing has exactly this slope
exec(compile(SRC.replace(A, "need = np.full(n, math.tan(math.radians(slope)))"), "one", "exec"), ONE.__dict__)

# READ OFF BY EYE from the figures of others: source, diameter, width, rib height mm, N on ONE wheel, push / weight at about 60 % slip
FIRST = [m for m in W.MEASURED if not m[0].startswith("Tohoku 2010")]
# Sutoh, Yusa, Nagatani, Yoshida: nine wheels, Toyoura sand, 6 kg on TWO wheels = 29.4 N each (the first sum had no weight and took 19.6 N, and used four of the nine)
NINE = [("nine wheels", 116, 50, 5, 29.4, .144), ("nine wheels", 116, 100, 5, 29.4, .175), ("nine wheels", 116, 150, 5, 29.4, .222),
        ("nine wheels", 202, 50, 9, 29.4, .272), ("nine wheels", 202, 100, 9, 29.4, .325), ("nine wheels", 202, 150, 9, 29.4, .37)]
MORE = [("nine wheels", 327, w, 15, 29.4, .364) for w in (50, 100, 150)]       # at 20 degrees they slip only 29 to 35 %: they push MORE than 0.36
# Yoshida, Nagatani, Yusa 2010, page 26: four wheels in ONE line, 40 mm wide, 400 mm long in all: diameter taken as 100 mm, rib height as 3 % (seen in the photo, not given)
LINE = [("four in line", 100, 40, 3, k * 9.81 / 4, p) for k, p in ((6, .233), (9, .163), (12, .128))]
# Irani, Bauer, Warkentin 2012, figure 9 b, d, e: smooth, 50 % slip
SMOOTH = [("smooth 200 x 75", 200, 75, 0, N, F / N) for N, F in ((14.9, 2.34), (47.9, 3.19), (63.9, 1.64))]
NEW = FIRST + NINE + LINE + SMOOTH
FORM = {"root": lambda x: math.sqrt(x), "log": lambda x: math.log(x)}

def fit(rows, form):
    M = np.array([[*W.shape(h / D), -FORM[form](W.load(D, b, N))] for _, D, b, h, N, _p in rows]); y = np.array([r[-1] for r in rows]); return np.linalg.lstsq(M, y, rcond=None)[0]
def push(c, form, D, b, rib, N): return float(np.dot(W.shape(rib), c[:3]) - c[3] * FORM[form](W.load(D, b, N)))
def share(mod, wheel, kg, p, c, **k):
    """the first sum's 6000 crossings, with the push p put in: the part that brakes becomes A - p, everything else stays"""
    D, b, rib = W.WHEELS[wheel]; a = float(np.dot(W.shape(rib), OLD[:3])); q = (a - p) / math.sqrt(W.load(D, b, kg * 9.81 / 4)); keep = mod.fit
    mod.fit = lambda *_: (np.array([*OLD[:3], q]), None)
    try: return mod.crossings(D, b, rib, kg, "dry sand", **k)
    finally: mod.fit = keep
OLD = W.fit()[0]; WH = list(W.WHEELS)
if __name__ == "__main__":
    out = {}
    print("1. THE OLD RULE AGAINST WHEELS IT NEVER SAW, OR SAW WITH A GUESSED WEIGHT\nsource, diameter, width, rib, N on a wheel | load | measured | old rule | off by")
    for r in NINE + LINE + SMOOTH:
        p = push(OLD, "root", r[1], r[2], r[3] / r[1], r[4]); print(f"{str(r[:5]):52s}| {W.load(*r[1:3], r[4]):4.2f} | {r[5]:.2f} | {p:5.2f} | {p - r[5]:+.2f}")
    for r in MORE: print(f"{str(r[:5]):52s}| {W.load(*r[1:3], r[4]):4.2f} | over {r[5]:.2f} | {push(OLD, 'root', r[1], r[2], r[3] / r[1], r[4]):.2f}")
    print("\n2. FITTED AGAIN TO ALL", len(NEW)); C = {}
    for f in FORM:
        C[f] = fit(NEW, f); e = np.array([push(C[f], f, r[1], r[2], r[3] / r[1], r[4]) - r[5] for r in NEW]); print(f"{f:5s} A smooth, low, high ribs, B: {C[f].round(3)}  typical error {math.sqrt((e**2).mean()):.3f}, largest {abs(e).max():.3f}"); out["fit " + f] = [round(float(x), 3) for x in C[f]]
    print("\n3. PUSH / WEIGHT, 3 kg on four wheels, dry sand: old rule, new root, new log. And the steepest slope of each, degrees"); P = {}
    for w in WH:
        D, b, rib = W.WHEELS[w]; P[w] = [push(OLD, "root", D, b, rib, 7.36)] + [push(C[f], f, D, b, rib, 7.36) for f in FORM]
        print(f"{w:24s} load {W.load(D, b, 7.36):4.2f} | " + " | ".join(f"{p:5.2f} ({math.degrees(math.atan(max(p, 0))):2.0f})" for p in P[w])); out["push " + w] = [round(p, 3) for p in P[w]]
    print("\n4. HELP NEEDED IN 100 CROSSINGS, 3 kg, dry sand (spread of the slopes 6, 10, 15 degrees)")
    for w in WH:
        for n, p in zip(("old", "new root", "new log"), P[w]): v = [share(W, w, 3, p, OLD, slope=s)["help"] for s in (6, 10, 15)]; print(f"{w:24s} {n:9s}", v); out[f"help {w} {n}"] = v
    print("\n5. EACH MEASURED WHEEL LEFT OUT ONCE, big and wide, low ribs, spread 6 / 10 degrees, the worst and the best answer")
    for name, rows, f in (("old ten", list(W.MEASURED), "root"), ("new all", NEW, "root"), ("new all", NEW, "log")):
        o = []
        for i in range(len(rows)):
            c = fit(rows[:i] + rows[i + 1:], f); p = push(c, f, 150, 50, .03, 7.36); o.append((share(W, WH[5], 3, p, OLD)["help"], share(W, WH[5], 3, p, OLD, slope=10)["help"], round(p, 3)))
        for lab in sorted({r[0] for r in rows}):
            k = [r for r in rows if r[0] != lab]; c = fit(k, f); p = push(c, f, 150, 50, .03, 7.36); print(f"  {name} {f}: without all of {lab:16s} push {p:.2f}, help {share(W, WH[5], 3, p, OLD)['help']} / {share(W, WH[5], 3, p, OLD, slope=10)['help']}")
        a = np.array(o); print(f"{name} {f}: push {a[:, 2].min()} to {a[:, 2].max()}, help {a[:, 0].min()} to {a[:, 0].max()} / {a[:, 1].min()} to {a[:, 1].max()}"); out[f"leave one out {name} {f}"] = a.tolist()
    print("\n6. ONE SLOPE FOR ALL CROSSINGS, new log rule: does not get over / needs help, of 100"); S = (0, 5, 10, 15, 20, 25, 30)
    print(" " * 26 + "  ".join(f"{s:>7d}" for s in S))
    for w in WH:
        q = [share(ONE, w, 3, P[w][2], OLD, slope=s) for s in S]; print(f"{w:26s}" + "  ".join(f"{x['stopped by the warning']:3.0f}/{x['help']:3.0f}" for x in q)); out[f"slope {w}"] = [(x["stopped by the warning"], x["help"]) for x in q]
    print("\n7. ONE GUESS AT A TIME, big and wide with low ribs, 3 kg, new log rule, spread 6 / 10 degrees")
    for n, k in (("as it is", {}), ("sand a third worse", dict(soft=1.33)), ("sand twice as bad", dict(soft=2.)), ("0.3 m/s", dict(v=.3))): print(f"{n:22s}", [share(W, WH[5], 3, P[WH[5]][2], OLD, slope=s, **k)["help"] for s in (6, 10)])
    keep = dict(W.DIG); W.DIG[.03] = (keep[.03][0] * 3, keep[.03][1]); print(f"{'digs 3 times as fast':22s}", [share(W, WH[5], 3, P[WH[5]][2], OLD, slope=s)["help"] for s in (6, 10)]); W.DIG.update(keep)
    json.dump(out, open(os.path.join(H, "wheels_first.json"), "w"), indent=0)
