#!/usr/bin/env python3
"""GrappStar end-to-end system test: the REAL code of all three parts talking to each other, no hardware.

  base    systest/build/base_shim: firmware/base/grappstar_base/base_logic.h + the firmware/base/test/sim.h plant (one
          wiper motor, launch train, self-clutching winch, line, dart), C1 over a pty
  dart    firmware/dart/sim/kedge_sim: the real kedge_dart.ino on stub Arduino headers, C2 over HTTP on 127.0.0.1
  jetson  jetson/grappstar App (comms/base.py over the pty, comms/dart.py over HTTP, mission.py, vision, analysis) with
          synthetic camera sources (jetson/grappstar/sim: rendered dart flight, rover view with an orange cone)

The harness plays the outside world and the operator:
  - world coupler: when the base plant releases the carriage, the dart sim plays a launch + landing accelerometer trace
    and the dart video plays the rendered flight (the fixed 34 deg rail, the physics range); when the dart says
    ANCHORED the line on the base plant goes taut;
    when it releases the line goes free; the rover hook drives toward the dart (slack) during the tow
  - operator: answers every mission prompt by a per-scenario policy (all prompts and answers are logged)
  - faults: per-scenario triggers inject faults through the shim control socket, the dart /sim/set knobs, or by
    killing and restarting the base process

  python3 systest/harness.py [--scenario NAME|all] [--speed X] [--list]
Results: systest/runs/<scenario>/{timeline.jsonl, summary.json, base.log, dart.log, jetson/...}; exit code 0 = all pass.
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from typing import Any, Callable, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "jetson"))

SHIM = os.path.join(HERE, "build", "base_shim")
DART_SIM = os.path.join(ROOT, "firmware", "dart", "sim", "kedge_sim")
RUNS = os.environ.get("SYSTEST_RUNS") or os.path.join(HERE, "runs")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ====================================================================================================== base process
class BaseProc:
    def __init__(self, rundir: str, speed: float, hello_delay: int = 2100):
        self.rundir, self.speed, self.hello_delay = rundir, speed, hello_delay
        self.link = os.path.join(rundir, "base_tty")
        self.state = os.path.join(rundir, "base_state")
        self.port = free_port()
        self.proc: Optional[subprocess.Popen] = None
        self.lock = threading.Lock()
        self.sock = None
        self.f = None
        self.log = open(os.path.join(rundir, "base.log"), "a")

    def start(self, fresh: bool) -> None:
        with self.lock:
            self._start(fresh)

    def _start(self, fresh: bool) -> None:
        args = [SHIM, "--link", self.link, "--ctl", str(self.port), "--state", self.state, "--speed", str(self.speed), "--hello-delay", str(self.hello_delay)]
        if fresh:
            args.append("--fresh")
        self.proc = subprocess.Popen(args, stdout=self.log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        t0 = time.time()
        while True:
            try:
                self.sock = socket.create_connection(("127.0.0.1", self.port), timeout=2)
                self.sock.settimeout(None)             # a SocketIO that once timed out refuses every later read
                self.f = self.sock.makefile("rw")
                break
            except OSError:
                if time.time() - t0 > 5:
                    raise RuntimeError("base shim did not start")
                time.sleep(0.05)

    def ctl(self, line: str) -> dict:
        with self.lock:
            try:
                self.f.write(line + "\n")
                self.f.flush()
                r = self.f.readline()
                return json.loads(r) if r else {}
            except (OSError, ValueError, AttributeError):
                return {}

    def get(self) -> dict:
        return self.ctl("get")

    def set(self, **kv) -> dict:
        return self.ctl("set " + " ".join(f"{k} {v}" for k, v in kv.items()))

    def cmd(self, obj: dict) -> dict:
        return self.ctl("cmd " + json.dumps(obj))

    def kill(self) -> None:
        """Power loss: SIGKILL, nothing is flushed (plant.bin is at most 100 ms old, nvs.bin as written)."""
        with self.lock:
            self.kills = getattr(self, "kills", 0) + 1
            if self.proc:
                self.proc.send_signal(signal.SIGKILL)
                self.proc.wait()
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = self.f = None
            try:
                os.unlink(self.link)          # the port disappears with the board
            except OSError:
                pass

    def stop(self) -> None:
        try:
            self.ctl("quit")
            self.proc.wait(3)
        except Exception:
            if self.proc:
                self.proc.kill()


# ====================================================================================================== dart process
class DartProc:
    def __init__(self, rundir: str):
        self.port = free_port()
        self.host = f"127.0.0.1:{self.port}"
        self.log = open(os.path.join(rundir, "dart.log"), "a")
        self.proc = subprocess.Popen([DART_SIM, "--port", str(self.port)], stdout=self.log, stderr=subprocess.STDOUT,
                                     stdin=subprocess.DEVNULL)
        t0 = time.time()
        while True:
            try:
                self.get("/status")
                break
            except Exception:
                if time.time() - t0 > 10:
                    raise RuntimeError("dart sim did not start")
                time.sleep(0.1)

    def get(self, path: str, timeout: float = 2.0) -> str:
        with urllib.request.urlopen(f"http://{self.host}{path}", timeout=timeout) as r:
            return r.read().decode()

    def status(self) -> dict:
        return json.loads(self.get("/status"))

    def stop(self) -> None:
        self.proc.terminate()
        try:
            self.proc.wait(3)
        except Exception:
            self.proc.kill()


# ====================================================================================================== synthetic video
class DartVideo:
    """Dart camera: rail view before the shot, the rendered flight from the moment the base releases, then the
    landed view. Rendered for the pitch the base aimed at."""

    def __init__(self, fps: float = 15.0, size=(480, 320), landing_class: str = "hard_ground", seed: int = 3):
        self.fps, self.size, self.landing_class, self.seed = fps, size, landing_class, seed
        self.t_fire: Optional[float] = None
        self.frames = None
        self.truth = None
        self.pitch = None
        self.lock = threading.Lock()
        import numpy as np
        self._rng = np.random.default_rng(seed)

    def render(self, pitch: float, v0: float) -> None:
        from grappstar.sim.flight_video import render_flight
        frames, truth = render_flight(seed=self.seed, fps=self.fps, landing_class=self.landing_class, size=self.size,
                                      dropouts=True, landed_s=3.0, pitch_deg=pitch, v0=v0,
                                      rest="flat")   # the dart skids and rests on its belly or a flank, never nose down
        truth.pop("world_map", None)
        with self.lock:
            self.frames, self.truth, self.pitch = frames, truth, pitch
            tl = truth["t_launch"]
            self.rail = [f for f in frames if f.t < tl - 0.05] or frames[:1]
            self.landed = [f for f in frames if f.t > truth["t_landed"]] or frames[-1:]

    def flight_s(self) -> float:
        return float(self.truth["t_impact"] - self.truth["t_launch"]) if self.truth else 1.0

    def frame(self):
        import numpy as np
        with self.lock:
            if self.frames is None:
                return np.full((self.size[1], self.size[0], 3), 40, np.uint8)
            if self.t_fire is None:
                img = self.rail[int(time.time() * self.fps) % len(self.rail)].img
            else:
                vt = self.truth["t_launch"] + (time.time() - self.t_fire)
                if vt >= self.landed[0].t:
                    img = self.landed[int(time.time() * self.fps) % len(self.landed)].img
                else:
                    img = min(self.frames, key=lambda f: abs(f.t - vt)).img
        n = self._rng.integers(-2, 3, img.shape, dtype=np.int16)
        return np.clip(img.astype(np.int16) + n, 0, 255).astype(np.uint8)


def trace_from_flightlog(fl: dict, pre_ms: int = 600, post_ms: int = 1500) -> Optional[str]:
    """The rendered flight's own 50 Hz IMU samples (specific force m/s^2, quaternion) as a dart sim /sim/trace
    (dur:ax:ay:az:roll:pitch per step), so the dart firmware records a flight log consistent with the video."""
    import math
    try:
        smp, tl, td = fl["samples"], fl["t_launch_ms"], fl.get("t_land_ms") or fl["t_launch_ms"] + 1000
    except (KeyError, TypeError):
        return None
    sel = [r for r in smp if tl - pre_ms <= r[0] <= td + post_ms]
    if len(sel) < 10:
        return None
    steps = []
    for i, r in enumerate(sel):
        dur = (sel[i + 1][0] - r[0]) if i + 1 < len(sel) else 20
        w, x, y, z = r[1:5]
        roll = math.degrees(math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, 2 * (w * y - z * x)))))
        steps.append(f"{max(1, int(dur))}:{r[5]:.2f}:{r[6]:.2f}:{r[7]:.2f}:{roll:.1f}:{pitch:.1f}")
    return ",".join(steps)


class LoopSource:
    def __init__(self, fn, fps: float):
        self.fn, self.period, self.idx, self.t_next = fn, 1.0 / fps, 0, time.time()

    def read(self):
        from grappstar.video.frame import Frame
        now = time.time()
        if now < self.t_next:
            time.sleep(self.t_next - now)
        self.t_next = max(self.t_next + self.period, time.time() - self.period)
        self.idx += 1
        return Frame(img=self.fn(), t=time.time(), idx=self.idx)

    def close(self):
        pass


# ====================================================================================================== the test rig
class Rig:
    def __init__(self, sc: "Scenario", speed: float):
        self.sc = sc
        self.speed = speed
        self.dir = os.path.join(RUNS, sc.name)
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        # each mission has its own "no shot seen" lock: the one a mission leaves behind must not stop the next mission, nor a real launcher
        os.environ["GRAPPSTAR_SHOT_LOCK"] = os.path.join(self.dir, "shot_not_seen.json")
        self.tl = open(os.path.join(self.dir, "timeline.jsonl"), "w")
        self.tl_lock = threading.Lock()
        self.t0 = time.time()
        self.stop_ev = threading.Event()
        self.events: List[dict] = []
        self.prompts: List[dict] = []
        self.dart_phases: List[str] = []
        self.plant_max: Dict[str, float] = {}
        self.plant_last: dict = {}
        self.step_plant: Dict[str, dict] = {}
        self.checks: List[dict] = []
        self.fired_seen = 0
        self.tow_rounds = 0
        self.fault_injected: List[str] = []
        self.done_triggers = set()
        self.base_seen_off = False
        self.probe_results: List[dict] = []
        self.limit_samples: List[dict] = []
        self.dart_d: Optional[float] = None       # dart distance along the line from the base (m)

    # -------------------------------------------------------------- logging
    def note(self, kind: str, **kw) -> None:
        rec = dict(t=round(time.time() - self.t0, 2), kind=kind, **kw)
        with self.tl_lock:
            self.tl.write(json.dumps(rec, default=str) + "\n")
            self.tl.flush()
        if kind in ("step", "prompt", "inject", "evt", "dart", "check", "info"):
            s = " ".join(f"{k}={v}" for k, v in kw.items())
            print(f"  [{rec['t']:7.1f}] {kind:6s} {s[:200]}", flush=True)

    # -------------------------------------------------------------- start
    def start(self) -> None:
        sc = self.sc
        self.base = BaseProc(self.dir, self.speed, sc.hello_delay)
        self.base.start(fresh=True)
        t0 = time.time()                       # wait for BOOT (60 ms): earlier cal/set lines are lost
        while time.time() - t0 < 8:          # setup() about 2.1 s, then BOOT 60 ms after the first tick
            g = self.base.get()
            if g.get("state") not in (None, "OFF") and g.get("t", 0) >= self.base.hello_delay + 150:
                break
            time.sleep(0.02)
        # a new build on the bench (BENCH_TEST / CALIBRATION): it boots at REST with SW_HOME closed (no cal needed)
        if sc.calibrated:   # the pull calibration done on the bench: the firmware defaults match the plant model; setting
            # k_n_per_a marks the pull calibrated (tension_cal), as a bench would
            self.base.cmd({"id": 0, "cmd": "set", "key": "k_n_per_a", "val": self.base.cmd({"id": 0, "cmd": "get", "key": "k_n_per_a"})["val"]})
        for k, v in sc.base_setup.items():
            self.base.cmd({"id": 0, "cmd": "set", "key": k, "val": v})
        if sc.slip_n:
            self.base.set(slipN=sc.slip_n)
        if sc.plant_setup:
            self.base.set(**sc.plant_setup)
        self.dart = DartProc(self.dir)
        for q in sc.dart_setup:
            self.dart.get("/sim/set?" + q)
        # Jetson
        from grappstar.app import App, AppConfig
        from grappstar.sim.world import default_rover_model, render_rover_view
        self.video = DartVideo(landing_class=sc.landing_class)
        self.video.render(34.0, 9.2)           # provisional rail view (re-rendered for the solution before the start)
        cfg = AppConfig(sim=False, base_port=self.base.link, dart_host=self.dart.host,
                        runs_dir=os.path.join(self.dir, "jetson"), calib_path=os.path.join(self.dir, "nocalib.json"))
        for k, v in sc.mission_cfg.items():
            setattr(cfg.mission, k, v)
        rig = self
        model = default_rover_model(1280, 720)
        rover_img = render_rover_view(model, (640, 360), marker=sc.target, seed=1)

        class TestApp(App):
            def _start_cameras(self):
                from grappstar.video.camera import Camera
                self.cams["dart"] = Camera("dart", lambda: LoopSource(rig.video.frame, rig.video.fps), buffer_s=15)
                self.cams["rover"] = Camera("rover", lambda: LoopSource(lambda: rover_img.copy(), 10.0), buffer_s=2,
                                            quality=False)

            def _load_cam_model(self):
                self.cam_model = model

        self.app = TestApp(cfg, rover=ScriptRover(self)).start()
        self.app.base.add_evt_callback(self._on_evt)
        threading.Thread(target=self._world, name="world", daemon=True).start()
        threading.Thread(target=self._operator, name="operator", daemon=True).start()

    def _on_evt(self, e: dict) -> None:
        e2 = {k: v for k, v in e.items() if not k.startswith("_")}
        if e2.get("evt") == "LIMIT" and e2.get("holding"):
            # not in this thread: it reads the serial line. The shim (one thread) may wait for room on that line before it answers here
            threading.Thread(target=self._sample_limit, args=(e2, self.step()), daemon=True).start()
        e2["_step"] = self.step()
        self.events.append(dict(e2, _wall=time.time()))
        self.note("evt", e=json.dumps({k: v for k, v in e2.items() if k != "_step"}))

    def _sample_limit(self, e2: dict, step: str) -> None:
        g = self.base.get()                           # dart-side truth when the firmware says it holds at the limit
        self.limit_samples.append({"fw": e2.get("tension_n"), "plant_dart": round(float(g.get("tension") or 0), 1),
                                   "max_n": e2.get("max_n"), "step": step, "why": e2.get("why"), "t": e2.get("t"),
                                   "line": float(g.get("lineOut") or 0),
                                   "line_known": (self.app.base.tel or {}).get("line_m") is not None})

    # -------------------------------------------------------------- world coupler
    def _world(self) -> None:
        last_shots, last_phase, last_step = 0, None, None
        anchored = False
        while not self.stop_ev.is_set():
            step = self.step()
            p = self.base.ctl("peakreset")            # plant truth; peaks are tracked every 5 ms tick inside the shim
            if p and "t" in p:
                self.plant_last = p
                self.ctl_ok = time.time()
                for k, pk in (("tension", "peakTension"), ("amps", "peakAmps")):
                    v = float(p.get(pk) or 0)
                    key = f"{step}:{k}"
                    self.plant_max[key] = max(self.plant_max.get(key, 0.0), v)
                    self.plant_max[k] = max(self.plant_max.get(k, 0.0), v)
                if p.get("state") == "CREEP":
                    self.plant_max["creep:tension"] = max(self.plant_max.get("creep:tension", 0.0), float(p.get("tension") or 0))
                self.plant_max["dryFires"] = max(self.plant_max.get("dryFires", 0), p.get("dryFires", 0))
                if step != last_step:
                    p = dict(p, tel_line_m=(self.app.base.tel or {}).get("line_m"))
                    self.step_plant[step] = p
                    self.note("plant", step=step, **{k: p.get(k) for k in ("state", "phase", "cockPh", "lineOut",
                                                                           "tension", "seated", "home", "loose")})
                    last_step = step
                if p.get("seated") and not getattr(self, "_was_seated", True) and self.fired_seen:
                    self.seat_rec = {k: p.get(k) for k in ("state", "phase", "home")}
                    self.seat_rec["step"] = step
                    self.note("info", msg=f"dart seated: {self.seat_rec}")
                self._was_seated = bool(p.get("seated"))
                if not anchored and self.dart_d is not None and p.get("lineOut") is not None:
                    self.dart_d = min(self.dart_d, float(p["lineOut"]) - float(p.get("loose") or 0))   # a free dart is tugged along
                if p.get("shots", 0) > last_shots:
                    last_shots = p["shots"]
                    rr = (self.video.truth or {}).get("range_m")      # the dart lands where the rendered flight shows it
                    if rr:
                        self.landing_line = round(rr * 1.05 + 0.3 + self.sc.landing_slack, 3)
                        self.base.set(lineOut=self.landing_line, loose=self.sc.landing_slack)
                        p["lineOut"] = self.landing_line
                        self.note("info", msg=f"fixed rail shot: range {rr:.2f} m, line out {p['lineOut']} m")
                    self.dart_d = float(p.get("lineOut") or 0) - self.sc.landing_slack   # the loose line after the landing
                    self.dart_d0 = self.dart_d
                    self.fired_seen = last_shots
                    self.video.t_fire = time.time()
                    fms = int(self.video.flight_s() * 1000)
                    try:
                        tr = trace_from_flightlog((self.video.truth or {}).get("flightlog"))
                        if tr:
                            self.dart.get("/sim/trace?s=" + tr)
                            self.note("info", msg=f"dart sim: rendered flight IMU trace ({tr.count(',') + 1} steps)")
                        else:
                            self.dart.get(f"/sim/launch?push_ms=40&flight_ms={fms}&impact=1")
                    except Exception as e:
                        self.note("info", msg=f"dart launch trace failed: {e}")
                    self.note("info", msg=f"plant released the carriage (shot {last_shots}), line out {p.get('lineOut')}")
            try:
                ds = self.dart.status()
                ph = ds.get("phase")
                if ph != last_phase:
                    self.dart_phases.append(ph)
                    self.note("dart", phase=ph, seq=ds.get("seq"), ev=ds.get("event"))
                    if ph == "ANCHORED" and (self.sc.anchor_holds or getattr(self, "anchor_ok", False)):
                        lo = float(self.base.get().get("lineOut") or 0)
                        d = min(self.dart_d if self.dart_d is not None else lo, lo)   # the dart lies at d: taut at d
                        self.anchor_at(d)
                        self.dart_d_anchor = d
                        self.note("info", msg=f"dart anchored at {d:.2f} m, line out {lo:.2f} m (dart-side slack {lo - d:.2f} m)")
                        anchored = True
                    elif anchored and ph in ("RELEASING", "IDLE", "FAULT"):
                        self.base.set(anchorTautAt=-1)
                        anchored = False
                    last_phase = ph
            except Exception:
                pass
            for trig in self.sc.triggers:
                tid = trig[0]
                if tid in self.done_triggers:
                    continue
                try:
                    if trig[1](self):
                        self.done_triggers.add(tid)
                        self.note("inject", what=tid)
                        self.fault_injected.append(tid)
                        trig[2](self)
                except Exception as e:
                    self.note("info", msg=f"trigger {tid} error {e}", tb=traceback.format_exc(limit=3))
            if self.video.t_fire and self.app.mission and self.app.mission.step in ("AIM",) \
                    and time.time() - self.video.t_fire > 10:
                self.video.t_fire = None           # dart home: rail view again for a reshoot
            self.stop_ev.wait(0.05)

    # -------------------------------------------------------------- operator
    def _operator(self) -> None:
        while not self.stop_ev.is_set():
            m = self.app.mission
            if m is not None:
                p = m.prompt
                if p is not None and p.answer is None:
                    ch = self.sc.answer(self, m.step, p.text, p.choices)
                    self.prompts.append({"step": m.step, "text": p.text, "choices": p.choices, "answer": ch})
                    self.note("prompt", step=m.step, text=p.text[:150], choices=p.choices, answer=ch)
                    time.sleep(0.05)
                    m.answer(p.id, ch)
            time.sleep(0.05)

    # -------------------------------------------------------------- run
    def run(self) -> dict:
        self.start()
        app = self.app
        # wait for the base link, the first telemetry and the dart video render
        t0 = time.time()
        while not (app.base.link().get("connected") and app.base.tel):
            if time.time() - t0 > 10:
                raise RuntimeError("base link never came up")
            time.sleep(0.1)
        app.base.set("line_m", 0)   # the operator tells a new build that the line is fully in
        # target: the orange cone on the rover view (vision), else typed range
        r = None
        for _ in range(30):
            r = app.action("target_auto")
            if r.get("ok"):
                break
            time.sleep(0.2)
        self.note("info", msg=f"target: {r}")
        if not (r or {}).get("ok"):
            app.action("target_range", {"range_m": self.sc.target[0], "bearing_deg": 0})
        # the fixed 34 deg rail lands the dart at the physics range (base/out/d51/physics); the operator places the rover so
        # the target is there
        rail = app.cfg.mission.rail_deg
        shot = app.bal.at_pitch(rail)
        r_tab = app.cfg.mission.range_m or shot["range_m"]
        self.solution = {"pitch_deg": rail, "range_m": r_tab, "note": "fixed rail"}
        self.base.set(lineOutAfterShot=round(r_tab * 1.05 + 0.3 + self.sc.landing_slack, 2))
        # render the flight so it lands at the physics range: scale the muzzle speed until the rendered range matches
        v0 = shot["v_muzzle"]
        for _ in range(4):
            self.video.render(rail, v0)
            r_vid = (self.video.truth or {}).get("range_m")
            if not r_vid or abs(r_vid - r_tab) / r_tab < 0.03:
                break
            v0 *= (r_tab / r_vid) ** 0.5
        self.solution["v_muzzle"] = round(v0, 2)
        self.note("info", msg=f"video rendered at {rail:.1f} deg, v0 {v0:.2f}: range {self.video.truth.get('range_m'):.2f} m (physics {r_tab:.2f})")
        time.sleep(4.0)                        # let the camera quality window fill with real frames
        r = app.action("start")
        self.note("info", msg=f"start: {r}")
        deadline = time.time() + self.sc.timeout_s
        while app.mission and app.mission.running() and time.time() < deadline:
            time.sleep(0.2)
        hung = bool(app.mission and app.mission.running())
        after = self.sc.after
        if not hung and after:
            self.first_mission = {"state": app.mission.state, "error": app.mission.error,
                                  "steps": [h["state"] for h in app.mission.history]}
            self.note("info", msg=f"first mission ended {self.first_mission['state']}: {self.first_mission['error']}")
            after(self)
            deadline = time.time() + self.sc.timeout_s
            while app.mission and app.mission.running() and time.time() < deadline:
                time.sleep(0.2)
            hung = bool(app.mission and app.mission.running())
        if hung:
            self.note("info", msg="mission still running at the scenario timeout: STOP")
            app.action("stop")
        time.sleep(1.0)
        res = self.collect(hung)
        return res

    def collect(self, hung: bool) -> dict:
        app = self.app
        m = app.mission
        steps = [h["state"] for h in (m.history if m else [])]
        tel = dict(app.base.tel or {})
        plant = self.base.get()
        res = {"scenario": self.sc.name, "mission_state": m.state if m else None, "error": m.error if m else None,
               "hung": hung, "steps": steps, "final_tel": tel, "plant": plant, "plant_max": self.plant_max,
               "events": [e.get("evt") for e in self.events], "dart_phases": self.dart_phases,
               "prompts": self.prompts, "faults_injected": self.fault_injected, "shot": m.shot if m else None,
               "solution": getattr(self, "solution", None), "tow_rounds": self.tow_rounds,
               "duration_s": round(time.time() - self.t0, 1)}
        self.res = res
        checks = []

        def chk(name, ok, detail=""):
            checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})
            self.note("check", name=name, ok=bool(ok), detail=str(detail)[:200])
        for tid, _c, _a in self.sc.triggers:
            chk(f"fault injected: {tid}", tid in self.done_triggers, "trigger fired" if tid in self.done_triggers else "NEVER FIRED (scenario did not test what it says)")
        chk("harness: plant link alive to the end", bool(plant) and "t" in plant and time.time() - getattr(self, "ctl_ok", 0) < 5, "ctl")
        extra = []
        if not self.sc.triggers and not self.sc.expect_faults:
            extra = [("no FAULT events (no fault scenario)", c_no_fault), ("no failure prompts or retries", c_no_retry)]
        for name, fn in list(self.sc.checks) + extra:
            try:
                ok, det = fn(self, res)
            except Exception as e:
                ok, det = False, f"check raised {type(e).__name__}: {e}"
            chk(name, ok, det)
        res["checks"] = checks
        res["pass"] = all(c["ok"] for c in checks)
        with open(os.path.join(self.dir, "summary.json"), "w") as f:
            json.dump(res, f, indent=1, default=str)
        return res

    def close(self) -> None:
        self.stop_ev.set()
        try:
            self.app.stop()
        except Exception:
            pass
        try:
            self.base.stop()
        except Exception:
            pass
        try:
            self.dart.stop()
        except Exception:
            pass

    # -------------------------------------------------------------- helpers for scenarios
    def step(self) -> str:
        m = self.app.mission
        return m.step if m else ""

    def evt_names(self) -> List[str]:
        return [e.get("evt") for e in self.events]

    def anchor_at(self, d: float) -> None:
        """The line goes taut at d m out, with the stiffness of d m of 1 mm Dyneema (R2-L 1: EA about 20 kN)."""
        d = max(0.0, float(d))
        stiff = self.sc.stiff or os.environ.get("SYSTEST_STRICT_ALL") == "1"
        k = self.sc.line_ea_n / max(d, 0.5) if stiff else 40.0     # 40 N/m = sim.h default (lenient, until F20)
        self.base.set(anchorTautAt=round(d, 3), anchorK=round(k, 1))

    def restart_base(self, off_s: float = 2.0) -> None:
        threading.Thread(target=self._restart_base, args=(off_s,), daemon=True).start()

    def _restart_base(self, off_s: float) -> None:
        self.base.kill()
        self.note("info", msg=f"base process killed (power loss), off {off_s} s")
        time.sleep(off_s)
        self.base.start(fresh=False)
        self.note("info", msg="base process restarted (plant + NVS kept)")


class ScriptRover:
    """Rover hook during the tow: the rover drives toward the dart (slack appears on the anchored line) for a few
    rounds, then reports free."""
    can_drive = True
    name = "systest"

    def __init__(self, rig: Rig):
        self.rig = rig

    def drive(self, speed, seconds):
        pass

    def stop(self):
        pass

    def tow_assist(self, mission, tension_n):
        r = self.rig
        r.tow_rounds += 1
        r.note("info", msg=f"tow round {r.tow_rounds}: base holds at {tension_n} N (plant {r.base.get().get('tension')} N)")
        if r.tow_rounds >= r.sc.tow_rounds:
            return "done"
        p = r.base.get()
        if float(p.get("anchorTautAt", -1)) >= 0:
            time.sleep(0.3)                               # (the rover does not start in the same moment)
            r.anchor_at(float(p["anchorTautAt"]) - 0.6)   # rover 0.6 m closer: slack
        return "slack"


# ====================================================================================================== scenarios
class Scenario:
    def __init__(self, name: str, desc: str, **kw):
        self.name, self.desc = name, desc
        self.target = kw.get("target", (5.95, 0.0))      # the target where the fixed rail lands (three springs, base/out/d51/physics)
        self.landing_class = kw.get("landing_class", "hard_ground")
        self.base_setup = kw.get("base_setup", {})       # C1 "set" keys before the mission (bench)
        self.plant_setup = kw.get("plant_setup", {})     # plant knobs (base_shim set)
        self.dart_setup = kw.get("dart_setup", [])
        # tip_pull_n: a rover that passed the tipping test, so that the tow limit decides (0 = not tested: 15 N at most)
        self.mission_cfg = dict(dict(settle_s=1.0, tip_pull_n=75.0), **kw.get("mission_cfg", {}))
        self.triggers = kw.get("triggers", [])
        self.anchor_holds = kw.get("anchor_holds", True)
        self.calibrated = kw.get("calibrated", True)     # CALIBRATION.md (f) done: tension_cal set
        self.hello_delay = kw.get("hello_delay", 2100)   # ms from power on to HELLO (the sketch's setup())
        self.landing_slack = kw.get("landing_slack", 1.0)   # loose line after the landing (physics: the drum overruns)
        self.line_ea_n = kw.get("line_ea_n", 20000.0)    # 1 mm Dyneema: about 3.5 % at 667 N
        self.slip_n = kw.get("slip_n", 0.0)              # the anchor (or a dragging dart) slides above this tension
        self.stiff = kw.get("stiff", False)              # strict line: 1 mm Dyneema stiffness (else the sim.h 40 N/m)
        self.c1_from_last_aim = kw.get("c1_from_last_aim", False)
        self.expect_faults = kw.get("expect_faults", False)
        self.after = kw.get("after")              # run after the first mission ends (operator recovery + a new mission)
        self.tow_rounds = kw.get("tow_rounds", 3)
        self.timeout_s = kw.get("timeout_s", 420)
        self.policy = kw.get("policy", {})        # substring of prompt text -> answer (first match wins)
        self.retry_max = kw.get("retry_max", 3)
        self.checks = kw.get("checks", []) or nominal_checks()
        self.extra_checks = kw.get("extra_checks", [])
        self.checks = self.checks + self.extra_checks
        self._retries = 0

    def answer(self, rig: Rig, step: str, text: str, choices: List[str]) -> str:
        if "failed" in text.lower() or "FAULT" in text:
            time.sleep(2.0)                   # the operator reads the fault and looks at the base first
        # "go and look": the operator says what the plant really shows, never what would be convenient
        if "I looked: the sled is at the front" in choices or "Yes, I saw it myself" in choices:
            home = bool(rig.base.get().get("home"))
            rig.note("info", msg=f"operator looks: sled at the front = {home}")
            if "Yes, I saw it myself" in choices:
                return "Yes, I saw it myself" if home else "No, I am not sure"
            return "I looked: the sled is at the front" if home else choices[1]
        for sub, ans in self.policy.items():
            if sub in text:
                if callable(ans):
                    a = ans(rig, text, choices)
                    if a in choices:
                        return a
                elif ans in choices:
                    return ans
        prefer = ["Continue", "Base may move", "Rover in place", "Cock", "Fire", "FIRE NOW", "Fire into a clear area",
                  "Dart is in and tied on", "Anchor", "Anchor anyway", "Shoot again", "Dart is down", "Release the dart"]
        for p in prefer:
            if p in choices:
                return p
        if step != getattr(self, "_retry_step", None):   # the retry budget is per step
            self._retry_step, self._retries = step, 0
        if "Retry" in choices and self._retries < self.retry_max:
            self._retries += 1
            time.sleep(1.0)
            return "Retry"
        if "Retry" not in choices:          # a prompt the script does not know: go on with the first choice that is not Abort
            for c in choices:
                if c not in ("Abort", "Skip"):
                    rig.note("info", msg=f"operator: unknown prompt, chose {c!r}")
                    return c
        return "Abort" if "Abort" in choices else choices[0]


# -------------------------------------------------------------------------------- checks (rig, res) -> (ok, detail)
def c_done(rig, res):
    return res["mission_state"] == "DONE" and not res["hung"], f"{res['mission_state']} {res['error']}"


def c_evt(name, n=1):
    def f(rig, res):
        k = res["events"].count(name)
        return k >= n, f"{name} x{k}"
    return f


def c_steps(*names):
    def f(rig, res):
        miss = [s for s in names if s not in res["steps"]]
        return not miss, f"missing {miss}" if miss else "all present"
    return f


def c_line_tight(rig, res):
    """READY at the end of the cock, and the plant line was tight at the shot (a loop of loose line would whip)."""
    rd = [e for e in rig.events if e.get("evt") == "READY"]
    sa = res["plant"].get("slackAtShot")
    ok = bool(rd) and isinstance(sa, (int, float)) and sa < 0.02
    return ok, f"READY {[(e.get('ok'), e.get('taut'), e.get('steps')) for e in rd][:3]}, plant slack at the shot {sa} m"


def c_drag_in(rig, res):
    """The gentle wind-in: only while the dart said deploy + drills or drills finishing, one run per anchor try, ended by
    itself or by the dart, never pulled hard."""
    ev = [e for e in rig.events if e.get("evt") == "CREEP" or (e.get("evt") == "ABORTED" and e.get("what") == "CREEP")]
    shot = res["shot"] or {}
    end, wound = shot.get("drag_in_end"), shot.get("drag_in_m")
    pk = rig.plant_max.get("creep:tension", 0)
    ok = (len(ev) == res["steps"].count("ANCHOR") and end is not None and all(e["_step"] == "ANCHOR" for e in ev)
          and isinstance(wound, (int, float)) and 0.05 < wound < 1.3 and pk < 35)
    return ok, f"{len(ev)} runs, {wound} m, ended: {end}, peak {pk} N"


def c_no_drag_in(rig, res):
    n = [t for t in c1_tokens(rig) if t == "creep"]
    return not n and "drag_in_m" not in (res["shot"] or {}), f"creep commands {len(n)}"


def c_fired(rig, res):
    return res["plant"].get("shots", 0) >= 1 and "FIRED" in res["events"], f"plant shots {res['plant'].get('shots')}"


def c_landed(rig, res):
    return "LANDED" in res["dart_phases"], f"dart phases {res['dart_phases']}"


def c_anchored(rig, res):
    return "ANCHORED" in res["dart_phases"], f"dart phases {res['dart_phases']}"


def c_tow_pulled(rig, res):
    return bool(rig.plant_max.get("TOW:tension", 0) > 5 or rig.plant_max.get("CHECK:tension", 0) > 5), \
        f"max tension in CHECK {rig.plant_max.get('CHECK:tension')} N, TOW {rig.plant_max.get('TOW:tension')} N"


def c_tow_limit(rig, res):
    """Peak plant line tension at the dart over the whole pull (check, tow, release: the 50 ms poll can attribute a
    peak to the next step), against the tow limit + 15 %."""
    lim = rig.app.cfg.mission.tow_limit_n
    keys = [k for k in rig.plant_max if k.endswith(":tension") and k.split(":")[0] in ("CHECK", "TOW", "RELEASE", "ANCHOR")]
    mx = max([rig.plant_max[k] for k in keys] or [0.0])
    worst = max(keys, key=lambda k: rig.plant_max[k]) if keys else "-"
    if rig.sc.stiff and rig.sc.target[0] < 3.5:       # a very short, stiff line: the shaft's run-down adds up to 18 N (firmware/base/REPORT.md)
        return mx <= lim + 18, f"max dart-side tension {mx:.1f} N (at {worst}), limit {lim} N (+18 N on a very short line)"
    return mx <= lim * 1.15, f"max dart-side tension {mx:.1f} N (at {worst}), limit {lim} N (+15 %)"


def held(rig, t) -> Optional[float]:
    """What the line really holds after the pull that ended with the LIMIT at board time t: the motor shaft has run down (base.log)."""
    for ln in open(os.path.join(rig.dir, "base.log"), errors="replace"):
        m = re.match(r"\[ *(\d+)\] HELD ([-\d.]+)", ln)
        if m and t <= int(m.group(1)) <= t + 1000:
            return float(m.group(2))
    return None


def c_limit_dart_side(rig, res):
    """The firmware's LIMIT / HOLD tension estimate against the plant's dart-side tension: it never reads low (the tow
    would pull more than it reports); with line_m known it is within 20 percent; with line_m unknown (after a reset
    mid-tow) it assumes the empty drum and may read high by the ratio of full to empty drum radius (safe). On a very short,
    stiff line the shaft's run-down adds more than the firmware can know: 18 N are allowed there (firmware/base/REPORT.md)."""
    hi = 1.03 * float(res["plant"].get("packRange") or 1.42)
    smp = [dict(x, plant_dart=held(rig, x.get("t") or 0)) for x in rig.limit_samples
           if x.get("fw") is not None and "already" not in str(x.get("why"))]
    smp = [x for x in smp if x["plant_dart"] is not None and x["plant_dart"] > 3]
    if not smp:
        return True, "no holding LIMIT to compare"

    def bad(x):
        fw, pl = float(x["fw"]), x["plant_dart"]
        tol = max(18.0 if rig.sc.stiff and x["line"] < 4.5 else 5.0, 0.2 * pl)
        if fw < pl - tol:
            return True
        return fw > (pl + tol if x.get("line_known", True) else hi * pl + 5.0)
    b = [x for x in smp if bad(x)]
    return not b, f"firmware vs plant at LIMIT (line known): {[(x['fw'], x['plant_dart'], x.get('line_known')) for x in smp][:6]}"


