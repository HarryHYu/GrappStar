#!/usr/bin/env python3
"""Looks through a finished clean copy and fails loudly when something private or broken is in it.

  python3 check_clean_copy.py FOLDER [--word NAME ...]

make_clean_copy.py calls it by itself and hands over the names it finds in the project's git history. Extra names (a friend, a school, a street)
stand one per line in ~/.config/grappstar/private_words, outside every project. This program holds no private word itself.
What it prints never repeats the private text, only the kind, the file and the line.
Needs pdftotext (poppler-utils), and the Python packages pypdf and pillow. If one is missing, the check FAILS: a file nobody looked into is not clean.
Exit code 0 = nothing found, 1 = something found.
"""
import argparse
import io
import multiprocessing
import os
import posixpath
import re
import shutil
import subprocess
import sys
import zipfile
from html.parser import HTMLParser
from urllib.parse import unquote

LIMIT = 20_000_000
PRIVATE_WORDS = os.path.expanduser("~/.config/grappstar/private_words")
TEXT = {".md", ".txt", ".py", ".sh", ".js", ".mjs", ".html", ".css", ".json", ".csv", ".svg", ".h", ".hpp", ".cpp", ".c", ".ino", ".yml", ".ini", ".tex",
        ".bib", ".dot", ".rules", ".service", ".toml", ".cfg", ".command", ".step", ""}

# kind, pattern. Searched in every file, also inside zip and 3mf files and in the words and links of a PDF.
RULES = [
    ("mail address", re.compile(r"(?<![\w.+-])(?!git@)[A-Za-z0-9][\w.+-]*@(?:[A-Za-z0-9-]+\.)+(?:com|org|net|edu|gov|au|io|dev|uk|de|me|info)\b")),
    ("home path", re.compile(r"(?<![\w.])/(?:home|Users)/[A-Za-z][\w.-]*|C:\\Users\\\w+")),
    ("private page", re.compile(r"claude\.ai/(?:artifact|code|chat|share|project)|session_01[A-Za-z0-9]{8}")),
    ("chat text", re.compile(r"(?i)\b(?:owner|builder|student|user|human)(?:'s words)?\s*:\s*[\"\u201c]|<pasted|^\s*(?:Human|Assistant):", re.M)),
    ("swear word", re.compile(r"(?i)\b(?:fuck\w*|shit\w*|bullshit|bitch\w*|asshole|bastard|wtf|dumbass|crap)\b")),
    ("competition draft", re.compile(r"\bConrad\b|Diamond (?:Challenge|film|paper)|docs/competitions/")),
    ("patent note", re.compile(r"(?i)provisional (?:patent|application)|grace period|patent attorney|IP Australia|patentab")),
    ("key or token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36}|github_pat_\w{40,}|sk-ant-[\w-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("WiFi password", re.compile(r"softAP\(\s*\"[^\"]*\"\s*,\s*\"|^\s*PASS=\"?(?![\"$])\S", re.M)),
]
BAD_NAME = re.compile(r"(?i)(competition|conrad|diamond|judge|venue|patent|messages|pastes|filming|knowledge|claude\.md|memory|wifi_secret\.h$|\.env$|id_rsa)")

