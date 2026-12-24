"""Makes today.html: one phone page, works offline, everything inside.   python3 make.py [--base URL OUT.html [--help-page LINK]]
Without --base the links to the sheets are relative (the file lies in the repository). With it they start with URL, for a copy that lies somewhere else.
Read by this program, never typed: names, minutes, grams and pictures of the prints, the numbers of the sheets in docs/student, the answers of the help page.
The sentences are in facts.py, each with the words of its paper; the program stops when a paper no longer says them. Only dates.json is typed."""
import ast, base64, glob, hashlib, io, json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); FP = "docs/next_version/faster_print/"; NOW = "kedge/pack_v39/print_now/ready"
sys.path[:0] = [H, os.path.join(H, "../fix_it")]
import facts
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
            if not os.path.exists(f"{R}/{p}"): bad.append(f"{x.get('t')}: no such paper: {p}")
            elif not build.find(p, q): bad.append(f"{x.get('t')}: {p} does not say: {q}")
    need(not bad, "\n".join(bad))

def shrink(im, size, q=66):
    im = im.convert("RGBA"); w = Image.new("RGBA", im.size, "white"); w.alpha_composite(im); im = w.convert("RGB")
    bb = ImageChops.difference(im, Image.new("RGB", im.size, "white")).point(lambda v: 255 if v > 14 else 0).getbbox()
    if bb: im = im.crop((max(0, bb[0] - 8), max(0, bb[1] - 8), min(im.width, bb[2] + 8), min(im.height, bb[3] + 8)))
    im.thumbnail((size, size), Image.LANCZOS); b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return ["data:image/webp;base64," + base64.b64encode(b.getvalue()).decode(), im.width, im.height]
def pic(f, size=520):
    d = open(f"{R}/{f}", "rb").read(); used[f] = hashlib.sha256(d).hexdigest()[:16]
    if f.endswith(".svg"):
        with tempfile.TemporaryDirectory() as t:
            js = "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:900,height:700}});await p.goto('file://'+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()"
            subprocess.run(["node", "-e", js, f"{R}/{f}", t + "/p.png"], check=True); return shrink(Image.open(t + "/p.png"), size)
    return shrink(Image.open(io.BytesIO(d)), size)

def sheet(k):
    """[words for the student, path]. The number comes from the folder, so a new order there changes the page"""
    if "/" in k: need(os.path.exists(f"{R}/{k}"), "no paper " + k); return ["The sheet", k]
    f = [x for x in sorted(glob.glob(f"{R}/docs/student/*/*")) if k in os.path.basename(x)]
    need(len(f) == 1, f"docs/student has {len(f)} sheets called {k}")
    n, name = re.match(r"(\d+)_(.*)\.\w+$", os.path.basename(f[0])).groups(); e = os.path.basename(os.path.dirname(f[0])).split("_")[0]
    return [f"Envelope {e}, sheet {int(n)}: {name.replace('_', ' ')}", os.path.relpath(f[0], R)]

def prints():
    P = json.load(open(f"{R}/{FP}print_these_next/list.json"))["plates"]
    src = ast.parse(open(f"{R}/{FP}print_these_next.py", encoding="utf-8").read())           # the words of the print page, read without running that program
    L = next(n.value for n in src.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "L"); W = {}
    for e in L.elts:
        c = [x.value if isinstance(x, ast.Constant) else None for x in e.elts]; W[c[0]] = c
    num = "zero one two three four five six seven eight nine ten eleven twelve".split(); o = []
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdfimages", "-png", f"{R}/{FP}PRINT_THESE_NEXT.pdf", t + "/i"], check=True); I = sorted(glob.glob(t + "/i-*.png"))
        need(len(I) == len(P) + 1, f"PRINT_THESE_NEXT.pdf has {len(I)} pictures for {len(P)} prints"); used[FP + "PRINT_THESE_NEXT.pdf"] = hashlib.sha256(open(f"{R}/{FP}PRINT_THESE_NEXT.pdf", "rb").read()).hexdigest()[:16]
        for i, p in enumerate(P):
            k = re.sub(r"^\d+[ab]?_|\.3mf$", "", p["file"]); need(k in W, f"no words for the print {k}"); w = W[k]
            t_, say = (x.format(n=num[p["parts"]], both="", bearing="") if x else "" for x in (w[3], w[5])); say = say.replace(" Both files together .", "")
            need(re.sub(r"\s", "", t_[1:]) in re.sub(r"\s", "", subprocess.run(["pdftotext", "-raw", f"{R}/{FP}PRINT_THESE_NEXT.pdf", "-"], capture_output=True, text=True).stdout), f"the print page does not know: {t_}")
            why = p["folder"].split("/")[-1].replace("_", " ")
            o.append(dict(id=k, tag=p["tag"], file=p["file"], path=FP + "print_these_next/" + (p["folder"] + "/" if p["folder"] else "") + p["file"], t=t_[0].upper() + t_[1:], say=say, min=p["minutes"], g=round(p["grams"]), pl={"PLA": "normal plastic (PLA)", "TPU": "soft plastic (TPU)"}.get(p["plastic"], "black plastic, dried first"),
                          wait=why[:1].upper() + why[1:], pic=shrink(Image.open(I[i + 1]), 300, 62)))
    return o

def shapes(f):
    import zipfile
    z = zipfile.ZipFile(f); return sum((re.findall(r"<vertex ", z.read(n).decode()) for n in z.namelist() if n.endswith(".model")), [])