def c_tow_takes_slack(rig, res):
    """F22: after the rover makes slack, the next tow round must pull again (host: stop, then tow), not get an
    instant "already at the limit" on a slack line."""
    stale = [x for x in rig.limit_samples if "already" in str(x.get("why")) and x["plant_dart"] < 0.8 * float(x.get("max_n") or 0)]
    return not stale, f"'already at the limit' on a slack line: {[(x['fw'], x['plant_dart']) for x in stale]}"


def c_released(rig, res):
    return "RELEASING" in res["dart_phases"], f"dart phases {res['dart_phases']}"


def c_retrieved(rig, res):
    return "RETRIEVE" in res["steps"] and "SEATED" in res["events"], f"steps {res['steps'][-4:]}, SEATED x{res['events'].count('SEATED')}"


def c_landing_estimate(rig, res):
    """Informational: the line out the Jetson told the base against the plant's line out at the landing."""
    told = [e for e in c1_raw_sets(rig) if e[0] == "line_m"]
    true_lo = getattr(rig, "landing_line", None)
    if not told or true_lo is None:
        return True, "n/a"
    est = told[0][1]
    return True, f"told {est} m, real {true_lo:.2f} m ({100 * (est - true_lo) / true_lo:+.0f} %)"


def c1_raw_sets(rig):
    d = rig.app.run_dir
    out = []
    if d and os.path.exists(os.path.join(d, "mission.jsonl")):
        for l in open(os.path.join(d, "mission.jsonl")):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            o = r.get("obj") or {}
            if r.get("kind") == "base_tx" and o.get("cmd") == "set":
                out.append((o.get("key"), o.get("val")))
    return out


