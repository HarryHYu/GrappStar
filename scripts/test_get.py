"""scripts/get.sh on top of old folders: it may never lose a file of the user, and never throw away work that was committed.

GET_PATH=FOLDER runs get.sh with the programs of that folder only: tried with bash 3.2, the awk of the Mac and busybox in place of the GNU tools.

A pretend GitHub (a folder) with an old front branch and a newer dart-v1. The clone is broken off with Ctrl C in the middle of the checkout, as it happened on the Jetson."""
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import time

import pytest

GET = pathlib.Path(__file__).resolve().parent / "get.sh"
pytestmark = pytest.mark.skipif(os.name != "posix" or not shutil.which("git"), reason="needs git")
ENV = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_AUTHOR_NAME="x", GIT_AUTHOR_EMAIL="a@b", GIT_COMMITTER_NAME="x", GIT_COMMITTER_EMAIL="a@b", LC_ALL="C")
HIS = {"jetson/settings.json": "HIS SETTINGS", "jetson/runs/r1/log": "HIS RUN", "jetson/notes.txt": "HIS NOTES", "jetson/a.py": "HIS EDIT", "my photo.jpg": "HIS PHOTO"}


def sh(c, cwd):
    r = subprocess.run(["bash", "-c", c], cwd=cwd, capture_output=True, text=True, env=ENV)
    return r.stdout + r.stderr


def put(d, files):
    for f, t in files.items():
        p = pathlib.Path(d, f)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t)


@pytest.fixture(scope="module")
def hub(tmp_path_factory):
    s = tmp_path_factory.mktemp("hub") / "src"
    s.mkdir()
    sh("git init -q -b main . && git config uploadpack.allowFilter true && git config uploadpack.allowAnySHA1InWant true", s)
    put(s, {"jetson/.gitignore": "settings.json\n", "jetson/a.py": "old\n", "jetson_smart/start.py": "old\n", "firmware/f.ino": "f\n", "scripts/get.sh": "s\n", **{f"big/f{i}": f"{i} " * 600 for i in range(2500)}})
    sh("git add -A && git commit -qm main && git switch -qc dart-v1", s)
    put(s, {"jetson/a.py": "newer\n"})
    sh("git commit -qam newer", s)
    put(s, {"jetson/a.py": "new\n", "jetson_smart/slip.py": "x\n"})
    sh("git add -A && git commit -qm new", s)
    return s


def get(hub, d, kind="jetson"):
    p = os.environ.get("GET_PATH")
    return subprocess.run([p + "/bash" if p else "bash", str(GET), kind], capture_output=True, text=True, timeout=300, env=dict(ENV, GRAPPSTAR_URL=f"file://{hub}", GRAPPSTAR_DIR=str(d), HOME=str(d.parent), **({"PATH": p} if p else {}))).stdout


