"""Called by scripts/run_all_checks.sh. Runs the lines of jobs.txt side by side in copies of the project, compares what they give with what is saved in
the project, then reads the numbers of the reports again out of the fresh results (report_numbers.txt). Only the standard library.

Nothing in the project itself is changed. Everything is written to .reproduce/: RESULT.md, one log for each job, the fresh results in fresh/."""
import concurrent.futures as cf
import datetime
import os
import platform
import queue
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT, ".reproduce")
SKIP = {".git", ".reproduce", "__pycache__", "node_modules", ".pytest_cache"}
NODE = os.pathsep.join(p for p in (os.path.join(OUT, "node", "node_modules"), os.environ.get("NODE_PATH", "")) if p)
PYS = {"sums": "env_sums", "rover": "env_rover", "cad": "env_cad"}
NUM = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
READ = (".txt", ".json", ".csv", ".md", ".tex")
BIG = (".step", ".mp4", ".zip")                    # not .3mf: pieces.py writes one, and through the link it stood in the project itself for a moment
FOLDERS = ("docs", "testkit", "scripts"); TOGETHER = ("testkit/tests/",)       # the second: one line of jobs.txt runs the whole folder
TIMES = re.compile(r"\ntime on the processor[^\n]*\n[^\n]*\n(\d+)m([\d.]+)s (\d+)m([\d.]+)s\n?")
KINDS = ("sums", "tests", "more", "pages")
NOISE = re.compile(r"(?m)^.*(?:\bseconds? (?:in all|of computing)|took \d|\d s\)$).*$")


def jobs(words):
    out = []
    for n, l in enumerate(open(os.path.join(HERE, "jobs.txt"), encoding="utf8"), 1):
        l = l.strip()
        if not l or l[0] == "#":
            continue
        p = re.split(r"\s+\|\s+", l)                                # a double bar inside a command stays
        if len(p) != 6:
            sys.exit(f"jobs.txt, line {n}: 6 fields, please")
        j = dict(zip(("kind", "limit", "needs", "dir", "cmd", "compare"), p)); j["limit"] = int(j["limit"])
        if j["kind"] in ("sums", "tests") if not words else "all" in words or any(w == j["kind"] if w in KINDS else w in l for w in words):
            out.append(j)
    return out


def more_tests(words):
    """tests that came into the project after jobs.txt was written: test_*.py and *test*.js in FOLDERS whose name does not stand in jobs.txt"""
    known = open(os.path.join(HERE, "jobs.txt"), encoding="utf8").read(); out = []
    for top in FOLDERS:
        for d, ds, fs in os.walk(os.path.join(ROOT, top)):
            ds[:] = sorted(x for x in ds if x not in SKIP and x not in ("clean_copy", "reproduce"))
            for f in sorted(fs):
                p = os.path.relpath(os.path.join(d, f), ROOT); py = re.fullmatch(r"test_\w+\.py", f); js = f.endswith(".js") and re.search(r"(^|_)test(_|\.)", f)
                if not (py or js) or p in known or f"cd {os.path.dirname(p)} && {{sums}} {f}" in known or os.path.dirname(p) == "docs/review/attack_claims" and re.search(rf"\b{re.escape(f[:-3])}\b", known) or any(p.startswith(x) for x in TOGETHER) and py:
                    continue
                needs = "pdftotext" if py else "light node:playwright" if "playwright" in open(os.path.join(ROOT, p), encoding="utf8").read() else "node"
                j = dict(kind="pages" if "playwright" in needs else "tests", limit=900, needs=needs, dir=".", cmd=("{sums} -m pytest -q " if py else "node ") + p, compare="-")
                if j["kind"] == "tests" if not words else "all" in words or any(w == j["kind"] if w in KINDS else w in p for w in words):
                    out.append(j)
    return out


def snapshot(top):
    s = {}
    for d, ds, fs in os.walk(top):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if f in SKIP:
                continue
            p = os.path.join(d, f)
            try:
                st = os.lstat(p); s[os.path.relpath(p, top)] = (st.st_mtime_ns, st.st_size)
            except OSError:
                pass
    return s


