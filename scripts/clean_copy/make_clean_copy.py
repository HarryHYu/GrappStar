#!/usr/bin/env python3
"""Makes a clean copy of the project for judges and other strangers, in an empty folder on this computer. Puts nothing online.

  python3 scripts/clean_copy/make_clean_copy.py ~/clean_copy                 copy and check, about two minutes
  python3 scripts/clean_copy/make_clean_copy.py ~/clean_copy --tests quick   and run the short tests inside a second fresh copy
  python3 scripts/clean_copy/make_clean_copy.py ~/clean_copy --tests all     and the long ones too, about an hour
  python3 scripts/clean_copy/make_clean_copy.py ~/clean_copy --accept        after you have looked at the new files it named

What goes in stands in allow.txt, and only that. Files that came into an allowed folder since the last accepted run are named, and the program stops:
somebody has to look at them first (seen.txt holds the accepted names).
It reads what is saved in git (--ref, normally dart-v1), not what lies half finished in the folder.
Three things are changed on the way, only in the copy: links to files that stay out become plain words, the WiFi password becomes "your own", and the
page README.md is written for a stranger. The project itself, its git history and everything else on this computer are not touched.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_clean_copy as cc  # noqa: E402
import wifi_outside  # noqa: E402

QUICK = [
    ("program of the launcher", "sh firmware/base/test/run_tests.sh"),
    ("program of the dart", "sh firmware/dart/test/run_tests.sh"),
    ("test kit", "{py} -m pytest -q testkit/tests"),
    ("sums of the test kit's page", "node testkit/tests/enter_sums_test.js"),
    ("paper's analysis", "cd docs/report/paper/experiment && {py} test_analyse.py"),
    ("website", "{py} site/src/check.py"),
]
LONG = [
    ("program of the rover's computer", "cd jetson && {jpy} -m pytest -q"),
    ("the same, slow tests", "cd jetson && make -s -C tools/basesim && {jpy} -m pytest -q -m slow"),
    ("whole missions", "PY={jpy} sh systest/batch.sh 2"),
]


def git(*a, binary=False):
    r = subprocess.run(("git", "-C", ROOT) + a, capture_output=True)
    if r.returncode:
        sys.exit("git says: " + r.stderr.decode("utf8", "ignore").strip())
    return r.stdout if binary else r.stdout.decode("utf8")


def rx(p):
    return re.compile(re.escape(p).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*") + r"\Z")


def allow_list(path):
    out = []
    for n, l in enumerate(open(path, encoding="utf8"), 1):
        l = l.strip()
        if l and l[0] != "#":
            p = [x.strip() for x in l.split("|")]
            if len(p) != 3 or not all(p) or p[1].startswith(("*", "/", "!")) or ".." in p[1]:
                sys.exit(f"{path}, line {n}: must be   section | files | why   and the files must begin with a folder's name")
            out.append(p)
    return out


def choose(rules, files):
    """{file: section}. A line that fits nothing is a mistake: the file was moved, or the line is wrong."""
    got, empty = {}, []
    for s, p, _ in rules:
        r = rx(p); m = [f for f in files if r.match(f)]
        if not m:
            empty.append(p)
        for f in m:
            got.setdefault(f, s)
    return got, empty


def own_names():
    """Names and accounts out of the project's own git history, so that none has to be written into a program."""
    w = set()
    for n in set(git("log", "--all", "--format=%an").split("\n")):
        if n and not re.search(r"(?i)claude|bot\b|github|noreply|worker|helper", n):
            w.add(n); parts = re.findall(r"[A-Z][a-z]+|[a-z]{4,}", n)
            w.update(p for p in parts if len(p) >= 4)
            if len(parts) > 1:
                w.add(" ".join(parts))
    m = re.search(r"[:/]([\w-]+)/[\w.-]+?(?:\.git)?\s*$", git("config", "--get", "remote.origin.url"))
    if m:
        w.add(m[1])
    return sorted(w)


def unlink(text, f, inside, dirs):
    """Links to files that stay out become plain words. Returns the text and how many."""
    n = 0

    def one(m):
        nonlocal n
        u = m[2]
        if re.match(r"(?i)https?:|mailto:|#", u):
            return m[0]
        q = os.path.normpath(os.path.join(os.path.dirname(f), u.split("#")[0])).replace(os.sep, "/")
        if q in inside or q in dirs:
            return m[0]
        n += 1
        return m[1]
    return re.sub(r"(?<!!)\[((?:[^\]\[]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", one, text), n