def broken(hub, d, branch="dart-v1"):
    for _ in range(8):                                           # Ctrl C must hit the checkout, not the time before or after
        shutil.rmtree(d, ignore_errors=True)
        p = subprocess.Popen(["git", "clone", "-b", branch, f"file://{hub}", str(d)], stderr=subprocess.PIPE, text=True, start_new_session=True, env=ENV, preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        t = time.time()
        while time.time() - t < 30 and p.poll() is None:
            if (d / "big").is_dir() and len(os.listdir(d / "big")) > 150:
                os.killpg(p.pid, signal.SIGINT)
                break
        if "checkout failed" in p.communicate()[1]:
            return
    pytest.skip("this computer is too fast to break a clone")


def finished(d):
    sh("git restore --source=HEAD --staged --worktree :/", d)


def small(d, back=0):
    sh(f"git reset -q --soft HEAD~{back}; git sparse-checkout set jetson jetson_smart firmware; git reset -q --hard", d)


def case(name, hub, d):
    if name.startswith("get"):
        assert "DONE" in get(hub, d)
        if name == "get, broken in an update":
            (d / ".git/get_not_done").touch()
    elif name == "his own git, no commit":
        d.mkdir()
        sh("git init -q", d)
    elif name == "plain folder":
        d.mkdir()
    else:
        broken(hub, d, "main" if name.startswith("front") else "dart-v1")
        if "finished" in name:
            finished(d)
        if "small" in name:
            small(d, 1 if "old" in name else 0)
        if "reset" in name:
            sh("git reset -q", d)
        if "no index" in name:
            sh("git config core.sparseCheckout true; printf '/*\\n!/*/\\n/jetson/\\n' > .git/info/sparse-checkout", d)
    put(d, HIS)
    if name == "small, old, a file with a new name":
        put(d, {"jetson_smart/slip.py": "HIS SLIP"})
    if "committed" in name:
        sh("git add -A && git commit -qm his", d)
    if name == "his own git, no commit":
        sh("git add jetson/notes.txt jetson/a.py", d)
    if name == "broken, _old is there":
        put(d.parent / "GrappStar_old", {"older.txt": "HIS OLDER"})


def his(w):
    return {p.read_text(errors="replace"): p for p in w.rglob("*") if p.is_file() and ".git" not in p.parts and p.read_bytes()[:4] == b"HIS "}


@pytest.mark.parametrize("name,word", [
    ("broken", "DONE"), ("broken, _old is there", "DONE"), ("broken, git reset", "DONE"), ("broken, no index", "DONE"), ("front branch, broken", "DONE"), ("front branch, finished", "another branch"), ("finished", "DONE"), ("finished, committed", "DONE"),
    ("small", "DONE"), ("small, committed", "DONE"), ("small, old", "Type: mv"), ("small, old, committed", "git commit"), ("small, old, a file with a new name", "Type: mv"),
    ("get, done", "DONE"), ("get, committed", "DONE"), ("get, broken in an update", "DONE"), ("his own git, no commit", "DONE"), ("plain folder", "did not come from here")])
def test_nothing_of_his_is_lost(name, word, hub, tmp_path):
    d = tmp_path / "GrappStar"
    case(name, hub, d)
    before = set(his(tmp_path))
    assert len(before) >= 5
    one = get(hub, d)
    assert word in one, one
    two = get(hub, d)                                            # the second run was the dangerous one
    assert set(his(tmp_path)) == before, (name, one, two)
    if "Type: mv" in one:                                        # and the line it names helps
        line = one.split("Type: ")[1].split("   Then")[0]
        assert sh(line, tmp_path) == "" and "DONE" in get(hub, d) and set(his(tmp_path)) == before
    if name == "broken":
        assert "jetson/notes.txt" in one and "my photo.jpg" in one and (d / "jetson/settings.json").read_text() == "HIS SETTINGS" and (d / "jetson/a.py").read_text() == "new\n"


def test_his_file_has_the_name_of_a_new_one(hub, tmp_path):
    d = tmp_path / "GrappStar"
    assert "DONE" in get(hub, d)
    put(d, {"firmware/later.ino": "HIS LATER"})
    sh("git switch -q -c keep; git switch -q dart-v1", hub)
    put(hub, {"firmware/later.ino": "n\n"})
    sh("git add -A && git commit -qm later", hub)
    try:
        o = get(hub, d)
        assert "firmware/later.ino has the name of a new file" in o and (d / "firmware/later.ino").read_text() == "HIS LATER"
    finally:
        sh("git reset -q --hard HEAD~1; git branch -D keep", hub)


def test_an_update_and_a_break(hub, tmp_path):
    d = tmp_path / "GrappStar"
    assert "DONE" in get(hub, d) and "DONE" in get(hub, d) and (d / "jetson_smart/slip.py").read_text() == "x\n" and not (d / "big").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["GrappStar"]


def test_a_folder_name_with_a_blank_and_the_finders_files(hub, tmp_path):
    d = tmp_path / "My Mac" / "GrappStar"
    d.mkdir(parents=True)
    put(d, {".DS_Store": "finder"})                              # the Finder looked into an empty folder: that is not "somebody's files"
    assert "DONE" in get(hub, d)
    sh("git switch -qc other", d)
    put(d, {"docs/.DS_Store": "finder"})
    o = get(hub, d)
    line = o.split("Type: ")[1].split("   Then")[0]
    assert "another branch" in o and sh(line, tmp_path) == "" and "DONE" in get(hub, d)


def test_the_finders_files_are_not_named_as_his(hub, tmp_path):
    d = tmp_path / "GrappStar"
    case("broken", hub, d)
    put(d, {".DS_Store": "finder", "jetson/.DS_Store": "finder"})
    o = get(hub, d)
    assert ".DS_Store" not in o and "jetson/notes.txt" in o


def test_the_way_of_the_claude_on_the_jetson(hub, tmp_path):
    """jetson/FOR_THE_CLAUDE_ON_THE_JETSON.md: an own copy, an own branch, newer files, a patch; the download line never touches it"""
    page = (GET.parent.parent / "jetson/FOR_THE_CLAUDE_ON_THE_JETSON.md").read_text(encoding="utf-8")
    for line in ("GRAPPSTAR_DIR=~/GrappStar_work bash ~/GrappStar/scripts/get.sh jetson", "git switch -c jetson-work", "git fetch origin dart-v1 && git merge FETCH_HEAD", "git diff origin/dart-v1...HEAD > ~/for_the_chat.patch"):
        assert line in page
    d, w = tmp_path / "GrappStar", tmp_path / "GrappStar_work"
    assert "DONE" in get(hub, d) and "DONE" in get(hub, w)
    sh("git switch -c jetson-work", w)
    put(w, {"jetson/b.py": "HIS IDEA"})
    sh("git add -A && git commit -qm idea", w)
    sh("git switch -q -c keep; git switch -q dart-v1", hub)
    put(hub, {"jetson/later.py": "n\n"})
    sh("git add -A && git commit -qm later", hub)
    try:
        assert "DONE" in get(hub, d) and (d / "jetson/later.py").exists() and (w / "jetson/b.py").read_text() == "HIS IDEA"
        o = sh("git fetch origin dart-v1 && git merge --no-edit FETCH_HEAD", w)
        assert (w / "jetson/later.py").exists() and (w / "jetson/b.py").exists(), o
        p = sh("git diff origin/dart-v1...HEAD", w)
        assert "HIS IDEA" in p and "later.py" not in p and not (w / "big").exists(), p
    finally:
        sh("git reset -q --hard HEAD~1; git branch -D keep", hub)


def test_the_last_lines_name_real_files():
    t, root = GET.read_text(encoding="utf-8"), GET.parent.parent
    names = [x.split("|")[0] for x in t.split("next_step() {")[1].split("<<EOF\n")[1].split("\nEOF")[0].split("\n")]
    mac = t.split('MAC="')[1].split('"')[0].split()
    tree = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True).stdout.split("\n")
    assert len(names) == 4 and all(any(x == n or x.startswith(n + "/") for x in tree) and any(n == m or n.startswith(m + "/") for m in mac) for n in names)
    assert (root / "jetson_smart/start.py").exists() and (root / "jetson/FOR_THE_CLAUDE_ON_THE_JETSON.md").exists()
