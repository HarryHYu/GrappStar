"""STOP under attack: one pretend mission, one STOP at a chosen moment, one trouble on the line. Counts whatever still moves later than 0.5 s after STOP.
All pretended: launcher and dart are the mocks of grappstar/comms, the WiFi to the dart is a small proxy that is late, drops or doubles. No real part is moved.

    python3 tests/stop_bench.py [RUNS_PER_CASE] [PROCESSES]        prints the table (jetson/STOP_TABLE.md is one such run)
"""
import json
import os
import random
import shutil
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

import mission_harness as H                                                            # noqa: E402
from grappstar.app import App, AppConfig                                               # noqa: E402
from grappstar.comms.dart import Dart, DartPoller                                      # noqa: E402
from grappstar.ui.server import make_server                                            # noqa: E402

LATE = 0.5                          # s after STOP: nothing may move any more
SCALE = 12.0                        # the mocks run this much faster than real time; the links and STOP run in real time
STEPS = ["PREFLIGHT", "AIM", "COCK", "ARM", "FIRE", "FLIGHT", "LANDING_ZONE", "ANCHOR", "CHECK", "TOW", "RELEASE", "RETRIEVE"]
TROUBLES = {
    "none": "all links good",
    "dart request late": "every request reaches the dart 0.3 s late",
    "dart answers late": "the dart does it at once, its answer comes 1.5 s late",
    "dart command twice": "the dart gets every start command again 0.3 s later",
    "dart WiFi lost 1 s": "no request reaches the dart from STOP on, for 1 s",
    "launcher answers late": "every line from the launcher comes 0.8 s late",
    "USB lost 1 s": "the cable to the launcher drops at STOP, for 1 s",
    "Jetson restarts": "the program dies before it has answered STOP and is back after 1.5 s",
}


class Wifi:
    """The WiFi between Jetson and dart."""

    def __init__(self, dart_url):
        self.url, self.before, self.after, self.twice, self.lost, self.log = dart_url, 0.0, 0.0, False, False, []
        me = self

        class P(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                code, body = me.go(self.path)
                if code is None:
                    self.close_connection = True
                    return
                try:
                    self.send_response(code)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:
                    pass                                    # the Jetson gave up waiting
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), P)
        self.srv.daemon_threads = True
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": .05}, daemon=True).start()
        self.host = "127.0.0.1:%d" % self.srv.server_address[1]

    def ask(self, path):
        try:
            with urllib.request.urlopen(self.url + path, timeout=5) as r:
                return 200, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
        except OSError:
            return None, b""

    def go(self, path):
        if self.lost:
            time.sleep(.3)
            return None, b""
        time.sleep(self.before)
        r = self.ask(path)
        if self.twice and path.split("?")[0] in ("/auto", "/release"):
            t = threading.Timer(.3, self.ask, (path,))
            t.daemon = True
            t.start()
        if not path.startswith("/status"):
            time.sleep(self.after)
        return r

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class Cable:
    """The USB cable to the launcher: late or pulled."""

    def __init__(self, inner):
        self.inner, self.lag, self.lost, self.q = inner, 0.0, False, []

    def open(self):
        if self.lost:
            raise OSError("cable out")
        self.inner.open()

    def readline(self, timeout=0.2):
        if self.lost:
            raise OSError("cable out")
        end = time.monotonic() + timeout
        while True:
            left = end - time.monotonic()
            x = self.inner.readline(max(0.0, min(.01, left)))
            if x is not None:
                self.q.append((time.monotonic() + self.lag, x))
            if self.q and self.q[0][0] <= time.monotonic():
                return self.q.pop(0)[1]
            if left <= 0:
                return None

    def write(self, data):
        if self.lost:
            raise OSError("cable out")
        self.inner.write(data)

    def close(self):
        pass

    def __getattr__(self, k):
        return getattr(self.inner, k)


def make_app(r, folder):
    a = App(AppConfig(runs_dir=str(folder)))
    a.base, a.dart, a.mission, a.mlog = r.base, r.dart, r.m, r.log
    a.base_status = {}
    a.dart_poller = DartPoller(r.dart).start()
    if hasattr(a, "watch_start"):
        a.watch_start()
    return a


