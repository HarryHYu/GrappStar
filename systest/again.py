#!/usr/bin/env python3
"""Runs all whole missions with the programs of today and compares them, one by one, with a run before.

    python3 systest/again.py                      all missions, two at a time, about 45 minutes, then the comparison
    python3 systest/again.py --minutes 9          starts no new mission after 9 minutes. The same command again goes on where it stopped
    python3 systest/again.py --at 53709d73        the same, but with all programs as they were at that commit (a full copy of the project is
                                                 needed). They belong together: the rover's program of today refuses to pull with an older dart
    python3 systest/again.py --compare A.json B.json     only compares two records (A before, B after)
    python3 systest/again.py --real-time -n 4    all missions with the launcher at its true speed, about 40 minutes. Without it the launcher runs
                                                 twice as fast as the dart and the rover, and waiting times that are too short do not show
    python3 systest/again.py --check             one second: has any program changed since the newest record? Then it is time to run again

It works on a copy of the programs (systest/runs/again/), so you can go on changing files while it runs. A program that changed gets
a new copy and starts from zero. The record goes to systest/results/, the comparison to systest/results/COMPARED.md.
Everything is a simulation: no motor, no soil, no dart. Exit code 0 only when every mission ran, passed, and none is worse than before."""
import argparse, difflib, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK, KEEP = os.path.join(ROOT, "systest", "runs", "again"), os.path.join(ROOT, "systest", "results")
DART = "firmware/dart/kedge_dart"
PARTS = ["firmware/base/grappstar_base", "firmware/base/test/sim.h", DART, "firmware/dart/sim", "jetson/grappstar", "systest/harness.py", "systest/base_shim.cpp"]
PULLS = ("CHECK:tension", "TOW:tension")
TEXT = (".h", ".hpp", ".cpp", ".ino", ".py", ".js", ".html", ".css", ".json", ".yaml", ".toml", "Makefile")


def git(*a): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, check=True).stdout


def files(top, part):
    p = os.path.join(top, part)
    if os.path.isfile(p): return [part]
    return sorted(os.path.relpath(f, top) for f in glob.glob(p + "/**/*", recursive=True) if f.endswith(TEXT) and os.path.isfile(f))


def mark(top, parts):
    h = hashlib.sha256()
    for part in parts:
        for f in files(top, part): h.update(f.encode()); h.update(open(os.path.join(top, f), "rb").read())
    return h.hexdigest()[:10]


def find(top, f, rx): return re.search(rx, open(os.path.join(top, f), encoding="utf-8").read())[1]


def now():
    """the versions of today, for papers that other programs make"""
    try: dart = find(ROOT, DART + "/kedge_logic.h", r'KEDGE_FW_NUMBER "([\d.]+)"')
    except TypeError: dart = "?"
    return {"dart": dart, "launcher": find(ROOT, "firmware/base/grappstar_base/base_logic.h", r'GB_FW_VERSION "base-([\d.]+)"'), "day": time.strftime("%-d %B %Y", time.gmtime()),
            "dart_mark": mark(ROOT, [DART]), "rest_mark": mark(ROOT, [p for p in PARTS if p != DART])}


