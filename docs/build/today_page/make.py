"""Makes today.html: one phone page, works offline, everything inside.   python3 make.py [--base URL OUT.html [--help-page LINK] [--pull-page LINK] [--measure-page LINK]]
Without --base the links to the sheets are relative (the file lies in the repository). With it they start with URL, for a copy that lies somewhere else.
Read by this program, never typed: names, minutes, grams and pictures of the prints, the numbers of the sheets in docs/student, the answers of the help page.
The sentences are in facts.py, each with the words of its paper; the program stops when a paper no longer says them. Only dates.json is typed."""
import ast, base64, datetime, glob, hashlib, io, json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); FP = "docs/next_version/faster_print/"; NOW = "kedge/pack_v39/print_now/ready"
sys.path[:0] = [H, os.path.join(H, "../fix_it"), os.path.join(H, "..")]
import facts
import make_student_set as MS
CUT = ("gbt", "m_fit", "fit_ask")           # here the short help ends and the big help page goes on
used = {}                                   # every picture file and its fingerprint, for the test

def need(ok, why):
    if not ok: raise SystemExit("STOP: " + why)

def check(X):
    import build
    bad = []
    for x in X:
        for p, q in x["src"]:
            build.F[p] = p
            if not p.startswith("git:") and not os.path.exists(f"{R}/{p}"): bad.append(f"{x.get('t')}: no such paper: {p}")
            elif not build.find(p, q): bad.append(f"{x.get('t')}: {p} does not say: {q}")
    need(not bad, "\n".join(bad))

def shrink(im, size, q=58, high=0):
    im = im.convert("RGBA"); w = Image.new("RGBA", im.size, "white"); w.alpha_composite(im); im = w.convert("RGB")
    bb = ImageChops.difference(im, Image.new("RGB", im.size, "white")).point(lambda v: 255 if v > 14 else 0).getbbox()
    if bb: im = im.crop((max(0, bb[0] - 8), max(0, bb[1] - 8), min(im.width, bb[2] + 8), min(im.height, bb[3] + 8)))
    im.thumbnail((size, high or size), Image.LANCZOS); b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return ["data:image/webp;base64," + base64.b64encode(b.getvalue()).decode(), im.width, im.height]
def pic(f, size=520, high=0):
    d = open(f"{R}/{f}", "rb").read(); used[f] = hashlib.sha256(d).hexdigest()[:16]
    if f.endswith(".svg"):
        c = f"{H}/svg_{os.path.basename(f)[:-4]}_{used[f][:8]}.png"          # drawn once by the browser and kept: GitHub's quick test has no browser. Another drawing has another name
        if not os.path.exists(c):
            js = "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:900,height:700}});await p.goto('file://'+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()"
            for o in glob.glob(f"{H}/svg_{os.path.basename(f)[:-4]}_*.png"): os.remove(o)
            subprocess.run(["node", "-e", js, f"{R}/{f}", c], check=True)
        return shrink(Image.open(c), size, high=high)
    return shrink(Image.open(io.BytesIO(d)), size, high=high)

short = lambda w: re.sub(r"(file \d+[a-c]?)_\w+", r"\1", w)          # the number is enough, the name stands beside it
def sheet(k):
    """[words for the student, path]. The number comes from the folder, so a new order there changes the page"""
    if "/" in k: need(os.path.exists(f"{R}/{k}"), "no paper " + k); return [facts.NAMES[k], k]
    A = [f[0].lstrip("+") for q in MS.SETS for f in q["files"]]; w = k if k in A else next(iter([a for a in A if k in a] if sum(k in a for a in A) == 1 else []), None); need(w, f"no sheet, or more than one, is called {k}")
    name = w.replace("_", " ")
    p = MS.place(w); need(os.path.exists(f"{R}/{p[1].split('#')[0]}"), f"{k}: no file {p[1]}"); return [f"{name} ({short(p[0])})", p[1]]          # also for a sheet that left the folder: the zip, or a page of the thin folder