def one(step, offset=0.0, trouble="none", how="stop", at="command", seed=0, hold_question=False, scale=None):
    """STOP `offset` s after the step's command (at="command", a random one of the step) or after its start (at="step"). Negative: the command is
    held back that long after STOP, as a slow link does it. Returns dict(moved = s after STOP of the last movement or 0, state, ...)."""
    rnd = random.Random(seed)
    H.SCALE = scale or SCALE
    d = tempfile.mkdtemp()
    r = H.Rig(__import__("pathlib").Path(d), drill_s=40 if step == "ANCHOR" else 3.4)
    wifi = Wifi(r.dart.base)
    r.dart = r.m.dart = Dart(wifi.host, timeout=1.0, retries=1)
    wire = r.base.transport = Cable(r.base.transport)
    r.base.keepalive_s = 2.5
    threading.Thread(target=r.base._keepalive, daemon=True).start()
    a = make_app(r, d)
    srv = make_server(a, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": .05}, daemon=True).start()
    port = srv.server_address[1]
    t_stop, out, done = [], {}, threading.Event()
    moves, over = [], threading.Event()

    def eye():                                              # what the machines really do, not what the Jetson believes
        while not over.is_set():
            b, p = r.mb.moving(), r.md.phase
            if t_stop and (b or p in ("ANCHORING", "RELEASING")):
                moves.append((time.monotonic() - t_stop[0], ("launcher " + r.mb.state) if b else "dart " + p))
            time.sleep(.004)

    def press():
        if t_stop:
            return
        t_stop.append(time.monotonic())
        if trouble == "dart WiFi lost 1 s":
            wifi.lost = True
            threading.Timer(1.0, setattr, (wifi, "lost", False)).start()
        if trouble == "USB lost 1 s":
            wire.lost = True
            threading.Timer(1.0, setattr, (wire, "lost", False)).start()
        if trouble == "Jetson restarts":
            dead.set()
            r.base._stop.set()
            a.dart_poller.stop()
            wire.lost = wifi.lost = True
            threading.Timer(1.5, reborn).start()
            done.set()
            return

        def go():
            for _ in range(20):                             # the page sends it again until it is confirmed
                q = urllib.request.Request(f"http://127.0.0.1:{port}/api/action/{how}", data=b"{}", method="POST")
                try:
                    j = json.loads(urllib.request.urlopen(q, timeout=2.5).read())
                    out.setdefault("answer_s", round(time.monotonic() - t_stop[0], 3))
                    if j["ok"]:
                        break
                except OSError:
                    pass
                time.sleep(.4)
            done.set()
        threading.Thread(target=go, daemon=True).start()

    dead, again = threading.Event(), []

    def reborn():
        """A new program on the Jetson: it knows nothing of the mission before."""
        from grappstar.comms.base import BaseClient
        wire.lost = wifi.lost = False
        b = BaseClient(wire.inner, reconnect_s=.05, keepalive_s=2.5)
        n = App(AppConfig(runs_dir=d))
        n.base, n.dart, n.base_status = b.start(), Dart(wifi.host, timeout=1.0, retries=1), {}
        n.dart_poller = DartPoller(n.dart)
        n.dart_poller.start()
        if hasattr(n, "watch_start"):
            n.watch_start()
            again.append(types.SimpleNamespace(stop=n.watch_stop))
        again.extend([b, n.dart_poller])

    # the commands of the mission's own thread, in the step under test
    n_cmd, pick = [0], rnd.randint(1, 3)

    def hook(real, name_of):
        def call(*x, **k):
            mine = threading.current_thread().name == "mission"
            if mine and dead.is_set():
                time.sleep(60)
            if mine and at == "command" and r.m.step == step and not t_stop and name_of(x) not in ("status", "ping", "get", "/status"):
                n_cmd[0] += 1
                if n_cmd[0] == pick:
                    out["command"] = name_of(x)
                    if offset < 0:
                        press()
                        time.sleep(-offset)
                    else:
                        threading.Timer(offset, press).start()
            return real(*x, **k)
        return call
    r.dart._get = hook(r.dart._get, lambda x: x[0].split("?")[0])
    real_write = wire.write

    def name_line(x):
        try:
            return json.loads(x[0]).get("cmd", "?")
        except ValueError:
            return "?"
    wire.write = hook(real_write, name_line)
    if hold_question:
        ans = r.m.answer
        r.m.answer = lambda *x, **k: False if r.m.step == step else ans(*x, **k)
    threading.Thread(target=eye, daemon=True).start()
    try:
        r.m.start()
        t = time.monotonic()
        seen = None
        while not t_stop and time.monotonic() - t < 60:
            if r.m.step == step and seen is None:
                seen = time.monotonic()
                if trouble == "dart request late":          # the trouble begins with the step under test
                    wifi.before = .3
                if trouble == "dart answers late":
                    wifi.after = 1.5
                if trouble == "dart command twice":
                    wifi.twice = True
                if trouble == "launcher answers late":
                    wire.lag = .8
            if seen and at == "step" and time.monotonic() - seen >= offset:
                press()
            if seen and at == "command" and (r.m.step != step or time.monotonic() - seen > 6) and not n_cmd[0] >= pick:
                press()                                     # a step without that many commands: STOP now
                out["command"] = "-"
            if seen is None and not r.m.running():
                break
            time.sleep(.002)
        if not t_stop:
            return dict(out, skipped=True, step=step)
        done.wait(8)
        time.sleep(max(0.0, t_stop[0] + (6.0 if trouble != "none" else 1.5) - time.monotonic()))
        late = [m for m in moves if m[0] > LATE]
        return dict(out, step=step, moved=round(late[-1][0], 2) if late else 0.0, ran=round(sum(min(.05, b[0] - a[0]) for a, b in zip(late, late[1:])), 2), what=sorted({m[1] for m in late}),
                    state=r.m.state if trouble != "Jetson restarts" else "gone", still=bool(late and late[-1][0] > time.monotonic() - t_stop[0] - .1))
    finally:
        over.set()
        dead.set()
        threading.Timer(3.0, shutil.rmtree, (d,), {"ignore_errors": True}).start()
        if hasattr(a, "watch_stop"):
            a.watch_stop()
        a.dart_poller.stop()
        srv.stopping.set()
        srv.shutdown()
        srv.server_close()
        for x in again:
            (x.close if hasattr(x, "close") else x.stop)()
        wifi.close()
        r.close()


OFFSETS = [-.5, -.2, -.05, 0.0, .02, .1, .3, .5]


def job(j):
    import contextlib
    import io
    s, o, t, how, at, q, seed = j
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            x = one(s, o, t, how, at, seed, q)
    except Exception as e:
        x = dict(step=s, error=repr(e))
    return dict(x, trouble=t, offset=o, how=how, at=at)


def main(n=1, procs=4):
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(s, o, t, ("stop", "estop")[(i + k + z) % 2], "command", False, 1000 * z + 10 * k + i)
            for z in range(n) for t in TROUBLES for k, s in enumerate(STEPS) for i, o in enumerate(OFFSETS)]
    jobs += [(s, .3, t, "stop", "step", True, z) for z in range(n) for t in TROUBLES for s in STEPS]
    R = []
    with ProcessPoolExecutor(procs) as ex:
        for x in ex.map(job, jobs):
            R.append(x)
            if x.get("error") or x.get("moved") or x.get("skipped"):
                print("#", json.dumps(x), flush=True)
    print("\n| Trouble | STOPs | moved later than 0.5 s | last movement, s after STOP | it ran for, s | what |\n|---|---|---|---|---|---|")
    for t, why in TROUBLES.items():
        q = [x for x in R if x["trouble"] == t and "moved" in x]
        b = [x for x in q if x["moved"]]
        print(f"| {why} | {len(q)} | {len(b)} | {max([x['moved'] for x in b], default=0)} | {max([x['ran'] for x in b], default=0)} | {', '.join(sorted({w for x in b for w in x['what']})) or '-'} |")
    print("skipped", sum(bool(x.get("skipped")) for x in R), "errors", sum(bool(x.get("error")) for x in R))
    return R


if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
