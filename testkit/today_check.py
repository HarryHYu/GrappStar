"""Every link of today.html must be on origin/dart-v1, or in NEW below (files this branch brings with it), and the file must exist. The page stays under 60 KB.  python today_check.py"""
import os, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
page = (HERE / "today.html").read_text(encoding="utf-8")
links = sorted(set(re.findall(r'\["[^"]*"\s*,\s*"([^"]+\.(?:html|pdf|md|3mf))"\]', page)) | set(re.findall(r'href="([^"$#]+)"', page)))
# files the page may link to although origin/dart-v1 does not have them yet: they go there together with today.html
NEW = {"jetson_smart/TONIGHT.md", "testkit/check_me/check.html", "testkit/check_me/REPEAT.md"}
bad = []
for l in links:
    path = os.path.normpath(os.path.join("testkit", l))
    here = (HERE.parent / path).is_file()
    there = subprocess.run(["git", "-C", str(HERE.parent), "cat-file", "-e", f"origin/dart-v1:{path}"], capture_output=True).returncode == 0
    ok = there or (path in NEW and here)
    print(("ok " if ok else "NOT ALLOWED ") + path + ("" if there else "   (new: goes with today.html)" if ok else "   (not on dart-v1, not in NEW)"))
    if not ok: bad.append(path)
size = len(page.encode("utf-8"))
print(len(links), "links,", size, "bytes")
sys.exit(1 if bad or size >= 60000 or not links else 0)