def copy(commit, real=False):
    """a copy of the programs, of today or of an older commit. Returns its folder and what is in it"""
    tmp = os.path.join(WORK, "new%d" % os.getpid())
    skip = shutil.ignore_patterns("runs*", "build", "__pycache__", "*.o", "kedge_sim", "results", ".venv", "node_modules")
    if commit:
        os.makedirs(tmp)
        with tarfile.open(fileobj=io.BytesIO(git("archive", commit, "firmware", "jetson", "systest"))) as t: t.extractall(tmp, filter="data")
    else:
        for d in ("firmware", "jetson", "systest"): shutil.copytree(os.path.join(ROOT, d), os.path.join(tmp, d), ignore=skip)
    logic = DART + "/kedge_logic.h"
    try: dart = find(tmp, logic, r'KEDGE_FW_NUMBER "([\d.]+)"')
    except TypeError: dart = find(tmp, logic, r'FW_VERSION = "kedge-dart-v([\d.]+)"')
    w = {"dart": dart, "launcher": find(tmp, "firmware/base/grappstar_base/base_logic.h", r'GB_FW_VERSION "base-([\d.]+)"'), "dart_mark": mark(tmp, [DART]),
         "rest_mark": mark(tmp, [p for p in PARTS if p != DART]), "older": bool(commit), "real_time": real, "started": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    try: w["commit"] = git("rev-parse", "--short=8", commit or "HEAD").decode().strip()
    except (OSError, subprocess.CalledProcessError): w["commit"] = "unknown"
    top = os.path.join(WORK, f"dart{dart}_{w['dart_mark'][:6]}_{w['rest_mark'][:6]}" + ("_real_time" if real else ""))
    if os.path.isdir(top): shutil.rmtree(tmp); w = json.load(open(os.path.join(top, "what.json")))
    else: json.dump(w, open(os.path.join(tmp, "what.json"), "w"), indent=1); os.replace(tmp, top)
    return top, w


def short(r, about):
    """what counts of one mission"""
    peak = [v for k, v in (r.get("plant_max") or {}).items() if k in PULLS and v is not None]       # not the jerk of the rope at the shot
    return {"about": about, "asked": [c["check"] for c in r["checks"]], "pass": bool(r.get("pass")), "end": r.get("mission_state"), "error": str(r.get("error") or ""), "checks_ok": sum(c["ok"] for c in r["checks"]), "checks": len(r["checks"]),
            "failed": [f"{c['check']}: {c['detail']}" for c in r["checks"] if not c["ok"]], "seconds": r.get("duration_s"), "highest_pull_n": max(peak, default=0),
            "steps": r.get("steps"), "dart": r.get("dart_phases"), "events": r.get("events"), "questions": [f"{p['step']}: {p['text'][:90]} -> {p['answer']}" for p in r.get("prompts", [])]}


def run(top, n, minutes, real=False):
    about = dict(l.split(None, 1) for l in subprocess.run([sys.executable, "systest/harness.py", "--list"], cwd=top, capture_output=True, text=True, check=True).stdout.splitlines()); names = list(about)
    out = lambda s: os.path.join(top, "done", s + ".json")
    os.makedirs(os.path.join(top, "done"), exist_ok=True)
    subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'systest'); import harness; harness.build()"], cwd=top, check=True)
    todo, going, t0 = [s for s in names if not os.path.exists(out(s))], {}, time.time()
    print(f"{len(names) - len(todo)} of {len(names)} are done, {len(todo)} to go", flush=True)
    try:
        while todo or going:
            while todo and len(going) < n and time.time() - t0 < minutes * 60:
                s = todo.pop(0); shutil.rmtree(os.path.join(top, "systest", "runs", s), ignore_errors=True)
                going[s] = subprocess.Popen([sys.executable, "systest/harness.py", "--scenario", s, "--speed", "1" if real else "2"], cwd=top, stdout=open(os.path.join(top, "done", s + ".log"), "w"), stderr=subprocess.STDOUT)
                time.sleep(5)
            if not going: break
            for s, p in list(going.items()):
                if p.poll() is None: continue
                del going[s]; f = os.path.join(top, "systest", "runs", s, "summary.json")
                r = short(json.load(open(f)), about[s]) if os.path.exists(f) else {"about": about[s], "asked": [], "pass": False, "end": None, "error": f"the harness broke off, see {s}.log", "checks_ok": 0, "checks": 0, "failed": ["no result"], "seconds": None, "highest_pull_n": None, "steps": [], "dart": [], "events": [], "questions": []}
                json.dump(r, open(out(s) + ".tmp", "w"), indent=1); os.replace(out(s) + ".tmp", out(s))
                print(f"{'PASS' if r['pass'] else 'FAIL'}  {s:22} {r['seconds']} s  {'; '.join(r['failed'])[:200]}", flush=True)
            time.sleep(1)
    finally:
        for p in going.values(): p.terminate()
        for p in going.values(): p.wait()
    return names, {s: json.load(open(out(s))) for s in names if os.path.exists(out(s))}


