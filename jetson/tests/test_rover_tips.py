"""A light rover tips onto its nose at 22 to 53 N (calculated), and nobody on board notices: the pull falls while it tips.
So every pull is capped at two thirds of the tipping pull that was measured by hand, and at 15 N while nobody measured it."""
import json
import types

import pytest

from grappstar import cli
from grappstar.app import App, AppConfig
from grappstar.mission import MissionConfig, tip_cap_n
from grappstar.rover import AutoRover, OperatorRover
from mission_harness import Rig

MISSING = "tipping test is missing"


@pytest.fixture
def make(tmp_path):
    rigs = []

    def f(**kw):
        r = Rig(tmp_path, **kw)
        r.sent = []
        r.base.on_line = lambda d, o: r.sent.append(dict(o, step=r.m.step)) if d == "tx" else None
        rigs.append(r)
        return r
    yield f
    for r in rigs:
        if r.m.thread and r.m.thread.is_alive():
            r.m.abort("end of the test")
        r.close()


def pulls(r, step):
    return [o["max_n"] for o in r.sent if o.get("cmd") in ("tow", "reel", "retrieve") and o["step"] == step]


def asked(r, sub):
    return [t for t, _ in r.answers if sub in t]


@pytest.mark.parametrize("tip,limit,cap", [(0, 40, 15.0), (0, 10, 10.0), (27, 40, 18.0), (25, 40, 16.6), (12, 40, 8.0),
                                          (75, 40, 40.0), (200, 50, 50.0)])
def test_the_lowest_rule_counts(tip, limit, cap):
    c = MissionConfig(tip_pull_n=tip, tow_limit_n=limit)
    assert min(c.tow_limit_n, tip_cap_n(c)) == cap
    assert not tip or cap <= tip * 2 / 3


def test_untested_rover_15_n_and_the_question_says_so(make):
    r = make()
    m = r.run(120)
    assert m.state == "DONE", m.error
    t = asked(r, "The line pulls next")
    assert len(t) == 1 and "15 N at most" in t[0] and MISSING in t[0]
    assert max(pulls(r, "CHECK") + pulls(r, "TOW") + pulls(r, "RETRIEVE")) <= 15.0 and len(pulls(r, "TOW")) >= 2


def test_two_thirds_of_the_tipping_pull_everywhere(make):
    """Also the check pull (15 N) and the retrieve (20 N): a dart that is caught pulls the rover over just the same."""
    r = make()
    r.m.cfg.tip_pull_n = 14.0                    # 3 kg, wheel base 20 cm
    m = r.run(120)
    assert m.state == "DONE", m.error
    t = asked(r, "The line pulls next")
    assert "9.3 N at most" in t[0] and MISSING not in t[0]
    assert set(pulls(r, "CHECK") + pulls(r, "TOW") + pulls(r, "RETRIEVE")) == {9.3}


def test_a_firm_rover_pulls_with_the_tow_limit(make):
    r = make()
    r.m.cfg.tip_pull_n = 90.0
    m = r.run(120)
    assert m.state == "DONE" and max(pulls(r, "TOW")) > 20 and pulls(r, "RETRIEVE") == [20.0]


def test_let_the_dart_go_instead_of_a_tow(make):
    r = make()
    r.policy["The line pulls next"] = "Let the dart go"
    m = r.run(120)
    assert m.state == "DONE" and not pulls(r, "TOW") and "RELEASE" in r.steps()


class Asker:
    """A mission that only writes down the question."""

    def __init__(self, answer, tip=0.0, shot=None):
        self.answer, self.cfg, self.shot = answer, MissionConfig(tip_pull_n=tip), shot or {}

    def ask(self, text, choices, **kw):
        self.text, self.choices = text, choices
        return self.answer