def dart_prints():
    """the dart team's folder print_now holds nothing that the print list does not know"""
    known = {"round11_dummy_cell_alone_PLA.3mf", "round11_key_PLA.3mf", "round11_soft_parts_TPU.3mf", "round11_try_today_hard_pieces_PLA.3mf", "round11_try_today_soft_pieces_TPU.3mf"}          # key and soft parts are inside prints 6, 7 and 8
    new = {os.path.basename(f) for f in glob.glob(f"{R}/{NOW}/*.3mf")} - known; need(not new, f"new in {NOW}, not on the page yet: {sorted(new)}")
    P = {re.sub(r"^\d+[ab]?_|\.3mf$", "", p["file"]): p["file"] for p in json.load(open(f"{R}/{FP}print_these_next/list.json"))["plates"]}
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
    import tree_g as t; N = t.N; F = {f[1] for f in t.FAULTS}; red = {n["go"]: i for i, n in N.items() if n["k"] == "s"}; menu = {x["go"]: i for i, n in N.items() if n["k"] == "m" for x in n["items"]}; o, q, E = {}, [], []
    for i, w in facts.DANGER + facts.BROKE:
        need(i in N and i in F, f"the help page has no fault {i}"); via = red[menu[i]] if N[i].get("risk") else None; E.append(dict(go=i, t=w, via=via, d=(i, w) in facts.DANGER)); q.append(i)
        if via: o[via] = dict(k="s", t=N[via]["t"], do=N[via]["do"], btn=N[via]["btn"])
    while q:
        i = q.pop(); n = N[i]
        if i in o or i in CUT: continue
        need(n["k"] in "qe", f"help page {i} is a {n['k']}: put it into CUT"); o[i] = {k: n[k] for k in ("k", "q", "t", "look", "do", "yes", "no", "dk", "still", "kind", "ol", "sl") if n.get(k)}
        if n.get("m"): o[i]["look"] = ["The big help page shows how to measure this."]
        q += [n[a] for a in ("yes", "no", "dk", "still") if n.get(a)]
    return dict(first=E, nodes=o)

def build_page(pictures=True):
    global pic, shrink
    keep = pic, shrink
    if not pictures: pic = lambda f, size=0: used.setdefault(f, hashlib.sha256(open(f"{R}/{f}", "rb").read()).hexdigest()[:16]) and ["", 1, 1]; shrink = lambda *a, **k: ["", 1, 1]
    try:
        check([facts.DRILL, *facts.DOORS, *facts.TASKS, *facts.NOT_YET, dict(t="outside", src=facts.OUTSIDE)]); old = dart_prints()
        D = json.load(open(H + "/dates.json"))["dates"]; film = open(f"{R}/docs/report/FILMING_PLAN_2.md", encoding="utf-8").read()
        for d in D: need(not d["paper"] or d["paper"] in film, f"FILMING_PLAN_2.md does not say: {d['paper']}")
        P = prints(); [p.update(newest(p)) for p in P if p["id"] in old]; ids = {p["id"] for p in P}; X = []
        for x in [facts.DRILL, *facts.TASKS]:
            y = {k: v for k, v in x.items() if k not in ("src", "sheet", "sheet2", "pic")}
            y["needs"] = [n if n[0] == "t" else "p:" + next((i for i in ids if n[2:] in i), "") for n in x.get("needs", [])]; need("p:" not in y["needs"], f"{x['t']}: its print is gone")
            y["sheets"] = [sheet(x[k]) for k in ("sheet", "sheet2") if x.get(k)]
            if x.get("pic"): y["pic"] = pic(x["pic"])
            X.append(y)
        return dict(drill=X[0], tasks=X[1:], doors=[{k: v for k, v in d.items() if k != "src"} for d in facts.DOORS], prints=P, wait=[{k: v for k, v in n.items() if k != "src"} for n in facts.NOT_YET],
                    dates=[{k: v for k, v in d.items() if k != "paper"} for d in D], help=help_(), how="base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf", helppage="docs/build/fix_it/fix_it.html", used=dict(sorted(used.items())))
    finally: pic, shrink = keep

def main():
    base, out = (sys.argv[2].rstrip("/") + "/", sys.argv[3]) if "--base" in sys.argv else ("../../../", H + "/today.html")
    d = build_page(); d["made"] = subprocess.run(["git", "-C", R, "log", "-1", "--format=%cI"], capture_output=True, text=True, check=True).stdout.strip(); d["base"] = base
    if "--help-page" in sys.argv: d["helppage"] = sys.argv[sys.argv.index("--help-page") + 1]   # the help page online: on GitHub a phone shows only its source text
    t = open(H + "/template.html", encoding="utf-8").read(); need(t.count("/*DATA*/") == 1, "template.html without /*DATA*/")
    note = H + "/../../../scripts/copy_note.html"; need(not os.path.exists(note) or open(note, encoding="utf-8").read().strip() in t, "template.html: take the sentence of scripts/copy_note.html again")
    t = t.replace("/*DATA*/", json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")); open(out, "w", encoding="utf-8").write(t)
    print(f"{len(d['tasks']) + 1} things to do, {len(d['prints'])} prints, {len(d['wait'])} not yet, {len(d['help']['first'])} faults with {len(d['help']['nodes'])} pages, {len(t.encode()) / 1e6:.2f} MB: {out}"); need(len(t.encode()) < 1.5e6, "over 1.5 MB")
if __name__ == "__main__": main()