def asked(a, b):
    """questions that only one of the two runs has. The same question in other words is not new; the camera's verdict on the landing changes from run to run"""
    k = lambda r: [(q.split(":")[0], re.sub(r"[\d.]+", "#", q.split(": ", 1)[1]).split(" -> ")[0]) for q in r["questions"] if not q.startswith("LANDING_ZONE")]
    x, y = k(a), k(b)
    for q in list(x):
        near = [z for z in y if z[0] == q[0] and difflib.SequenceMatcher(None, z[1], q[1]).ratio() > .6]
        if near: x.remove(q); y.remove(near[0])
    return [f"{s}: {w}" for s, w in x], [f"{s}: {w}" for s, w in y]


def differ(a, b, clock=True):
    """same, better or worse, and in what. Time counts only from 5 percent and 10 seconds on, pull from 3 N on: smaller steps come from the computer"""
    why = []; changed = a["about"] != b["about"] or set(a["asked"]) != set(b["asked"])
    if changed: why.append("**the test itself was changed.** Before: " + a["about"] + ". Now: " + b["about"] if a["about"] != b["about"] else "other checks: " + "; ".join(sorted(set(a["asked"]) ^ set(b["asked"]))))
    if a["pass"] != b["pass"]: why.append("now passes" if b["pass"] else "now fails: " + "; ".join(b["failed"]))
    for k, w in (("end", "ends"), ("steps", "steps"), ("dart", "the dart's states"), ("events", "the launcher's reports")):
        if a[k] != b[k]:
            x, y = a[k] or [], b[k] or []
            if k == "end": why.append(f"ended {x}, now {y}"); continue
            gone, new = [q for q in x if x.count(q) > y.count(q)], [q for q in y if y.count(q) > x.count(q)]
            uniq = lambda l: "; ".join(dict.fromkeys(l)) or "nothing"
            why.append(f"{w}: gone {uniq(gone)}, new {uniq(new)}" if gone or new else f"{w}: other order")
    slow = None
    if clock and a["seconds"] and b["seconds"] and abs(b["seconds"] - a["seconds"]) > max(10, .05 * a["seconds"]): slow = b["seconds"] > a["seconds"]; why.append(f"{a['seconds']:.0f} s, now {b['seconds']:.0f} s")
    if a["highest_pull_n"] is not None and b["highest_pull_n"] is not None and abs(b["highest_pull_n"] - a["highest_pull_n"]) > 3: why.append(f"highest pull {a['highest_pull_n']:.0f} N, now {b['highest_pull_n']:.0f} N")
    if a["pass"] != b["pass"]: return ("better" if b["pass"] else "worse"), why
    if not b["pass"]: return "fails in both", why
    return ("another test, passes" if changed else "same" if not why else "slower" if slow else "faster" if slow is False else "passes, another way"), why


