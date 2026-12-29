#!/usr/bin/env python3
"""Check the links and file paths in all tracked .md files. Only the standard library. Takes a few seconds.

  python3 check_links.py [REPO]          pages that describe the present
  python3 check_links.py [REPO] --all    history and archive pages too
  python3 check_links.py [REPO] --skipped   list the pages that were skipped, and why

What is checked, against the files git knows (that is what a visitor of the public copy sees):
  LINK   every relative link and picture, [x](path), ![x](path), <img src="path">, <a href="path">, and #headings
  PATH   every `path in backticks` that looks like a file or folder of this repository
Kinds of trouble:
  BROKEN     the file is nowhere
  UNTRACKED  the file is on this computer but not in git: a visitor cannot open it
Files that a program makes later (settings, calibration, mission results) are left out, see MADE_LATER; --later shows them.
Exit code 1 if anything is BROKEN or UNTRACKED.
"""
import fnmatch
import os
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote

# Pages that only describe the past. (pattern, why)
HISTORY = [
    ("*.tpl.md", "a template, not a page: its pictures are right in the finished page"),
    ("*.template.md", "a template, not a page: its links are right in the finished page"),
    ("kedge/vendor/*", "somebody else's library (three.js)"),
    ("originals/*", "source files, untouched on purpose"),
    ("knowledge/*", "old notes and plans, November"),
    ("review/*", "reviews of the November design"),
    ("docs/LOG.md", "log: each line describes its own day"),
    ("docs/review/*", "reviews of one day; they name the reviewer's own working files"),
    ("docs/test_runs/*", "record of one test run"),
    ("docs/README_dec2026_old.md", "old front page"),
    ("docs/README_sep2026.md", "old front page"),
    ("docs/build/README_draft.md", "old front page, draft"),
    ("docs/build/REPORT.md", "report on the November guide"),
    ("base/spec/panel/*", "design study of 3 November"),
    ("base/spec/proposals/*", "old proposal"),
    ("base/spec/BASE_SPEC.md", "spec of the base before D51"),
    ("base/spec/DECISIONS.md", "log of decisions: old rows name old files"),
    ("base/spec/REVIEW_*.md", "review of an older version"),
    ("base/cad/*", "notes on the parts of D49/D50"),
    ("base/out/base/*", "output of D49/D50"),
    ("base/out/show/*", "output of the November show build"),
    ("base/out/display/*", "output of the November display build"),
    ("base/out/system/NOTES.md", "notes on older simulations"),
    ("base/pack/*", "test pieces of D50"),
    ("base/physics/FINDINGS.md", "findings of November"),
    ("base/physics/REPORT.md", "report of November"),
    ("base/physics/SUMMARY.md", "summary of November"),
    ("kedge/dist_v3[0-6]/*", "packed copies of older darts"),
    ("kedge/dist_v29/*", "packed copy of an older dart"),
    ("kedge/out3[0-6]/*", "output of older darts"),
    ("kedge/HANDOVER_v26_original.md", "handover of v26"),
    ("kedge/DART_PHYSICS3?.md", "physics of older darts"),
    ("kedge/DART_V31_NOTES.md", "notes on v31"),
    ("kedge/V3[1-6]_*.md", "progress notes of older darts"),
    ("kedge/proto/*", "prototype drills of v32"),
    ("kedge/pack_proto/*", "prototype drills of v32"),
    ("kedge/review/*", "review of v35"),
    ("kedge/sim_righting/*", "simulation notes of v34"),
    ("kedge/gs/*", "ground station before the base"),
    ("kedge/fw/gs/*", "ground station before the base"),
    ("render/*", "film of 11 November (v35, D50)"),
    ("kedge/round10/*", "how to build the next dart: names files that only that build makes"),
]