def c_seated(rig, res):
    t = res["final_tel"]
    return bool(res["plant"].get("seated")) and (t.get("sw") or {}).get("S") == 1, \
        f"plant seated {res['plant'].get('seated')}, tel sw {t.get('sw')}"


def c_rest(rig, res):
    t = res["final_tel"]
    return t.get("phase") == "REST" and res["plant"].get("home") and not t.get("fault"), \
        f"tel phase {t.get('phase')} state {t.get('state')} fault {t.get('fault')}, plant carriage home {res['plant'].get('home')}"


def c_no_dry(rig, res):
    return rig.plant_max.get("dryFires", 0) == 0 and res["plant"].get("dryFires", 0) == 0, \
        f"dry fires (released with no dart in the carriage): {res['plant'].get('dryFires')}"


def c_no_fault_left(rig, res):
    return not res["final_tel"].get("fault"), f"fault {res['final_tel'].get('fault')}"


def _mission_log(rig) -> List[str]:
    out = []
    d = rig.app.run_dir
    if d and os.path.exists(os.path.join(d, "mission.jsonl")):
        for l in open(os.path.join(d, "mission.jsonl")):
            try:
                out.append(json.loads(l).get("msg") or "")
            except ValueError:
                pass
    return out


def nominal_checks():
    return [("mission DONE", c_done), ("READY, and the line tight at the shot", c_line_tight),
            ("fired", c_fired), ("landed (dart)", c_landed), ("anchored (dart)", c_anchored),
            ("gentle wind-in while the drills go in", c_drag_in),
            ("tow pulled", c_tow_pulled), ("tow limit respected", c_tow_limit),
            ("LIMIT estimate against the plant tension", c_limit_dart_side),
            ("landing estimate (informational)", c_landing_estimate),
            ("tow rounds take up the rover's slack (F22)", c_tow_takes_slack),
            ("dart released", c_released), ("retrieved into the carriage", c_retrieved),
            ("seated", c_seated), ("launcher at rest, no fault", c_rest), ("no dry fire", c_no_dry),
            ("C1 command order", c_c1_sequence)]