def compare(fa, fb):
    A, B = json.load(open(fa)), json.load(open(fb)); a, b = A["missions"], B["missions"]
    name = lambda w: ("launcher at its true speed, " if w.get("real_time") else "launcher at double speed, ") + f"dart program {w['dart']}, launcher program {w['launcher']}, project at {w['commit']}"
    rows, worse = [], []; real = B["what"].get("real_time", False) != A["what"].get("real_time", False)
    home = sum(r["pass"] and r["end"] == "DONE" for r in b.values()); early = [s for s in b if b[s]["pass"] and b[s]["end"] != "DONE"]
    for s in b:
        kind, why = differ(a[s], b[s], not real) if s in a else ("new mission", [])
        if kind in ("worse", "fails in both") or (kind == "new mission" and not b[s]["pass"]): worse.append(s)
        rows.append(f"| `{s}` | {'passed' if s in a and a[s]['pass'] else 'failed' if s in a else ''} | {'passed' if b[s]['pass'] else 'FAILED'} | **{kind}** | {'' if b[s]['highest_pull_n'] is None else '%.0f N' % b[s]['highest_pull_n']} | {'<br>'.join(why).replace('|', '/')} |")
    talk = {}
    for s in b:
        for i, l in enumerate(asked(a[s], b[s]) if s in a else ([], [])):
            for q in set(l): talk.setdefault((i, q), []).append(s)
    ok = lambda m: f"{sum(r['pass'] for r in m.values())} of {len(m)}"
    o = ["# Whole missions, run again and compared", "", "Made by `systest/again.py`, do not change by hand. All of it is a simulation: no motor, no soil and no dart was in it.", "",
         f"- **Before:** {name(A['what'])}, run {A['what']['started']}: **{ok(a)} passed.**", f"- **Now:** {name(B['what'])}, run {B['what']['started']}: **{ok(b)} passed.**",
         f"- **What \"passed\" means now:** in {home} the mission ran to its end with the dart back home." + (f" In {len(early)} the right answer is to stop before that, and it stopped: {', '.join(early)}." if early else ""),
         "- **Between the two:** " + ("only the dart's program is different." if A["what"]["rest_mark"] == B["what"]["rest_mark"] else "the launcher's or the rover's program or the pretend world changed too, so a difference need not come from the dart."), "",
         "| Mission | Before | Now | Result | Highest pull on the dart now | What is different |", "|---|---|---|---|---|---|"] + rows + ["", "Time counts as different from 5 percent and 10 seconds on, the highest pull (test pull and tow) from 3 N on. Smaller steps come from the computer itself.", "", "## Questions to the person", ""]
    o += [f"- {'Only before' if i == 0 else 'New'}, in {len(m)} of {len(b)} missions" + (f" ({', '.join(m)})" if len(m) < 6 else "") + f": \"{q}\"" for (i, q), m in sorted(talk.items(), key=lambda z: (-len(z[1]), z[0]))] or ["The same in both."]
    o += ["", "Only the first 90 letters of a question are kept. A number stands as #.", ""]
    open(os.path.join(KEEP, "COMPARED_REAL_TIME.md" if real else "COMPARED.md"), "w", encoding="utf-8").write("\n".join(o))
    gone = [s for s in a if s not in b]
    print("\n".join(rows)); print(f"before {ok(a)}, now {ok(b)}; worse or failing: {', '.join(worse) or 'none'}" + (f"; not run now: {', '.join(gone)}" if gone else "")); return worse or gone


def records():
    """oldest first; a run of an older commit (--at) comes before all the others, whenever it ran"""
    return sorted(glob.glob(KEEP + "/dart*.json"), key=lambda x: (lambda w: (not w["older"], w["started"]))(json.load(open(x))["what"]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--at", default="", metavar="COMMIT"); p.add_argument("-n", type=int, default=2, help="missions at a time"); p.add_argument("--minutes", type=float, default=1e6)
    p.add_argument("--compare", nargs=2, metavar=("BEFORE", "NOW")); p.add_argument("--before", default="", help="the record to compare with; without it the newest other one")
    p.add_argument("--check", action="store_true"); p.add_argument("--real-time", action="store_true"); a = p.parse_args(); os.makedirs(KEEP, exist_ok=True); os.makedirs(WORK, exist_ok=True)
    if a.check:
        w = json.load(open(records()[-1]))["what"]
        new = [n for n, was, now in (("the dart's program", w["dart_mark"], mark(ROOT, [DART])), ("the launcher's or the rover's program or the pretend world", w["rest_mark"], mark(ROOT, [p for p in PARTS if p != DART]))) if was != now]
        print(f"newest record: dart {w['dart']}, launcher {w['launcher']}, {w['started']}. " + ("Changed since: " + " and ".join(new) + ". Run systest/again.py" if new else "Nothing changed since.")); return 1 if new else 0
    if a.compare: return 1 if compare(*a.compare) else 0
    top, what = copy(a.at, a.real_time); print("dart", what["dart"], "launcher", what["launcher"], "in", os.path.relpath(top, ROOT), flush=True)
    names, got = run(top, a.n, a.minutes, a.real_time)
    if len(got) < len(names): print(f"{len(got)} of {len(names)} done. The same command goes on."); return 3
    f = os.path.join(KEEP, ("real_time_" if a.real_time else "") + f"dart{what['dart']}_launcher{what['launcher']}_{what['dart_mark'][:6]}{what['rest_mark'][:6]}.json")
    json.dump({"what": what, "missions": got}, open(f, "w"), indent=1); print("record:", os.path.relpath(f, ROOT))
    others = [x for x in records() if x != f]
    before = a.before or (others[-1] if others else "")
    if before: return 1 if compare(*((f, before) if a.at and not a.before else (before, f))) else 0      # an older commit is the "before"
    return 0 if all(r["pass"] for r in got.values()) else 1


if __name__ == "__main__": sys.exit(main())
