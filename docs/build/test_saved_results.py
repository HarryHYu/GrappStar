"""A saved result that is older than its program: the program is run again. Other numbers turn this red, and then the papers that quote them are wrong too.
python3 -m pytest -q docs/build/test_saved_results.py      seconds when nothing was changed
Red? python3 scripts/reproduce/fresh.py changed            shows every number that moved. Add --take to save the new results, then correct every paper that says the old numbers."""
import os, shutil, subprocess, sys
import pytest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, os.path.join(ROOT, "scripts", "reproduce"))
if not all(os.path.exists(os.path.join(ROOT, "scripts", "reproduce", f)) for f in ("fresh.py", "jobs.txt", "saved_from.json")): pytest.skip("scripts/reproduce is not in this copy", allow_module_level=True)
import fresh as F
SLOW = 60                       # seconds. What takes longer is not run in a test: somebody has to run fresh.py
B, J = F.book(), {F.name(j): j for j in F.calculations()}


def left_out(f): return subprocess.run(["git", "-C", ROOT, "ls-files", "-t", "--error-unmatch", f], capture_output=True, text=True).stdout.startswith("S")
def here(e): return not any(not os.path.exists(os.path.join(ROOT, f)) and left_out(f) for f in list(e["from"]) + e["saved"])


LATE = {k: c for k, e in B.items() for c in [F.changed(e)] if c and here(e)}


def test_every_result_that_is_kept_is_written_down():
    """the launcher on the rover, the shot, the dart and the soil: the results that the reports stand on"""
    kept = {f for e in B.values() for f in e["saved"]}
    for f in ("docs/rover/sums/recoil.json", "docs/rover/sums/rule12.json", "docs/rover/sums/maypull.json", "docs/rover/sums/holes.json", "base/out/d51/physics/motor_chain.json", "base/out/d51/physics/d51_physics.json"): assert f in kept, f
    assert not set(B) - set(J), "not in jobs.txt any more: python3 scripts/reproduce/fresh.py changed"


@pytest.mark.parametrize("key", sorted(LATE))
def test_the_newer_program_gives_the_saved_numbers(key):
    e = B[key]; why = f"changed since the result was saved: {', '.join(LATE[key])}. Run: python3 scripts/reproduce/fresh.py changed"
    assert e["seconds"] <= SLOW, f"nobody ran it again ({e['seconds']} s). " + why
    if "cc " in J[key]["cmd"] and not shutil.which("cc"): pytest.skip("no C compiler here")
    bad = F.again(key, e, J[key])
    if any("No module named" in b for b in bad): pytest.skip(bad[0])
    assert not bad, "; ".join(bad) + ". " + why


@pytest.mark.parametrize("line, red", [("x = 2.5", False), ("x = 5 / 2     # written in another way", False), ("x = 2.9", True), ("x = 1 / 0", True)])
def test_this_test_can_turn_red(tmp_path, line, red):
    d = tmp_path / "docs"; d.mkdir(); (d / "in.txt").write_text("4"); prog = "x = 2.5\nimport json\njson.dump({'hop_mm': x * float(open('in.txt').read())}, open('hop.json', 'w'))\n"; (d / "hop.py").write_text(prog)
    j = dict(kind="sums", limit=60, needs="-", dir="docs", cmd="{sums} hop.py", compare="-"); top = str(tmp_path.resolve())
    rc, _, _, read, wrote = F.run(j, top); assert rc == 0 and read == {"docs/hop.py", "docs/in.txt"} and wrote == {"docs/hop.json"}
    e = dict(seconds=1, saved=["docs/hop.json"], **{"from": {f: F.sha(os.path.join(top, f)) for f in read}}); assert not F.changed(e, top)
    (d / "hop.py").write_text(prog.replace("x = 2.5", line)); assert bool(F.changed(e, top)) == (line != "x = 2.5"); assert bool(F.again("hop", e, j, top)) == red
    (d / "hop.py").write_text(prog); (d / "in.txt").write_text("7"); assert F.changed(e, top) == ["docs/in.txt"] and F.again("hop", e, j, top)          # the program is the same, the file it reads is not
