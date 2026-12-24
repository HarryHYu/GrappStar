"""Every program that takes a number from the student, each as a function text -> taken or not. Used by test_limits.py. phone = garden page, kit = the page of all other tests, laptop = garden_analyse, table = from_phone, paper = tables typed from a photo, after = after_a_test"""
import contextlib, io, json, os, subprocess, sys, tempfile
T = os.path.dirname(os.path.abspath(__file__)); A_ = os.path.dirname(T); R = os.path.abspath(os.path.join(A_, "../../..")); sys.dont_write_bytecode = True
sys.path[:0] = [A_, os.path.join(A_, "first_numbers"), os.path.join(A_, "../which_ground"), os.path.join(R, "scripts"), os.path.join(R, "testkit")]
import garden_analyse as GA, from_phone as FP, sand_short as SA, small_tests as ST, after_a_test as AT
import importlib.util as IU; _s = IU.spec_from_file_location("kit_analyse", os.path.join(R, "testkit/analyse.py")); TK = IU.module_from_spec(_s); _s.loader.exec_module(TK)          # another analyse.py lies in this folder
G = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n"; q = lambda t: '"' + t + '"' if "," in t else t


def file_(f, text):
    with tempfile.TemporaryDirectory() as d:
        n = os.path.join(d, "t.csv"); open(n, "w").write(text)
        try: return f(n)
        except (ValueError, SystemExit): return None
def laptop(line): r = file_(GA.read, G + line); return bool(r and r[0])
def table(line): g, _, _ = FP.clean(G + line); return bool(g)
def sand(line, head=""): return bool(file_(SA.read, head + G + line))
def paper(kind, line): k, out, _ = ST.table(",".join(ST.HEADS[kind]) + ",note\n" + line); assert k == kind; return bool(out)
def after(kind, line):
    try: AT.possible(kind, ",".join(ST.HEADS[kind][:7] + (("going", "pull_kg") if kind == "drill" else ())) + ",note\n" + line); return True
    except AT.Stop: return False


NODE = r"""const fs=require('fs'),vm=require('vm'),R=process.argv[1],c=require(R+'/docs/next_version/anchor_tests/results/core.js');
const p=fs.readFileSync(R+'/testkit/enter.html','utf8'),tk=(a,b)=>p.slice(p.indexOf(a),p.indexOf(b)),box=vm.createContext({TextEncoder,console});vm.runInContext(tk("const SCHEMA = ","const SKETCH = ")+tk("const G = P.G;","/* What the page says and asks")+"\nthis.api={SCHEMA,cleanRow};",box);const s=box.api;
const a=fs.readFileSync(R+'/docs/next_version/anchor_tests/results/app.js','utf8'),cut=(x,y)=>a.slice(a.indexOf(x),a.indexOf(y));
const F=new Function('c','SET',Object.keys(c).filter(n=>n!=='SET').map(n=>`const ${n}=c.${n}`).join(';')+';const S={way:"sand"};'+cut('const SAND =','const part = way')+';return{wrongSand,wrongPush}')(c,JSON.parse(fs.readFileSync(R+'/docs/next_version/anchor_tests/results/pieces.json')));
const J=JSON.parse(fs.readFileSync(0)),L=['soil','round','piece','kg_first_5cm','kg_60_to_120cm','end','note'];
console.log(JSON.stringify(J.map(([w,x])=>{const r=Object.fromEntries(L.map(k=>[k,x[k]||'']));if(w==='garden')return!c.wrong(r,[]);if(w==='sand')return!F.wrongSand(r,[]);if(w==='push')return!F.wrongPush(x.t);const t=s.SCHEMA.tests.find(q=>q.id===w),b=s.cleanRow(t,x).bad||[],l=t.columns.find(q=>q.name===x._col).label;return!b.some(z=>z.startsWith(l))})))"""
def KIT_CELL(c, v):
    if hasattr(TK, "cell"): return TK.cell(c, v)[1] == ""
    x = TK.number(v); return x is not None and c["min"] <= x <= c["max"]
