import json
import time

import pytest

from grappstar import cli
from grappstar.comms.mock_base import FW


def test_selftest():
    assert cli.main(["selftest"]) == 0


def test_base_via_pty(capsys):
    from grappstar.comms.mock_base import serve_pty
    mb = serve_pty(time_scale=10)
    try:
        assert cli.main(["base", "ping", "--port", mb.pty_path]) == 0
        assert '"ok": true' in capsys.readouterr().out
        assert cli.main(["base", "cmd", '{"cmd": "get", "key": "fw"}', "--port", mb.pty_path]) == 0
        assert FW in capsys.readouterr().out
    finally:
        mb.stop()


def test_dart_status(capsys):
    from grappstar.comms.mock_dart import MockDart
    md = MockDart().start()
    try:
        assert cli.main(["dart", "status", "--host", md.host]) == 0
        assert '"phase"' in capsys.readouterr().out
        assert cli.main(["dart", "status", "--host", "127.0.0.1:1", "--timeout", "0.2"]) == 2
    finally:
        md.stop()


def test_calibrate_default(tmp_path):
    out = tmp_path / "cam.json"
    assert cli.main(["calibrate", "default", "--height", "0.5", "--pitch", "12", "--out", str(out)]) == 0
    assert json.loads(out.read_text())["height_m"] == 0.5


def test_settings_json_defaults(tmp_path, monkeypatch, capsys):
    import json as _j
    p = tmp_path / "settings.json"
    p.write_text(_j.dumps({"imu_axes": "y,-x,z", "tow_limit": 25, "range-m": 5.5, "drag": 0.25}))
    monkeypatch.setattr(cli, "SETTINGS", str(p))
    seen = {}
    monkeypatch.setattr(cli, "cmd_serve", lambda a: seen.update(vars(a)) or 0)
    assert cli.main(["serve", "--sim", "--tow-limit", "30"]) == 0
    assert seen["imu_axes"] == "y,-x,z"      # from the file
    assert seen["tow_limit"] == 30.0          # the command line wins
    assert seen["range_m"] == 5.5
    assert "drag" not in seen and 'unknown setting "drag"' in capsys.readouterr().out    # an option of the old launcher


def test_base_fire_one_connection(monkeypatch, capsys):
    from grappstar.comms.mock_base import serve_pty
    mb = serve_pty(time_scale=10)
    try:
        port = mb.pty_path
        import time; time.sleep(0.5)                 # past the base's BOOTING window
        assert cli.main(["base", "cock", "--port", port]) == 0
        t0 = time.time()
        while not (mb.state == "IDLE" and mb.ready()) and time.time() - t0 < 20:
            time.sleep(0.05)
        assert mb.ready()
        monkeypatch.setattr("builtins.input", lambda prompt="": "nope")
        assert cli.main(["base", "fire", "--port", port]) == 1      # not confirmed: nothing sent
        assert not any(r["cmd"] in ("arm", "fire") for r in mb.received)
        monkeypatch.setattr("builtins.input", lambda prompt="": "FIRE")
        rc = cli.main(["base", "fire", "--port", port])
        out = capsys.readouterr().out
        assert any(r["cmd"] == "fire" for r in mb.received), out
        assert rc == 0 and "FIRED" in out and "RESET" in out, out
    finally:
        mb.stop()


def test_settings_example_fits_the_options():
    """Every key of settings.example.json is an option of serve, with the default the options have."""
    import os
    from grappstar.mission import MissionConfig
    ex = json.load(open(os.path.join(os.path.dirname(os.path.dirname(__file__)), "settings.example.json")))
    seen = {}
    import unittest.mock as um
    with um.patch.object(cli, "cmd_serve", lambda a: seen.update(vars(a)) or 0), um.patch.object(cli, "SETTINGS", "/none"):
        assert cli.main(["serve", "--sim"]) == 0
    assert set(ex) <= set(seen), set(ex) - set(seen)
    assert ex["range_m"] == seen["range_m"] == MissionConfig().range_m == 0
    assert ex["tip_pull_n"] == seen["tip_pull_n"] == MissionConfig().tip_pull_n == 0
    assert ex["tow_limit"] == seen["tow_limit"] == MissionConfig().tow_limit_n
    assert cli.HOST_TIMEOUT_S == MissionConfig().host_timeout_s


