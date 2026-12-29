"""Do the phone page and the sheet say the same?   python -m pytest -q test_calculator.py   (needs node, the last test Playwright for node)"""
import json, os, re, subprocess, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import calculator, sheet as page
F = os.path.join(HERE, "WHEELS_IN_SAND_calculator.html"); T = open(F, encoding="utf-8").read(); JS = re.search(r"<script>(.*)</script>", T, re.S)[1]
def node(code): return subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}).stdout


def test_made_from_the_newest_sums(): assert calculator.html() == T


def test_all_48_fields_as_on_the_sheet():
    q = [(D, b, r, k) for D, b in page.SIZES for r in (0, 1) for k in page.KG]
    a = json.loads(node(JS+f";console.log(JSON.stringify({json.dumps(q)}.map(x=>answer(x[0],x[1],!!x[2],x[3]))))"))
    fields = re.findall(r"<td style='background:(#\w+)(;outline[^']*)?'>(\d+)°</td>", open(os.path.join(HERE, "WHEELS_IN_SAND.html"), encoding="utf-8").read())
    assert len(q) == len(fields) == 48
    for x, y, (col, frame, deg) in zip(q, a, fields):
        assert y["slope"] == int(deg) and y["tested"] == bool(frame), (x, y, deg)
        assert col == ("#cfe8cf" if y["slope"] >= 10 else "#ffe9b0" if y["slope"] >= 5 else "#f6c4bd")
        assert y["low"] <= y["slope"]+2.5 and y["high"] >= y["slope"]-2.5


def test_nothing_from_outside(): assert not re.search(r"https?:|//\w+\.|src=|@import|url\(|fetch|XMLHttp|cookie|localStorage|beacon", T)


def browser():
    """is there a browser for node on this machine? (GitHub's fast tests have none)"""
    try: return subprocess.run(["node", "-e", "require('playwright').chromium.launch().then(b=>b.close())"], capture_output=True, timeout=90, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}).returncode == 0
    except (OSError, subprocess.SubprocessError): return False


@pytest.mark.skipif(not browser(), reason="can not run here: needs Node with Playwright and its browser")
def test_on_a_small_phone():
    out = json.loads(node("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:320,height:568},offline:true}),p=await c.newPage(),e=[];p.on('pageerror',x=>e.push(''+x));
await p.goto('file://%s');const r={};r.wide=await p.evaluate(()=>document.documentElement.scrollWidth);r.high=await p.evaluate(()=>document.documentElement.scrollHeight);r.first=await p.innerText('#out');
await p.fill('#d','8');await p.fill('#w','3');await p.fill('#m','2');r.mine=await p.innerText('#out');await p.check('#r1');r.ribs=await p.innerText('#out');await p.fill('#w','2,5');r.comma=await p.innerText('#out');
r.bad=[];for(const v of ['','abc','-3','0','999','1e3'])await p.fill('#w',v),r.bad.push(await p.getAttribute('#out','class'));r.e=e;await b.close();console.log(JSON.stringify(r))})()""" % F))
    assert out["wide"] <= 320 and out["high"] <= 2*568 and out["e"] == [], out
    assert "Yellow" in out["mine"] and "5 degrees" in out["mine"] and "not tested" in out["mine"] and "Green" in out["ribs"] and "degrees" in out["comma"] and set(out["bad"]) == {"n"}, out
