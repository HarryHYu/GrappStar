#!/usr/bin/env python3
"""Is a saved result older than its program? Every saved result remembers the exact text of the files it was made from (saved_from.json).

    python3 scripts/reproduce/fresh.py                 which saved results have a program, or a file it reads, that was changed since? (a second)
    python3 scripts/reproduce/fresh.py rover/sums      run the calculations with these words again, compare number by number with the saved results.
                                                       The same: it is written down. Other numbers: it says which, and keeps the new files in .reproduce/new/
    python3 scripts/reproduce/fresh.py changed         the same for everything that was changed
    ... --take                                         and put the new files in the place of the old ones. Then correct every paper that says the old numbers

test_saved_results.py (docs/build) uses it. The calculations are the lines of jobs.txt. What they read is watched while they run, so nobody keeps a list by hand."""
import concurrent.futures as cf
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BOOK = os.path.join(HERE, "saved_from.json"); NEW = os.path.join(ROOT, ".reproduce", "new")
sys.path.insert(0, HERE)
import run as R  # noqa: E402
R.SKIP.add(".venv")

# set_before has its own owner and its results are known to be behind. Tests have nothing saved. The others need a program that is not on every computer.
LEAVE = re.compile(r"set_before|-m pytest|\{rover\}|\{cad\}|scripts/reproduce/|\{sums\} (?:drill_in|predict)\.py \| -$")
CODE = (".py", ".c", ".cpp", ".js", ".json", ".csv", ".txt", ".toml")
SPY = '''import atexit, os, sys
_top, _out, _seen = os.environ["SPY_TOP"] + os.sep, os.environ["SPY_OUT"], {}
def _spy(event, args):
    if event == "open" and args and isinstance(args[0], str):
        p = args[0] if args[0][:1] == "/" else os.path.join(os.getcwd(), args[0])
        if p.startswith(_top) or ".." in p:
            p = os.path.normpath(p); w = (isinstance(args[1], str) and any(c in args[1] for c in "wax+")) or (isinstance(args[2], int) and args[2] & 3)
            if p.startswith(_top): _seen.setdefault(p, bool(w))
sys.addaudithook(_spy)
def _end():
    open(os.path.join(_out, str(os.getpid())), "w").write("\\n".join(("W " if w else "R ") + p for p, w in _seen.items()))
atexit.register(_end)
'''


def name(j): return f"{j['dir']}: {j['cmd'].replace('{sums}', 'python3')}"


def calculations(): return [j for j in R.jobs(["sums", "more"]) if j["kind"] in ("sums", "more") and not LEAVE.search(f"{j['dir']} {j['cmd']} | {j['compare']}") and set(j["needs"].split()) <= {"-", "cc"}]


def sha(p):
    """the text without the marks of Windows line ends; None when the file is not in this copy"""
    return hashlib.sha256(open(p, "rb").read().replace(b"\r\n", b"\n")).hexdigest()[:16] if os.path.isfile(p) else None


def book(): return json.load(open(BOOK, encoding="utf8")) if os.path.exists(BOOK) else {}


def changed(entry, root=ROOT):
    """files that this result was made from and that are other ones today"""
    return [f for f, h in entry["from"].items() if sha(os.path.join(root, f)) != h]


def run(j, top, limit=None):
    """runs one calculation in the copy `top`. Gives (exit code, what it printed, files read, files written)"""
    out = tempfile.mkdtemp(); open(os.path.join(out, "sitecustomize.py"), "w").write(SPY); note = os.path.join(out, "seen"); os.mkdir(note)
    env = dict(os.environ, GRAPPSTAR_BUILD="D51", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", NUMBA_NUM_THREADS="1", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", PYTHON_CPU_COUNT="2", PYTHONHASHSEED="0",
               PYTHONPATH=out, SPY_TOP=top, SPY_OUT=note)
    p = subprocess.Popen(["sh", "-c", j["cmd"].replace("{sums}", sys.executable)], cwd=os.path.join(top, j["dir"]), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        o, e = p.communicate(timeout=limit or j["limit"]); rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL); o, e = p.communicate(); rc = -1
    seen = {}
    for f in os.listdir(note):
        for l in open(os.path.join(note, f), encoding="utf8").read().splitlines(): seen[os.path.relpath(l[2:], top)] = seen.get(os.path.relpath(l[2:], top), False) or l[0] == "W"
    shutil.rmtree(out)
    for w in re.findall(r"[\w./-]+\.(?:c|cpp|h)\b", j["cmd"]): seen.setdefault(os.path.normpath(os.path.join(j["dir"], w)), False)          # the C compiler is not watched
    return rc, o.decode("utf8", "ignore"), e.decode("utf8", "ignore"), {f for f, w in seen.items() if not w}, {f for f, w in seen.items() if w}


def in_order(f, t):
    """a .json with its names in the order of the alphabet: programs that work on several cores write them as they come"""
    try: return json.dumps(json.loads(t), sort_keys=True, indent=0) if f.endswith(".json") else t
    except ValueError: return t


