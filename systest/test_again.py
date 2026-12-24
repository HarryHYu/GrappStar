"""python3 -m pytest -q systest/test_again.py   (one second, no mission runs)"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import again

R = {"about": "a mission", "asked": ["seated"], "pass": True, "end": "DONE", "failed": [], "seconds": 200, "highest_pull_n": 42, "steps": ["COCK", "FIRE", "DONE"], "dart": ["IDLE", "ANCHORED"], "events": ["FIRED"], "questions": ["FIRE: FIRE? It lands 4.8 m out -> Fire"]}
def other(**k): r = copy.deepcopy(R); r.update(k); return r


def test_kinds():
    kind = lambda b, a=R: again.differ(a, b)[0]
    assert kind(other(seconds=209, highest_pull_n=44)) == "same"
    assert kind(other(seconds=260)) == "slower" and kind(other(seconds=140)) == "faster"
    assert kind(other(**{"pass": False, "failed": ["seated: no"]})) == "worse" and kind(R, other(**{"pass": False})) == "better"
    assert again.differ(R, other(steps=["COCK", "FIRE", "COCK", "DONE"]))[0] == "passes, another way"
    assert again.differ(R, other(about="another mission", seconds=40))[0] == "another test, passes"
    assert "highest pull 42 N, now 50 N" in again.differ(R, other(highest_pull_n=50))[1]


def test_questions():
    gone, new = again.asked(R, other(questions=["FIRE: FIRE? It lands 3.0 m out -> Fire", "CHECK: Is everybody away? -> Pull"]))
    assert gone == [] and new == ["CHECK: Is everybody away?"]


def test_paper(tmp_path, monkeypatch):
    monkeypatch.setattr(again, "KEEP", str(tmp_path)); w = {"dart": "1", "launcher": "2", "commit": "x", "started": "now", "rest_mark": "r"}
    f = []
    for i, m in enumerate(({"a": R, "b": R}, {"a": R, "b": other(**{"pass": False, "failed": ["seated: no"]})})):
        f.append(str(tmp_path / f"{i}.json")); json.dump({"what": w, "missions": m}, open(f[-1], "w"))
    assert again.compare(*f) == ["b"] and "1 of 2" in (tmp_path / "COMPARED.md").read_text()
    assert not again.compare(f[0], f[0])
