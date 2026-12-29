"""Are the numbers the same in analyse.py, in results.py and on the phone page? All pulls here are INVENTED (dice).
   python3 test_results.py        needs matplotlib, node, and playwright for the page. About half a minute."""
import csv, json, math, os, random, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
import garden_analyse as A, build, results as R
HEAD = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n"
NODE = """const c=require('./core.js'),fs=require('fs'),[P,T]=JSON.parse(fs.readFileSync(0));const o=T.map(t=>{try{const r=c.read(t);return{report:c.report(r.pulls,P,r.invented,r.ended),up:c.upLine(r.pulls),models:c.soilsOf(r.pulls.filter(p=>['out','limit'].includes(p.end))).flatMap(s=>[null,...c.PAIRS].map(q=>c.model(r.pulls,P,r.invented,s,q||undefined,r.ended)))}}catch(e){return{error:e.message}}});console.log(JSON.stringify(o))"""
def dice(seed):
    r = random.Random(seed); L = [HEAD.strip()]; full = seed % 2 == 0      # every second table is a whole test: twelve rounds or more, nearly nothing spoiled
    for s in r.sample(list(A.SOILS), r.choice((1, 1, 2))):
        if r.random() < .3: L.append(f"# ended: {s}")
        few = r.choice((2, 5, len(A.ALL)))
        for i in [*range(1, r.choice((12, 13, 14) if full else (1, 3, 4, 5, 6, 11, 12, 13)) + 1), *(range(41, 49) if seed % 4 == 0 else ())]:
            for n in r.sample(list(A.ALL), len(A.ALL) if full and seed % 6 else few):
                kg = round(math.exp(r.gauss(1, .7)), r.choice((0, 1, 2, 3))) or .1; e = r.choices(A.ENDS, (160, 4, .2, .2) if full else (12, 1, 1, 1))[0]; kg = min(kg, 20); t = f"{kg:g}"
                if r.random() < .1: t = '"' + t.replace(".", ",") + '"'
                L.append(f"{s},{i},{n},{t if e in ('out', 'limit') else ''},{r.choice(('0', '1.5', '2.125', '')) if e == 'limit' else r.choice(('0', '1.5', '2.125', '3.375')) if e == 'out' else ''},{e},{r.choice(('', 'windy', '" a, b"', 'invented' if seed % 3 == 0 else ''))}")
    return "\n".join(L) + "\n"
BAD = ["moon,1,plate,2,,out,", "dug bed,1,spoon,2,,out,", "dug bed,1,plate,200,,out,", "dug bed,1,plate,2,,maybe,", "dug bed,x,plate,2,,out,", "dug bed,1,plate,,,out,", "dug bed,1,thick stick,0,,out,", "dug bed,1,flat plough,1,,out,", "dug bed,1,plate,2,,out,\ndug bed,1,plate,3,,out,", "dug bed,1,plate,2x,,out,"]
def python(t, d):
    f = os.path.join(d, "t.csv"); open(f, "w").write(t)
    try: p, inv = A.read(f); e = A.ended(f)
    except ValueError as e: return dict(error=str(e))
    return dict(report=A.report(p, R.P, inv, e), up=R.up_line(p), models=[R.model(p, inv, s, q, e) for s in A.SOILS if any(x["soil"] == s and R.good(x) for x in p) for q in (None, *A.PAIRS)])
def node(T): return json.loads(subprocess.run(["node", "-e", NODE], cwd=H, input=json.dumps([R.P, T]), capture_output=True, text=True, check=True).stdout)
def no_tendency(N, T):
    """before 12 rounds, 8 of them whole, in a ground nobody says anything that shows a tendency, in both programs (they are the same text): no kg, no ratio, no range"""
    seen = {"go on": 0, "ended": 0, "whole": 0}
    for n, t in zip(N, T):
        if "report" not in n: continue
        for q in re.split(r"\n\n?(?=(?:%s)\n)" % "|".join(s.upper() for s in A.SOILS), "\n" + n["report"])[1:]:
            wait = re.search(r"^  (\d+) of 12 rounds, go on, the answer comes after round 12\.", q, re.M) or re.search(r"^  Ended after (\d+) of 12: no answer, (\d+) rounds? kept\.", q, re.M)
            if not wait: seen["whole"] += 1; continue
            assert int(wait[1]) < 12 and not re.search(r"middle \d| kg|times|range|WRONG|Predicted|higher|lower|helps", q), q; seen["ended" if "Ended" in wait[0] else "go on"] += 1
    assert min(seen.values()) > 20, seen; return seen
