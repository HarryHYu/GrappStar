"""All numbers of WILL_AN_ANCHOR_HELP.html, read from where they stand in this repository. Nothing is typed here twice; a sentence that is gone stops the program.
Also the sum itself in Python (answer), so that a test can compare the page with it."""
import csv, importlib.util, inspect, json, math, os, re, sys
import numpy as np
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.abspath(H+"/../.."); ROOT = os.path.abspath(N+"/../.."); G = 9.81
def mod(name, path):
    old = sys.path[:]; sys.path.insert(0, os.path.dirname(path)); s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); sys.path[:] = old; return m
def says(f, pattern):
    t = re.sub(r"\s+", " ", open(f"{ROOT}/{f}", encoding="utf-8").read().replace("**", "")); m = re.search(pattern, t); assert m, f"{f} does not say it any more: {pattern}"; return [float(x) for x in m.groups()]
WF = mod("wheels_first", N+"/wheels_first/wheels_first.py"); SU = mod("wheel_sums", N+"/wheels_first/one_page/sums.py"); TREE = mod("tree", N+"/which_way/tree.py"); PULL = mod("ground_pull", N+"/which_ground/pull.py")
DIG = mod("dig", N+"/who_gets_stuck/point_of_no_return/src/dig.py"); WW = mod("which_wheel", ROOT+"/jetson_smart/smart_rover/sim/which_wheel.py")
P = {r["id"]: r for r in csv.DictReader(open(ROOT+"/docs/report/predictions/predictions.csv", encoding="utf-8"))}
def line(i, k=1.): r = P[i]; return [float(r["low"])/k, float(r["best"])/k if r["best"] else None, float(r["high"])/k]
def dart(gr):
    q = [P[f"DART-{gr}-{x}"] for x in ("kit", "there-A", "there-B") if f"DART-{gr}-{x}" in P]; b = [float(r["best"]) for r in q if r["best"]]
    return [min(float(r["low"]) for r in q)/G, float(np.median(b))/G if b else None, max(float(r["high"]) for r in q)/G]
def three(v): v = sorted(v); return [x/G for x in v]
FITS = [[f, *map(float, S[f])] for S in (SU.C, SU.LESS) for f in ("root", "log")]                     # as in the wheel calculator
sig = inspect.signature(TREE.world).parameters; M = {(r[0], r[1], r[2], r[3]): r[5] for r in WF.NEW}
stop3 = float(P["SCREW-hand-1500-long-pull"]["high"]); wet = np.load(N+"/which_way/places.npz")["wet"][:, 4+24+3*5+2]/G      # places.py, COL(68, 'hand')+2: dug bed, long point, by hand
says("docs/next_version/one_scoop/ONE_SCOOP.md", r"(?=Never on lawn or settled soil)")
D = dict(
    sand=WF.W.SAND if hasattr(WF.W, "SAND") else WW.SAND, fits=FITS, grip=list(WW.GRIP), brake=dict(dry=WW.GROUND["dry sand"][0], damp=WW.GROUND["damp sand"][0], bed=WW.GROUND["loose bed"][0]),
    ribs_measured=min(M["Tohoku 2012", 150, 100, 5]-M["Tohoku 2012", 150, 100, 0], M["Harbin 2013", 315, 165, 10]-M["Harbin 2013", 315, 165, 0]),
    drag=list(sig["drag"].default), own=list(sig["own"].default), roll=list(DIG.ROLL), dead=[[m, *v] for m, v in PULL.DEAD.items()],
    careful=says("docs/report/HOW_HARD_SOURCES.md", r"\| ([\d.]+) \(1 minus 40 %\)")[0],
    small=TREE.IN["top_screw"][0], winch=TREE.IN["screw_winch"][0]/G, launcher=says("docs/next_version/which_way/WHERE_THE_DART.md", r"everything on the rover ([\d.]+) kg")[0], hand=says("docs/safety/SMALL_TESTS_CARD.md", r"Sand, cart \| (\d+) kg")[0],
    none=[[int(k.split()[1]), v[3]] for k, v in json.load(open(N+"/which_way/one_rule.json")).items() if k.startswith("rover")],
    ways=dict(
        scoop=dict(dry=line("SAND-scoop"), damp=three(says("docs/next_version/scoop_checked/README.md", r"Damp sand \| [\d/ ]+N \| (\d+) / (\d+) / (\d+) N")), bed=three(says("docs/next_version/scoop_checked/README.md", r"Dug bed \| [\d/ ]+N \| (\d+) / (\d+) / (\d+) N")), settled=[0, 0, 0], lawn=[0, 0, 0]),
        screw=dict(dry=(lambda b, l, h: [l/G, b/G, h/G])(*says("docs/next_version/set_before/hold_checked/README.md", r"Dry sand stays hopeless: (\d+) N \((\d+) to (\d+)\)")), damp=(lambda h, l: [l/G, None, h/G])(*says("docs/next_version/set_before/KIT.md", r"damp sand (\d+) / (\d+)")),
                   bed=[min(stop3, float(x)) for x in np.percentile(wet, (10, 50, 90))], settled=line("SCREW-hand-1500-long-pull"), lawn=None),
        dart=dict(dry=dart("dry_sand"), damp=dart("damp_sand"), bed=dart("dug_bed"), settled=dart("settled_soil"), lawn=dart("hard_lawn")),
        stick=dict(dry=line("STICK-dry_sand", G), damp=line("STICK-damp_sand", G), bed=line("STICK-dug_bed", G), settled=line("STICK-settled_soil", G), lawn=line("STICK-hard_lawn", G))))