def prints():
    P = json.load(open(f"{R}/{FP}print_these_next/list.json"))["plates"]
    src = ast.parse(open(f"{R}/{FP}print_these_next.py", encoding="utf-8").read())           # the words of the print page, read without running that program
    L = next(n.value for n in src.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "L"); W = {}
    for e in L.elts:
        c = [x.value if isinstance(x, ast.Constant) else None for x in e.elts]; W[c[0]] = c
    num = "zero one two three four five six seven eight nine ten eleven twelve".split(); o = []
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdfimages", "-png", f"{R}/{FP}PRINT_THESE_NEXT.pdf", t + "/i"], check=True); I = sorted(glob.glob(t + "/i-*.png"))
        need(len(I) == len(P), f"PRINT_THESE_NEXT.pdf has {len(I)} pictures for {len(P)} prints"); used[FP + "PRINT_THESE_NEXT.pdf"] = hashlib.sha256(open(f"{R}/{FP}PRINT_THESE_NEXT.pdf", "rb").read()).hexdigest()[:16]
        for i, p in enumerate(P):
            k = re.sub(r"^\d+[a-e]?_|\.3mf$", "", p["file"]); need(k in W, f"no words for the print {k}"); w = W[k]
            t_, say = (x.format(n=num[p["parts"]], both="", bearing="") if x else "" for x in (w[3], w[5])); say = say.replace(" Both files together .", "")
            need(re.sub(r"\s", "", t_[1:]) in re.sub(r"\s", "", subprocess.run(["pdftotext", "-raw", f"{R}/{FP}PRINT_THESE_NEXT.pdf", "-"], capture_output=True, text=True).stdout), f"the print page does not know: {t_}")
            why = " ".join(p["folder"].split("/")[1:] or [p["folder"]]).replace("_", " ")
            o.append(dict(id=k, tag=p["tag"], file=p["file"], path=FP + "print_these_next/" + (p["folder"] + "/" if p["folder"] else "") + p["file"], t=t_[0].upper() + t_[1:], say=say, min=p["minutes"], g=round(p["grams"]), pl={"PLA": "normal plastic (PLA)", "TPU": "soft plastic (TPU)"}.get(p["plastic"], "black plastic, dried first"),
                          wait=(w[4].format(bearing=10) if w[4] and "police" in w[4] else why[:1].upper() + why[1:]).replace("after the police have answered", "after a yes from the police"), dir=p["folder"], pic=shrink(Image.open(I[i]), 300, 52)))
    return o

def shapes(f):
    import zipfile
    z = zipfile.ZipFile(f); return sum((re.findall(r"<vertex ", z.read(n).decode()) for n in z.namelist() if n.endswith(".model")), [])
def dart_prints():
    """the dart team's folder print_now holds nothing that the print list does not know"""
    known = {"round11_dummy_cell_alone_PLA.3mf", "round11_key_PLA.3mf", "round11_soft_parts_TPU.3mf", "round11_try_today_hard_pieces_PLA.3mf", "round11_try_today_soft_pieces_TPU.3mf"}          # key and soft parts are inside prints 6, 7 and 8
    new = {os.path.basename(f) for f in glob.glob(f"{R}/{NOW}/*.3mf")} - known; need(not new, f"new in {NOW}, not on the page yet: {sorted(new)}")
    P = {re.sub(r"^\d+[a-e]?_|\.3mf$", "", p["file"]): os.path.join(p["folder"], p["file"]) for p in json.load(open(f"{R}/{FP}print_these_next/list.json"))["plates"]}
    old = []
    for a, b in (("small_dart_plate_hard", "round11_try_today_hard_pieces_PLA"), ("small_dart_plate_soft", "round11_try_today_soft_pieces_TPU")):
        if len(shapes(f"{R}/{FP}print_these_next/{P[a]}")) != len(shapes(f"{R}/{NOW}/{b}.3mf")): old.append(a)
    return old          # these files of the print list have other pieces than the dart team's newest: the page says so

def newest(p):
    """the dart team's newer file in place of the one in the print list, with the minutes and grams of its own sheet"""
    k = ("PLA", "hard_pieces_PLA") if "hard" in p["id"] else ("TPU", "soft_pieces_TPU"); t = " ".join(subprocess.run(["pdftotext", "-raw", f"{R}/{os.path.dirname(NOW)}/TRY_TODAY_small_plate.pdf", "-"], capture_output=True, text=True, check=True).stdout.split())
    m = re.search(rf"\({k[0]}, (?:about )?(\d+) minutes, (\d+) g\)", t); need(m, "TRY_TODAY_small_plate.pdf: no time for " + k[1])
    return dict(path=f"{NOW}/round11_try_today_{k[1]}.3mf", file=f"round11_try_today_{k[1]}.3mf", min=int(m[1]), g=int(m[2]), newer=1)

