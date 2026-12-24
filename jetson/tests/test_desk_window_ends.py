"""The window on the Jetson's own monitor (python3 -m grappstar desk): however it ends, no server stays behind and keeps the camera.
The screen parts are pretended, so this runs on a computer without tkinter and Pillow."""
import importlib
import os
import signal
import sys
import types

import pytest


class NoScreen(Exception):
    pass


@pytest.fixture
def desk(monkeypatch, tmp_path):
    tk, pil = types.ModuleType("tkinter"), types.ModuleType("PIL")
    tk.TclError = NoScreen
    pil.Image = pil.ImageTk = types.ModuleType("x")
    monkeypatch.setitem(sys.modules, "tkinter", tk)
    monkeypatch.setitem(sys.modules, "PIL", pil)
    monkeypatch.delitem(sys.modules, "grappstar.desk", raising=False)
    m = importlib.import_module("grappstar.desk")
    monkeypatch.setattr(m, "JETSON_DIR", str(tmp_path))
    monkeypatch.setattr(m, "Desk", lambda root, api: None)
    monkeypatch.setattr(m.Api, "refresh_token", lambda self: None)
    old = signal.getsignal(signal.SIGINT)
    yield m
    signal.signal(signal.SIGINT, old)
    sys.modules.pop("grappstar.desk", None)


class Server:
    """the started server"""
    def __init__(self, *a, **k):
        self.ended = False
        Server.last = self

    def poll(self):
        return None

    def terminate(self):
        self.ended = True

    def wait(self, *_):
        return 0


def test_no_monitor_starts_no_server(desk, monkeypatch, capsys):
    def none():
        raise NoScreen("no display name and no $DISPLAY environment variable")
    monkeypatch.setattr(desk.tk, "Tk", none, raising=False)
    monkeypatch.setattr(desk.subprocess, "Popen", lambda *a, **k: pytest.fail("a server without a window"))
    assert desk.main([]) == 1
    assert "monitor" in capsys.readouterr().out


@pytest.mark.parametrize("end", ["Ctrl+C", "Ctrl+C while it starts", "closed", "server silent"])
def test_the_server_ends_with_the_window(desk, monkeypatch, capsys, end):
    class Root:
        quit_ = False

        def withdraw(self):
            pass
        deiconify = withdraw

        def quit(self):
            self.quit_ = True

        def mainloop(self):
            if end == "Ctrl+C":
                os.kill(os.getpid(), signal.SIGINT)
                assert self.quit_                                # the window goes too, no traceback
    up = iter([False, False, True])

    def server_up(api):
        if end == "server silent":
            clock[0] += 30
            return False
        if end == "Ctrl+C while it starts" and hasattr(Server, "last"):
            raise KeyboardInterrupt
        return next(up)
    clock = [0.0]
    if hasattr(Server, "last"):
        del Server.last
    monkeypatch.setattr(desk.tk, "Tk", Root, raising=False)
    monkeypatch.setattr(desk.subprocess, "Popen", Server)
    monkeypatch.setattr(desk, "server_up", server_up)
    monkeypatch.setattr(desk, "time", types.SimpleNamespace(monotonic=lambda: clock[0], sleep=lambda s: None))
    assert desk.main([]) == (1 if end == "server silent" else 0)
    assert Server.last.ended
    assert os.path.exists(os.path.join(desk.JETSON_DIR, "runs", "desk_server.log"))      # so that there is something to look at the first time


def test_missing_part_is_one_sentence(monkeypatch, capsys):
    from grappstar import cli
    monkeypatch.setitem(sys.modules, "PIL", None)
    monkeypatch.delitem(sys.modules, "grappstar.desk", raising=False)
    monkeypatch.setitem(sys.modules, "tkinter", types.ModuleType("tkinter"))
    assert cli.main(["desk"]) == 1
    assert "sudo apt install python3-tk python3-pil" in capsys.readouterr().out


def test_the_picture_does_not_push_its_own_frame_bigger():
    """A label with a border asks for more than its picture: the next picture filled that too, and the window grew by 2 pixels with every frame."""
    import re
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "grappstar", "desk.py"), encoding="utf-8").read()
    lab = re.findall(r"self\.img_\w+ = tk\.Label\(([^)]*)\)", src)
    assert len(lab) == 2 and all(f"{k}=0" in x for x in lab for k in ("bd", "highlightthickness", "padx", "pady"))