# (file, kind, words that must stand in the same line, why this is all right)
EXCEPT = [
    ("docs/report/GrappStar_Report.md", "competition draft", "docs/competitions/", "names files as sources and says that they are not public"),
    ("docs/report/GrappStar_Report.pdf", "competition draft", "docs/competitions/", "the same list, printed"),
    ("base/tools/web/render.html", "broken link", "data.js", "a template: the program that uses it writes this file"),
]
UI = "jetson/grappstar/ui/"
MDLINK = re.compile(r"!?\[(?:[^\]\[]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FENCE = re.compile(r"^\s*(```|~~~)")


def name_rules(words):
    out = []
    for w in sorted({w.strip() for w in words if len(w.strip()) >= 3}, key=str.lower):
        out.append(("personal name or account", re.compile(r"(?<![A-Za-z])" + re.escape(w).replace(r"\ ", r"[\s_.-]*") + r"(?![a-z])", re.I if len(w) > 4 else 0)))
    return out


def files_of(root):
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != ".git")
        for f in sorted(fs):
            yield posixpath.join(os.path.relpath(d, root).replace(os.sep, "/"), f).removeprefix("./")


def slug(h):
    h = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", h)
    return re.sub(r"[^\w\- ]", "", h.strip().lower().replace("`", ""), flags=re.UNICODE).replace(" ", "-")


def anchors(text):
    seen, out, fence = {}, set(re.findall(r"\b(?:id|name)=[\"']([^\"']+)", text)), False
    for l in text.split("\n"):
        if FENCE.match(l):
            fence = not fence
        m = None if fence else re.match(r"#{1,6}\s+(.*?)\s*#*$", l)
        if m:
            s = slug(m[1]); n = seen.get(s, 0); seen[s] = n + 1
            out.add(s if not n else f"{s}-{n}")
    return out


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if not v:
                continue
            if k in ("id", "name"):
                self.ids.add(v)
            elif k in ("href", "src", "poster", "data-src", "data-small", "data-still", "data-poster") and tag != "image":
                self.links.append((self.getpos()[0], v))


class Check:
    def __init__(self, root, words=()):
        self.root, self.bad, self.excused = root, [], []
        extra = open(PRIVATE_WORDS, encoding="utf8").read().split("\n") if os.path.exists(PRIVATE_WORDS) else []
        self.words = list(words) + extra
        self.rules = RULES + name_rules(self.words)
        self.files = list(files_of(root)); self.set = set(self.files)
        self.dirs = {posixpath.dirname(f) for f in self.files}
        for d in list(self.dirs):
            while d:
                d = posixpath.dirname(d); self.dirs.add(d)
        self.text = {}

    def add(self, kind, f, where=""):
        x = (kind, f, str(where))
        if x not in self.bad:
            self.bad.append(x)

    def look(self, f, text, where=None, raw=False):
        """All rules on one text. The line number is told, never the words. raw: not a text but the inside of a picture, a film or a mesh. Four
        letters in a row happen there by chance, so swear words are only looked for in texts, and not inside long blocks of coded data."""
        for kind, r in self.rules:
            if raw and kind in ("swear word", "chat text", "competition draft", "patent note", "WiFi password"):
                continue
            for m in r.finditer(text):
                if kind == "swear word" and re.fullmatch(r"\S{80,}", text[max(0, m.start() - 60):m.end() + 60]):
                    continue
                a = text.rfind("\n", 0, m.start()) + 1; b = text.find("\n", m.end()); line = text[a:b if b >= 0 else None]
                why = [e for e in EXCEPT if e[0] == f and e[1] == kind and e[2] in line]
                if why:
                    self.excused.append((kind, f, why[0][3]))
                else:
                    self.add(kind, f, where or f"line {text.count(chr(10), 0, m.start()) + 1}")

    def look_bytes(self, f, b, where=None, depth=0):
        if b[:4] == b"PK\x03\x04" and depth < 3:
            try:
                z = zipfile.ZipFile(io.BytesIO(b))
            except zipfile.BadZipFile:
                return self.add("cannot be opened", f, where or "")
            for n in z.namelist():
                self.look(f, n, f"name of a file inside")
                self.look_bytes(f, z.read(n), f"inside: {n}", depth + 1)
        elif b[:5] == b"%PDF-":
            self.look_pdf(f, b, where)
        else:
            raw = b"\0" in b[:4000] or b"\0" in b[-4000:]
            self.look(f, b.decode("latin1" if raw else "utf8", "ignore"), where, raw)
            if b[:3] == b"\xff\xd8\xff" or b[:8] == b"\x89PNG\r\n\x1a\n" or b[8:12] == b"WEBP":
                self.look_picture(f, b, where)
            if b"\xa9xyz" in b or b"com.apple.quicktime.location" in b:
                self.add("place in a film", f, where or "")

    def look_picture(self, f, b, where):
        try:
            from PIL import Image
            Image.MAX_IMAGE_PIXELS = None
            e = Image.open(io.BytesIO(b)).getexif()
        except Exception as x:
            return self.add("cannot be opened", f, f"{where or ''} {type(x).__name__}")
        if e.get_ifd(0x8825):
            self.add("place in a picture", f, where or "")
        if any(e.get(t) for t in (0x010F, 0x0110, 0x013B)):
            self.add("camera or author in a picture", f, where or "")

    def look_pdf(self, f, b, where):
        try:
            from pypdf import PdfReader
            t = subprocess.run(["pdftotext", "-", "-"], input=b, capture_output=True, check=True, timeout=120).stdout.decode("utf8", "ignore")
            r = PdfReader(io.BytesIO(b))
            self.look(f, t, where or "in the printed words")
            self.look(f, " ".join(str(v) for v in (r.metadata or {}).values()), where or "in the title data")
            for i, p in enumerate(r.pages, 1):
                for a in p.get("/Annots") or []:
                    act = a.get_object().get("/A"); act = act.get_object() if act else {}
                    uri = act.get("/URI") or act.get("/F")
                    if uri:
                        self.look(f, str(uri), f"link on page {i}")
                        if act.get("/S") != "/URI" or not re.match(r"[a-z]+:", str(uri)):
                            self.link(f, str(uri), f"page {i}")
        except Exception as x:
            self.add("cannot be opened", f, f"{where or ''} {type(x).__name__}")

    def read(self, f):
        if f not in self.text:
            self.text[f] = open(os.path.join(self.root, f), encoding="utf8", errors="ignore").read()
        return self.text[f]

    def link(self, f, u, where):
        if re.match(r"(?i)(https?|mailto|data|javascript|blob|tel|about):|//|\$\{|\{\{", u) or u in ("#", ""):
            return
        path, _, h = u.partition("#"); path = unquote(path.split("?")[0])
        if f.startswith(UI) and path.startswith("/"):                      # the rover's own page, served by its program: /static/x is a file, the rest are orders
            if not path.startswith("/static/"):
                return
            f, path = UI + "x", path[1:]
        q = posixpath.normpath(posixpath.join(posixpath.dirname(f), path)) if path else f
        if q != "." and q not in self.set and q not in self.dirs:
            why = [e for e in EXCEPT if e[0] == f and e[1] == "broken link" and e[2] == u]
            return self.excused.append(("broken link", f, why[0][3])) if why else self.add("broken link", f, f"{where}: {u}")
        if h and q.endswith(".md") and unquote(h) not in anchors(self.read(q)):
            self.add("broken link", f, f"{where}: {u} (no such heading)")

    def links(self, f):
        t = self.read(f)
        if f.endswith(".md"):
            fence = False
            for n, l in enumerate(t.split("\n"), 1):
                if FENCE.match(l):
                    fence = not fence
                if not fence:
                    l = re.sub(r"(?<!`)`[^`]*`(?!`)(?!\])", "", l) if "](" not in l else l
                    for u in MDLINK.findall(l) + re.findall(r"<(?:img|a)\b[^>]*?(?:src|href)=[\"']([^\"']+)", l):
                        self.link(f, u, f"line {n}")
        elif f.endswith(".html"):
            p = Page(); p.feed(t)
            for n, u in p.links:
                self.link(f, u, f"line {n}")

    def run(self):
        for tool in ("pdftotext",):
            if not shutil.which(tool):
                self.add("tool is missing", tool, "install poppler-utils")
        if not self.words:
            self.add("no names to look for", PRIVATE_WORDS, "call it with --word, or write that file")
        big = sorted(self.files, key=lambda f: -os.lstat(os.path.join(self.root, f)).st_size)
        with multiprocessing.get_context("fork").Pool() as pool:
            for bad, ok in pool.imap_unordered(self.one, big):
                for x in bad:
                    self.add(*x)
                self.excused += ok
        self.bad.sort()
        return self.bad

    def one(self, f):
        """Everything about one file. Runs beside the others."""
        self.bad, self.excused = [], []
        p = os.path.join(self.root, f)
        if os.path.islink(p):
            self.add("points out of the copy", f); return self.bad, self.excused
        if os.path.getsize(p) > LIMIT:
            self.add("over 20 MB", f, f"{os.path.getsize(p) / 1e6:.1f} MB")
        if BAD_NAME.search(f):
            self.add("file that must stay out", f)
        self.look(f, f, "in the file's own name")
        b = open(p, "rb").read()
        if b.startswith(b"version https://git-lfs"):
            self.add("empty stand-in for a large file", f)
        self.look_bytes(f, b)
        self.links(f)
        return self.bad, self.excused


def report(bad, out=print):
    kinds = {}
    for k, f, w in bad:
        kinds.setdefault(k, []).append((f, w))
    for k, v in sorted(kinds.items()):
        out(f"\nFOUND {len(v)}: {k}")
        for f, w in v[:40]:
            out(f"   {f}  {w}")
        if len(v) > 40:
            out(f"   and {len(v) - 40} more")
    out(f"\nNOT CLEAN: {len(bad)} things. Do not show this copy to anybody." if bad else "\nCLEAN: nothing found.")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("--word", action="append", default=[], help="a name that must not be inside")
    a = a.parse_args()
    if not os.path.isdir(a.folder):
        sys.exit(f"no such folder: {a.folder}")
    c = Check(a.folder, a.word); bad = c.run(); report(bad)
    sys.exit(1 if bad else 0)