def table(got, size, rules):
    secs, out = [], ["| Part | Files | Size |", "|---|---|---|"]
    for s, _, _ in rules:
        if s not in secs:
            secs.append(s)
    for s in secs:
        fs = [f for f in got if got[f] == s]
        out.append(f"| {s} | {len(fs)} | {sum(size[f] for f in fs) / 1e6:.1f} MB |")
    out.append(f"| **all** | **{len(got)}** | **{sum(size[f] for f in got) / 1e6:.0f} MB** |")
    return "\n".join(out)


WHY_OUT = [("docs/next_version", "studies of the next machine: another project, still changing every day"), ("docs/student", "the builder's own envelopes, copies of sheets"),
           ("docs/learn", "practice for the team"), ("docs/classpack", "sheets for a school lesson"), ("docs/build", "daily plans and the long guide, written to one person, with links to private pages"),
           ("docs/media", "the single films and the programs that made them; the one minute film is in"), ("docs/report", "plans for filming and for the next weeks"),
           ("docs/review", "reviews of single days; the second sums are in"), ("docs/safety", "two letters that need a parent's own words"), ("kedge", "old darts, and everything the drawing program makes again"),
           ("base", "old launchers, and everything the drawing program makes again"), ("render", "film of an older version"), ("jetson_smart", "a first try at a smarter rover, not part of this machine"),
           ("site", "the programs that build the website"), ("scripts", "tools for the team"), ("jetson", "an old report and an old printed guide"), ("", "working notes, old plans and old files")]


def contents(path, got, size, rules, day):
    out = [f"# What is in the clean copy, and what stays out\n\nMade by make_clean_copy.py --list, state of the project on {day}. Do not change it by hand.\n\n{table(got, size, rules)}\n\n## In\n\n| Part | Files | Number | Size | Why |\n|---|---|---|---|---|"]
    for s, p, why in rules:
        fs = [f for f in size if rx(p).match(f)]
        out.append(f"| {s} | `{p}` | {len(fs)} | {sum(size[f] for f in fs) / 1e6:.2f} MB | {why} |")
    out.append("\n## Out\n\nEverything that is not on the list. Sorted by folder:\n\n| Folder | Files | Size | What it is |\n|---|---|---|---|")
    rest = {}
    for f in size:
        if f not in got:
            k = next(d for d, _ in WHY_OUT if not d or f.startswith(d + "/")); rest.setdefault(k, []).append(f)
    for d, why in WHY_OUT:
        if d in rest:
            out.append(f"| {'`' + d + '`' if d else 'everything else'} | {len(rest[d])} | {sum(size[f] for f in rest[d]) / 1e6:.1f} MB | {why} |")
    n = [f for f in size if f not in got]
    out.append(f"| **all** | **{len(n)}** | **{sum(size[f] for f in n) / 1e6:.0f} MB** | and the whole git history |")
    open(path, "w", encoding="utf8").write("\n".join(out) + "\n")