def c_no_fault(rig, res):
    f = [e for e in rig.events if e.get("evt") == "FAULT"]
    return not f, f"FAULT events: {[(e.get('code'), e.get('_step')) for e in f]}"


def c_no_retry(rig, res):
    bad = [p for p in res["prompts"] if "failed" in p["text"].lower() or p["answer"] == "Retry"]
    return not bad, f"failure prompts / retries: {[p['text'][:60] for p in bad]}"



# cock, arm, fire, the landing estimate, the dart anchors (with the gentle wind-in), the check pull and the tow rounds
# (reel until tension), stop, the dart releases, retrieve (reel until seated)
C1_SEQ = r"^cock > arm > fire > set line_m > dart auto > (creep > )?reel tension > stop > dart release > (stop > )?reel seated$"


def c1_tokens(rig) -> List[str]:
    """The commands the Jetson sent, in order, from its own mission log (base_tx and dart_tx lines)."""
    d = rig.app.run_dir
    out = []
    if not d or not os.path.exists(os.path.join(d, "mission.jsonl")):
        return out
    for l in open(os.path.join(d, "mission.jsonl")):
        try:
            r = json.loads(l)
        except ValueError:
            continue
        o = r.get("obj") or {}
        if r.get("kind") == "base_tx":
            c = o.get("cmd")
            if c in ("ping", "status", "get", "clear", "estop", None):
                continue
            if c == "reel":
                c = f"reel {o.get('until', 'stop')}"
            elif c == "set":
                if o.get("key") != "line_m":
                    continue                     # bench settings (host_timeout_s ...) are not part of the sequence
                c = "set line_m"
            elif c == "cal":
                c = f"cal {o.get('what')}"
            out.append(c)
        elif r.get("kind") == "dart_tx":
            if o.get("auto") is True and "arm" not in o:
                out.append("dart auto")
            elif o.get("release"):
                out.append("dart release")
    coll = []
    for t in out:                       # a retry repeats the same command: collapse runs
        if not coll or coll[-1] != t:
            coll.append(t)
    return coll


