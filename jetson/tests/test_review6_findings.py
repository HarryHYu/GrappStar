"""Review round 6: STOP when something is broken, stale data, two operators, clock steps, settings with nonsense.
Every test here fails on the code as reviewed (base-3.0.4 round, 22 Dec 2026) and passes with the fix."""
import json
import os
import signal
import subprocess
import sys
import threading
import time

import pytest

from grappstar.app import App, AppConfig
from grappstar.comms.base import BaseClient, BaseDisconnected, BaseTimeout, pipe_pair
from grappstar.comms.dart import Dart, DartError, DartPoller
from grappstar.comms.mock_base import MockBase, World
from grappstar.jlog import JLog
from grappstar.mission import Mission, MissionConfig

from mission_harness import Rig

JETSON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def until(fn, timeout=5.0, step=0.01):
    t_end = time.monotonic() + timeout
    while time.monotonic() < t_end:
        if fn():
            return True
        time.sleep(step)
    return bool(fn())


def _app(tmp_path, base=None, dart=None, mission=None, log=None, **cfg):
    """An App around ready made links (no cameras, no simulator)."""
    a = App(AppConfig(runs_dir=str(tmp_path), **cfg))
    a.base, a.dart, a.mission, a.mlog = base, dart, mission, log
    return a


class NoDart:
    """A dart nobody can reach."""
    last, last_t, on_line, stop_owed = None, 0.0, None, False

    def safe_stop(self, fast=False):
        return False

    def status(self):
        raise DartError("dart unreachable")

    def link(self):
        return {"connected": False}


class Cable:
    """MockBase + BaseClient (both in real time) with a USB cable that can be pulled for a moment."""

    def __init__(self, reconnect_s=0.3):
        a, b = pipe_pair()
        self.b = b
        self.mb = MockBase(a, time_scale=1.0, world=World()).start()
        self.c = BaseClient(b, reconnect_s=reconnect_s, keepalive_s=2.5).start()
        assert self.c.wait_connected(3)
        self.c.wait_tel(lambda t: True, 3)
        assert until(lambda: self.mb.settings.get("host_timeout_s") == 2.5, 3)

    def pull(self):
        self.b.broken = True
        with self.b.cv:
            self.b.cv.notify_all()
        assert until(lambda: not self.c.connected, 2)

    def plug(self):
        self.b.rx.clear()
        self.b.broken = False

    def got(self, *names):
        with self.mb.lock:
            return [m["cmd"] for m in self.mb.received if m.get("cmd") in names]

    def close(self):
        self.c.close()
        self.mb.stop()


# ---------------------------------------------------------------- STOP
@pytest.mark.skipif(not os.path.exists("/dev/full"), reason="needs /dev/full")
def test_stop_works_with_a_full_disk(tmp_path):
    """The SD card is full (the missions record video): every log line raises. STOP must still stop the base."""
    r = Rig(tmp_path)
    try:
        r.policy = {"Preflight OK": lambda p: "Base may move"}
        r.m.start()
        assert until(lambda: r.mb.state == "COCK", 20)
        r.log.f = open("/dev/full", "a", buffering=1)          # from here on: No space left on device
        a = _app(tmp_path, r.base, r.dart, r.m, r.log)
        res = a.act_stop()
        assert res["ok"], res
        assert until(lambda: not r.mb.moving(), 1.0) and "stop" in [m["cmd"] for m in r.mb.received]
        r.m.thread.join(5)
        assert r.m.state == "ABORTED"
        assert "disk" in (a.status().get("warn") or "").lower() or r.log.error_text
    finally:
        r.close()


def test_stop_pressed_during_a_usb_glitch_is_delivered_when_the_link_is_back(tmp_path):
    """The cable wiggles for a second (shorter than the base's 2.5 s watchdog) and STOP falls into the gap. When the
    link is back the keep-alive feeds the watchdog again: without the stop the launcher goes on being drawn."""
    k = Cable()
    try:
        k.c.cock()
        assert until(lambda: k.mb.state == "COCK", 2)
        k.pull()
        a = _app(tmp_path, k.c, NoDart())
        res = a.act_stop()
        assert not res["ok"]                              # not confirmed yet, and it says so
        k.plug()
        assert until(lambda: k.c.connected, 3)
        assert until(lambda: not k.mb.moving(), 1.5), "the base still draws the launcher after STOP"
        assert until(lambda: not k.c.stop_owed, 1.0)
    finally:
        k.close()


