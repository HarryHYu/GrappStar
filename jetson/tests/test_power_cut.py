"""The power goes off, or the disk is full, while something is written: the old file stays whole, and a film can still be read. Pretended with kill -9 and a write that fails."""
import json
import os
import subprocess
import sys
import time

import pytest

from grappstar import keep
from grappstar.comms.shot_lock import ShotLock
from grappstar.video.replay import FileSource

JETSON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_the_old_file_stays_until_the_new_one_is_whole(tmp_path, monkeypatch):
    p = str(tmp_path / "calib.json")
    keep.write_json(p, {"a": 1})
    os.symlink(p, tmp_path / "link.json")
    keep.write_json(str(tmp_path / "link.json"), {"a": 2}, indent=1)
    assert json.load(open(p)) == {"a": 2} and os.path.islink(tmp_path / "link.json")

    def full(fd):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(keep.os, "fsync", full)
    with pytest.raises(OSError):
        keep.write_json(p, {"a": 3})
    assert json.load(open(p)) == {"a": 2} and sorted(os.listdir(tmp_path)) == ["calib.json", "link.json"]


def test_killed_again_and_again_while_it_writes(tmp_path):
    p = str(tmp_path / "x.json")
    code = f"import sys; sys.path.insert(0, {JETSON!r})\nfrom grappstar.keep import write_json\ni = 0\nwhile True:\n    i += 1; write_json({p!r}, dict(i=i, x=[i] * 20000)); i == 1 and print('go', flush=True)"
    for k in range(12):
        q = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
        q.stdout.readline()
        time.sleep(.003 * k)
        q.kill()
        q.wait()
        d = json.load(open(p))
        assert d["x"] == [d["i"]] * 20000


def test_the_lock_is_on_the_disk_before_fire_goes_out(tmp_path, monkeypatch):
    """The power can go off with the shot: afterwards nobody may believe that the launcher is empty."""
    order = []
    real = keep.os.fsync
    monkeypatch.setattr(keep.os, "fsync", lambda fd: (order.append("disk"), real(fd))[1])

    class C:
        tel = {}

        def add_evt_callback(self, f):
            pass

        def cmd(self, name, **k):
            order.append(name)
            return {"ok": True}
    p = str(tmp_path / "lock.json")
    ShotLock(C(), p).cmd("fire", token=1)
    assert order.index("disk") < order.index("fire") and ShotLock(C(), p).why


def test_a_film_that_was_cut_off_can_be_read(tmp_path):
    f = str(tmp_path / "a.avi")
    code = f"""import sys, time; sys.path.insert(0, {JETSON!r})
import numpy as np
from grappstar.video.record import Recorder
from grappstar.video.frame import Frame
r = Recorder({f!r}, fps=30); g = np.random.default_rng(0).integers(0, 255, (240, 320, 3), dtype=np.uint8)
for i in range(100000):
    r.write(Frame(img=np.roll(g, i, 1), t=1000 + i / 30, idx=i, quality=1.0, bad=False))
    if i == 120: print("go", flush=True)
"""
    q = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
    q.stdout.readline()
    q.kill()
    q.wait()
    os.truncate(f, int(os.path.getsize(f) * .8))                    # and the end never came onto the disk
    s, n, t = FileSource(f), 0, 0
    while (x := s.read()) is not None:
        assert x.t > t
        n, t = n + 1, x.t
    assert n > 50


def test_films_are_pushed_onto_the_disk_while_they_run(tmp_path, monkeypatch):
    from grappstar import app
    n = []
    monkeypatch.setattr(app, "KEEP_S", .02)
    monkeypatch.setattr(app.os, "sync", lambda: n.append(1))
    a = app.App(app.AppConfig(runs_dir=str(tmp_path)))

    class Cam:
        rec = None

        def status(self):
            return {"recording": self.rec}
    a.cams = {"rover": Cam()}
    import threading
    threading.Thread(target=a._keep, daemon=True).start()
    time.sleep(.2)
    assert not n
    a.cams["rover"].rec = "x.avi"
    time.sleep(.2)
    a.watch_stop()
    assert n
