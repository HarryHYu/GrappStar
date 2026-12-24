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
