"""Does the page say what the sources say?   python -m pytest -q test_page.py   (needs node with Playwright)"""
import json, os, random, re, subprocess, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_page as MP
F = HERE+"/WILL_AN_ANCHOR_HELP.html"; T = open(F, encoding="utf-8").read(); JS = re.search(r"<script>(.*)</script>", T, re.S)[1]
def node(code): return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}).stdout)
R = random.Random(5); HOW, GROUND = ("level", "half", "belly"), ("dry", "damp", "bed", "settled", "lawn")
CASES = [(R.choice((.5, 1, 2, 3, 5, 10, 20, 30)), R.choice((2, 4, 6)), R.choice((60, 80, 100, 150, 200)), R.choice((14, 30, 50, 80)), rib, how, g) for how in HOW for g in GROUND for rib in (False, True)]


def test_made_from_the_newest_sources(): assert MP.html() == T


def test_the_page_calculates_like_the_sources():
    got = node(JS+f";console.log(JSON.stringify({json.dumps(CASES)}.map(x=>answer(...x))))")
    flat = lambda x: [z for v in (x.values() if isinstance(x, dict) else x) for z in flat(v)] if isinstance(x, (dict, list, tuple)) else [x]
    assert len(CASES) == 30
    for c, a in zip(CASES, got):
        b = MP.answer(*c); assert len(flat(a)) == len(flat(b)), c
        for x, y in zip(flat(a), flat(b)): assert x == y or abs(x-y) < 1e-6, (c, x, y)


def test_the_need_is_the_one_of_which_way():
    """sunk to the middle, the push of any wheel as in the tree: the same middle and edges as its 200,000 drawn places"""
    np = MP.np; w = MP.TREE.world(200000, 3, wheels="measured")["driven"]; q = MP.answer(1, 4, 100, 50, False, "half", "settled")["need"]
    assert np.allclose(q, np.percentile(w, (10, 50, 90)), atol=.01)


def test_hold_and_winch_both_count():
    for c in CASES:
        for k in ("scoop", "screw", "stick"):
            w = MP.answer(*c)["ways"][k]
            if w["says"] == "yes": assert w["hold"][0] >= w["need"][2] and MP.D["winch"] >= w["need"][2]


def test_same_wheels_as_the_wheel_calculator():
    t = open(HERE+"/../../wheels_first/one_page/WHEELS_IN_SAND_calculator.html", encoding="utf-8").read(); fits = json.loads(re.search(r"const FITS = (\[\[.*?\]\]),", t)[1])
    assert all(a[0] == b[0] and max(abs(x-y) for x, y in zip(a[1:], b[1:])) < 1e-5 for a, b in zip(fits, MP.D["fits"]))


def test_nothing_from_outside(): assert not re.search(r"https?:|//\w+\.|src=|@import|url\(|fetch|XMLHttp|cookie|localStorage|beacon|GrappStar", T)


def browser():
    """is there a browser for node on this machine? (GitHub's fast tests have none)"""
    try: return subprocess.run(["node", "-e", "require('playwright').chromium.launch().then(b=>b.close())"], capture_output=True, timeout=90, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}).returncode == 0
    except (OSError, subprocess.SubprocessError): return False


@pytest.mark.skipif(not browser(), reason="can not run here: needs Node with Playwright and its browser")
def test_on_a_small_phone():
    r = node("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:320,height:568},offline:true}),p=await c.newPage(),r={e:[],high:0,wide:0};p.on('pageerror',x=>r.e.push(''+x));
await p.goto('file://%s');r.first=await p.innerText('#head');for(const h of ['level','half','belly'])for(const g of ['dry','damp','bed','settled','lawn'])for(const x of ['0','1']){await p.selectOption('#h',h);await p.selectOption('#g',g);await p.selectOption('#r',x);
const t=await p.innerText('body');if(/NaN|undefined|null/.test(t))r.e.push(h+g+x);r.high=Math.max(r.high,await p.evaluate(()=>document.documentElement.scrollHeight));r.wide=Math.max(r.wide,await p.evaluate(()=>document.documentElement.scrollWidth))}
await p.selectOption('#h','level');r.level=await p.innerText('#head');r.bad=[];for(const v of ['','x','-1','0','99']){await p.fill('#m',v);r.bad.push(await p.innerText('#head'))}await b.close();console.log(JSON.stringify(r))})()""" % F)
    assert r["e"] == [] and r["wide"] <= 320 and r["high"] <= 3*568, r
    assert "no machine needed" in r["first"] and "no machine needed" in r["level"] and all("0.5 to 30" in x for x in r["bad"]), r
