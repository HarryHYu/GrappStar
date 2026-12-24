"""Every print file (.3mf) that a sheet names has its print settings inside.   python3 -m pytest -q docs/build/test_settings_inside.py   (a second or two, no Bambu Studio)
A file without them prints with whatever the program has set: wrong layers, 15 percent full, no brim, and nobody sees it before the part breaks.
Repair: from settings_inside import add; add(file, layer=.28, walls=4, infill=100, brim=5)      docs/next_version/faster_print/settings_inside.py
settings_inside_old.txt holds the old ones that already lacked them on 24 December 2026. It may only get shorter: never add a new file to it."""
import os
import re
import subprocess
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OLD = os.path.join(HERE, "settings_inside_old.txt")
LOGS = ("docs/test_runs/", "docs/review/", "review/", "docs/safety/THE_25_FACTS.md")          # what was done and found: nobody prints from these
INSIDE = "Metadata/project_settings.config"
NAME = re.compile(r"[\w./+-]+\.3mf")


def git(*a):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    assert r.returncode in (0, 1), r.stderr
    return [q for q in r.stdout.split("\0") if q]


def has_settings(path):
    with zipfile.ZipFile(path) as z:
        return INSIDE in z.namelist() and len(z.read(INSIDE)) > 1000


def meant(sheet, word, by_name):
    """the files a sheet means: the one at that path (from the sheet, or from the top of the project), else every file of that name"""
    for base in (os.path.dirname(sheet), ""):
        p = os.path.normpath(os.path.join(base, word))
        if "/" in word and p in by_name.get(os.path.basename(p), ()):
            return [p]
    return by_name.get(os.path.basename(word), [])


def look():
    """{file without settings: sheets that send somebody to it}, number of files opened"""
    by_name = {}
    for f in git("ls-files", "-z", "--", "*.3mf"):
        by_name.setdefault(os.path.basename(f), []).append(f)
    good, bad = {}, {}
    for s in git("grep", "-z", "-l", "-F", ".3mf", "--", "*.md", "*.html"):
        if s.startswith(LOGS):
            continue
        with open(os.path.join(ROOT, s), encoding="utf-8", errors="replace") as h:
            words = set(NAME.findall(h.read()))
        for w in words:
            here = [f for f in meant(s, w, by_name) if os.path.exists(os.path.join(ROOT, f))]          # a small checkout has not every folder
            for f in here:
                if f not in good:
                    good[f] = has_settings(os.path.join(ROOT, f))
            if not any(good[f] for f in here):          # a name alone, two copies: one that is ready is enough
                for f in here:
                    bad.setdefault(f, set()).add(s)
    return bad, len(good)


def old():
    with open(OLD, encoding="utf-8") as h:
        return {q.strip() for q in h if q.strip() and not q.startswith("#")}


def test_every_named_print_file_has_its_settings_inside():
    bad, n = look()
    assert n > 10, "found hardly any print file: the search is broken"
    new = {f: sorted(s)[:3] for f, s in bad.items() if f not in old()}
    assert not new, "no settings inside, these print with whatever the program has set (repair: see the top of this test):\n" + "\n".join(f"  {f}   named in {', '.join(s)}" for f, s in sorted(new.items()))


def test_the_old_list_only_gets_shorter():
    done = [f for f in sorted(old()) if os.path.exists(os.path.join(ROOT, f)) and has_settings(os.path.join(ROOT, f))]
    assert not done, f"these have their settings now, take them off settings_inside_old.txt: {done}"
    gone = sorted(old() - set(git("ls-files", "-z", "--", "*.3mf")))
    assert not gone, f"these files are gone or moved, take them off settings_inside_old.txt: {gone}"


def test_it_sees_a_file_without_settings(tmp_path):
    a, b = tmp_path / "a.3mf", tmp_path / "b.3mf"
    with zipfile.ZipFile(a, "w") as z:
        z.writestr("3D/3dmodel.model", "<model/>")
    with zipfile.ZipFile(b, "w") as z:
        z.writestr(INSIDE, "x" * 2000)
    assert not has_settings(a) and has_settings(b)
    names = {"P.3mf": ["base/P.3mf", "base/ready/P.3mf"]}
    assert meant("docs/x.md", "../base/P.3mf", names) == ["base/P.3mf"] and len(meant("docs/x.md", "P.3mf", names)) == 2