def compare(j, top, printed, wrote, root=ROOT):
    """{saved result: (same?, words)} for every result that is kept in the project, and the text of the new ones"""
    new = {f: open(os.path.join(top, f), encoding="utf8", errors="ignore").read() for f in wrote if f.endswith(R.READ) and os.path.isfile(os.path.join(top, f))}
    new.update({os.path.normpath(os.path.join(j["dir"], c)): printed for c in j["compare"].split() if c != "-"})
    res = {f: R.numbers(in_order(f, open(os.path.join(root, f), encoding="utf8", errors="ignore").read()), in_order(f, t)) for f, t in sorted(new.items()) if os.path.isfile(os.path.join(root, f))}
    return res, {f: new[f] for f in res}


def small_copy(entry, top, root=ROOT):
    """only what the calculation read the last time, and the program files beside it: a changed program may ask its neighbours"""
    want = set(entry["from"]) | set(entry["saved"])
    for d in {os.path.dirname(f) for f in want}:
        if os.path.isdir(os.path.join(root, d)): want |= {os.path.join(d, f) for f in os.listdir(os.path.join(root, d)) if f.endswith(CODE) and os.path.isfile(os.path.join(root, d, f)) and os.path.getsize(os.path.join(root, d, f)) < 5e6}
    for f in want:
        if os.path.isfile(os.path.join(root, f)): os.makedirs(os.path.dirname(os.path.join(top, f)), exist_ok=True); shutil.copy2(os.path.join(root, f), os.path.join(top, f))


def again(key, entry, j, root=ROOT):
    """the faults of one changed calculation, run again in a small copy"""
    with tempfile.TemporaryDirectory() as top:
        top = os.path.realpath(top); small_copy(entry, top, root); rc, o, e, _, wrote = run(j, top); res, _ = compare(j, top, o, wrote, root)
        if rc: return [f"{key} stops: {(e.strip() or o.strip() or 'no words').splitlines()[-1][:200]}"]
        return [f"{f}: {t}" for f, (ok, t) in res.items() if not ok] + [f"{f} is not made any more" for f in entry["saved"] if f not in res]


def write_down(words, take=False, workers=None):
    B, J = book(), {name(j): j for j in calculations()}; old = {k for k in B if k not in J}
    todo = [k for k in J if k in B and changed(B[k])] if "changed" in words else [k for k in J if any(w in k for w in words) or "all" in words]
    todo.sort(key=lambda k: -J[k]["limit"]); n = min(workers or os.cpu_count() or 2, max(1, len(todo))); shutil.rmtree(NEW, ignore_errors=True); bad = 0
    kept = set(subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=off", "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines())
    if not todo: print("Nothing to run."); return 0
    print(f"{len(todo)} calculations on {n} cores. The copies are being made.", flush=True); copies = R.Copies(n)

    def one(k):
        w = copies.q.get()
        try:
            t = time.time(); rc, o, e, read, wrote = run(J[k], os.path.realpath(w)); res, new = compare(J[k], w, o, wrote)
            return k, rc, e, {a: sha(os.path.join(w, a)) for a in sorted((read - wrote) & kept)}, res, new, time.time() - t        # as it was in the copy: somebody may write in the project meanwhile
        finally:
            copies.clean(w); copies.q.put(w)
    with cf.ThreadPoolExecutor(n) as ex:
        for f in cf.as_completed([ex.submit(one, k) for k in todo]):
            k, rc, e, read, res, new, s = f.result(); wrong = [f"{a}: {t}" for a, (ok, t) in res.items() if not ok]
            if rc: print(f"STOPS    {k}\n         {(e.strip().splitlines() or [''])[-1][:200]}", flush=True); bad += 1; continue
            if not res: print(f"nothing saved   {k}", flush=True); B.pop(k, None); continue
            for a, t in new.items():
                if wrong: p = os.path.join(ROOT if take else NEW, a); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf8").write(t)
            if wrong and not take: print(f"DIFFERS  {k}\n         " + "\n         ".join(wrong), flush=True); bad += 1; continue
            B[k] = dict(seconds=round(s), saved=sorted(res), **{"from": read})
            print(f"{'TAKEN' if wrong else 'same '}    {s:4.0f} s  {k}" + ("\n         " + "\n         ".join(wrong) if wrong else ""), flush=True)
    for k in old: B.pop(k)
    shutil.rmtree(os.path.join(R.OUT, "copies"), ignore_errors=True)
    json.dump(dict(sorted(B.items())), open(BOOK, "w", encoding="utf8"), indent=0); print(f"{len(B)} calculations stand in {os.path.relpath(BOOK, ROOT)}." + (" New files: .reproduce/new/" if bad and not take else "")); return bad


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--take"]
    if a: sys.exit(bool(write_down(a, "--take" in sys.argv)))
    late = {k: changed(v) for k, v in book().items()}; late = {k: v for k, v in late.items() if v}
    for k, v in late.items(): print(f"{k}\n    changed since: {', '.join(v)}")
    print(f"{len(late)} of {len(book())} calculations have a changed program or input." + (" Run: python3 scripts/reproduce/fresh.py changed" if late else ""))