def test_serve_refuses_bad_limits(capsys, monkeypatch):
    monkeypatch.setattr(cli, "SETTINGS", "/none")
    assert cli.main(["serve", "--sim", "--tow-limit", "51"]) == 2
    assert cli.main(["serve", "--sim", "--range-m", "0.5"]) == 2


@pytest.mark.parametrize("what,done", [("cock", "READY"), ("retrieve", "SEATED")])
def test_base_motion_commands_stay_until_the_motor_rests(what, done, capsys):
    """The base stops its motor when the host goes silent: a program that sent cock and left would stop it half way."""
    from grappstar.comms.mock_base import serve_pty
    mb = serve_pty(time_scale=20)
    try:
        time.sleep(0.5)
        if what == "retrieve":
            with mb.lock:
                mb.world.dart, mb.line_m, mb.line_est = "free", 1.0, 1.0
        assert cli.main(["base", what, "--port", mb.pty_path]) == 0
        out = capsys.readouterr().out
        assert done in out and "ABORTED" not in out, out
        assert mb.state == "IDLE" and (mb.ready() if what == "cock" else mb.world.dart == "seated")
    finally:
        mb.stop()


def test_ctrl_c_stops_the_motor(monkeypatch, capsys):
    from grappstar.comms.mock_base import serve_pty
    mb = serve_pty(time_scale=5)
    real, n = time.sleep, []

    def sleep(s):
        real(s)
        if s == 0.1 and mb.state == "COCK":                       # follow_motion's loop
            n.append(s)
            if len(n) == 5:
                raise KeyboardInterrupt
    try:
        real(1.0)
        monkeypatch.setattr(cli.time, "sleep", sleep)
        assert cli.main(["base", "cock", "--port", mb.pty_path]) == 1
        monkeypatch.undo()
        assert "stopped" in capsys.readouterr().out
        real(0.3)
        assert mb.state == "IDLE" and mb.phase == "COCKING"
    finally:
        mb.stop()


def test_console_line_parsing():
    assert cli.parse_console_line("  ") is None
    assert cli.parse_console_line("stop") == {"cmd": "stop"}
    assert cli.parse_console_line("reel duty=0.3 max_n=20 until=stop") == {"cmd": "reel", "duty": 0.3, "max_n": 20,
                                                                          "until": "stop"}
    assert cli.parse_console_line('{"cmd": "set", "key": "limit_n", "val": 30}')["val"] == 30
    import pytest
    with pytest.raises(ValueError):
        cli.parse_console_line("reel 0.3")
    with pytest.raises(ValueError):
        cli.parse_console_line('{"key": "x"}')


def test_base_console_one_connection_shows_tel_and_sends_commands():
    """docs: CALIBRATION (f) needs telemetry live while sending stop: one connection does both."""
    import io
    from grappstar.comms.base import BaseClient, pipe_pair
    from grappstar.comms.mock_base import MockBase
    import time
    a, b = pipe_pair()
    mb = MockBase(a, time_scale=10).start()
    c = BaseClient(b, reconnect_s=0.05).start()
    try:
        assert c.wait_connected(3.0)
        time.sleep(0.5)                              # past BOOTING
        out = io.StringIO()
        inp = io.StringIO('status\nbogus 1\n{"cmd": "get", "key": "fw"}\ncock\nquit\nstop\n')
        assert cli.base_console(c, inp, out, tel_every=0.0) == 0
        time.sleep(1.5)
        text = out.getvalue()
        assert "TEL state=" in text and "REPLY" in text and "ERROR" in text
        assert f'"val": "{FW}"' in text
        assert "EVENT" in text or '"ok": true' in text
        assert text.count("REPLY") == 3                # "stop" after quit is never sent
    finally:
        c.close()
        mb.stop()