def help_():
    import tree_m as t; N = t.N; F = {f[1] for f in t.FAULTS}; red = {n["go"]: i for i, n in N.items() if n["k"] == "s"}; menu = {}; o, q, E = {}, [], []
    for i, n in N.items():                                          # a danger is reached through the red page of its own menu
        if n["k"] == "m":
            for x in n["items"]:
                if i in red or x["go"] not in menu: menu[x["go"]] = i
    MORE = sorted({b for c in facts.CARDS.values() for b in c.get("broke", [])} - {b for b, _ in facts.DANGER + facts.BROKE}); names = {g: a for a, g, _ in t.FAULTS}; allow = {i for i in [*MORE, *(b for b, _ in facts.BROKE)] if N[i]["k"] == "m"}
    for i, w in facts.DANGER + facts.BROKE + [(i, names.get(i) or N[i]["t"]) for i in MORE]:
        need(i in N and (i in F or i in allow), f"the help page has no fault {i}"); via = red.get(i) if i in allow else red[menu[i]] if N[i].get("risk") else None
        E.append(dict(go=i, t=w, via=via, d=(i, w) in facts.DANGER, own=i in MORE)); q.append(i)
        if via: o[via] = dict(k="s", t=N[via]["t"], do=N[via]["do"], btn=N[via]["btn"])
    while q:
        i = q.pop(); n = N[i]
        if i in o or i in CUT or n["k"] in "ms" and i not in allow: continue            # not here: the big help page goes on
        if n["k"] == "m": o[i] = dict(k="m", t=n["t"], items=[[x["t"], x["go"]] for x in n["items"]]); q += [x["go"] for x in n["items"]]; continue
        o[i] = {k: n[k] for k in ("k", "q", "t", "look", "do", "yes", "no", "dk", "still", "kind", "ol", "sl") if n.get(k)}
        if n.get("m"): o[i]["look"] = ["The big help page shows how to measure this."]
        q += [n[a] for a in ("yes", "no", "dk", "still") if n.get(a)]
    return dict(first=E, nodes=o)

def news():
    N = json.load(open(H + "/news.json", encoding="utf-8"))["news"]; now = datetime.datetime.now(datetime.timezone.utc)
    for n in N: need(len(n["t"]) <= 90 and n["t"].count(".") <= 2, "news.json: one short sentence: " + n["t"]); need(datetime.datetime.fromisoformat(n["at"]) <= now + datetime.timedelta(hours=3), "news.json: from the future: " + n["t"])
    N.sort(key=lambda n: datetime.datetime.fromisoformat(n["at"]), reverse=True); return [dict(at=n["at"], t=n["t"], link=sheet(n["link"]) if n["link"] else None) for n in N[:3]]

def fill(o):
    """@(Name) in a sentence = where that sheet lies, folder and file as on the disk. Asked from make_student_set.py, so a new number there changes the page"""
    if isinstance(o, str): return re.sub(r"@\((\w+)\)", lambda m: short(MS.place(m[1])[0]), o)
    return {k: fill(v) for k, v in o.items()} if isinstance(o, dict) else [fill(v) for v in o] if isinstance(o, list) else tuple(fill(v) for v in o) if isinstance(o, tuple) else o

def build_page(pictures=True): return fill(_page(pictures))