def phone(L): return json.loads(subprocess.run(["node", "-e", NODE, R], input=json.dumps(L), capture_output=True, text=True, check=True).stdout)
def kit(L):
    """the same lines through testkit/analyse.py: is this one column taken?"""
    o, sc = [], {t["id"]: t for t in json.load(open(os.path.join(R, "testkit/schema.json"), encoding="utf-8"))["tests"]}
    for w, x in L: c = next(c for c in sc[w]["columns"] if c["name"] == x["_col"]); o.append(KIT_CELL(c, x[x["_col"]]))
    return o


# ---- after 4 January
sys.path[:0] = [os.path.join(R, "docs/report/measure_it")]
def load(name, f): s = IU.spec_from_file_location(name, os.path.join(R, f)); m = IU.module_from_spec(s); s.loader.exec_module(m); return m
EYE, SLIP, CLUB, SCORE = load("eye_read_", "jetson_smart/smart_rover/eye_read.py"), load("slip_read_", "jetson_smart/smart_rover/slip_read.py"), load("club_", "docs/report/measure_it/club.py"), load("score_", "docs/report/predictions/score.py")
def rows(mod, **r):
    try: return len(mod.check([r])) == 1
    except mod.Bad: return False
eye = lambda **k: rows(EYE, **{**dict(round="4", true_cm="30", came_cm="30", seconds="5", saw_percent="90", word="", light="100", counts="yes"), **k})
slip = lambda **k: rows(SLIP, **{**dict(round="1", wheel_cm="60", came_cm="58", slip_percent="3", first_stuck_turn="", counts="yes", ruler_cm="57"), **k})
def motor(t):
    try: AT.own_test("motor", f"bag_g,past_level,ma,note\n82,yes yes yes,{q(t)},\n"); return True
    except AT.Stop: return False
def club(kg="4", mass="4"): f = lambda n: CLUB.read(n); return bool(file_(f, G.strip() + ",mass_kg\ndry sand,1,cart locked," + q(kg) + ",,out,," + q(mass) + "\n"))
def table_check(t):
    with tempfile.TemporaryDirectory() as d: open(os.path.join(d, "measured.csv"), "w").write("id,value,tries,note\nTABLE-bag-back," + q(t) + ",3,\n"); return "TABLE-bag-back" in SCORE.Data(os.path.join(d, "none"), d).hand
WHEEL = r"""const fs=require('fs'),t=fs.readFileSync(process.argv[1],'utf8'),s=[...t.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).find(x=>x.includes('addEventListener("input"'));
console.log(JSON.stringify(JSON.parse(fs.readFileSync(0)).map(v=>{const E={};const el=i=>E[i]=E[i]||{value:v[i]||"",checked:false,textContent:"",innerHTML:"",className:"",addEventListener(){}};new Function('document',s)({getElementById:el});return E.out.className!=="n"})))"""
def wheel_page(L): return json.loads(subprocess.run(["node", "-e", WHEEL, os.path.join(R, "docs/next_version/wheels_first/one_page/WHEELS_IN_SAND_calculator.html")], input=json.dumps(L), capture_output=True, text=True, check=True).stdout)
def typed(show, *a):
    """the number behind --turn or --height: does the program go on? It stops later for want of a screen, that is not our question"""
    r = subprocess.run([sys.executable, "-c", "import sys, importlib.util as u, unittest.mock as m\nfor k in ('cv2', 'numpy'):\n    if u.find_spec(k) is None: sys.modules[k] = m.MagicMock()\nfrom smart_rover import demo; demo.screen_problem = lambda: 'WENT ON'; sys.exit(demo.main(sys.argv[2:], sys.argv[1]))", show, *a], cwd=os.path.join(R, "jetson_smart"), capture_output=True, text=True); return "WENT ON" in r.stdout
