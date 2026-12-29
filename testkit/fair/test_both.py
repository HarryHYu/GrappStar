"""Do analyse.py and analyse.html say the same? Plays made-up (SIMULATED) logs through both.   python test_both.py   (needs numpy, and node with playwright)"""
import os, sys, json, subprocess, tempfile
import numpy as np
import design
HERE = os.path.dirname(os.path.abspath(__file__))

def fake(seed, law):
    rng = np.random.default_rng(seed); n = 0; out = ["pull,evening,anchor,grams,note"]
    true = {k[0]: design.grams(v) for k, v in design.ANCHORS.items()} if law == "sum" else dict(A=40, B=40, C=40, D=40, H=5)
    for evening in (1, 2):
        for r in range(1, 7):
            for k in list(rng.permutation(list("ABCD"))) + (["H"] if r % 2 == 0 else []):
                n += 1; rows = design.ANCHORS[[x for x in design.ANCHORS if x[0] == k][0]]
                out.append(f"{n},{evening},{k},{design.pulls(true[k], 5 * len(rows), 1, rng, 1.5)[0]:.0f},SIMULATED")
    return "\n".join(out) + "\n"

JS = """const {chromium}=require('playwright'),fs=require('fs');(async()=>{const cases=JSON.parse(fs.readFileSync(process.argv[1]));const b=await chromium.launch(),page=await b.newPage(),errors=[];
page.on('pageerror',e=>errors.push(String(e)));await page.goto('file://'+process.argv[2]);const res=[];for(const c of cases){await page.fill('#log',c.log);await page.selectOption('#most',c.most);await page.selectOption('#counts',c.counts);await page.click('#go');
res.push({out:(await page.innerText('#out')).trim(),figs:await page.locator('#figs svg').count()});}await page.screenshot({path:process.argv[3],fullPage:true});await b.close();console.log(JSON.stringify({res,errors}));})();"""

cases, python = [], []
for seed, law, most, counts in [(1, "sum", "D", "depth"), (2, "sum", "A", "width"), (3, "equal", "C", "depth"), (4, "sum", "C", "depth"), (5, "equal", "D", "width"), (1, "sum", "D", "depth")]:
    log = fake(seed, law)
    if len(cases) == 5:                                      # a spoiled log: every warning must come out the same
        ls = log.strip().split("\n")[1:]; ls = sorted(ls, key=lambda l: l.split(",")[2])
        rows = [l.split(",") for l in ls]
        for i, r in enumerate(rows): r[0] = str(i + 1 + (i > 20)); r[1] = "1" if i < 27 else "2"
        for r in rows:
            if r[1] == "2": r[3] = str(int(float(r[3]) * 0.4))
        log = "\n".join(",".join(r) for r in rows) + "\n"
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/log.csv", "w").write(log)
        python.append(subprocess.run([sys.executable, "-B", os.path.join(HERE, "analyse.py"), f"{d}/log.csv", "--most", most, "--counts", counts], capture_output=True, text=True, check=True).stdout.strip())
    cases.append(dict(log=log, most=most, counts=counts))
with tempfile.TemporaryDirectory() as d:
    json.dump(cases, open(f"{d}/c.json", "w"))
    shot = os.path.join(tempfile.gettempdir(), "fair_page.png")
    got = json.loads(subprocess.run(["node", "-e", JS, f"{d}/c.json", os.path.join(HERE, "analyse.html"), shot], capture_output=True, text=True, check=True).stdout)
seen = set()
for py, r in zip(python, got["res"]):
    assert r["out"] == py and r["figs"] == 2, f"--- python\n{py}\n--- page\n{r['out']}"
    seen |= {w for w in ("HOLDS", "WRONG", "OPEN") if w in py}; print(py.split("\n\n")[1], end="\n\n")
assert python[-1].count("Careful") >= 3, python[-1]
assert not got["errors"] and seen == {"HOLDS", "WRONG", "OPEN"}, (got["errors"], seen)
print("analyse.py and analyse.html agree on 6 simulated logs, warnings included; HOLDS, WRONG and OPEN all occur")