def test_no_motion_while_a_stop_is_not_confirmed(tmp_path):
    k = Cable(reconnect_s=0.05)
    try:
        with k.mb.lock:
            k.mb.ignore |= {"stop", "estop"}              # the base does not answer the stop
        assert k.c.safe_stop() is False and k.c.stop_owed
        with pytest.raises(BaseDisconnected, match="STOP"):
            k.c.cock()
        with k.mb.lock:
            k.mb.ignore.clear()
        assert until(lambda: not k.c.stop_owed, 2.0)      # sent again until the base says ok
        k.c.cock()
    finally:
        k.close()


def test_usb_glitch_after_fire_does_not_leave_the_shot_running(tmp_path):
    """FIRE is on its way (the shot comes about 10 s after the command), the link drops for a second. The mission
    shows "FIRE failed": the base must not shoot behind that message."""
    k = Cable()
    log = JLog(str(tmp_path / "m.jsonl"))
    try:
        with k.mb.lock:                                   # drawn and wound in, as after a cock
            k.mb.phase, k.mb.cock_deg, k.mb.taken_up, k.mb.seated_at_cock = "COCKED", k.mb.cock_stop(), True, True
        m = Mission(k.c, NoDart(), {}, None, log, cfg=MissionConfig(), run_dir=str(tmp_path), analyse=lambda *a, **q: {})
        asked = []

        def ask(text, choices, danger=False, timeout=None, **kw):
            asked.append(text)
            if "failed" in text:
                time.sleep(1.5)
                asked.append(("moving", k.mb.moving(), k.mb.state))
                from grappstar.mission import Aborted
                raise Aborted("test ends here")
            return choices[0]
        m.ask = ask
        th = threading.Thread(target=lambda: pytest.raises(Exception, m._do, "FIRE", m.fire), daemon=True)
        th.start()
        assert until(lambda: k.mb.state == "FIRE", 5)
        k.pull()
        time.sleep(0.2)
        k.plug()
        th.join(10)
        end = [x for x in asked if isinstance(x, tuple)]
        assert end and end[0][1] is False, f"the base goes on to the shot behind the message: {end}"
        assert k.mb.world.dart == "seated"
    finally:
        log.close()
        k.close()


def test_stop_answered_with_an_error_is_not_ok():
    """A line cut by a write timeout joins the next one: the base answers BAD_JSON (id null). That is not a stop."""
    k = Cable()
    try:
        k.c.cock()
        assert until(lambda: k.mb.state == "COCK", 2)
        real, bad = k.mb.handle_line, []

        def garble(line):
            if b'"stop"' in line and not bad:
                bad.append(line)
                return real(b'{"id":7,"cmd":"pi' + line)
            return real(line)
        k.mb.handle_line = garble
        assert k.c.safe_stop() is True
        assert bad and not k.mb.moving(), "safe_stop said ok, the motor runs on"
    finally:
        k.close()


def test_stop_reaches_the_dart_after_a_wifi_gap(tmp_path):
    """STOP while the dart drills and one WiFi packet is lost: the dart must still get it."""
    r = Rig(tmp_path, drill_s=1e6)                         # it would drill on and on
    try:
        r.dart.auto()
        assert until(lambda: r.md.phase == "ANCHORING", 3)
        real, down = r.dart._get, [True]

        def gap(path, *a, **k):
            if down[0]:
                raise DartError("dart unreachable (gap)")
            return real(path, *a, **k)
        r.dart._get = gap
        poll = DartPoller(r.dart).start()
        a = _app(tmp_path, r.base, r.dart, None, r.log)
        res = a.act_stop()
        assert "NO REPLY" in res["msg"] or "not answer" in res["msg"]
        time.sleep(0.3)
        assert r.md.phase == "ANCHORING"
        down[0] = False
        assert until(lambda: r.md.phase != "ANCHORING", 2.0), "the dart drills on after STOP"
        poll.stop()
    finally:
        r.close()