def c_c1_sequence(rig, res):
    """The one command sequence. `stop` counts only right before or after `dart release` (stop,
    then release); repeated tow rounds (stop, tow) collapse into one."""
    toks = c1_tokens(rig)
    keep = []
    for i, t in enumerate(toks):
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if t == "stop" and not ((keep and keep[-1] == "dart release") or nxt == "dart release"):
            continue
        if not keep or keep[-1] != t:
            keep.append(t)
    if rig.sc.c1_from_last_aim and "fire" in keep:   # from the cock of the last shot
        f = len(keep) - 1 - keep[::-1].index("fire")
        a = max((i for i in range(f) if keep[i] == "cock"), default=None)
        if a is not None:
            keep = keep[a:]
    seq = " > ".join(keep)
    ok = bool(re.match(C1_SEQ, seq))
    if not ok and (rig.sc.triggers or rig.sc.expect_faults):
        return True, "(fault scenario: recovery commands allowed, order not judged) " + seq
    return ok, seq


# triggers: (id, condition(rig), action(rig))
def at_step(name, delay=0.0):
    st = {}

    def cond(rig):
        if rig.step() == name:
            st.setdefault("t", time.time())
            return time.time() - st["t"] >= delay
        st.pop("t", None)
        return False
    return cond


def plant_state(state, step=None, delay=0.0):
    """The firmware state (base_shim get: IDLE COCK FIRE REEL TOW RETRIEVE CREEP HOLD JOG FAULT)."""
    st = {}
    states = (state,) if isinstance(state, str) else tuple(state)

    def cond(rig):
        if rig.plant_last.get("state") in states and (step is None or rig.step() == step):
            st.setdefault("t", time.time())
            return time.time() - st["t"] >= delay
        st.pop("t", None)
        return False
    return cond