def rnd(x): return x if not isinstance(x, float) else round(x, 5)
def clean(x): return {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else [clean(v) for v in x] if isinstance(x, (list, tuple)) else rnd(float(x)) if isinstance(x, (float, np.floating)) else x
D = clean(D)
# ------------------------------------------------ the sum
def push(c, h, w, rib, kg):
    load = kg*G/(D["sand"]*w/1000*(h/1000)**2); q = .02/.07; s = c[2]+(c[3]-c[2])*q if rib else c[1]; return s-c[4]*(math.sqrt(load) if c[0] == "root" else math.log(load))
def on(ground, p, rib):
    """the wheel rule is for dry sand; in other loose ground the part that brakes changes (which_wheel.py)"""
    a = D["grip"]; A = a[1]+(a[2]-a[1])*.02/.07 if rib else a[0]; return A-(A-p)*D["brake"][ground]
def share(kg, k):
    t = D["dead"]; m = min(max(kg, t[0][0]), t[-1][0])
    for a, b in zip(t, t[1:]):
        if m <= b[0]: q = math.log(m/a[0])/math.log(b[0]/a[0]); return a[k+1]+q*(b[k+1]-a[k+1])
def answer(kg, n, h, w, rib, how, ground):
    loose = ground in D["brake"]; own = [max(0, on(ground, push(c, h, w, rib, kg/n), rib)) for c in D["fits"]] if loose else D["own"]; lo, hi = min(own), max(own); mid = (lo+hi)/2
    if how == "level": s = [0, max(0, D["roll"][1]-mid), max(0, D["roll"][2]-lo)]
    elif how == "half":
        v = []
        for i in range(50):
            o = lo+(hi-lo)*(i+.5)/50; f = max(D["drag"][0], o); v += [max(f+(D["drag"][1]-f)*(j+.5)/50-o, .001) for j in range(50)]
        v.sort(); s = [v[250], v[1250], v[2250]]
    else: s = None
    def need(top): return [(s[k] if s else share(kg+top, k))*(kg+top) for k in range(3)]
    out = dict(need=need(0), ways={})
    def judge(x, need_): return "none" if x is None else "yes" if x[0] >= need_[2] else "no" if x[2] < need_[0] or x[2] == 0 else "open"
    if not loose: r = None
    elif how == "belly": r = [0, 0, 0]
    elif rib: r = "have"
    else: g = [on(ground, push(c, h, w, True, kg/n), True)-on(ground, push(c, h, w, False, kg/n), False) for c in D["fits"]]; r = [min(D["ribs_measured"], *g)*kg, sorted(g)[1]*kg, max(g)*kg]
    def put(name, x, top, winch=None):
        q = need(top); y = [v if v is None else min(v, winch) for v in x] if winch and x else x      # RULES.md: strong enough = not more than the hold AND not more than the winch
        out["ways"][name] = dict(hold=x, use=y, need=q, says="have" if x == "have" else judge(y, q))
    put("friend", [D["hand"]]*3, 0); put("ribs", r, 0)
    for k in ("scoop", "screw", "stick"): put(k, D["ways"][k][ground], D["small"], D["winch"])
    put("dart", D["ways"]["dart"][ground], D["launcher"]); return out
if __name__ == "__main__": print(json.dumps(D, indent=1))