def main():
    T = [dice(i) for i in range(400)] + [HEAD + b for b in BAD] + [open(os.path.join(H, "..", "tests", "INVENTED_pulls.csv")).read()]
    with tempfile.TemporaryDirectory() as d:
        J, N = node(T), [python(t, d) for t in T]; N = json.loads(json.dumps(N))
        for i, (a, b) in enumerate(zip(J, N)): assert a == b, (i, a, b)
        two = [sum("rounds from 41 on are not used" in x.get("report", "") for x in N), sum(" from 41 on" not in x.get("report", " from 41 on") and "41," in t for x, t in zip(N, T))]; assert min(two) >= 1, two; E = sum("error" in x for x in N); assert E >= len(BAD); m = [x for n in N if "models" in n for x in n["models"]]; assert any(x["ratio"] for x in m) and any(not x["ratio"] for x in m)
        for x in m: assert all((r["middle"] is None) == (r["pulls"] < 5) for r in x["rows"]) and (x["ratio"] is None or x["rounds"] >= 5) and (not x["early"] or x["ratio"] is None and not x["rows"] and "answer" in x["line"])
        no_tendency(N, T)
        assert all(any(r["piece"] == n and r["middle"] for x in m for r in x["rows"]) for n in A.ALL)
        assert any("middle pulls were" in x["sentences"][0] for x in m) and any("no piece has" in x["sentences"][0] for x in m)
        assert open(os.path.join(H, "ENTER_PULLS.html"), encoding="utf-8").read() == build.page() and json.load(open(os.path.join(H, "pieces.json"))) == build.settings(), "the page is old: run build.py first"
        print(f"{len(T)} invented tables, {len(m)} pictures' numbers, {E} refused tables: page and python say the same, word for word")
        r = random.Random(4); K = [[round(5 * math.exp(g + r.gauss(0, .2)), 2), round(4.8 * math.exp(g + r.gauss(0, .2)), 2)] for g in [r.gauss(0, .15) for _ in range(12)]]; out = sys.argv[1] if len(sys.argv) > 1 else d; json.dump(K, open(os.path.join(out, "typed.json"), "w"))
        if subprocess.run(["node", "-e", "require('playwright').chromium.launch().then(b=>b.close())"], cwd=H, capture_output=True, timeout=90).returncode:
            print("analyse.py and the page's program say the same. The page in a browser: can not run here (needs Node with Playwright and its browser)"); return
        b = subprocess.run(["node", "browser_test.js", out], cwd=H, capture_output=True, text=True); print(b.stdout.strip()); assert b.returncode == 0, b.stderr[-1500:]; f = os.path.join(out, "INVENTED_page.csv"); p, inv = A.read(f); G = json.load(open(os.path.join(out, "page.json"))); M = R.model(p, inv, "settled soil")
        assert inv and [q["kg"] for q in p] == [k for x in K for k in x] and G["sentences"] == M["sentences"] and G["report"] == A.report(p, R.P, inv) and G["chart"] == M["line"]
        q = subprocess.run([sys.executable, "results.py", f, "--up", os.path.join(out, "INVENTED_page_up.csv")], cwd=H, capture_output=True, text=True, check=True).stdout; assert all(s in q for s in G["sentences"]) and "INVENTED" in q and "3 of 3" in q
        sys.path.insert(0, os.path.join(H, "..", "..", "which_ground")); import sand_short as W; w = W.read(os.path.join(out, "INVENTED_sand_short.csv")); assert len(w) == 22 and [x['end_kg'] for x in w if x['piece'] == 'cart half speed'] == [4.5] and [round(x["kg"], 2) for x in w if x["piece"] == "cart turned"] == [2, 2.1, .9, 2.3, 2.4, 2.5] and [round(x["kg"], 2) for x in W.read(os.path.join(out, "INVENTED_sand_no_push.csv")) if x["piece"] == "cart turned"][2] == .7 and len(W.read(os.path.join(out, "INVENTED_old_sand.csv"))) == 15 and [x["kg"] for x in w if x["piece"] == "one scoop"] == [5, 0, 5, 5, 5] and len(W.ratio(w, "cart locked", "cart free")[0]) == 1 and W.plan({k: {x["round"] for x in w if x["piece"] == k and int(x["round"]) < 7} for k in W.PIECES}) == ["cart turned"] and len(W.ratio(w, "one scoop", "cart locked")[0]) == 5
        try: A.read(os.path.join(out, "INVENTED_sand_short.csv")); assert False, "the garden program must refuse the sand table"
        except ValueError: pass
        sys.path.insert(0, os.path.join(H, "..", "first_numbers")); import from_phone as FP; S = FP.sort_files([os.path.join(out, "INVENTED_all.txt")]); assert S["level"]; got = [FP.run(q, u, os.path.join(d, k)) for k, q, u in (("a", S["level"], None), ("b", f, os.path.join(out, "INVENTED_page_up.csv")))]; assert got[0]["Q"] == got[1]["Q"] and got[0]["kind"] == got[1]["kind"], "the one file gives another answer than the table"
        from matplotlib.image import imread
        for z, (w, h, _) in R.SIZES.items():
            for n in (f"INVENTED_page_{z}.png",): i = imread(os.path.join(out, n)); assert i.shape[:2] == (h, w), (n, i.shape)
        print("table saved on the page, read by analyse.py and results.py: same numbers, same sentences, pictures in the right size\n" + M["line"] + " INVENTED")
if __name__ == "__main__": main()