# ---------------------------------------------------------------- fire preconditions, two operators
def test_first_answer_counts():
    """Two pages answer the same card within a moment: Abort first, FIRE NOW second. Abort must win."""
    m = Mission(None, None, {}, None, JLog(None))
    got = []

    def run():
        try:
            got.append(m.ask("Second confirmation: FIRE NOW?", ["FIRE NOW", "Abort"], danger=True))
        except Exception as e:
            got.append(str(e))
    th = threading.Thread(target=run, daemon=True)
    th.start()
    assert until(lambda: m.prompt is not None, 2)
    with m._pcv:                                           # both requests before the mission thread wakes up
        assert m.answer(m.prompt.id, "Abort")
        assert not m.answer(m.prompt.id, "FIRE NOW")
    th.join(3)
    assert got == ["operator chose Abort"]


def test_two_starts_at_once_give_one_mission(tmp_path):
    r = Rig(tmp_path)
    made = []
    try:
        a = _app(tmp_path, r.base, r.dart)
        a.cams = {}
        real = a._make_mission

        def slow():
            m = real()
            time.sleep(0.2)
            made.append(m)
            return m
        a._make_mission = slow
        out = []
        ts = [threading.Thread(target=lambda: out.append(a.action("start", {})["ok"])) for _ in range(2)]
        [t.start() for t in ts]
        [t.join(5) for t in ts]
        assert sorted(out) == [False, True] and len([m for m in made if m.running()]) == 1
    finally:
        for m in made:
            m.abort("end")
        r.close()


def test_fire_now_goes_stale(tmp_path):
    """FIRE NOW stays open while the operator walks away: somebody taps it minutes later, with people in front of the
    launcher. The first question (area clear?) must come again."""
    r = Rig(tmp_path, cfg=MissionConfig(fire_now_timeout_s=0.5))
    try:
        seen = []

        def second(p):
            seen.append(p.id)
            if len(seen) == 1:
                time.sleep(1.0)                            # too late: this answer must not count
            return "FIRE NOW"
        r.policy = {"FIRE NOW": second}
        first = lambda: [t for t, _ in r.answers if t.startswith("FIRE")]
        r.m.start()
        assert until(lambda: r.shot_done() if hasattr(r, "shot_done") else r.world.dart != "seated", 40)
        assert len(first()) == 2, "the area clear question was not asked again"
    finally:
        r.m.abort("end")
        r.close()


def test_dart_silent_at_arm_asks_before_the_shot(tmp_path):
    """The dart's WiFi is gone when the shot is due (flat battery, wrong network). Fired like that it can neither
    anchor nor let go: the operator must decide, not a line in the log."""
    r = Rig(tmp_path)
    try:
        r.policy = {"does not answer": "Abort"}
        r.dart._get = lambda *a, **k: (_ for _ in ()).throw(DartError("dart unreachable"))
        with pytest.raises(Exception, match="Abort"):
            r.m.arm()
        assert any("does not answer" in t for t, _ in r.answers)
    finally:
        r.close()


def test_moving_the_rover_updates_the_question(tmp_path):
    """"Turn the rover 5 degrees right." The operator turns it and taps the target again: the card must show the new
    numbers, not the old order."""
    r = Rig(tmp_path, target=(3.8, 9.0))
    try:
        texts = []

        def place(p):
            texts.append(p.text)
            if "Turn the rover" in p.text:
                r.target = {"range_m": 3.8, "bearing_deg": 0.0, "t": time.time()}
                until(lambda: r.m.prompt is None or r.m.prompt.id != p.id, 1.0)
            return p.choices[0]
        r.policy = {"Rover in place": place}
        r.m.aim()
        assert "9 degrees right" in texts[0]
        assert "Turn the rover" not in texts[-1] and len(texts) == 2
        assert r.m.shot["bearing_deg"] == 0.0
    finally:
        r.close()