def test_the_questions_say_wheels_and_winch_together():
    """Turning wheels while the winch winds: not first the winch, then the wheels."""
    m = Asker("Start pulling")
    assert OperatorRover().tow_start(m, 15.0) == "go"
    for part in ("Turn the wheels slowly while the line winds in. It helps; how much, we measure.", "about 5 cm each second",
                 "gets under a wheel", "They lift: STOP"):
        assert part in m.text, part
    a = Asker("Take up slack", tip=30.0)
    assert OperatorRover().tow_assist(a, 15.0) == "slack" and a.choices == ["Take up slack", "Rover free", "Abort"]
    for part in ("Line is holding at 15 N", "start the wheels slowly and press Take up slack at once", "while the line winds in",
                 "not faster than the line", "They lift: STOP"):
        assert part in a.text, part
    assert "Drive the rover gently" not in a.text and "percent" not in a.text + m.text
    assert "Never drive away" not in a.text
    assert "Never drive away from the dart" in (lambda x: (OperatorRover().tow_assist(x, 5.0), x.text)[1])(
        Asker("Rover free", shot={"pull_cap_n": 5.0}))
    assert OperatorRover().tow_start(Asker(None), 15.0) == "abort"
    assert AutoRover().tow_start(types.SimpleNamespace(), 15.0) == "go"


def test_the_setting_on_the_page_and_under_manual(tmp_path):
    a = App(AppConfig(runs_dir=str(tmp_path)))
    sent = []
    a.base = types.SimpleNamespace(tel=None, stop_owed="", link=lambda: {"connected": True}, retrieve=lambda **k: sent.append(k["max_n"]))
    folded = {"phase": "IDLE", "seq": "released", "arms_on_stops": False, "warnings": []}
    a.dart = types.SimpleNamespace(last=folded, link=lambda: {"connected": True})
    c = a.status()["config"]
    assert c["tip_pull_n"] == 0 and c["pull_max_n"] == 15.0
    assert a.act_set("tip_pull_n", 27)["ok"] and a.status()["config"]["pull_max_n"] == 18.0
    for bad in (2.7, -1, 500, float("nan")):     # 2.7: the scale showed kilograms
        r = a.act_set("tip_pull_n", bad)
        assert not r["ok"] and "times 10" in r["msg"], bad
    assert a.cfg.mission.tip_pull_n == 27
    assert a.act_retrieve()["ok"] and sent == [18.0]


@pytest.mark.parametrize("val,good", [(27, True), (0, True), (2.7, False), ("much", False), (True, False)])
def test_the_setting_in_settings_json(tmp_path, monkeypatch, val, good):
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"tip_pull_n": val}))
    monkeypatch.setattr(cli, "SETTINGS", str(p))
    seen = {}
    monkeypatch.setattr(cli, "cmd_serve", lambda a: seen.update(vars(a)) or 0)
    assert cli.main(["serve", "--sim"]) == 0
    assert seen["tip_pull_n"] == (val if good else 0.0)
    assert bool(seen.get("notes")) is not good


def test_words_beside_stop():
    import os
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "grappstar")
    js, desk = open(os.path.join(d, "ui", "static", "app.js")).read(), open(os.path.join(d, "desk.py")).read()
    assert "Watch the rear wheels. They lift: STOP." in js and "Watch the rear wheels. They lift: STOP." in desk
    assert "The tipping test is missing" in js


@pytest.mark.parametrize("answer,moved", [("Rover came to the dart", False), ("Dart slid to the rover", True)])
def test_a_line_that_is_nearly_all_in_is_not_called_holding(make, answer, moved):
    """systest dart_drags20: the dart slid 4 m to the rover, the short line "held" at 13 N, and the page went on asking for more slack."""
    r = make()
    r.policy["line is left"] = answer

    def near(e):
        if e.get("evt") == "LIMIT" and r.m.step == "TOW":
            r.mb.line_est = 0.45
    r.base.add_evt_callback(near)
    m = r.run(120)
    assert m.state == ("ABORTED" if moved else "DONE"), m.error     # a dart pulled out is never DONE
    asked = [t for t, _ in r.answers if "line is left" in t]
    assert len(asked) == 1 and "Only 0.5 m" in asked[0].replace("0.4 m", "0.5 m") and m.shot["anchor_moved"] is moved


def test_a_drive_without_tow_start_still_tows(make):
    """systest and any drive written before tow_start have only tow_assist: the tow starts at once."""
    r = make()
    asked = []

    class Old:
        can_drive, name = True, "old"

        def tow_assist(self, mission, tension_n):
            asked.append(tension_n)
            return "done"
    r.m.rover = Old()
    m = r.run(120)
    assert m.state == "DONE", m.error
    assert len(asked) == 1