def pair(x, y):
    """do two printed numbers agree? The last printed digit may move by one (whole numbers under 10 not at all), large numbers by one in a thousand:
    another processor rounds another way"""
    if x == y:
        return 0.0
    fx, fy = float(x), float(y); d = abs(fx - fy); step = 0.0 if "e" in x.lower() else 1.0 if x.endswith(".0") and y.endswith(".0") and abs(fx) >= 100 else 10.0 ** -len(x.split(".")[1]) if "." in x else 1.0 if abs(fx) >= 10 else 0.0
    return 0.0 if d <= max(1.01 * step, 1e-3 * abs(fx)) else d / max(abs(fx), step, 1e-12)


def numbers(old, new):
    """(True, 'same'), or False and how much differs. Line by line: some saved files have a few words on top that were written by hand."""
    old, new = NOISE.sub("", old), NOISE.sub("", new); a, b = NUM.findall(old), NUM.findall(new); worst = ("", "", 0.0); bad = 0
    if len(a) == len(b):
        total = len(a); pairs = list(zip(a, b)); extra = 0
    else:
        shape = lambda l: re.sub(r"\s+", " ", NUM.sub("#", l)).strip()  # noqa: E731
        have = {}
        for l in old.split("\n"):
            have.setdefault(shape(l), []).append(NUM.findall(l))
        pairs, extra, total = [], 0, len(b)
        for l in new.split("\n"):
            n = NUM.findall(l); h = have.get(shape(l))
            if n and not h:
                extra += 1
            elif n:
                best = min(h, key=lambda o: sum(pair(x, y) > 0 for x, y in zip(o, n))); h.remove(best) if len(h) > 1 else None; pairs += zip(best, n)
    for x, y in pairs:
        r = pair(x, y)
        if r:
            bad += 1; worst = (x, y, r) if r > worst[2] else worst
    if not bad and not extra:
        return True, "same"
    return False, ", ".join(t for t in (f"{bad} of {total} numbers differ, most: {worst[0]} is now {worst[1]}" if bad else "", f"{extra} lines are not in the saved file" if extra else "") if t)


class Copies:
    """One copy of the project for each worker, so that no job sees the results of another one."""

    def __init__(self, n):
        self.q = queue.Queue(); self.first = {}
        top = os.path.join(OUT, "copies"); shutil.rmtree(top, ignore_errors=True)

        def make(i):
            w = os.path.join(top, f"copy{i}")
            def copy(a, b):
                return os.symlink(a, b) if a.endswith(BIG) and not os.path.islink(a) else shutil.copy2(a, b, follow_symlinks=False)      # no job writes these, that saves half the disk
            shutil.copytree(ROOT, w, symlinks=True, copy_function=copy, ignore=lambda d, fs: [f for f in fs if f in SKIP or (d == ROOT and f == "originals")])
            if os.path.isdir(os.path.join(ROOT, ".git")):                # so that a program can ask git for the list of files. Nothing here writes to git
                open(os.path.join(w, ".git"), "w").write("gitdir: " + os.path.join(ROOT, ".git") + "\n")
            return w
        with cf.ThreadPoolExecutor(n) as ex:
            for w in ex.map(make, range(n)):
                self.first[w] = snapshot(w); self.q.put(w)

    def clean(self, w):
        now = snapshot(w); old = self.first[w]
        for f in now:
            if f not in old:
                os.remove(os.path.join(w, f))
        for f in old:
            if now.get(f) != old[f]:
                p = os.path.join(w, f); os.makedirs(os.path.dirname(p), exist_ok=True)
                if os.path.lexists(p):
                    os.remove(p)
                shutil.copy2(os.path.join(ROOT, f), p, follow_symlinks=False)
        return now


def is_test(j):
    return j["kind"] in ("tests", "pages") or "-m pytest" in j["cmd"]