# Files that a program makes on the user's own computer, and file names given as an example. Not trouble. (pattern, why)
MADE_LATER = [
    ("*shot_not_seen.json", "made on the Jetson after a shot nobody saw"),
    ("*.venv*", "Python environment, made by kedge/setup_mac.sh"),
    ("curve.png", "made by testkit/film_reader/any_film.py"), ("peak.jpg", "made by the film reader"), ("table.csv", "made by the film reader"),
    ("review.html", "made by the film reader"), ("corrections.json", "saved from the film reader's review page"), ("myfilm.mp4", "a name in an example command"),
    ("my_table.csv", "the student's own numbers of the pull experiment"), ("my_net.py", "a name in an example command"),
    ("try_alarm.csv", "written by the alarm's desk test"), ("drive.csv", "written by the alarm kit on a drive"), ("OUT.mp4", "a name in an example command"),
    ("*parts/toons/still_*.jpg", "made by the film program on a render machine"), ("*preview_ID.mp4", "a name in an example command"),
    ("*spec/motor_measured.json", "made by base/tools/measure_photo.py from the photos"),
    ("*motor_measured.json", "the same"), ("work/check_*.jpg", "made by photo.py motor solve"),
    ("picture.jpg", "made by base/tools/motor_day.py"), ("sentence.txt", "made by base/tools/motor_day.py"), ("*4_FIRST_check_sheet_PLA.3mf", "made by base/tools/motor_day.py"),
    ("*points.json", "filled in by hand for base/tools/measure_photo.py"),
    ("*my_pulls*.csv", "saved by the student from the page ENTER_PULLS or written by hand"),
    ("*sand_*.csv", "typed in by the student after the morning on sand"),
    ("*shot_not_seen.json", "written by the rover computer after a shot that nobody saw"),
    ("*settings.json", "made on the Jetson, not for git"),
    ("*calib/*", "made by the calibration on the Jetson"),
    ("*runs/*", "made by each mission on the Jetson"),
    ("*landing.png", "made by each mission"), ("*mosaic.png", "made by each mission"),
    ("*flightlog_shot*.json", "made by each mission"), ("*shots.csv", "made by each mission"),
    ("*pattern.png", "made by the camera calibration"), ("*snap_*.png", "made by the camera calibration"),
    ("out.pdf", "a name in an example command"), ("parts.npz", "made by docs/rover/sums/a_export.py"),
    ("*my_readings.csv", "the student's own numbers of the nail test"), ("morning_level.csv", "the numbers of the one morning test"), ("morning_up.csv", "the numbers of the one morning test"),
    ("*my_pulls.csv", "the student's own numbers of the garden test"), ("*my_day.csv", "the student's own numbers of the test sled"), ("sand_short.csv", "the numbers of the short morning on sand"), ("sand_day.csv", "the student's own numbers of the morning on sand"), ("newest.jpg", "made by the smart rover's desk test"), ("desk.txt", "made by the smart rover's desk test"),
    ("plan.csv", "made by docs/report/paper/experiment/draw.py"), ("reader.csv", "made by docs/report/paper/experiment/draw.py"), ("*experiment/results*", "made by docs/report/paper/experiment/analyse.py"),
    ("*testkit/results/*", "made by testkit/analyse.py from the measured numbers"),
    ("*test/out/*", "made by the tests of the dart's program"),
    ("*originals/measure_2026-11/*", "folder for the caliper photos, made by the builder"),
    ("*_FD1_03_S.mp4", "example of a file name"),
    ("film/sound*", "parts of the sound, made by docs/media/src/sound.py"),
    ("docs/competitions*", "the team's own notes, not in the public copy; the report says so. Only as `text`: a link to them is still trouble"),
]

EXT = {"md", "pdf", "py", "sh", "json", "png", "jpg", "jpeg", "svg", "html", "js", "mjs", "css", "3mf", "stl", "step", "stp",
       "npz", "csv", "txt", "h", "hpp", "cpp", "c", "ino", "zip", "gcode", "dxf", "dot", "rules", "service", "ini", "log",
       "yaml", "yml", "toml", "ipynb", "webp", "gif", "mp4", "job", "command"}
FENCE = re.compile(r"^\s*(```|~~~)")
MDLINK = re.compile(r"(!?)\[(?:[^\]\[]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REFDEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s+<?(\S+?)>?(?:\s|$)")
HTML = re.compile(r"<(?:img|a|source|video)\b[^>]*?\b(?:src|href)\s*=\s*[\"']([^\"']+)[\"']", re.I)
TICK = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
PATHCH = re.compile(r"^[A-Za-z0-9_.+*?\[\]\-/@]+$")


def sh(*a, cwd):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, check=True).stdout


