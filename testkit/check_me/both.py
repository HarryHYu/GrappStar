"""check.py and check.html must answer word for word the same: on every made-up table of sim.py and on some broken ones.
    python both.py          (needs node and the playwright package of node)"""
import json, os, subprocess, sys, tempfile
import check as C
import sim

H = os.path.dirname(os.path.abspath(__file__))
odd = ["", "a,b\n1,2", "try,hole,pull_g", "try;hole;h_cm;pull_g\n1;low;3;610,5\n2;high;12;abc\n3;low;3;610,5\n4;low;3;610,5\n4;low;3;610,5\n",
       'try,set,h_cm,pull_g,note\n1,h3,3,6000,"wet, slipped"\n2,h3,3,600,\n3,h3,3,620,\n4,h6,6,,\n',
       "try,anchor,grams,time,film\n1,peg,20,17:00,a\n2,peg,30,17:00,a\n3,peg,40,16:00,b\n",
       "date,soil_no,anchor,leg,limit_kg,nr,peak5_kg,peak_kg,stopped_by,left_out\n,1,dart,on,4,1,2.0,1.0,slid,\n,1,dart,on,4,1,1,9,limit,\n,1,dart,on,4,2,1,13,limit,yes\n,1,dart,on,4,3,,,not_in,\n",
       "try,wheel_mm,track_mm,out\n1,50,5,yes\n2,10,3,maybe\n"]
tables = odd + [t for k in sim.KINDS for how in (None, "ten", "unit", "swapv", "swapl") for t in sim.tables(k, how, .15, 20 if how else 60)]
JS = """const {chromium} = require("playwright"), fs = require("fs");
(async () => { const b = await chromium.launch(), p = await b.newPage(), bad = []; p.on("pageerror", e => bad.push(e.message));
  await p.goto("file://" + process.argv[3]);
  const out = await p.evaluate(t => t.map(report), JSON.parse(fs.readFileSync(process.argv[2])));
  await p.fill("#txt", "try,anchor,grams\\n1,peg,20\\n"); await p.click("#go"); if (!(await p.textContent("#out")).includes("1 rows")) bad.push("button does nothing");
  if (bad.length) throw new Error(bad.join()); process.stdout.write(JSON.stringify(out)); await b.close(); })();"""

with tempfile.TemporaryDirectory() as d:
    open(d + "/t.json", "w").write(json.dumps(tables)); open(d + "/r.js", "w").write(JS)
    env = dict(os.environ, NODE_PATH=subprocess.check_output(["npm", "root", "-g"], text=True).strip())
    page = json.loads(subprocess.check_output(["node", d + "/r.js", d + "/t.json", H + "/check.html"], env=env, text=True))
differ = [(t, C.report(t), p) for t, p in zip(tables, page) if C.report(t) != p]
for t, a, b in differ[:3]: print(repr(t[:300]), "\nPY:", a, "\nPAGE:", b)
print(f"{len(tables)} tables, {len(differ)} answered differently")
sys.exit(1 if differ else 0)