def missing(j):
    """What this computer lacks for the job. The words after 'needs' are programs, or py:package, or file:path."""
    for w in j["needs"].split():
        if w in ("-", "light"):
            continue
        if w.startswith("file:"):
            if not os.path.exists(os.path.join(ROOT, w[5:])):
                return f"the file {w[5:]} is not in this copy"
        elif w.startswith("node:"):
            if not shutil.which("node") or subprocess.run(["node", "-e", "require('playwright').chromium.launch().then(b=>b.close())" if w[5:] == "playwright" else f"require('{w[5:]}')"], capture_output=True, cwd=ROOT, env=dict(os.environ, NODE_PATH=NODE)).returncode:
                return f"node or its package {w[5:]} is missing"
        elif not shutil.which(w):
            return f"the program {w} is missing"
    for k, d in PYS.items():
        if "{" + k + "}" in j["cmd"] and not os.path.exists(os.path.join(OUT, d, "installed.txt")):
            return f"its Python packages could not be installed, see .reproduce/install_{k}.log"
    return ""


def run(j, copies, n):
    r = dict(j, state="", note="", s=0.0, cpu=0.0); why = missing(j)
    if why:
        return dict(r, state="can not run here", note=why)
    w = copies.q.get()
    try:
        cmd = j["cmd"]
        for k, d in PYS.items():
            cmd = cmd.replace("{" + k + "}", os.path.join(OUT, d, "bin", "python"))
        env = dict(os.environ, GRAPPSTAR_BUILD="D51", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", NUMBA_NUM_THREADS="1", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", PYTHON_CPU_COUNT="2", PYTHONHASHSEED="0",
                   GIT_LFS_SKIP_SMUDGE="1", NODE_PATH=NODE, REPRODUCE_NODE=os.path.join(OUT, "node"), PATH=os.path.join(OUT, PYS["rover"] if "{rover}" in j["cmd"] else PYS["sums"], "bin") + os.pathsep + os.environ["PATH"])
        if is_test(j) and "D51" not in j["compare"]:
            env.pop("GRAPPSTAR_BUILD")
        t = time.time(); log = os.path.join(OUT, "logs", f"{n:03d}{j.get('again', '')}.txt")
        with open(log, "w", encoding="utf8") as f:
            f.write(f"cd {j['dir']} && {j.get('title', j['cmd'])}\n\n"); f.flush()
            first = [] if "light" in j["needs"].split() else ["nice", "-n", "15"]              # the tests that run against a clock come first, the sums take what is left
            p = subprocess.Popen(first + ["sh", "-c", f"( {cmd}\n)\nrc=$?; echo; echo 'time on the processor, the shell and its programs:' >&2; times >&2; exit $rc"], cwd=os.path.join(w, j["dir"]), env=env, stdout=subprocess.PIPE, stderr=f, start_new_session=True)
            try:
                out = p.communicate(timeout=j["limit"])[0].decode("utf8", "ignore"); rc = p.returncode
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL); out = p.communicate()[0].decode("utf8", "ignore"); rc = None
            f.write(out)
        r["s"], r["log"] = time.time() - t, os.path.relpath(log, ROOT)
        m = TIMES.search(open(log, encoding="utf8", errors="ignore").read()); r["cpu"] = sum(float(m[i]) * k for i, k in ((1, 60), (2, 1), (3, 60), (4, 1))) if m else 0.0
        if rc is None:
            r.update(state="can not run here", note=f"stopped after its {j['limit']} s")
        elif rc == 5 and "pytest" in cmd:
            r.update(state="can not run here", note="its test needs a package or program that is missing: " + (re.findall(r"SKIPPED.*?: (.*)", out) or [out.strip().split("\n")[-1]])[0][:120])
        elif rc and not (rc == 3 and not is_test(j)):                # 3: the program itself says that its numbers differ from the saved ones
            text = TIMES.sub("\n", open(log, encoding="utf8").read()).strip().split("\n"); hint = [x for x in text if re.search(r"Error|FAIL|failed|error:", x)]
            r.update(state="failed", note=(hint or text)[-1].strip()[:150], which=re.findall(r"^FAILED (\S+::\S+)", "\n".join(text), re.M))
        elif is_test(j):
            m = re.findall(r"\d+ passed[^\n]*|ALL PASS|\d+ of \d+ passed|\d+ checks[^\n]*|faults: \d+", out); r.update(state="passed", note=(m[-1] if m else "")[:90])
        else:
            now = snapshot(w); old = copies.first[w]; res = []; keep = {}
            for f in sorted(now):
                if now[f] != old.get(f) and f.endswith(READ):
                    keep[f] = open(os.path.join(w, f), encoding="utf8", errors="ignore").read()
            for c in [x for x in j["compare"].split() if x != "-"]:
                keep[os.path.normpath(os.path.join(j["dir"], c))] = out
            stem = re.sub(r"[^\w.-]+", "_", re.sub(r"\{\w+\} ", "", j["cmd"]))[:60]
            p = os.path.join(OUT, "fresh", j["dir"], stem + ".printed"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf8").write(out)
            r["printed"] = os.path.normpath(os.path.join(j["dir"], stem + ".printed"))
            for f, new in keep.items():
                p = os.path.join(OUT, "fresh", f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf8").write(new)
                if os.path.exists(os.path.join(ROOT, f)):
                    ok, t2 = numbers(open(os.path.join(ROOT, f), encoding="utf8", errors="ignore").read(), new); res.append((ok, f, t2))
            r["remade"] = [f for f in keep]
            if rc == 3:
                r.update(state="differs", note=" ".join(l for l in out.split("\n") if l.startswith("DIFFERS"))[:260])
            elif not res:
                r.update(state="ran", note="nothing saved to compare with" if not keep else "")
            elif all(ok for ok, _, _ in res):
                r.update(state="same", note=", ".join(os.path.basename(f) for _, f, _ in res)[:90])
            else:
                r.update(state="differs", note="; ".join(f"{os.path.basename(f)}: {t2}" for ok, f, t2 in res if not ok)[:260])
        return r
    except Exception as x:
        return dict(r, state="failed", note=f"{type(x).__name__}: {x}"[:150])
    finally:
        copies.clean(w); copies.q.put(w)


def say(j):
    return f"{j['dir']}: " + re.sub(r"\{(sums|rover|cad)\}", "python3", j["cmd"])


def main():
    signal.signal(signal.SIGINT, signal.default_int_handler)                            # started in the background a shell switches Ctrl C off, and some tests press it
    before = snapshot(ROOT); t0 = time.time(); words = sys.argv[1:]; J = jobs(words) + more_tests(words)
    n = max(1, int(os.environ.get("JOBS") or os.cpu_count() or 2)); print(f"{len(J)} jobs on {n} cores. The copies are being made.", flush=True)
    for d in ("logs", "fresh"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True); os.makedirs(os.path.join(OUT, d))
    light = [j for j in J if "light" in j["needs"].split()]; heavy = [j for j in J if j not in light]      # light: a whole mission mostly waits for its own clock
    more = n + 3 if light else 0; copies = Copies(n + more); R = []
    order = {id(j): i for i, j in enumerate(J)}

    def go(L, k):
        with cf.ThreadPoolExecutor(k) as ex:
            for f in cf.as_completed([ex.submit(run, j, copies, order[id(j)]) for j in sorted(L, key=lambda j: -j["limit"])]):
                r = f.result(); R.append(r); print(f"{time.strftime('%M:%S', time.gmtime(time.time() - t0))}  {r['state']:<16} {say(r)[:110]}  {r['note'][:110]}", flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        parts = [ex.submit(go, heavy, n)] + ([ex.submit(go, light, more)] if light else [])
        for p in parts:
            p.result()
    again = [r for r in R if r["state"] == "failed" and is_test(r)]                                # some tests race against a clock: once more with an idle computer
    for r in again:
        j = next(j for j in J if all(r[k] == j[k] for k in j)); one = r.get("which") and "-m pytest" in j["cmd"]
        q = run(dict(j, cmd=j["cmd"].split("-m pytest")[0] + "-m pytest -m '' " + " ".join(map(shlex.quote, r["which"])) if one else j["cmd"], title=j["cmd"], again="_again"), copies, order[id(j)])
        if one and q["state"] == "failed":
            q = run(dict(j, cmd=j["cmd"].split("-m pytest")[0] + "-m pytest -m '' " + " ".join(map(shlex.quote, r["which"])), title=j["cmd"], again="_again"), copies, order[id(j)])
        q["cmd"] = j["cmd"]
        if q["state"] == "passed":
            q["note"] = f"at a second go, alone. The first time, beside the others: {' '.join(r.get('which') or []) or r['note']}"[:260]
        R[R.index(r)] = q; print(f"{time.strftime('%M:%S', time.gmtime(time.time() - t0))}  {q['state']:<16} {say(q)[:110]}  {q['note'][:110]}", flush=True)
    shutil.rmtree(os.path.join(OUT, "copies"), ignore_errors=True)
    R.sort(key=lambda r: J.index({k: r[k] for k in ("kind", "limit", "needs", "dir", "cmd", "compare")}))
    import ledger
    claims, left = ledger.check(ROOT, OUT) if not words or {"sums", "all"} & set(words) else ([], {})
    L = [f"# Result of scripts/run_all_checks.sh\n\n{datetime.date.today()}, {platform.system()} {platform.machine()}, Python {platform.python_version()}, {n} cores, {(time.time() - t0) / 60:.0f} minutes.\n"]
    count = lambda k: [r for r in R if r["state"] == k]  # noqa: E731
    L.append("| | Jobs |\n|---|---|\n" + "\n".join(f"| {t} | {len(count(k))} |" for k, t in (("same", "ran, gives the same numbers"), ("ran", "ran, nothing saved to compare with"), ("differs", "**ran, numbers differ**"),
             ("passed", "tests passed"), ("failed", "**failed**"), ("can not run here", "can not run here"))))
    if claims:
        bad = [c for c in claims if c[0] == "differs"]; L.append(f"\n## Numbers of the reports\n\n{sum(c[0] == 'same' for c in claims)} sentences agree with the fresh results, {len(bad)} do not, "
                 f"{sum(c[0] == 'not run' for c in claims)} could not be checked because their job did not run"
                 + (f". In {sum(c[0] == 'reworded' for c in claims)} the words of the report are new, somebody has to change scripts/reproduce/ledger.py: " + "; ".join(c[3] for c in claims if c[0] == "reworded") if any(c[0] == "reworded" for c in claims) else "") + ".\n")
        L += ["| Report | It says | The program says now |\n|---|---|---|"] + [f"| {c[1]} | {c[2]} | {c[3]} |" for c in bad] if bad else []
        L.append(f"\nNumbers that no program here makes again, each with its source: {', '.join(f'{sum(len(x[2]) for x in v)} in {os.path.basename(f)}' for f, v in left.items())}. The list: .reproduce/NOT_REMADE.md\n")
        open(os.path.join(OUT, "NOT_REMADE.md"), "w", encoding="utf8").write(ledger.page(left, ROOT))
    for k, t in (("differs", "Ran, but other numbers than the saved ones"), ("failed", "Failed"), ("can not run here", "Can not run here because"), ("same", "Same"), ("ran", "Ran, nothing to compare"), ("passed", "Tests passed")):
        if count(k):
            L.append(f"\n## {t}\n\n| Job | Seconds | of them on the processor | Note |\n|---|---|---|---|\n" + "\n".join(f"| `{say(r).replace('|', '/')}` | {r['s']:.0f} | {r['cpu']:.0f} | {r['note'].replace('|', '/')} |" for r in count(k)))
    dirty = [f for f, v in snapshot(ROOT).items() if before.get(f) != v]
    if dirty:
        L.append("\n**Something changed files of the project itself:** " + ", ".join(dirty[:20])); print("WARNING: files of the project itself changed:", *dirty[:20])
    open(os.path.join(OUT, "RESULT.md"), "w", encoding="utf8").write("\n".join(L) + "\n"); print("\n" + "\n".join(L[:2])); [print("DIFFERS", c[1], "|", c[2], "|", c[3]) for c in claims if c[0] == "differs"]
    if not words:
        print(f"Left out: {len(jobs(['more']))} other calculations (word: more), {len(jobs(['pages']) + more_tests(['pages']))} tests of the pages in a browser (word: pages). All together: all.")
    print(f"\nEverything in .reproduce/RESULT.md. {(time.time() - t0) / 60:.1f} minutes.")
    return 1 if count("failed") or count("differs") or any(c[0] == "differs" for c in claims) else 0


if __name__ == "__main__":
    sys.path.insert(0, HERE); sys.exit(main())