def _page(pictures=True):
    global pic, shrink
    keep = pic, shrink
    if not pictures: pic = lambda f, size=0, high=0: used.setdefault(f, hashlib.sha256(open(f"{R}/{f}", "rb").read()).hexdigest()[:16]) and ["", 1, 1]; shrink = lambda *a, **k: ["", 1, 1]
    try:
        C = facts.CARDS; need({x["id"] for x in [facts.DRILL, *facts.TASKS]} == set(C), "facts.CARDS and the jobs are not the same"); need(all(c.get(k) for c in C.values() for k in ("take", "stop", "put")), "a job without take, stop or put"); need(set(facts.LINE) == set(C), "facts.LINE and the jobs are not the same")
        check([dict(t=k, src=c["src"]) for k, c in C.items()] + [dict(t="chat", src=facts.CHAT[1]), dict(t="out", src=facts.OUT[1]), dict(t="am", src=facts.AM[1]), dict(t="the one line", src=facts.LINE_SRC), dict(t="cart", src=facts.CART_SRC), dict(t="first", src=facts.FIRST[1]), dict(t="late", src=facts.LATE[1]), dict(t="roll", src=facts.ROLL[1]), dict(t="send", src=facts.FIN_SEND[1]), *(dict(t="finished " + k, src=n["src"]) for k, n in facts.FIN.items()), *(dict(t=f"answer {k} {x['t'] if 't' in x else ''}", src=x["src"]) for k, n in facts.ASK.items() for x in [n, *n["a"]]), dict(t="only ribs", src=facts.RIBS["src"]), dict(t="after a no", src=facts.NO["src"]), dict(t="how to print", src=facts.PRINTHOW[1]), dict(t="plans", src=facts.PLANS[1]), dict(t="water", src=facts.WATER[1]), dict(t="no plans", src=facts.NOPLANS[1]), dict(t="kilos", src=facts.KILOS[1]), dict(t="films", src=facts.FILMS[1]), dict(t="sunday", src=facts.SUNDAY[1]), dict(t="spares", src=facts.SPARES["src"])]); check([facts.DRILL, *facts.DOORS, *facts.TASKS, *facts.NOT_YET, dict(t="outside", src=facts.OUTSIDE)]); old = dart_prints()
        J = json.load(open(H + "/dates.json")); D = J["dates"]; check([dict(t=p["job"], src=[(dict(thin=facts.TH, diamond=facts.OD)[p["paper"]], p["q"])]) for p in J["plan"] if p["paper"]]); need({p["job"] for p in J["plan"]} <= set(C), "dates.json plans a job that is not there"); film = open(f"{R}/docs/report/FILMING_PLAN_2.md", encoding="utf-8").read()
        for d in D: need(not d["paper"] or d["paper"] in film, f"FILMING_PLAN_2.md does not say: {d['paper']}")
        P = prints(); Z = set(subprocess.run(["unzip", "-Z1", f"{R}/{FP}First_week.zip"], capture_output=True, text=True, check=True).stdout.split("\n")); [p.update(first=1) for p in P if any(z.endswith("/" + p["file"]) for z in Z)]; need({c["id"] for c in facts.CART} <= {p["id"] for p in P}, "a print of the sand days is gone from the print list"); need({p["id"] for p in P if "sand" in (p["wait"] or "")} <= {c["id"] for c in facts.CART}, "a new print for the sand days: say in facts.CART when it is due"); [p.update(newest(p)) for p in P if p["id"] in old]; ids = {p["id"] for p in P}; X = []
        for x in [facts.DRILL, *facts.TASKS]:
            y = {k: v for k, v in {**C[x["id"]], **x}.items() if k not in ("src", "sheet", "sheet2", "sheet3", "pic")}
            y["needs"] = [n if n[0] == "t" else "p:" + next((i for i in ids if n[2:] in i), "") for n in x.get("needs", [])]; need("p:" not in y["needs"], f"{x['t']}: its print is gone")
            l = facts.LINE[x["id"]]; y["stop1"], y["put1"] = l[:2]; y["sheets"] = [[f"Thin folder, page {l[2]}", f"{facts.FOLDER}#page={l[2]}"]] * bool(l[2]) + ([["The page Only Diamond", facts.OD]] if x["id"] == "sand2" else []) + [sheet(x[k]) for k in ("sheet3", "sheet", "sheet2") if x.get(k)]; y["sheets"] = [q for n, q in enumerate(y["sheets"]) if q[1] not in [z[1] for z in y["sheets"][:n]]]
            if x.get("pic"): y["pic"] = pic(x["pic"], high=320)          # the page shows a job picture at most 150 high: twice that is sharp on a phone, more is only weight
            X.append(y)
        return dict(drill=X[0], tasks=X[1:], doors=[{**{k: v for k, v in d.items() if k != "src"}, "plan": sheet(d["plan"])} for d in facts.DOORS], first=facts.FIRST[0], late=facts.LATE[0], askplans=facts.ASKPLANS, roll=facts.ROLL[0], chat=facts.CHAT[0], out=facts.OUT[0], am=facts.AM[0], spot=facts.SPOT, pages=dict(pull="docs/next_version/anchor_tests/results/ENTER_PULLS.html", measure="testkit/enter.html"), prints=P, wait=[{k: v for k, v in n.items() if k != "src"} for n in facts.NOT_YET],
                    dates=[{k: v for k, v in d.items() if k != "paper"} for d in D], plan=[{k: v for k, v in p.items() if k in ("job", "days", "way")} for p in J["plan"]], fin={k: {a: b for a, b in n.items() if a != "src"} for k, n in facts.FIN.items()}, send=facts.FIN_SEND[0], ask={k: dict(q=n["q"], look=n["look"], a=[{a: b for a, b in x.items() if a != "src"} for x in n["a"]]) for k, n in facts.ASK.items()}, printhow=facts.PRINTHOW[0], plans=facts.PLANS[0], water=facts.WATER[0], shallow=facts.NOPLANS[0], kilos=facts.KILOS[0], films=facts.FILMS[0], sunday=facts.SUNDAY[0], toodry=facts.TOODRY, spares={k: v for k, v in facts.SPARES.items() if k != "src"}, zips=[FP + "First_week.zip", FP + "Print_these_next.zip", FP + "Later.zip"], no={k: v for k, v in facts.NO.items() if k != "src"}, ribs={k: v for k, v in facts.RIBS.items() if k != "src"}, cart=facts.CART, news=news(), help=help_(), how="base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf", helppage="docs/build/fix_it/fix_it.html", used=dict(sorted(used.items())))
    finally: pic, shrink = keep