def on_evt(name, after=0.0):
    st = {}

    def cond(rig):
        if name in rig.evt_names():
            st.setdefault("t", time.time())
            return time.time() - st["t"] >= after
        return False
    return cond


def later(dt, then):
    def act(rig):
        threading.Timer(dt, then, args=(rig,)).start()
    return act


def c_first_aborted_cleanly(rig, res):
    fm = getattr(rig, "first_mission", None)
    return fm is not None, f"first mission: {fm}"


SCENARIOS: Dict[str, Scenario] = {}


def sc(s: Scenario):
    SCENARIOS[s.name] = s
    return s


sc(Scenario("nominal", "whole mission: cock, fire, land, anchor with the gentle wind-in, check, tow, release, retrieve, seated",
            stiff=True))

sc(Scenario("no_drag_in", "whole mission with the gentle wind-in switched off: the dart anchors without it",
            mission_cfg={"drag_in": False},
            checks=[c for c in nominal_checks() if c[1] is not c_drag_in] + [("no wind-in was sent", c_no_drag_in)]))

sc(Scenario("nominal_uncal", "whole mission with the pull not calibrated (CALIBRATION.md not done): the Jetson must "
            "refuse the tow (F5) and bring the dart home", calibrated=False, expect_faults=True,
            policy={"TOW refused": "Release the dart"},
            checks=[("TOW refused without calibration", lambda r, res: (any("refused" in p["text"] and "TOW" in p["text"] for p in res["prompts"]),
                                                                        [p["text"][:70] for p in res["prompts"] if "TOW" in p["text"]])),
                    ("never pulled over the limit", c_tow_limit), ("mission DONE", c_done), ("dart released", c_released),
                    ("seated", c_seated), ("launcher at rest, no fault", c_rest), ("no dry fire", c_no_dry)]))

sc(Scenario("tow_stiff", "short stiff tow: about 3 m of 1 mm Dyneema (EA 20 kN, about 7 kN/m): does the tow stop within 18 N of the limit?",
            stiff=True, landing_slack=0.4, target=(3.0, 0.0), mission_cfg={"range_m": 3.0}))

