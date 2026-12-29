"""paper.src.html + ../note/paper_numbers.json + new_numbers.json -> paper.html, and a check: calculated numbers are filled in from the sum, every other number must stand in a rules, source or result file. Stops if one does not. (It finds a number without a source, not a number in the wrong place: small ones like 5 stand everywhere.)  python build.py ; then node make.js
[[T:x_]] three sets "a, b and c"; [[T1:x_]] with one digit; [[R:x_]] three cells; [[r:x]] rounded; [[2:x]] two digits; [[AGREE]] largest difference to the second program."""
import csv, html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = {**json.load(open(H+"/../note/paper_numbers.json")), **json.load(open(H+"/new_numbers.json"))}; B = {r["set"]+r["case"]: float(r["saved"]) for r in csv.DictReader(open(H+"/../note/second_program.csv"))}; used = []
PAIR = {f"{c}{h} cm": f"high{h}_{c}" for c in "123" for h in (55, 28, 18, 11, 8)} | {c+n: k+c for c in "123" for n, k in (("18 cm, p .6", "base"), ("18 cm, p .6, 110 N", "hold110_"), ("18 cm, p .6, wheels still", "still_"), ("18 cm, p .6, no alarm", "noalarm_"))}
diff = {a: abs(B[a]-D[b]) for a, b in PAIR.items()}; M = lambda s, c: c if c in D else c+"_"+s; diff.update({"new "+r["case"]+" set "+r["set"]: abs(float(r["saved"])-D[M(r["set"], r["case"])]) for r in csv.DictReader(open(H+"/second_program.csv"))}); worst = max(diff.values()); print(f"second program: {len(diff)} values, largest difference {worst:.2f} ({max(diff, key=diff.get)}), mean {sum(diff.values())/len(diff):.2f}")
def fill(m):
    k, _, x = m[1].partition(":"); g = lambda c, n=0: f"{D[x+str(c)]:.{n}f}"
    if k == "AGREE": s = str(int(-(-worst//1)))
    elif k in ("T", "T1"): n = int(k == "T1"); s = f"{g(1, n)}, {g(2, n)} and {g(3, n)}"
    elif k == "R": s = "".join(f"<td class=n>{g(c, 2).replace('-', '&minus;')}</td>" for c in (1, 2, 3))
    else: s = f"{D[x]:.{2 if k == '2' else 0}f}"
    used.append(s); return "\x01"+s+"\x02"


src = open(H+"/paper.src.html").read(); t = re.sub(r"\[\[(.+?)\]\]", fill, src); open(H+"/paper.html", "w").write(t.replace("\x01", "").replace("\x02", ""))
body = t[t.index("<h1>"):t.index("<h2>Sources")]; own = html.unescape(re.sub(r"<[^>]+>", " ", re.sub("\x01.*?\x02", " ", body))); own = re.sub(r"\[\d(, \d)*\]|Table \d|Figure \d|Sets? \d( and \d)?|sets? \d( and \d)?|\(\d\)|(?m:^\s*\d\. )|<h2>\d\.", " ", own)
F = lambda p: open(H+"/../"+p).read()
FILES = {"system/RULES.md": F("system/RULES.md"), "INPUTS.md": F("INPUTS.md"), "system/chain.py": F("system/chain.py"), "why_back/WHY_BACK.md": F("why_back/WHY_BACK.md"), "note/why_lower.txt": F("note/why_lower.txt"), "note/paper_numbers.py": F("note/paper_numbers.py"), "note/sources.md": F("note/sources.md"), "note_2/sources.md": F("note_2/sources.md"), "note_2/RULES.md": F("note_2/RULES.md"), "note_2/new_numbers.txt": F("note_2/new_numbers.txt"), "note_2/climb.txt": F("note_2/climb.txt")}
bad = []
for m in re.finditer(r"(?<![\w.])\d+(?:[.,]\d+)*", own):
    n = m[0].replace(",", ""); where = [f for f, x in FILES.items() if re.search(rf"(?<![\d.]){re.escape(n)}(?![\d])", x.replace(",", "")) or re.search(rf"(?<![\d.]){re.escape(m[0])}(?!\d)", x)]; ctx = " ".join(own[max(0, m.start()-28):m.end()+22].split()); print(f"  {m[0]:>7s}  {', '.join(where[:3]) or '*** NOWHERE ***':60s} {ctx}"); bad += [m[0]]*(not where)
a = re.sub(r"<[^>]+>", " ", t[t.index('id="abstract">')+14:t.index("</div>", t.index('id="abstract">'))].replace("\x01", "").replace("\x02", "")); print("abstract:", len(a.replace("Abstract.", "").split()), "words;", len(used), "numbers filled in by the program; without a file:", bad); sys.exit(bool(bad) or worst > 2.5)          # largest: tippers at 8 cm in set 2, 10.0 against 12.1; not explained
