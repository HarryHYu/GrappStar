"""Command line: python3 -m grappstar <command> ...

  serve       operator web page (http://<jetson>:8080); --sim runs everything simulated
  cameras     list cameras and their formats
  snap        save frames from a camera (for calibration images)
  base        talk to the base: status | ping | monitor | console | cock | fire | tow | retrieve | reel DUTY SECONDS |
              stop | estop | clear | cmd '<json>' | looked '<what you saw>'
  dart        talk to the dart: status | key C --hold S | stop | auto | release | flightlog
  mockbase    run the simulated base on a pseudo terminal (--pty) for testing the client
  mockdart    run the simulated dart HTTP API
  calibrate   rover camera: intrinsics | ground | mount | marker | default (writes calib/rovercam.json)
  replay      re-run the flight and landing analysis on a recorded run folder
  learn       re-learn the vision thresholds on your own footage: extract | latency | flight | terrain
  selftest    checks that need no hardware
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
from typing import Optional

HERE = os.path.dirname(os.path.abspath(__file__))
JETSON_DIR = os.path.dirname(HERE)
DEFAULT_CALIB = os.path.join(JETSON_DIR, "calib", "rovercam.json")
SETTINGS = os.path.join(JETSON_DIR, "settings.json")
DEFAULT_DART_CALIB = os.path.join(JETSON_DIR, "calib", "dartcam.json")
HOST_TIMEOUT_S = 2.5   # the base stops its motor when this program has been silent for so long (same as the page's)


def _size(s: str):
    w, h = s.lower().split("x")
    return (int(w), int(h))


def _good_size(v) -> bool:
    w, h = _size(v)
    return 160 <= w <= 4096 and 120 <= h <= 2160


def _good_axes(v) -> bool:
    from .comms.dart import _axis_matrix
    return _axis_matrix(v) is not None          # raises for a mirrored or misspelled one


def _between(lo: float, hi: float):
    return lambda v: not isinstance(v, bool) and lo <= float(v) <= hi


def _text(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _proven(v) -> bool:
    from .mission import proven
    return proven(v) is not None


# what a value in settings.json must look like, and the words for the page when it does not
SETTING_OK = {
    "rover_size": (_good_size, 'like "1280x720"'), "dart_size": (_good_size, 'like "720x480"'),
    "fourcc": (lambda v: v in ("YUYV", "MJPG"), "YUYV or MJPG"), "rover_fourcc": (lambda v: v in ("YUYV", "MJPG"), "YUYV or MJPG"),
    "deinterlace": (lambda v: v in ("none", "bob", "blend", "linear"), "none, bob, blend or linear"),
    "tow_limit": (_between(1, 50), "1 to 40 (N), 50 with drills_proven"),
    "drills_proven": (lambda v: v == "" or _proven(v), 'like "2027-01-10 5.2" (day, kilos on the luggage scale), or ""'),
    "tip_pull_n": (lambda v: _between(0, 200)(v) and not 0 < float(v) < 5, "5 to 200 (N, a scale in kg: times 10), or 0 = not tested"),
    "range_m": (lambda v: _between(0, 12)(v) and not 0 < float(v) < 1, "0 or 1 to 12 (metres)"),
    "deck_height": (_between(0, 1.0), "0 to 1 (metres, so 15 cm is 0.15)"),
    "dart_video_latency_s": (_between(0, 1.0), "0 to 1 (seconds)"),
    "dart_hfov_deg": (lambda v: v is None or _between(20, 200)(v), "20 to 200 (degrees)"),
    "dart_aspect": (lambda v: v in ("4:3", "16:9"), "4:3 or 16:9"),
    "imu_axes": (_good_axes, 'like "y,-x,z" (a turn, not a mirror picture)'),
    "port": (lambda v: isinstance(v, (int, str)) and _between(1, 65535)(int(v)) and not isinstance(v, bool), "1 to 65535"),
    "sim_seed": (lambda v: isinstance(v, (int, str)) and not isinstance(v, bool) and int(v) >= 0, "a whole number"),
    "no_drag_in": (lambda v: isinstance(v, bool), "true or false"), "sim": (lambda v: isinstance(v, bool), "true or false"),
    "gst": (lambda v: isinstance(v, bool), "true or false"),
    **{k: (_text, "a text in quotes") for k in ("base", "dart", "rover_cam", "dart_cam", "host", "calib", "dart_cam_calib",
                                                "sim_landing", "token", "model", "ballistics", "runs")},
}


def site_settings(path: str, known) -> tuple:
    """settings.json -> (the values that make sense, what was wrong). One bad value costs only itself: the default is
    used and the page says so. The boot service must come up whatever is in the file."""
    try:
        with open(path) as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            raise ValueError("it must start with { and end with }")
    except Exception as e:
        return {}, [f"settings.json is NOT USED, all defaults count ({e})."]
    good, notes = {}, []
    for k, v in raw.items():
        name = k.replace("-", "_")
        if name not in known:
            notes.append(f'settings.json: unknown setting "{k}" ignored.')
            continue
        if name == "token" and isinstance(v, int) and not isinstance(v, bool):
            v = str(v)                      # a password of digits without quotes must not leave the page open
        ok, want = SETTING_OK.get(name, (lambda v: True, ""))
        try:
            fine = bool(ok(v))
        except Exception:
            fine = False
        if fine:
            good[name] = v
        else:
            notes.append(f'settings.json: "{k}": {json.dumps(v)} is not possible, the default counts. It must be {want}.')
    return good, notes


def cmd_serve(a) -> int:
    from .app import App, AppConfig
    from .ui.server import serve
    cfg = AppConfig(sim=a.sim, base_port=a.base, dart_host=a.dart, rover_cam=a.rover_cam, dart_cam=a.dart_cam,
                    dart_fourcc=a.fourcc, rover_fourcc=a.rover_fourcc, rover_size=_size(a.rover_size),
                    dart_size=_size(a.dart_size), gstreamer=a.gst, ui_token=a.token or "",
                    sim_landing=a.sim_landing, sim_seed=a.sim_seed, calib_path=a.calib,
                    dart_deinterlace=a.deinterlace, terrain_model=a.model, ballistics_path=a.ballistics,
                    deck_height_m=a.deck_height, dart_cam_calib=a.dart_cam_calib, dart_hfov_deg=a.dart_hfov_deg,
                    dart_aspect=a.dart_aspect, dart_video_latency_s=a.dart_video_latency_s,
                    notes=list(getattr(a, "notes", [])))
    if a.runs:
        cfg.runs_dir = a.runs
    if not 1.0 <= a.tow_limit <= 50.0:
        print(f"--tow-limit {a.tow_limit}: must be 1 to 50 N (pull at the dart; the base refuses more)")
        return 2
    if a.tip_pull_n and not 5.0 <= a.tip_pull_n <= 200.0:
        print(f"--tip-pull-n {a.tip_pull_n}: must be 5 to 200 N (a scale in kg: times 10), or 0 = not tested")
        return 2
    if a.range_m and not 1.0 <= a.range_m <= 12.0:
        print(f"--range-m {a.range_m}: must be 1 to 12 m, or 0 for the computed distance")
        return 2
    from .mission import proven, pull_ceiling_n
    if a.drills_proven and proven(a.drills_proven) is None:
        print(f'--drills-proven {a.drills_proven!r}: must be the day and the kilos held, like "2027-01-10 5.2" (4 kg or more)')
        return 2
    cfg.mission.drills_proven = a.drills_proven
    cfg.mission.tow_limit_n = min(a.tow_limit, pull_ceiling_n(cfg.mission))
    if cfg.mission.tow_limit_n < a.tow_limit:
        print(f"tow limit {a.tow_limit:g} N: 4 kg (40 N) is the most until the drills are proven (--drills-proven). Using {cfg.mission.tow_limit_n:g} N.")
    cfg.mission.tip_pull_n = float(a.tip_pull_n)
    cfg.mission.range_m = a.range_m
    cfg.mission.drag_in = not a.no_drag_in
    cfg.mission.imu_axes = a.imu_axes
    try:                                # systemctl stop and the desk window send SIGTERM: end like Ctrl+C, so that
        signal.signal(signal.SIGTERM, signal.default_int_handler)      # the base is stopped and the videos are closed
    except ValueError:
        pass                            # not the main thread (tests)
    app = App(cfg).start()
    print(f"GrappStar operator page: http://0.0.0.0:{a.port}/  ({'SIMULATOR' if a.sim else 'hardware'})")
    try:
        serve(app, host=a.host, port=a.port)
    except KeyboardInterrupt:
        pass
    finally:
        app.stop()
    return 0


def cmd_cameras(a) -> int:
    from .video.discover import find_cameras
    cams = find_cameras()
    if not cams:
        print("no cameras found (is the capture dongle / Kiyo plugged in? ls /dev/video*)")
        return 1
    for c in cams:
        print(f"{c.get('dev')}  role={c.get('role')}  name={c.get('name')}")
        if c.get("by_id"):
            print(f"    by-id: {c['by_id']}")
        for f in c.get("formats") or []:
            sizes = ", ".join(f"{s.get('w')}x{s.get('h')}@{'/'.join(str(x) for x in s.get('fps', []))}"
                              for s in (f.get("sizes") or [])[:6]) if isinstance(f, dict) else str(f)
            name = f.get("fourcc") if isinstance(f, dict) else ""
            print(f"    {name}: {sizes}")
    return 0


def cmd_snap(a) -> int:
    import cv2
    from .video.capture import V4L2Source
    src = V4L2Source(a.dev, fourcc=a.fourcc, width=_size(a.size)[0], height=_size(a.size)[1], fps=a.fps)
    os.makedirs(a.out, exist_ok=True)
    print(f"camera mode {getattr(src, 'info', '')}")
    n = 0
    try:
        while n < a.n:
            if a.interval <= 0:
                input(f"[{n + 1}/{a.n}] Enter to capture (move the board between shots) ")
            else:
                time.sleep(a.interval)
            f = None
            for _ in range(5):         # flush stale buffered frames
                f = src.read()
            if f is None:
                print("no frame")
                continue
            p = os.path.join(a.out, f"snap_{n:02d}.png")
            cv2.imwrite(p, f.img)
            print("saved", p)
            n += 1
    finally:
        src.close()
    return 0


def _base_client(a):
    from .comms.base import BaseClient
    c = BaseClient(a.port, keepalive_s=HOST_TIMEOUT_S).start()
    if not c.wait_connected(3.0):
        print(f"cannot open {a.port}: {c.last_error or 'no link'}")
        print("check: ls -l /dev/grappstar-base /dev/ttyACM*; are you in the dialout group?")
        sys.exit(2)
    return c


def parse_console_line(line: str) -> Optional[dict]:
    """base console input as a command, None for blank, ValueError with the right spelling (comms/console_words.py)."""
    from .comms.console_words import parse
    return parse(line)


def tel_line(t: dict) -> str:
    """One short telemetry line for the console (the full JSON is in base monitor)."""
    keys = ("state", "phase", "fault", "tension_n", "amps", "line_m", "cock_deg")
    sw = "".join(sorted((t.get("sw") or {}).keys()))
    return "TEL " + "  ".join(f"{k}={t.get(k)}" for k in keys if k in t) + f"  sw={sw}"


def pulls_rope(o: dict) -> bool:
    """Does this command wind the rope in?"""
    return o.get("cmd") in ("tow", "reel", "retrieve", "creep") or o.get("cmd") == "jog" and o.get("dir") == -1


def rope_asked(what: str) -> bool:
    """Before a single command that pulls: one question to the person at the keyboard. A script is not asked."""
    if not sys.stdin.isatty():
        return True
    try:
        input(f"{what}: Everybody 3 m away from the rope, to the side? Enter = yes, Ctrl+C = no ")
        return True
    except (KeyboardInterrupt, EOFError):
        print("\nnot sent")
        return False


def base_console(c, inp, out, tel_every: float = 0.5) -> int:
    """One connection: prints telemetry (every tel_every s) and every event, and sends what is typed. "quit" ends.
    After a fire without a seen shot it refuses everything that moves or clears until a person says what they saw (comms/shot_lock.py)."""
    from .comms.shot_lock import HELP, Locked, ShotLock
    from .mission import ROPE_Q
    lock = ShotLock(c)
    last = {"t": 0.0}
    pull = {"ask": False, "cmd": None}          # ask: a shot came to its end, and the winch has not pulled since

    def on_reset(e):
        if e.get("evt") == "RESET" and e.get("ok") is True:
            pull["ask"] = True
    c.add_evt_callback(on_reset)

    def on_tel(t):
        now = time.monotonic()
        if now - last["t"] >= tel_every:
            last["t"] = now
            print(tel_line(t), file=out, flush=True)
    c.add_tel_callback(on_tel)
    c.add_evt_callback(lambda e: print("EVENT", json.dumps({k: v for k, v in e.items() if k[0] != "_"}),
                                       file=out, flush=True))
    print('base console: type a command ("stop", "status", "cal seated", "set springs 1", "reel duty=0.3 max_n=20 until=stop") or a JSON '
          'line; "quit" ends', file=out, flush=True)
    if lock.why:
        print("LOCKED", HELP, file=out, flush=True)
    for line in inp:
        if line.strip() in ("quit", "exit", "q"):
            break
        try:
            said = lock.looked(line)
            if said is not None:
                print("LOOKED", said, file=out, flush=True)
                continue
            obj, word = None, line.strip().lower()
            if pull["cmd"] is not None:
                if word == "wait":
                    print("WAITING, nothing moves.", ROPE_Q, "Type  pull  or  wait", file=out, flush=True)
                    continue
                if word == "pull":
                    obj, pull["ask"] = pull["cmd"], False
                pull["cmd"] = None              # every other line: not sent, and that line counts
            elif word in ("pull", "wait"):
                print("Nothing waits for an answer.", file=out, flush=True)
                continue
            obj = obj or parse_console_line(line)
            if obj is None:
                continue
            if pull["ask"] and not lock.why and pulls_rope(obj):
                pull["cmd"] = obj
                print("NOT SENT YET.", ROPE_Q, "Type  pull  or  wait", file=out, flush=True)
                continue
            name = obj.pop("cmd")
            obj.pop("id", None)
            r = lock.cmd(name, check=False, timeout=3.0, **obj)
            print("REPLY", json.dumps(r), file=out, flush=True)
        except Locked as e:
            print("LOCKED", e, file=out, flush=True)
        except Exception as e:              # bad input or a timeout: say so and keep the console open
            print("ERROR", e, file=out, flush=True)
    return 0


def follow_motion(c, mark: int) -> int:
    """Stay connected until the motor rests: this program keeps the base's host watchdog fed, so leaving early would
    stop the motion. Prints the events; Ctrl+C stops the motor. Returns 0 when it ended without FAULT or ABORTED."""
    bad, seen = False, mark

    def show():
        nonlocal bad, seen
        for e in c.events(seen):
            seen = e["_seq"]
            bad = bad or e.get("evt") in ("FAULT", "ABORTED") or e.get("ok") is False
            print("EVENT", json.dumps({k: v for k, v in e.items() if k[0] != "_"}), flush=True)
    t0 = time.time()
    try:
        while True:
            time.sleep(0.1)
            show()
            if not c.connected:
                print("link lost: the base stops the motor by itself")
                return 1
            if time.time() - t0 > 0.5 and c.tel_t > t0 + 0.3 and (c.tel or {}).get("state") in (
                    "IDLE", "READY", "HOLD", "FAULT"):
                show()
                return 1 if bad else 0
    except KeyboardInterrupt:
        r = c.cmd("stop", check=False, timeout=1.0)
        print("stopped" if r.get("ok") else f"stop: {r}")
        return 1


def cmd_base(a) -> int:
    from .comms.base import BaseTimeout, base_fw_text
    from .comms.console_words import check
    from .comms.shot_lock import Locked, ShotLock
    if a.what == "cmd" and a.args:              # a wrong word: say so before anything else
        try:
            obj = check(json.loads(a.args[0])) if a.args[0].lstrip().startswith("{") else parse_console_line(" ".join(a.args))
        except ValueError as e:
            print("not sent:", e)
            return 2
    if pulls_rope(obj if a.what == "cmd" and a.args else {"cmd": a.what}) and not rope_asked(a.what):
        return 1
    c = _base_client(a)
    try:
        lock = ShotLock(c)
        if a.what == "looked":
            c.wait_tel(lambda t: True, 3.0)
            print(lock.looked(" ".join(a.args)) or lock.looked("i looked"))
            return 1 if lock.why else 0
        if a.what == "console":
            return base_console(c, sys.stdin, sys.stdout)
        if a.what == "monitor":
            c.add_tel_callback(lambda t: print(json.dumps(t)))
            c.add_evt_callback(lambda e: print("EVENT", json.dumps({k: v for k, v in e.items() if k[0] != "_"})))
            while True:
                time.sleep(1)
        if a.what == "fire":
            # bench test: one connection, confirm, arm, fire at once with the token, print FIRED and RESET
            t = c.wait_tel(lambda t: True, 3.0)
            print(f"state {t.get('state')}  phase {t.get('phase')}  (fire needs READY: run  base cock  first)")
            if input("Red bar out, area clear, line free, nobody in front of the rail? Type FIRE to confirm: ").strip() != "FIRE":
                print("not fired")
                return 1
            m = c.event_mark()
            r = lock.cmd("arm", check=False)
            if not r.get("ok"):
                print(json.dumps(r))
                return 1
            r = lock.cmd("fire", token=r["token"], check=False)
            print(json.dumps(r))
            if not r.get("ok"):
                return 1
            print("the shot comes after about 10 seconds, sometimes up to half a minute (Ctrl+C stops it)")
            return follow_motion(c, m)
        m = c.event_mark()
        if a.what == "cmd":
            if not a.args:
                raise ValueError('base cmd needs a command, like  base cmd cal seated')
            name = obj.pop("cmd")
            obj.pop("id", None)
            r = lock.cmd(name, check=False, timeout=a.timeout, **obj)
        elif a.what in ("cock", "retrieve"):
            r = lock.cmd(a.what, check=False, timeout=a.timeout)
        elif a.what == "tow":
            r = lock.cmd("tow", max_n=float(a.max_n), check=False, timeout=a.timeout)
        elif a.what == "reel":
            # bench test: reel for a fixed time (default 1 s), always followed by stop
            duty = float(a.args[0]) if a.args else 0.5
            secs = float(a.args[1]) if len(a.args) > 1 else 1.0
            try:
                r = lock.cmd("reel", duty=duty, max_n=float(a.max_n), until="stop", check=False)
                if r.get("ok"):
                    time.sleep(min(secs, 10.0))
            finally:
                try:
                    c.cmd("stop", check=False, timeout=1.0)
                except Exception:
                    print("WARNING: stop not acknowledged: run  python3 -m grappstar base stop")
        elif a.what == "status":
            r = c.cmd("status", check=False)
            if c.tel and "tel" not in r:
                r["tel"] = c.tel
        else:
            r = lock.cmd(a.what, check=False, timeout=a.timeout)
        print(json.dumps(r, indent=1))
        if base_fw_text(r.get("fw")):
            print("NOTE:", base_fw_text(r["fw"]))
        if r.get("ok") and a.what in ("cock", "tow", "retrieve", "cmd"):
            return follow_motion(c, m)          # returns at once when nothing moves
        return 0 if r.get("ok") else 1
    except BaseTimeout as e:
        print("timeout:", e)
        return 1
    except Locked as e:
        print(e)
        return 3
    except ValueError as e:                 # a wrong command: say how it is written
        print("not sent:", e)
        return 2
    except KeyboardInterrupt:
        return 0
    finally:
        c.close()


def cmd_dart(a) -> int:
    from .comms.dart import Dart, DartError
    d = Dart(a.host, timeout=a.timeout)
    try:
        if a.what == "status":
            print(json.dumps(d.status(), indent=1))
        elif a.what == "key":
            d.hold(a.c, a.hold)
            print("done (stopped)")
        elif a.what == "stop":
            print(d.stop())
        elif a.what == "auto":
            d.auto()                         # righting first if needed, then the anchor (dart limit 240 s)
            s = d.wait_phase(("ANCHORED",), 260, log=print, restart_fails=True)
            print(s["phase"], "in the ground:", s.get("ground", "this program cannot tell"), s.get("ground_why") or "")
        elif a.what == "release":
            d.release()
            s = d.wait_phase(("IDLE",), 190, log=print, want_seq="released", restart_fails=True)   # a /stop gives IDLE + "aborted"
            print("released" if s.get("seq") == "released" else s["phase"])
        elif a.what == "flightlog":
            fl = d.flightlog()
            if a.out:
                with open(a.out, "w") as f:
                    json.dump(fl, f)
                print("saved", a.out, len(fl["samples"]), "samples")
            else:
                print(json.dumps({k: v for k, v in fl.items() if k != "samples"}), len(fl["samples"]), "samples")
        elif a.what == "watch":
            while True:
                s = d.status()
                print(f"{s['phase']:<10} {s.get('rail_V')} V {s.get('current_mA')} mA  {s.get('event')}")
                time.sleep(0.2)
        return 0
    except DartError as e:
        print(e)
        print("check: is this machine on the KEDGE WiFi? ping 192.168.4.1")
        return 2
    except KeyboardInterrupt:
        d.safe_stop()
        return 0


def cmd_mockbase(a) -> int:
    from .comms.mock_base import serve_pty
    mb = serve_pty(time_scale=a.scale)
    print(f"mock base on {mb.pty_path}")
    print(f"try: python3 -m grappstar base --port {mb.pty_path} status")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        mb.stop()
    return 0


def cmd_mockdart(a) -> int:
    from .comms.mock_dart import MockDart
    md = MockDart(port=a.port, host=a.bind).start()
    print(f"mock dart on http://{md.host}")
    print("type launch, land or quit (Enter after each)")
    try:
        while True:
            s = input("> ").strip()
            if s == "launch":
                md.launch()
            elif s == "land":
                md.land()
            elif s in ("quit", "q"):
                break
    except (KeyboardInterrupt, EOFError):
        pass
    md.stop()
    return 0


def cmd_calibrate(a, rest) -> int:
    from .vision import calibrate
    argv = list(rest)
    if argv and argv[0] == "mount":
        argv[0] = "ground"
    intr_json = os.path.join(os.path.dirname(DEFAULT_CALIB), "intrinsics.json")
    if argv and argv[0] in ("ground", "marker", "default") and "--out" not in argv:
        os.makedirs(os.path.dirname(DEFAULT_CALIB), exist_ok=True)
        argv += ["--out", DEFAULT_CALIB]
    # mount/marker: use the checkerboard intrinsics saved by `calibrate intrinsics`, not the Kiyo estimate
    if (argv and argv[0] in ("ground", "marker") and "--intrinsics" not in argv
            and not any(x.startswith("--intrinsics=") for x in argv) and os.path.isfile(intr_json)):
        argv += ["--intrinsics", intr_json]
        print(f"using intrinsics {intr_json}")
    if argv and argv[0] == "intrinsics" and "--out" not in argv:
        os.makedirs(os.path.dirname(DEFAULT_CALIB), exist_ok=True)
        argv += ["--out", intr_json]
    return int(calibrate.main(argv) or 0)


def cmd_replay(a) -> int:
    from .replay import replay_run
    res = replay_run(a.folder, out=a.out, shot=a.shot)
    tr = res.get("terrain") or {}
    fl = res.get("flight") or {}
    print(json.dumps({"terrain": {k: tr.get(k) for k in ("cls", "score", "verdict", "reasons")},
                      "flight": {k: fl.get(k) for k in ("t_launch", "t_impact", "t_landed", "range_m")},
                      "files": res.get("files"), "errors": res.get("errors")}, indent=1))
    return 0


def cmd_selftest(a) -> int:
    from .selftest import run
    return run(verbose=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m grappstar", description="GrappStar rover software")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("serve", help="operator web page")
    s.add_argument("--sim", action="store_true", help="simulated base, dart and cameras")
    s.add_argument("--host", default="0.0.0.0")
    s.add_argument("--port", type=int, default=8080)
    s.add_argument("--base", default="/dev/grappstar-base")
    s.add_argument("--dart", default="192.168.4.1")
    s.add_argument("--rover-cam", default="/dev/grappstar-rovercam")
    s.add_argument("--dart-cam", default="/dev/grappstar-dartcam")
    s.add_argument("--fourcc", default="YUYV", choices=["YUYV", "MJPG"], help="dart capture format")
    s.add_argument("--rover-fourcc", default="MJPG", choices=["YUYV", "MJPG"])
    s.add_argument("--rover-size", default="1280x720")
    s.add_argument("--dart-size", default="720x480")
    s.add_argument("--deinterlace", default="none", choices=["none", "bob", "blend", "linear"])
    s.add_argument("--gst", action="store_true", help="capture through GStreamer (nvjpegdec)")
    s.add_argument("--token", help="require this token to open the page")
    s.add_argument("--calib", default=DEFAULT_CALIB)
    s.add_argument("--model", help="ONNX terrain classifier (optional)")
    s.add_argument("--ballistics", help="shot table (default base/out/d51/physics/d51_physics.json)")
    s.add_argument("--tow-limit", type=float, default=40.0, help="tow tension limit, N: 40 (4 kg) at most")
    s.add_argument("--drills-proven", default="", help='off by default. "DAY KG", like "2027-01-10 5.2": the drills held KG on the '
                   "luggage scale that day; then the tow limit may be up to that, 50 N at most")
    s.add_argument("--tip-pull-n", type=float, default=0.0, help="tipping test by hand: the pull that just lifts the rover's rear "
                   "wheels, N. The line never pulls with more than two thirds of it; 0 = not tested, then 15 N at most")
    s.add_argument("--range-m", type=float, default=0.0,
                   help="how far out the dart lands, measured with a tape, m (0 = the computed distance)")
    s.add_argument("--no-drag-in", action="store_true",
                   help="no gentle wind-in of the line while the dart drills (also a switch on the page)")
    s.add_argument("--runs", help="folder for run logs (default jetson/runs)")
    s.add_argument("--deck-height", type=float, default=0.15,
                   help="base deck top above the ground on the rover, m (measure it: sets the camera height)")
    s.add_argument("--imu-axes", default="x,y,z",
                   help="BNO085 chip axes as dart body axes, from the bench test, e.g. 'y,-x,z'")
    s.add_argument("--dart-cam-calib", default=DEFAULT_DART_CALIB,
                   help="dart camera lens calibration from 'calibrate dart' (used when the file exists)")
    s.add_argument("--dart-hfov-deg", type=float, default=None,
                   help="dart camera horizontal field of view when not calibrated (default 135, the Caddx Ant guess)")
    s.add_argument("--dart-aspect", default="4:3", help="picture shape the dart camera sends (4:3 or 16:9)")
    s.add_argument("--dart-video-latency-s", type=float, default=0.06,
                   help="dart video capture delay, s (measure it: python3 -m grappstar learn latency)")
    s.add_argument("--sim-landing", default="hard_ground")
    s.add_argument("--sim-seed", type=int, default=0)

    sub.add_parser("cameras", help="list cameras")

    s = sub.add_parser("snap", help="save frames from a camera")
    s.add_argument("--dev", default="/dev/grappstar-rovercam")
    s.add_argument("--fourcc", default="MJPG")
    s.add_argument("--size", default="1280x720")
    s.add_argument("--fps", type=int, default=15)
    s.add_argument("--n", type=int, default=15)
    s.add_argument("--interval", type=float, default=0.0, help="seconds between shots (0 = press Enter)")
    s.add_argument("--out", default=os.path.join(JETSON_DIR, "calib", "images"))

    s = sub.add_parser("base", help="talk to the base")
    s.add_argument("what", choices=["status", "ping", "monitor", "console", "cmd", "looked", "stop", "estop", "clear", "cock",
                                    "reel", "tow", "retrieve", "fire"],
                   help="cock: about a minute of small moves, then READY; fire: confirm, then arm and fire on one "
                        "connection (the token lives 3 s); reel: duty and seconds, then stop; tow: until --max-n. "
                        "cock, fire, tow and retrieve stay connected until the motor rests, Ctrl+C stops it")
    s.add_argument("args", nargs="*")
    s.add_argument("--port", "--base", dest="port", default="/dev/grappstar-base")
    s.add_argument("--timeout", type=float, default=2.0)
    s.add_argument("--max-n", default=30.0, help="reel / tow: tension limit at the dart, N (at most 50)")

    s = sub.add_parser("dart", help="talk to the dart")
    s.add_argument("what", choices=["status", "key", "stop", "auto", "release", "flightlog", "watch"])
    s.add_argument("c", nargs="?", help="key: 1 ! pods down / up, 2 @ leg out / back, 3 # drills in / out (quote ! # in the shell)")
    s.add_argument("--hold", type=float, default=1.0)
    s.add_argument("--host", default="192.168.4.1")
    s.add_argument("--timeout", type=float, default=1.5)
    s.add_argument("--out")

    s = sub.add_parser("mockbase", help="simulated base on a pty")
    s.add_argument("--pty", action="store_true", default=True)
    s.add_argument("--scale", type=float, default=1.0)

    s = sub.add_parser("mockdart", help="simulated dart")
    s.add_argument("--port", type=int, default=8780)
    s.add_argument("--bind", default="127.0.0.1")

    sub.add_parser("calibrate", help="rover camera calibration (see calibrate --help)", add_help=False)

    s = sub.add_parser("replay", help="re-run analysis on a run folder")
    s.add_argument("folder")
    s.add_argument("--out")
    s.add_argument("--shot", type=int, default=None)

    sub.add_parser("selftest", help="no-hardware checks")

    sub.add_parser("learn", help="re-learn the vision thresholds on your own footage (learn --help)",
                   add_help=False)

    sub.add_parser("desk", help="desktop window on the Jetson's monitor (desk --sim for the simulator)",
                   add_help=False)

    argv = sys.argv[1:] if argv is None else list(argv)
    if argv and argv[0] == "calibrate":
        return cmd_calibrate(None, argv[1:])
    if argv and argv[0] == "desk":
        try:
            from .desk import main as desk_main
        except ImportError as e:
            print(f"The window needs a part that is missing ({e}). With internet, type: "
                  "sudo apt install python3-tk python3-pil python3-pil.imagetk")
            return 1
        return desk_main(argv[1:])
    if argv and argv[0] == "learn":
        from .learn import main as learn_main
        return learn_main(argv[1:])
    # site settings: jetson/settings.json holds defaults for serve (keys = option names with _ instead of -),
    # so the systemd service and the command line agree. Command line options still win.
    if argv and argv[0] == "serve" and os.path.exists(SETTINGS):
        site, notes = site_settings(SETTINGS, {x.dest for x in sub.choices["serve"]._actions})
        for n in notes:
            print("WARNING:", n)
        sub.choices["serve"].set_defaults(notes=notes, **site)
        print(f"settings from {SETTINGS}")
    a = ap.parse_args(argv)
    return {"serve": cmd_serve, "cameras": cmd_cameras, "snap": cmd_snap, "base": cmd_base, "dart": cmd_dart,
            "mockbase": cmd_mockbase, "mockdart": cmd_mockdart, "replay": cmd_replay,
            "selftest": cmd_selftest}[a.cmd](a)