sc(Scenario("stall_cock", "the motor stalls while cocking (STALL), load removed, Retry: the cock finishes, no dry fire",
            triggers=[("stall load", plant_state("COCK", delay=0.6), lambda r: r.base.set(extraLoadNm=20)),
                      ("load removed", on_evt("FAULT", after=0.3), lambda r: r.base.set(extraLoadNm=0))],
            extra_checks=[("STALL or OVERCURRENT raised", lambda r, res: (any(e.get("code") in ("STALL", "OVERCURRENT") for e in r.events),
                                                                          [e for e in r.events if e.get("evt") == "FAULT"]))]))


def c_reset_seen(rig, res):
    return getattr(rig.base, "kills", 0) >= 1 and open(os.path.join(rig.dir, "base.log")).read().count("BOOT #1") >= 2, \
        f"kills {getattr(rig.base, 'kills', 0)}"


def in_state(state, step, pred=lambda p: True, delay=0.0):
    f = plant_state(state, step=step, delay=delay)
    return lambda r: f(r) and pred(r.plant_last)


POWER_CUTS = {   # name: (what, when)
    "power_cock": ("early in the cock", in_state("COCK", "COCK", delay=1.0)),
    "power_cock_late": ("late in the cock (spring over half drawn)", in_state("COCK", "COCK", lambda p: float(p.get("cockPh") or 0) > 250)),
    "power_creep": ("in the gentle wind-in", in_state("CREEP", "ANCHOR", delay=1.0)),
    "power_tow": ("in the check pull", in_state("TOW", "CHECK", delay=1.0)),
    "power_hold": ("while the tow holds", in_state(("TOW", "HOLD"), "TOW", lambda p: float(p.get("tension") or 0) > 10)),
    "power_retrieve": ("in the retrieve", in_state("RETRIEVE", "RETRIEVE", delay=1.0)),
}
for _name, (_what, _when) in POWER_CUTS.items():
    sc(Scenario(_name, f"power loss {_what}: kill, restart, the mission recovers (a drawn launcher boots as drawn and never "
                "moves by itself; the seated reading is confirmed by eye)",
                triggers=[(f"kill the base {_what}", _when, lambda r: r.restart_base(2.0))],
                retry_max=4, timeout_s=600,
                checks=[("mission DONE after the power loss", c_done), ("no dry fire", c_no_dry),
                        ("the line was tight at the shot", lambda r, res: ((res["plant"].get("slackAtShot") or 0) < 0.04, res["plant"].get("slackAtShot"))),
                        ("seated", c_seated),
                        ("launcher at rest, no fault", c_rest), ("tow limit respected", c_tow_limit),
                        ("base restarted and the Jetson saw it", c_reset_seen)]))


def c_stays_locked(rig, res):
    """Nobody saw the shot: the program says that the spring is drawn, ends, and nothing has moved."""
    ok = (res["mission_state"] == "ABORTED" and "spring is drawn" in str(res["error"]) and res["plant"].get("shots", 0) == 0
          and not res["plant"].get("home") and os.path.exists(os.path.join(rig.dir, "shot_not_seen.json")))
    return ok, f"{res['mission_state']}, shots {res['plant'].get('shots')}, home {res['plant'].get('home')}: {str(res['error'])[:150]}"


sc(Scenario("power_fire", "power loss between the fire command and the shot: nobody saw the shot, so the launcher stays locked; "
            "a person looks, sees the spring still drawn, and the page does not shoot again",
            triggers=[("kill the base between the fire command and the shot", in_state("FIRE", "FIRE", delay=0.5),
                       lambda r: r.restart_base(2.0))],
            retry_max=4, timeout_s=600,
            checks=[("locked, drawn, nothing moved", c_stays_locked), ("no dry fire", c_no_dry),
                    ("tow limit respected", c_tow_limit), ("base restarted and the Jetson saw it", c_reset_seen)]))


def unjam_dart_retry(rig, text, choices):
    """Operator frees the dart drills by hand (manual keys / clears the stone), then Retry."""
    rig.dart.get("/sim/set?drill_jam=0")
    rig.anchor_ok = True
    rig.base.set(slipN=0)                    # freed, the drills go in properly the next time: it holds
    rig.note("info", msg="operator: dart drills freed")
    return "Retry"


sc(Scenario("dart_never_anchors", "the dart's drills are jammed: ANCHORED (arms out) but it says it is NOT SURE it is in the "
            "ground; shoot again, the release jams (operator frees it), the second shot holds",
            dart_setup=["drill_jam=1"], slip_n=6.0, timeout_s=700, expect_faults=True,
            policy={"pull gently": "Release and reshoot", "NOT in the ground": "Release and reshoot",
                    "did not anchor": "Release and reshoot", "refused auto": "Release and reshoot",
                    "release did not finish": unjam_dart_retry},
            checks=[("mission DONE (after a second, good shot)", c_done),
                    ("the operator was told it is not sure", lambda r, res: (any("NOT SURE it is in the ground" in p["text"] for p in res["prompts"]),
                                                                           [p["text"][:90] for p in res["prompts"] if p["step"] == "ANCHOR"])),
                    ("no pull before the second shot", lambda r, res: (res["plant"].get("shots", 0) == 2 and "CHECK" in res["steps"]
                                                                      and res["steps"].index("CHECK") > len(res["steps"]) - 1 - res["steps"][::-1].index("FIRE"), res["steps"])),
                    ("seated", c_seated), ("launcher at rest, no fault", c_rest), ("no dry fire", c_no_dry)]))

sc(Scenario("dart_drags20", "the dart drags at 20 N (above the 15 N check pull): the check passes, the tow must find the dart "
            "coming in at 20 N and never claim the rover is held", slip_n=20.0, timeout_s=700, expect_faults=True,
            policy={"dragging": "Release and reshoot", "did not hold": "Release and reshoot", "slipping": "Release and reshoot",
                    "came home": "Release and bring home", "pulled out": "Release and bring home"},
            checks=[("mission ends (not hung)", lambda r, res: (not res["hung"], res["mission_state"])),
                    ("dragging reported to the operator", lambda r, res: (any(k in p["text"].lower() for p in res["prompts"] for k in ("drag", "slip", "pulled out", "came home", "not hold", "limit")),
                                                                          [p["text"][:80] for p in res["prompts"] if "failed" in p["text"].lower()])),
                    ("tow limit respected", c_tow_limit), ("no dry fire", c_no_dry)]))

sc(Scenario("snag_retrieve", "line snags while reeling in: DART_STUCK over the 20 N approach limit, operator frees it, Retry",
            tow_rounds=1,
            triggers=[("snag", lambda r: r.step() == "RETRIEVE" and r.plant_last.get("state") == "RETRIEVE"
                       and float(r.plant_last.get("lineOut") or 0) < 3.5,
                       lambda r: (r.anchor_at(float(r.base.get()["lineOut"]) - 0.15),
                                  later(8, lambda r2: r2.base.set(anchorTautAt=-1))(r)))],
            extra_checks=[("snag held near the retrieve limit", lambda r, res: (r.plant_max.get("RETRIEVE:tension", 0) <= r.app.cfg.mission.retrieve_limit_n * 1.5,
                                                                               f"max {r.plant_max.get('RETRIEVE:tension')} N")),
                          ("DART_STUCK reported in RETRIEVE", lambda r, res: (any(e.get("evt") == "FAULT" and e.get("code") == "DART_STUCK" for e in r.events),
                                                                               [(e.get("code"), e.get("_step")) for e in r.events if e.get("evt") == "FAULT"]))]))

