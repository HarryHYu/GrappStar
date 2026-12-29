"""Every link of today.html must exist: here in the working tree, or on origin/dart-v1. Also: the page stays under 60 KB.  python today_check.py"""
import os, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
page = (HERE / "today.html").read_text(encoding="utf-8")
links = sorted(set(re.findall(r'\["[^"]*"\s*,\s*"([^"]+\.(?:html|pdf|md))"\]', page)) | set(re.findall(r'href="([^"$#]+)"', page)))
bad = []
for l in links:
    path = os.path.normpath(os.path.join("testkit", l))
    here = (HERE.parent / path).is_file()
    there = subprocess.run(["git", "-C", str(HERE.parent), "cat-file", "-e", f"origin/dart-v1:{path}"], capture_output=True).returncode == 0
    print(("ok " if here or there else "MISSING ") + path + ("" if there else "   (not on dart-v1: needs film/render7)"))
    if not (here or there): bad.append(path)
size = len(page.encode("utf-8"))
print(len(links), "links,", size, "bytes")
sys.exit(1 if bad or size >= 60000 or not links else 0)