class Repo:
    def __init__(self, root):
        self.root = root
        self.files = [f for f in sh("git", "ls-files", "-z", cwd=root).split("\0") if f]
        self.fset = set(self.files)
        self.dirs = {""}
        self.base = {}
        for f in self.files:
            self.base.setdefault(posixpath.basename(f), []).append(f)
            d = posixpath.dirname(f)
            while d and d not in self.dirs:
                self.dirs.add(d)
                d = posixpath.dirname(d)
        self.dbase = {}
        for d in self.dirs:
            self.dbase.setdefault(posixpath.basename(d), []).append(d)
        self.globs = {}

    def glob(self, pat):
        if pat not in self.globs:
            rx = re.compile(fnmatch.translate(pat.rstrip("/")))
            self.globs[pat] = any(rx.match(f) for f in self.files) or any(rx.match(d) for d in self.dirs)
        return self.globs[pat]

    def state(self, p):
        """OK, UNTRACKED or BROKEN for a path from the top of the repository."""
        p = posixpath.normpath(p) if p else ""
        if p in (".", ""):
            return "OK"
        if p.startswith(".."):
            return "BROKEN"
        if any(c in p for c in "*?["):
            return "OK" if self.glob(p) else "BROKEN"
        if p in self.fset or p in self.dirs or p + ".3mf" in self.fset:          # a print file may be named without its ending
            return "OK"
        return "UNTRACKED" if os.path.exists(os.path.join(self.root, p)) else "BROKEN"

    def hint(self, p, src):
        """Where the file probably is now."""
        b = posixpath.basename(p.rstrip("/"))
        cand = self.base.get(b) or self.dbase.get(b) or []
        if not cand:
            return ""
        top = src.split("/")[0]
        cand = sorted(cand, key=lambda c: (bool(why_history(c)), "dist_" in c, c.split("/")[0] != top, len(c)))
        return cand[0] + (" (and %d more)" % (len(cand) - 1) if len(cand) > 1 else "")


def why_history(f):
    for pat, why in HISTORY:
        if fnmatch.fnmatchcase(f, pat):
            return why
    return ""


def why_later(tok):
    t = re.sub(r"^(\.\.?/)+", "", tok)
    for pat, why in MADE_LATER:
        if fnmatch.fnmatchcase(t, pat) or fnmatch.fnmatchcase(t.rstrip("/") + "/", pat):
            return why
    return ""


def slug(h):
    h = re.sub(r"[`*]|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", h.strip().lower())
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")


def anchors(text):
    out, seen, fence = set(), {}, False
    for ln in text.splitlines():
        if FENCE.match(ln):
            fence = not fence
        m = None if fence else re.match(r"#{1,6}\s+(.*?)\s*#*$", ln)
        if m:
            s = slug(m.group(1))
            n = seen.get(s, 0)
            seen[s] = n + 1
            out.add(s if not n else "%s-%d" % (s, n))
        out.update(re.findall(r"(?:id|name)=[\"']([^\"']+)[\"']", ln))
    return out


def ancestors(d):
    while True:
        yield d
        if not d:
            return
        d = posixpath.dirname(d)