def with_remember(t):
    """the part for a phone that has forgotten everything: remember.js without its long comments"""
    need(t.count("/*REMEMBER*/") == 1, "template.html without /*REMEMBER*/"); return t.replace("/*REMEMBER*/", re.sub(r"(?ms)^/\*.*?\*/\n", "", open(H + "/remember.js", encoding="utf-8").read()).strip())

def main():
    base, out = (sys.argv[2].rstrip("/") + "/", sys.argv[3]) if "--base" in sys.argv else ("../../../", H + "/today.html")
    d = build_page(); d["made"] = subprocess.run(["git", "-C", R, "log", "-1", "--format=%cI"], capture_output=True, text=True, check=True).stdout.strip(); d["base"] = base
    if "--help-page" in sys.argv: d["helppage"] = sys.argv[sys.argv.index("--help-page") + 1]   # the help page online: on GitHub a phone shows only its source text
    # on GitHub a phone shows only the source text of a page: without a link the page is named, not linked
    for k in d["pages"]: d["pages"][k] = sys.argv[sys.argv.index(f"--{k}-page") + 1] if f"--{k}-page" in sys.argv else d["pages"][k] if base.startswith("..") else ""
    t = with_remember(open(H + "/template.html", encoding="utf-8").read()); need(t.count("/*DATA*/") == 1, "template.html without /*DATA*/")
    note = H + "/../../../scripts/copy_note.html"; need(not os.path.exists(note) or open(note, encoding="utf-8").read().strip() in t, "template.html: take the sentence of scripts/copy_note.html again")
    seen = {}          # the same picture on two jobs: once in the file, the second job names the first
    for x in d["tasks"]:
        if x.get("pic"): x["pic"] = [f"@{seen[x['pic'][0]]}" if x["pic"][0] in seen else x["pic"][0], *x["pic"][1:]]; seen.setdefault(x["pic"][0], x["id"])
    t = t.replace("/*DATA*/", json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")); open(out, "w", encoding="utf-8").write(t)
    print(f"{len(d['tasks']) + 1} things to do, {len(d['prints'])} prints, {len(d['wait'])} not yet, {len(d['help']['first'])} faults with {len(d['help']['nodes'])} pages, {len(t.encode()) / 1e6:.2f} MB: {out}"); need(len(t.encode()) < 4e5, "over 0.4 MB")
if __name__ == "__main__": main()
