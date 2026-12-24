"""No new file over 20 MB: the project is already too heavy to fetch. The old big ones stand in big_files_allowed.txt. Why: REPO_SIZE.md"""
import json, os, subprocess, urllib.request
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
LIMIT = 20_000_000


def git(*a, **k): return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, check=True, **k).stdout


def too_big(sizes, allowed): return sorted(f"{p} ({n / 1e6:.0f} MB)" for p, n in sizes.items() if n > LIMIT and p not in allowed)


def allowed(): return {l.strip() for l in open(os.path.join(HERE, "big_files_allowed.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")}


def sizes():
    """path -> size of every file that is committed or added; in a copy without all contents GitHub's list tells the size of the others"""
    ids = {}
    for l in git("-c", "core.quotepath=off", "ls-files", "-s").splitlines():
        left, path = l.split("\t", 1); ids[path] = left.split()[1]
    gone = {l[1:] for l in git("rev-list", "--objects", "--missing=print", "HEAD^{tree}").splitlines() if l.startswith("?")}
    here = sorted(set(ids.values()) - gone)
    size = dict(zip(here, (int(x) if x.isdigit() else 0 for x in git("cat-file", "--batch-check=%(objectsize)", input="\n".join(here) + "\n").split())))
    if gone:
        url = git("remote", "get-url", "origin").strip().removesuffix(".git").replace("https://github.com/", "https://api.github.com/repos/")
        try:
            with urllib.request.urlopen(f"{url}/git/trees/{git('rev-parse', 'HEAD^{tree}').strip()}?recursive=1", timeout=30) as r: t = json.load(r)
            assert not t["truncated"]
        except Exception as e:
            old = allowed(); unknown = [p for p, i in ids.items() if i in gone and p not in old]
            pytest.skip(f"this copy has only some of the files, and GitHub's list did not come ({e}): {len(unknown)} files not checked")
        size.update((x["sha"], x["size"]) for x in t["tree"] if x["type"] == "blob" and x["sha"] in gone)
    return {p: size.get(i, 0) for p, i in ids.items()}


def test_the_check_finds_a_big_file():
    assert too_big({"a.step": LIMIT + 1, "b.step": LIMIT + 1, "c": LIMIT}, {"b.step"}) == ["a.step (20 MB)"]


def test_no_new_file_over_20_mb():
    bad = too_big(sizes(), allowed())
    assert not bad, "too big for this project, see docs/build/REPO_SIZE.md: " + ", ".join(bad)