# ---------------------------------------------------------------- stale data
def test_a_silent_base_is_not_shown_as_connected():
    """The USB port is open but the base says nothing any more (program hung): the page showed a green BASE."""
    k = Cable()
    try:
        with k.mb.lock:
            k.mb.silent = True
            k.mb.ignore |= {"ping", "status", "set", "get"}
        k.c.tel_t -= 10.0
        k.c.rx_t -= 10.0
        if hasattr(k.c, "_tel_mono"):
            k.c._tel_mono -= 10.0
        time.sleep(0.3)
        assert k.c.link()["connected"] is False
    finally:
        k.close()


class OldCam:
    """A camera whose cable was pulled a minute ago: latest() still has the last picture."""

    def __init__(self, img):
        from grappstar.video.frame import Frame
        self.f = Frame(img=img, t=time.time() - 60, idx=5)

    def latest(self):
        return self.f

    def status(self):
        return {"connected": False, "age_s": 60.0}


def test_no_target_from_an_old_picture(tmp_path):
    from grappstar.sim.world import default_rover_model, render_rover_view
    a = _app(tmp_path)
    a.cam_model = default_rover_model()
    a.cams = {"rover": OldCam(render_rover_view(a.cam_model, marker=(6.0, 0.0)))}
    for r in (a.action("target_auto", {}), a.action("target_click", {"u": 0.5, "v": 0.7})):
        assert not r["ok"] and "old" in r["msg"].lower(), r
    assert a.target is None


# ---------------------------------------------------------------- clock steps (the Jetson has no clock battery)
def test_clock_set_back_does_not_block_the_dart_link(monkeypatch):
    d = Dart("127.0.0.1:9", timeout=0.2)
    d._get = lambda path, *a, **k: '{"phase": "IDLE", "t_ms": 1}'
    d.status()
    real = time.time
    monkeypatch.setattr(time, "time", lambda: real() - 3600)      # network time arrives: one hour back
    done = threading.Event()
    threading.Thread(target=lambda: (d.status(), done.set()), daemon=True).start()
    assert done.wait(1.5), "Dart.status() sleeps for an hour and blocks every other caller"


def test_clock_set_back_does_not_freeze_the_rover_picture(monkeypatch):
    import numpy as np
    from grappstar.video.camera import Camera
    from grappstar.video.frame import Frame
    n = [0]

    def src():
        class S:
            info = {}

            def read(self):
                n[0] += 1
                time.sleep(0.01)
                return Frame(img=np.zeros((20, 20, 3), np.uint8), t=time.time(), idx=n[0])

            def close(self):
                pass
        return S()
    c = Camera("rover", src, quality=False, buffer_s=2, max_fps=15)
    try:
        assert until(lambda: c.status()["frames"] > 3, 3)
        real = time.time
        monkeypatch.setattr(time, "time", lambda: real() - 3600)
        time.sleep(0.2)
        k = c.latest().idx
        time.sleep(0.7)
        assert c.latest().idx > k, "the picture stands still for an hour while the page says connected"
    finally:
        c.stop()


# ---------------------------------------------------------------- settings, files, service
@pytest.mark.parametrize("bad", [
    {"rover_size": "big"}, {"tow_limit": None}, {"dart_size": 720}, {"imu_axes": "y,x,z"}, {"deck_height": 15},
    {"fourcc": "H264"}, {"port": 99999}, {"range_m": "far"}, {"dart_video_latency_s": 60}])
def test_nonsense_in_settings_json_does_not_stop_the_program(tmp_path, monkeypatch, bad):
    """One wrong value in settings.json: the page must come up with the default for it and say so (the boot service
    would restart for ever, or the mission would fail after the shot)."""
    from grappstar import cli
    from grappstar.mission import MissionConfig
    f = tmp_path / "settings.json"
    f.write_text(json.dumps(dict(bad, dart_hfov_deg=120.0)))
    monkeypatch.setattr(cli, "SETTINGS", str(f))
    got = {}

    class FakeApp:
        def __init__(self, cfg):
            got["cfg"] = cfg

        def start(self):
            return self

        def stop(self):
            pass
    import grappstar.app as app_mod
    import grappstar.ui.server as srv
    monkeypatch.setattr(app_mod, "App", FakeApp)
    monkeypatch.setattr(srv, "serve", lambda app, host, port: got.update(port=port))
    assert cli.main(["serve", "--runs", str(tmp_path)]) == 0
    cfg, d = got["cfg"], AppConfig()
    assert cfg.dart_hfov_deg == 120.0                                 # the good value counts
    assert cfg.rover_size == d.rover_size and cfg.dart_size == d.dart_size and got["port"] == 8080
    assert cfg.mission.tow_limit_n == 40.0 and cfg.mission.range_m == 0.0 and cfg.deck_height_m == 0.15
    assert cfg.mission.imu_axes == "x,y,z" and cfg.dart_fourcc == "YUYV" and cfg.dart_video_latency_s == 0.06
    assert any(next(iter(bad)) in n for n in cfg.notes), cfg.notes    # shown on the page