def check_path(repo, src, tok):
    """A `token`: None if it does not look like a repository path, else (state, where it should be)."""
    t = tok.strip().rstrip(".,;:")
    t = re.sub(r":\d+(-\d+)?$", "", t)                       # file.py:123
    t = re.sub(r"(\.py|\.md|\.sh|\.h|\.cpp)::?\w+$", r"\1", t)   # file.py::test
    t = t[2:] if t.startswith("./") else t
    if not t or not PATHCH.match(t) or t.startswith(("/", "-", "~", "@")) or "//" in t:
        return None
    here = posixpath.dirname(src)
    ext = t.rsplit(".", 1)[-1].lower() if "." in posixpath.basename(t) else ""
    if "/" in t.rstrip("/"):
        first = t.split("/")[0]
        if first == "..":
            p = posixpath.normpath(posixpath.join(here, t))
            s = repo.state(p)
            if s == "BROKEN":                                # part of a command that runs in a top folder (cd base; ...)
                s2 = repo.state(re.sub(r"^(\.\./)+", "", t))
                return (s2, re.sub(r"^(\.\./)+", "", t))
            return (s, p)
        worst = None
        for a in ancestors(here):
            p = posixpath.join(a, t)
            s = repo.state(p)
            if s == "OK":
                return ("OK", p)
            if s == "UNTRACKED":
                worst = ("UNTRACKED", p)
        if worst:
            return worst
        # part of a path from some other folder ("cad/lib/fits.py" written in docs/)
        if not any(c in t for c in "*?["):
            tail = "/" + t.rstrip("/")
            if any(c == t or c.endswith(tail) for c in repo.base.get(posixpath.basename(tail), [])) or \
               any(c.endswith(tail) for c in repo.dbase.get(posixpath.basename(tail), [])):
                return ("OK", t)
        elif repo.glob("*/" + t):
            return ("OK", t)
        known = any(posixpath.join(a, first) in repo.dirs for a in ancestors(here)) or first in repo.dbase
        if known and (ext in EXT or t.endswith("/") or first in repo.dirs):
            return ("BROKEN", t)
        return None
    if ext in EXT and not t.startswith("."):                 # a bare file name
        stem = t.rsplit(".", 1)[0]
        if not stem or stem in ("*",):
            return None
        if any(c in t for c in "*?["):
            return ("OK", t) if repo.glob(t) or repo.glob("*/" + t) else ("BROKEN", t)
        if t in repo.base:
            return ("OK", t)
        for a in ancestors(here):
            if os.path.exists(os.path.join(repo.root, a, t)):
                return ("UNTRACKED", posixpath.join(a, t))
        return ("BROKEN", t)
    return None


def check_file(repo, src, cache):
    text = open(os.path.join(repo.root, src), encoding="utf-8", errors="replace").read()
    here = posixpath.dirname(src)
    found, fence = [], False
    for n, ln in enumerate(text.splitlines(), 1):
        if FENCE.match(ln):
            fence = not fence
            continue
        if fence:
            continue
        plain = TICK.sub(lambda m: " " * len(m.group(0)), ln)
        targets = [m.group(2) for m in MDLINK.finditer(ln) if plain[m.start()] != " "]
        targets += [m.group(1) for m in REFDEF.finditer(plain)] + HTML.findall(plain)
        for t in targets:
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.\-]*:", t) or t.startswith("//"):
                continue
            path, _, frag = t.partition("#")
            path = unquote(path.split("?")[0])
            p = src if not path else posixpath.normpath(path.lstrip("/") if path.startswith("/") else posixpath.join(here, path))
            s = repo.state(p)
            if s != "OK":
                found.append((n, "LINK", s, t, repo.hint(p, src)))
            elif frag and p.endswith(".md"):
                if p not in cache:
                    cache[p] = anchors(open(os.path.join(repo.root, p), encoding="utf-8", errors="replace").read())
                if unquote(frag).lower() not in cache[p]:
                    found.append((n, "LINK", "BROKEN", t, "no such heading in " + p))
        for m in TICK.finditer(ln):
            for tok in m.group(1).split():
                r = check_path(repo, src, tok)
                if r and r[0] != "OK" and ("--later" in sys.argv or not why_later(tok)):
                    found.append((n, "PATH", r[0], tok, r[1] if r[0] == "UNTRACKED" else repo.hint(tok, src)))
    return found


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = sh("git", "rev-parse", "--show-toplevel", cwd=args[0] if args else ".").strip()
    repo = Repo(root)
    pages = [f for f in repo.files if f.endswith(".md") and os.path.isfile(os.path.join(root, f))]
    skip = [] if "--all" in sys.argv else [(f, why_history(f)) for f in pages if why_history(f)]
    skipped = {f for f, _ in skip}
    if "--skipped" in sys.argv:
        for f, why in skip:
            print("%s: %s" % (f, why))
        return 0
    bad, cache = 0, {}
    for f in pages:
        if f in skipped:
            continue
        for n, kind, state, tok, hint in check_file(repo, f, cache):
            bad += 1
            print("%s:%d: %s %s %s%s" % (f, n, kind, state, tok, "  -> " + hint if hint else ""))
    print("%d pages checked, %d history pages skipped, %d to repair" % (len(pages) - len(skipped), len(skipped), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