def tests(dest, which, py, jpy):
    bad = 0
    with tempfile.TemporaryDirectory(prefix="clean_copy_test_") as t:
        fresh = os.path.join(t, "copy"); shutil.copytree(dest, fresh)
        for name, cmd in QUICK + (LONG if which == "all" else []):
            t0 = time.time()
            r = subprocess.run(["sh", "-c", cmd.format(py=py, jpy=jpy)], cwd=fresh, capture_output=True, text=True, errors="ignore")
            last = [l for l in (r.stdout + r.stderr).split("\n") if l.strip()]
            print(f"{'PASS' if r.returncode == 0 else 'FAIL'}  {name} ({time.time() - t0:.0f} s): {last[-1][:150] if last else ''}", flush=True)
            if r.returncode:
                bad += 1; print("      " + "\n      ".join(x[:200] for x in last[-25:]))
    return bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("--ref", default="dart-v1"); a.add_argument("--accept", action="store_true")
    a.add_argument("--tests", choices=["no", "quick", "all"], default="no"); a.add_argument("--allow", default=os.path.join(HERE, "allow.txt"))
    a.add_argument("--list", action="store_true", help="also write CONTENTS.md: what is in and what stays out, with sizes")
    a.add_argument("--py", default=sys.executable, help="Python with the packages of the test kit")
    a.add_argument("--jpy", default=sys.executable, help="Python with numpy below 2, opencv, pyserial, pytest")
    a = a.parse_args(); dest = os.path.abspath(a.folder)
    if os.path.exists(dest) and (not os.path.isdir(dest) or os.listdir(dest)):
        sys.exit(f"STOP: {dest} is not an empty folder. I delete nothing. Give me a new name.")
    if (os.path.realpath(dest) + os.sep).startswith(os.path.realpath(ROOT) + os.sep):
        sys.exit("STOP: the copy must not lie inside the project.")

    size = {}
    for l in git("ls-tree", "-r", "-l", "-z", a.ref).split("\0"):
        if l:
            head, f = l.split("\t", 1); mode, kind, _, n = head.split()
            if kind == "blob" and mode != "120000":
                size[f] = int(n)
    rules = allow_list(a.allow); got, empty = choose(rules, sorted(size))
    if empty:
        sys.exit("STOP: these lines of allow.txt fit no file:\n   " + "\n   ".join(empty))
    seen_file = os.path.join(os.path.dirname(os.path.abspath(a.allow)), "seen.txt")
    seen = set(open(seen_file, encoding="utf8").read().split("\n")) if os.path.exists(seen_file) else set()
    new = [f for f in got if f not in seen]
    if new and not a.accept:
        sys.exit(f"STOP: {len(new)} files are new since somebody last looked. Look at them, then run again with --accept:\n   " + "\n   ".join(new[:60]))
    if a.accept:
        open(seen_file, "w", encoding="utf8").write("\n".join(sorted(got)) + "\n")

    os.makedirs(dest, exist_ok=True)
    tar = subprocess.Popen(["git", "-C", ROOT, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for f in got:
        tar.stdin.write(f"{a.ref}:{f}\n".encode()); tar.stdin.flush()
        n = int(tar.stdout.readline().split()[2]); b = tar.stdout.read(n); tar.stdout.read(1)
        p = os.path.join(dest, f); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(b)
        if f.endswith((".sh", ".command")) or b[:2] == b"#!":
            os.chmod(p, 0o755)
    tar.stdin.close(); tar.wait()

    dirs = set()
    for f in list(got) + ["README.md"]:
        d = os.path.dirname(f)
        while d:
            dirs.add(d); d = os.path.dirname(d)
    cut = 0
    for f in got:
        if f.endswith(".md"):
            p = os.path.join(dest, f); t, n = unlink(open(p, encoding="utf8").read(), f, set(got) | {"README.md"}, dirs)
            if n:
                open(p, "w", encoding="utf8").write(t); cut += n
    old = wifi_outside.old_password(dest); wifi = wifi_outside.apply(dest)
    day = git("log", "-1", "--format=%cd", "--date=format:%d %B %Y", a.ref).strip().lstrip("0")
    readme = open(os.path.join(HERE, "README_for_strangers.md"), encoding="utf8").read()
    open(os.path.join(dest, "README.md"), "w", encoding="utf8").write(readme.replace("{DAY}", day).replace("{TABLE}", table(got, size, rules)))
    if a.list:
        contents(os.path.join(HERE, "CONTENTS.md"), got, size, rules, day)
    print(f"{len(got)} files copied to {dest}\n{table(got, size, rules)}\n{cut} links to files that stay out are plain words now. WiFi password taken out of {wifi} files.")

    names = own_names()
    if not names:
        sys.exit("NOT CLEAN: found no name in the git history to look for. A shallow copy? Then the check would be blind.")
    if not os.path.exists(cc.PRIVATE_WORDS):
        print(f"Only the {len(names)} names out of the git history are looked for. Other names (friends, school, street) belong into {cc.PRIVATE_WORDS}, one per line.")
    c = cc.Check(dest, names)
    if old:
        c.rules.append(wifi_outside.rule(old))
    bad = c.run(); cc.report(bad)
    for k, f, why in sorted(set(c.excused)):
        print(f"   allowed: {k} in {f}: {why}")
    fails = tests(dest, a.tests, a.py, a.jpy) if a.tests != "no" and not bad else 0
    if a.tests != "no" and bad:
        print("The tests were not run: first make it clean.")
    sys.exit(1 if bad or fails else 0)


if __name__ == "__main__":
    main()