def test_broken_settings_json_is_said_on_the_page(tmp_path, monkeypatch):
    from grappstar import cli
    f = tmp_path / "settings.json"
    f.write_text('{"tow_limit": 25,}')                                # a comma too many
    monkeypatch.setattr(cli, "SETTINGS", str(f))
    got = {}
    import grappstar.app as app_mod
    import grappstar.ui.server as srv

    class FakeApp:
        def __init__(self, cfg):
            got["cfg"] = cfg
        start = lambda self: self
        stop = lambda self: None
    monkeypatch.setattr(app_mod, "App", FakeApp)
    monkeypatch.setattr(srv, "serve", lambda app, host, port: None)
    assert cli.main(["serve", "--runs", str(tmp_path)]) == 0
    assert any("settings.json" in n for n in got["cfg"].notes)


def test_two_runs_in_one_second_get_two_folders(tmp_path):
    """Without a network the Jetson starts every day at the same old time: a folder name can come back."""
    a = _app(tmp_path, dart=NoDart())
    d1 = a._new_run()
    open(os.path.join(d1, "dart_shot0.avi"), "w").close()
    time.sleep(0)
    d2 = a._new_run()
    assert d1 != d2


def test_preflight_looks_at_the_disk(tmp_path, monkeypatch):
    import shutil
    from collections import namedtuple
    U = namedtuple("U", "total used free")
    r = Rig(tmp_path)
    try:
        monkeypatch.setattr(shutil, "disk_usage", lambda p: U(10**11, 10**11, 50 * 10**6))
        with pytest.raises(Exception, match="disk"):
            r.m.preflight()
        monkeypatch.setattr(shutil, "disk_usage", lambda p: U(10**11, 9 * 10**10, 10**9))
        r.m.preflight()
        assert any("disk" in t for t, _ in r.answers)
    finally:
        r.close()


def test_bad_axes_do_not_fail_the_mission_after_the_shot(tmp_path):
    """The flight log cannot be read (axes with a wrong sign, a full disk): the landing zone goes on without it."""
    r = Rig(tmp_path, cfg=MissionConfig(imu_axes="y,x,z"))
    try:
        r.policy = {"Line is holding": "Rover free"}
        r.run(60)
        assert r.m.state == "DONE", r.m.error
    finally:
        r.close()


def test_sigterm_stops_the_machines(tmp_path):
    """systemctl stop / the desk window sends SIGTERM: the program must stop the base and close the video files."""
    code = ("import sys, time\n"
            "import grappstar.app as A, grappstar.ui.server as U\n"
            "class F:\n"
            "    def __init__(s, c): pass\n"
            "    def start(s): return s\n"
            "    def stop(s): print('STOPPED', flush=True)\n"
            "A.App = F\n"
            "def serve(app, host, port):\n"
            "    print('UP', flush=True)\n"
            "    time.sleep(30)\n"
            "U.serve = serve\n"
            "from grappstar import cli\n"
            f"sys.exit(cli.main(['serve', '--runs', {str(tmp_path)!r}]))\n")
    p = subprocess.Popen([sys.executable, "-c", code], cwd=JETSON, stdout=subprocess.PIPE, text=True)
    try:
        while "UP" not in p.stdout.readline():
            pass
        p.send_signal(signal.SIGTERM)
        out = p.communicate(timeout=10)[0]
        assert "STOPPED" in out and p.returncode == 0
    finally:
        p.kill()