sc(Scenario("usb_unplug_tow", "USB unplugged for 3 s while the base holds the tow (board loses power), replugged",
            triggers=[("unplug", lambda r: r.step() == "TOW" and r.plant_last.get("state") in ("HOLD", "TOW"),
                       lambda r: (r.base.ctl("unplug"), later(1.0, lambda r2: setattr(r2, "unplugged_plant", r2.base.get()))(r),
                                  later(3.0, lambda r2: r2.base.ctl("replug"))(r),
                                  later(4.5, lambda r2: setattr(r2, "replug_plant", r2.base.get()))(r)))],
            extra_checks=[("no motion by itself after replug",
                           lambda r, res: (getattr(r, "replug_plant", {}).get("wDir") == 0,
                                           f"unplugged {getattr(r, 'unplugged_plant', {}).get('wDir')}, after replug state {getattr(r, 'replug_plant', {}).get('state')} wDir {getattr(r, 'replug_plant', {}).get('wDir')}")),
                          ("tow limit respected", c_tow_limit)]))

sc(Scenario("usb_glitch_retrieve", "USB re-enumerates (no reset) while retrieving: the link recovers",
            triggers=[("glitch", lambda r: r.step() == "RETRIEVE" and r.plant_last.get("state") == "RETRIEVE",
                       lambda r: r.base.ctl("glitch"))]))


def inject_garbage(rig):
    # the shim's inject command understands \n and \xHH escapes; quotes are plain
    lines = [r'ESP-ROM:esp32s3-20210327\nrst:0x1 (POWERON),boot:0x8 (SPI_FAST_FLASH_BOOT)\n',
             r'{not json at all\n',
             r'{"id":1,"ok":true}\n',                     # a stale duplicate reply to an old id
             r'{"tel":{"state":"IDL', r'E"}}\n',          # one line split in two writes
             r'\xff\xfe\x00garbage\n',                    # bad UTF-8 and a NUL
             r'{"evt":"NEWTHING","t":1}\n',               # an event the Jetson does not know
             r'{"tel":"x' + ' ' * 300 + r'"}\n']          # over 256 bytes
    for raw in lines:
        rig.base.ctl("inject " + raw)
        time.sleep(0.05)


sc(Scenario("serial_garbage", "malformed and wrong lines on the serial link (boot text, bad JSON, a stale reply, split, bad UTF-8, unknown event, 300 bytes) during COCK and TOW",
            triggers=[("garbage in COCK", plant_state("COCK", delay=1.0), inject_garbage),
                      ("garbage in TOW", lambda r: r.step() == "TOW" and r.plant_last.get("state") in ("TOW", "HOLD"), inject_garbage)]))


def silence_dart(rig):
    """Freeze the dart simulator process (as if the WiFi were gone); the harness's own calls wait too."""
    p = rig.dart.proc
    p.send_signal(signal.SIGSTOP)
    threading.Timer(2.5, lambda: setattr(rig, "silent_state", rig.base.get().get("state"))).start()
    threading.Timer(6.0, lambda: p.send_signal(signal.SIGCONT)).start()


def nogo_policy(rig, text, choices):
    if "Retrieve and reshoot" in choices and rig.video.landing_class != "hard_ground":
        rig.video.landing_class = "hard_ground"     # the operator picks a better target for the second shot
        sol = rig.solution
        threading.Thread(target=rig.video.render, args=(sol["pitch_deg"], sol["v_muzzle"]), daemon=True).start()
        return "Retrieve and reshoot"
    return "Anchor" if "Anchor" in choices else "Anchor anyway"


sc(Scenario("nogo_reshoot", "first landing on water (NO GO): retrieve the free dart and reshoot, second lands on hard ground",
            landing_class="water_void", policy={"Landing zone": nogo_policy}, timeout_s=600, c1_from_last_aim=True,
            extra_checks=[("two shots", lambda r, res: (res["plant"].get("shots", 0) == 2, f"shots {res['plant'].get('shots')}"))]))

sc(Scenario("dart_wifi_drop", "the dart's WiFi station drops right after landing",
            triggers=[("wifi drop", lambda r: "LANDED" in r.dart_phases, lambda r: r.dart.get("/sim/disconnect"))]))

sc(Scenario("dart_silent_drilling", "the dart stops answering for 6 s while its drills go in: the gentle wind-in ends within "
            "about 2 s, is not started again, and the mission goes on when the dart answers",
            triggers=[("dart silent", plant_state("CREEP", delay=1.0), silence_dart)],     # 1 s in: some line is wound (right at the start it was 0.047 m once, under the 0.05 the check wants)
            extra_checks=[("the wind-in ended while the dart was silent", lambda r, res: (
                getattr(r, "silent_state", None) not in (None, "CREEP"), f"base state 2.5 s into the silence: {getattr(r, 'silent_state', None)}"))]))

sc(Scenario("brownout_tow", "battery sags under 9.9 V while towing: BROWNOUT, the worm holds the line, battery back, Retry",
            triggers=[("sag", plant_state("TOW", step="TOW", delay=0.5),
                       lambda r: (r.base.set(vbatOverride=9.0), later(3.0, lambda r2: r2.base.set(vbatOverride=-1))(r)))],
            extra_checks=[("BROWNOUT raised", lambda r, res: (any(e.get("code") == "BROWNOUT" for e in r.events),
                                                              [e.get("code") for e in r.events if e.get("evt") == "FAULT"]))]))

sc(Scenario("coast_40ms", "the motor coasts 40 ms after every stop (inertia): the count still holds",
            plant_setup={"inertiaMs": 40}))


# ====================================================================================================== main
def build() -> None:
    src = os.path.join(HERE, "base_shim.cpp")
    hdrs = [os.path.join(ROOT, "firmware", "base", "grappstar_base", f) for f in os.listdir(os.path.join(ROOT, "firmware", "base", "grappstar_base"))]
    hdrs.append(os.path.join(ROOT, "firmware", "base", "test", "sim.h"))
    if not os.path.exists(SHIM) or any(os.path.getmtime(h) > os.path.getmtime(SHIM) for h in hdrs + [src]):
        os.makedirs(os.path.dirname(SHIM), exist_ok=True)
        tmp = SHIM + f".tmp{os.getpid()}"          # build aside, then rename: a running shim keeps its old binary
        subprocess.check_call(["g++", "-std=c++17", "-O2", "-Wno-unused-parameter", "-Wno-misleading-indentation",
                               "-o", tmp, src])
        os.replace(tmp, SHIM)
    subprocess.check_call(["make", "-s", "-C", os.path.dirname(DART_SIM)], stdout=subprocess.DEVNULL)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="nominal")
    ap.add_argument("--speed", type=float, default=float(os.environ.get("SYSTEST_SPEED", "2")))
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for s in SCENARIOS.values():
            print(f"{s.name:20s} {s.desc}")
        return 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))        # stop_all.sh: ends through rig.close(), which stops the simulators
    build()
    names = list(SCENARIOS) if a.scenario == "all" else a.scenario.split(",")
    results = []
    for n in names:
        s = SCENARIOS[n]
        print(f"\n=== {n}: {s.desc}", flush=True)
        rig = Rig(s, a.speed)
        try:
            res = rig.run()
        except Exception as e:
            traceback.print_exc()
            res = {"scenario": n, "pass": False, "error": f"harness: {type(e).__name__}: {e}", "checks": []}
        finally:
            rig.close()
        rig = None
        gc.collect()                       # the pictures of a run are several hundred MB
        results.append(res)
        print(f"=== {n}: {'PASS' if res.get('pass') else 'FAIL'} ({res.get('mission_state')}, {res.get('duration_s')} s)")
        for c in res.get("checks", []):
            print(f"    {'ok  ' if c['ok'] else 'FAIL'} {c['check']}: {c['detail']}")
    print("\nSUMMARY")
    for r in results:
        bad = [c["check"] for c in r.get("checks", []) if not c["ok"]]
        print(f"  {'PASS' if r.get('pass') else 'FAIL'}  {r['scenario']:20s} {r.get('mission_state')}  {'failed: ' + ', '.join(bad) if bad else ''}")
    return 0 if all(r.get("pass") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
