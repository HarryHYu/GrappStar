"""App: owns the base link, the dart link, both cameras, the mission and the targeting. The operator page (ui/server.py)
talks only to this object: status(), action(name, args), camera(name), artifact(name).

Real hardware:  App(AppConfig(base_port="/dev/grappstar-base", dart_host="192.168.4.1", ...)).start()
Simulator:      App(AppConfig(sim=True)).start()
Nothing here blocks or crashes when a device is missing: links retry in the background and show as down on the page.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Optional

from .ballistics import Ballistics
from .comms.base import BaseClient, BaseDisconnected, BaseError, BaseTimeout, base_fw_text, fw_age
from .comms.shot_lock import ShotLock
from .comms.dart import Dart, DartError, DartPoller
from .jlog import JLog
from .mission import MOTOR_STEPS, PHONE_GONE, STEPS, UNSEEN_TEXT, Mission, MissionConfig, arms_down, dart_seated, fold_unsure, folded, placement, look_first, base_err_text, tip_cap_n, DART_MAX_N, pull_ceiling_n
from .rover import OperatorRover, RoverDrive

HERE = os.path.dirname(os.path.abspath(__file__))
JETSON_DIR = os.path.dirname(HERE)
log = logging.getLogger("grappstar.app")
KEEP_S = 5.0            # s between two times that films and logs are pushed onto the disk
GONE_S = 2.5            # s without a word from the page of the operator: it is gone (the page asks about 3 times a second)
AFTER_STOP_S = 10.0     # s after a STOP in which a dart that works again is stopped again: a start command came late or twice
GONE_TEXT = ("the phone that pressed the last button was gone (locked, no WiFi or battery), so all motors were stopped. The gearbox holds the line. "
             "Look at the machine first")


@dataclass
class AppConfig:
    sim: bool = False
    base_port: str = "/dev/grappstar-base"
    dart_host: str = "192.168.4.1"
    rover_cam: str = "/dev/grappstar-rovercam"
    dart_cam: str = "/dev/grappstar-dartcam"
    rover_fourcc: str = "MJPG"          # Kiyo X: MJPG for 720p at 30 fps (YUYV is limited to low fps at 720p)
    dart_fourcc: str = "YUYV"           # capture dongle: YUYV avoids the JetPack JPEG library mismatch
    rover_size: tuple = (1280, 720)
    dart_size: tuple = (720, 480)
    rover_fps: int = 15
    dart_fps: int = 30
    dart_deinterlace: str = "none"
    gstreamer: bool = False
    runs_dir: str = os.path.join(JETSON_DIR, "runs")
    calib_path: str = os.path.join(JETSON_DIR, "calib", "rovercam.json")
    ballistics_path: Optional[str] = None
    ui_token: str = ""
    sim_seed: int = 0
    sim_landing: str = "hard_ground"
    sim_time_scale: float = 1.0
    terrain_model: Optional[str] = None   # path to an ONNX classifier (optional)
    deck_height_m: float = 0.15           # base deck top above the ground on the rover (MEASURE)
    dart_cam_calib: str = os.path.join(JETSON_DIR, "calib", "dartcam.json")   # from `calibrate dart` (MEASURE)
    dart_hfov_deg: Optional[float] = None  # without a calibration: the Caddx Ant guess (vision.lens.DEFAULT_HFOV_DEG)
    dart_aspect: str = "4:3"
    dart_video_latency_s: float = 0.06    # capture delay of the dart video (MEASURE: learn latency)
    notes: list = field(default_factory=list)   # what is wrong with settings.json or a calibration file, for the page (cli.site_settings)
    mission: MissionConfig = field(default_factory=MissionConfig)


def _brief(d):
    """Drop long per-frame lists from a result dict (the page polls status several times a second)."""
    if not isinstance(d, dict):
        return d
    out = {}
    for k, v in d.items():
        if isinstance(v, (list, dict)) and len(v) > 20:
            continue
        out[k] = v
    return out


class App:
    def __init__(self, cfg: Optional[AppConfig] = None, rover: Optional[RoverDrive] = None):
        self.cfg = cfg or AppConfig()
        self.ui_token = self.cfg.ui_token
        self.rover = rover or OperatorRover()
        self.lock = threading.RLock()       # one start or manual move at a time (two pages, one phone pressed twice)
        os.makedirs(self.cfg.runs_dir, exist_ok=True)
        self.syslog = JLog(os.path.join(self.cfg.runs_dir, "system.jsonl"), echo=print)
        self.mlog: Optional[JLog] = None
        self.run_dir: Optional[str] = None
        self.sim = None
        self.bal0 = Ballistics.load(self.cfg.ballistics_path)
        self.target: Optional[dict] = None
        self.results: Dict[str, Any] = {}
        self.files: Dict[str, str] = {}
        self.mission: Optional[Mission] = None
        self.cams: Dict[str, Any] = {}
        self.cam_model = None
        self.terrain_model = None
        self.stop_t = self.moved_t = self._gone_t = 0.0
        self.pages: Dict[str, tuple] = {}   # page id: (when it asked last, somebody sees it)
        self.operator: Optional[str] = None  # the page that pressed the last button that moves something
        self._watch_end = threading.Event()

    @property
    def bal(self) -> Ballistics:
        """The shot table for the springs the base is set to ("set springs")."""
        return self.bal0.with_springs(getattr(getattr(self, "base", None), "springs", None))

    # ------------------------------------------------ setup
    def start(self) -> "App":
        c = self.cfg
        if c.sim:
            from .sim.world import SimWorld
            self.sim = SimWorld(seed=c.sim_seed, landing_class=c.sim_landing, time_scale=c.sim_time_scale)
            self.base = self.sim.base_client(keepalive_s=c.mission.host_timeout_s)
            self.dart = Dart(self.sim.dart_host, timeout=1.0)
        else:
            # the client itself sets and feeds the base's host watchdog, in and outside missions: a stalled program
            # or a dead Jetson stops the motor by itself
            self.base = BaseClient(c.base_port, keepalive_s=c.mission.host_timeout_s)
            self.dart = Dart(c.dart_host, timeout=1.0)
        ShotLock(self.base, "" if c.sim else None).guard()      # after a shot that nobody saw nothing moves before a person has looked
        self.base.on_line = self._base_line
        self.base.start()
        self.dart_poller = DartPoller(self.dart).start()
        self.watch_start()
        self._load_dart_lens()
        self.base_status: dict = {}
        threading.Thread(target=self._poll_base_status, name="base-status", daemon=True).start()
        self._load_cam_model()
        self._start_cameras()
        if c.terrain_model:
            try:
                from .vision.terrain import OnnxTerrainModel
                self.terrain_model = OnnxTerrainModel(c.terrain_model)
            except Exception as e:
                self.syslog.warn(f"terrain model not loaded: {e}")
        self.syslog.info(f"app started ({'SIMULATOR' if c.sim else 'hardware'}), shot table {self.bal0.source}")
        return self

    def _load_dart_lens(self) -> None:
        """The dart camera lens for the analysis: a calibration file, else the settings guess (vision/lens.py)."""
        c = self.cfg
        try:
            from .vision.lens import DartLens
            if self.sim:
                lens = DartLens.pinhole(100.0, tuple(c.dart_size))    # the --sim world renders the pinhole profile
            else:
                path = c.dart_cam_calib
                if path and not os.path.isabs(path):
                    path = os.path.join(JETSON_DIR, path)
                lens = DartLens.from_settings(path, c.dart_hfov_deg, None, c.dart_aspect,
                                              tuple(c.dart_size)).scaled(tuple(c.dart_size))
            c.mission.dart_lens = lens
            c.mission.video_latency_s = 0.0 if self.sim else float(c.dart_video_latency_s)
            self.syslog.info(f"dart lens: {lens.source}, horizontal FOV {lens.hfov_deg():.0f} deg")
            if "IS NOT USED" in lens.source:
                self.cfg.notes.append(f"dart camera: {lens.source.split('; ')[-1]}.")
            if "not measured" in lens.source:
                self.syslog.warn("dart camera lens not calibrated: python3 -m grappstar.vision.calibrate dart "
                                 "(README section 7b)")
        except Exception as e:
            self.syslog.warn(f"dart lens model not loaded ({e}): the analysis uses the raw frames")

    def _load_cam_model(self) -> None:
        from .sim.world import default_rover_model
        if self.sim:
            self.cam_model = self.sim.rover_model
            return
        try:
            from .campose import camera_model
            self.cam_model = camera_model(self.cfg.calib_path, tuple(self.cfg.rover_size),
                                          deck_height_m=self.cfg.deck_height_m)
            self.syslog.info(f"rover camera pose from {self.cam_model.pose_source}")
            for n in self.cam_model.bad_files:
                self.cfg.notes.append(n)
                self.syslog.warn(n)
        except Exception as e:
            self.cam_model = default_rover_model(*self.cfg.rover_size)
            self.syslog.warn(f"rover camera model: default guesses ({e})")
        if getattr(self.cam_model, "uncalibrated", False):
            from .campose import MOUNT_NOT_MEASURED
            self.syslog.warn(MOUNT_NOT_MEASURED if self.cam_model.notes == MOUNT_NOT_MEASURED else
                             "rover camera intrinsics not calibrated: python3 -m grappstar calibrate intrinsics")

    def _start_cameras(self) -> None:
        from .video.camera import Camera
        c = self.cfg
        if self.sim:
            self.cams["dart"] = Camera("dart", self.sim.dart_source, buffer_s=15)
            self.cams["rover"] = Camera("rover", self.sim.rover_source, buffer_s=2, quality=False)
            return
        from .video import capture

        def factory(dev, fourcc, size, fps):
            def make():
                if c.gstreamer and capture.has_gstreamer():
                    p = (capture.gst_pipeline_mjpeg(dev, size[0], size[1], fps) if fourcc == "MJPG"
                         else capture.gst_pipeline_yuyv(dev, size[0], size[1], fps))
                    return capture.GstSource(p)
                return capture.V4L2Source(dev, fourcc=fourcc, width=size[0], height=size[1], fps=fps)
            return make
        self.cams["dart"] = Camera("dart", factory(c.dart_cam, c.dart_fourcc, c.dart_size, c.dart_fps),
                                   deinterlace=c.dart_deinterlace, buffer_s=15)
        # rover camera: small buffer (1080p frames are big), quality check off (it is not an analog link)
        self.cams["rover"] = Camera("rover", factory(c.rover_cam, c.rover_fourcc, c.rover_size, c.rover_fps),
                                    buffer_s=2, quality=False, max_fps=c.rover_fps)

    def stop(self) -> None:
        self.watch_stop()
        if self.mission:
            self.mission.abort("app stop")
            if self.mission.thread:
                self.mission.thread.join(3.0)
        try:
            self.base.safe_stop()
        except Exception:
            pass
        for cam in self.cams.values():
            try:
                cam.stop()
            except Exception:
                pass
        try:
            self.dart_poller.stop()
            self.base.close()
        except Exception:
            pass
        if self.sim:
            self.sim.close()

    def _poll_base_status(self) -> None:
        """The shot phase is only in the status reply, not in telemetry: poll it once a second for the page."""
        while True:
            time.sleep(1.0)
            try:
                if self.base.connected:
                    r = self.base.cmd("status", timeout=1.0, check=False)
                    self.base_status = {k: v for k, v in r.items() if k not in ("id", "ok")}
            except Exception:
                pass

    def launcher_state(self, tel: dict, phase) -> str:
        """LOADED (the spring is drawn, or may be: from the first move of a cock until the shot), REST, NOT_KNOWN_SAFE
        (no base data and no reading that says it is at rest; and after FIRED until RESET: only that proves it empty) or
        UNKNOWN (never any data). The carriage contact H open
        counts as LOADED whatever the phase says. A reading older than 3 s says nothing about now: a base that was at
        rest stays REST only while it answers."""
        if not tel and phase is None:
            return "UNKNOWN"
        phase = tel.get("phase", phase)
        home = bool((tel.get("sw") or {}).get("H"))
        if (phase in ("COCKING", "COCKED", "FIRING") or tel.get("state") == "COCK"
                or (tel and not home and phase != "RESETTING")):
            return "LOADED"
        if phase is None:
            return "UNKNOWN"
        stale = self.base.tel_t > 0 and time.time() - self.base.tel_t > 3.0
        return "NOT_KNOWN_SAFE" if self._locked() or stale or phase == "RESETTING" or not self.base.connected else "REST"

    def _look(self) -> tuple:
        """(kind, plain words) while the base does not know whether the launcher is drawn: somebody has to look."""
        tel = self.base.tel or {}
        kind, text = look_first(getattr(self, "base_status", {}) if tel.get("fault") else {}, tel)
        m = getattr(self, "mission", None)
        if (not kind and self._locked() and tel.get("state") != "FIRE" and tel.get("phase") != "RESETTING"
                and not (m and m.running() and m.step == "FIRE")):
            return "unseen", UNSEEN_TEXT
        return kind, text

    def _locked(self) -> bool:
        return bool(getattr(getattr(self.base, "shot_lock", None), "why", ""))

    def warning(self) -> str:
        """What the operator must know at any moment, "" when all is well: a STOP that is not confirmed, a log that is not
        written, settings that were not used."""
        out = []
        if getattr(self.base, "stop_owed", ""):
            out.append("STOP IS NOT CONFIRMED BY THE LAUNCHER: sending it again. Stay away. To be sure, pull the yellow plug by its string.")
        if getattr(self.dart, "stop_owed", False) and self.dart.last:       # (a dart that was never on air has no drills to stop)
            out.append("The dart has not answered the STOP: sending it again. Its drills may still turn.")
        fw = getattr(self, "base_status", {}).get("fw")
        if fw_age(fw) == "old":
            out.append(base_fw_text(fw))
        lg = self.mlog or self.syslog
        if lg.error_text:
            out.append(lg.error_text[:1].upper() + lg.error_text[1:] + ".")
        return " ".join(out + list(self.cfg.notes))

    def _base_line(self, direction: str, obj: dict) -> None:
        lg = self.mlog
        if lg is not None:
            lg.base_line(direction, obj)

    # ------------------------------------------------ UI interface
    def status(self) -> dict:
        tel = self.base.tel or {}
        ds = self.dart.last or {}
        m = self.mission.status() if self.mission else {"state": "IDLE", "step": "", "steps": STEPS, "history": [],
                                                       "prompt": None, "error": "", "run_dir": None}
        look = self._look()
        log_tail = (self.mlog.tail if self.mlog else self.syslog.tail)[-12:]
        return {
            "t": time.time(),
            "sim": bool(self.sim),
            "base": dict(tel, link=self.base.link(),
                         seated=dart_seated(tel) if tel else None,   # sw S, read only with the carriage home (H)
                         phase=getattr(self, "base_status", {}).get("phase"), flew=look[0] == "flew", look=look[1],
                         launcher=self.launcher_state(tel, getattr(self, "base_status", {}).get("phase"))),
            "dart": dict(ds, link=self.dart.link()),
            "mission": m,
            "cams": {k: v.status() for k, v in self.cams.items()},
            "results": {"flight": _brief(self.results.get("flight")), "terrain": _brief(self.results.get("terrain")),
                        "mosaic": _brief(self.results.get("mosaic")), "errors": self.results.get("errors"),
                        "files": sorted(self.files)},
            "target": self.target,
            "warn": self.warning(),
            "log": log_tail,
            "config": {"tow_limit_n": self.cfg.mission.tow_limit_n, "range_m": self.cfg.mission.range_m,
                       "tip_pull_n": self.cfg.mission.tip_pull_n,
                       "pull_max_n": min(self.cfg.mission.tow_limit_n, tip_cap_n(self.cfg.mission), pull_ceiling_n(self.cfg.mission)),
                       "pull_ceiling_n": pull_ceiling_n(self.cfg.mission),
                       "expected_m": round(self._expected_m(), 2), "springs": self.bal.springs, "drag_in": bool(self.cfg.mission.drag_in),
                       "phone_gone": self.cfg.mission.phone_gone,
                       "cam_uncalibrated": bool(getattr(self.cam_model, "uncalibrated", True))},
        }

    def camera(self, name: str):
        return self.cams.get(name)

    def artifact(self, name: str) -> Optional[str]:
        if name == "mission.jsonl":
            p = self.mlog.path if self.mlog else self.syslog.path
            return p if p and os.path.exists(p) else None
        p = self.files.get(name)
        return p if p and os.path.exists(p) else None

    def action(self, name: str, args: Optional[dict] = None) -> dict:
        args = args or {}
        fn = getattr(self, "act_" + name, None)
        if fn is None:
            return {"ok": False, "msg": f"unknown action {name}"}
        try:
            r = fn(**args)
            return r if isinstance(r, dict) else {"ok": True, "msg": str(r or "ok")}
        except (TypeError, ValueError) as e:
            return {"ok": False, "msg": f"bad arguments for {name}: {e}"}
        except BaseError as e:
            return {"ok": False, "msg": base_err_text(e) or f"base refused: {e.err}"}
        except (BaseTimeout, BaseDisconnected, DartError) as e:
            return {"ok": False, "msg": str(e)}

    # ------------------------------------------------ actions
    def _busy(self) -> bool:
        return bool(self.mission and self.mission.running())

    def _new_run(self) -> str:
        # without a network the Jetson can start every day at the same old time: never write into an old folder
        d0 = d = os.path.join(self.cfg.runs_dir, time.strftime("%Y%m%d-%H%M%S"))
        for i in range(2, 1000):
            try:
                os.makedirs(d)
                break
            except FileExistsError:
                d = f"{d0}-{i}"
        self.run_dir = d
        self.mlog = JLog(os.path.join(d, "mission.jsonl"), echo=print)
        self.dart.on_line = self.mlog.dart_line
        self.mlog.info(f"run folder {d}")
        print(f"mission log folder: {d}")
        return d

    def _on_results(self, res: dict) -> None:
        self.results = res
        self.files.update(res.get("files", {}))

    def _make_mission(self) -> Mission:
        d = self._new_run()
        tm = self.terrain_model

        def analyse(frames, fl, outdir, **kw):
            from .analysis import run_post_flight
            return run_post_flight(frames, fl, outdir, terrain_model=tm, **kw)
        m = Mission(self.base, self.dart, self.cams, self.bal0, self.mlog, cfg=self.cfg.mission, rover=self.rover,
                    get_target=lambda: self.target, run_dir=d, analyse=analyse, on_results=self._on_results)
        m.remember(self.mission)            # a dart that restarted does not know that it is anchored
        return m

    def act_start(self) -> dict:
        with self.lock:
            if self._busy():
                return {"ok": False, "msg": "mission already running"}
            if self._locked():
                return {"ok": False, "msg": UNSEEN_TEXT + " Go and look, then press Recover dart: it asks what you saw"}
            if self.sim and not self.sim.wait_ready(0):
                return {"ok": False, "msg": "simulator still rendering the flight, try again in a few seconds"}
            self.mission = self._make_mission()
            self.mission.start()
        return {"ok": True, "msg": "mission started", "run_dir": self.run_dir}

    def act_recover(self) -> dict:
        """Bring the dart home after an aborted mission (review r2_H #4): release if anchored, fire a drawn launcher
        into a clear area, retrieve into the carriage. Same prompts and fault handling as a mission."""
        with self.lock:
            if self._busy():
                return {"ok": False, "msg": "mission running"}
            self.mission = self._make_mission()
            self.mission.start(recover=True)
        return {"ok": True, "msg": "recovery started", "run_dir": self.run_dir}

    def act_preflight(self) -> dict:
        """Run only the preflight checks (no motion)."""
        if self._busy():
            return {"ok": False, "msg": "mission running"}
        m = Mission(self.base, self.dart, self.cams, self.bal0, self.mlog or self.syslog, cfg=self.cfg.mission,
                    get_target=lambda: self.target, analyse=lambda *a, **k: {})
        m.ask = lambda text, choices, **k: choices[0]   # warnings are reported, not asked
        try:
            m.preflight()
            return {"ok": True, "msg": "preflight ok"}
        except Exception as e:
            return {"ok": False, "msg": f"preflight: {e}"}

    def act_answer(self, prompt_id: str, choice: str, text: Optional[str] = None) -> dict:
        if not self.mission:
            return {"ok": False, "msg": "no mission"}
        ok = self.mission.answer(prompt_id, choice, text=text)
        return {"ok": ok, "msg": "ok" if ok else "that prompt is no longer open"}

    def _halt(self) -> tuple:
        """Stop both motors at the same time: a launcher that answers late must not hold up the dart's stop, nor the other way round."""
        d = []
        t = threading.Thread(target=lambda: d.append(self.dart.safe_stop(fast=True)), daemon=True)
        t.start()
        ok_b = self.base.safe_stop()
        t.join(1.0)
        return ok_b, bool(d and d[0])

    def act_stop(self) -> dict:
        self.stop_t = time.time()
        crossed = self.mission.cancel_now() if self.mission else False
        ok_b, ok_d = self._halt()
        if self.mission:
            self.mission.abort("operator STOP")
        if crossed:                            # a motion command was on its way: it may have come after the stop
            ok_b = self.base.safe_stop()
        log = self.mlog or self.syslog
        log.warn(f"STOP: base {'ok' if ok_b else 'NO REPLY'}, dart {'ok' if ok_d else 'NO REPLY'}")
        msg = "Launcher stopped" if ok_b else "STOP NOT CONFIRMED by the launcher (NO REPLY): sending it again. Pull the yellow plug by its string"
        msg += ", dart stopped." if ok_d else ". Dart: NO REPLY, sending it again."
        return {"ok": ok_b, "base": ok_b, "dart": ok_d, "msg": msg}

    def act_estop(self) -> dict:
        self.stop_t = time.time()
        crossed = self.mission.cancel_now(base_stop=False) if self.mission else False      # the mission must not stop after the estop
        threading.Thread(target=self.dart.safe_stop, kwargs={"fast": True}, daemon=True).start()

        def send() -> dict:
            try:
                self.base.estop(timeout=0.5)       # never delayed by a slow dart link
                return {"ok": True, "msg": "ESTOP: wiper off"}
            except Exception as e:
                return {"ok": False, "msg": f"ESTOP not acknowledged: {e}"}
        r = send()
        if self.mission:
            self.mission.abort("operator ESTOP", base_stop=False)
        return send() if crossed else r         # crossed: a motion command was on its way, once more after it

    # ------------------------------------------------ the watch: what must happen without anybody pressing
    def page_seen(self, page: str, there: bool = True) -> None:
        """A page asked for the status. there=False: it says itself that nobody sees it (phone locked, another tab in front)."""
        self.pages[page] = (time.monotonic(), there)
        if len(self.pages) > 200:
            for k in sorted(self.pages, key=lambda k: self.pages[k][0])[:100]:
                self.pages.pop(k, None)

    def operator_gone(self) -> bool:
        """The page that pressed the last button that moves something is silent or hidden. Other open pages do not count: nobody may sit there."""
        if self.operator is None:
            return False
        t, there = self.pages.get(self.operator, (0.0, False))
        return not there or time.monotonic() - t > GONE_S

    def watch_start(self) -> None:
        threading.Thread(target=self._watch, name="watch", daemon=True).start()

        threading.Thread(target=self._keep, name="keep", daemon=True).start()

    def _keep(self) -> None:
        """Films and logs really onto the disk every 5 s: without it a power cut takes up to half a minute of them. Its own thread, a slow
        disk holds up nobody else."""
        while not self._watch_end.wait(KEEP_S):
            if self._busy() or any(getattr(c, "status", dict)().get("recording") for c in self.cams.values()):
                os.sync()

    def watch_stop(self) -> None:
        self._watch_end.set()

    def _watch(self) -> None:
        again_t = 0.0
        new_b = new_d = True                    # this program has just started
        while not self._watch_end.wait(0.05):
            try:
                tel, d, m = self.base.tel or {}, self.dart.last or {}, self.mission
                run = bool(m and m.running())
                b_moves = tel.get("state") not in (None, "IDLE", "READY", "HOLD", "FAULT", "JOG") and time.time() - self.base.tel_t < 1.0
                d_moves = d.get("phase") in ("ANCHORING", "RELEASING") and time.time() - self.dart.last_t < 1.0
                # 1. a program that has just started has not started any motor: the one before died in the middle, maybe with a STOP in its hands
                if tel and new_b:
                    new_b = False
                    if b_moves and not run and not self.moved_t:
                        self.syslog.warn("the launcher was moving when this program started: stopped")
                        self.base.safe_stop()
                if d and new_d:
                    new_d = False
                    if d_moves and not run:
                        self.syslog.warn("the dart was working when this program started: stopped")
                        self.dart.safe_stop(fast=True)
                # 2. a command that reached the dart after the STOP (late or twice): stop it again
                if (d_moves and time.time() - self.stop_t < AFTER_STOP_S and self.dart.last_t > self.stop_t + 0.05
                        and (not run or m.cancel.is_set()) and not self.dart.stop_owed):
                    self.dart.safe_stop(fast=True)
                # ... and while a start command is still on its way to the dart: one stop could overtake it, so again and again until it is over
                if run and m.cancel.is_set() and m.dart_crossed and time.monotonic() - again_t > 0.2:
                    again_t = time.monotonic()
                    threading.Thread(target=self.dart.safe_stop, kwargs={"fast": True}, daemon=True).start()
                # 3. the phone is gone
                self._phone_gone(m if run else None, b_moves and tel.get("phase") != "RESETTING", d_moves)
            except Exception:
                log.exception("watch")

    def _phone_gone(self, m: Optional[Mission], b_moves: bool, d_moves: bool) -> None:
        if self.cfg.mission.phone_gone != "stop" or not self.operator_gone():
            return
        busy = bool(m and m.step in MOTOR_STEPS and m.prompt is None and not m.away and not m.cancel.is_set()
                    and (self.base.tel or {}).get("phase") != "RESETTING")      # the run back to rest ends by itself in a safe state
        if not (busy or b_moves or d_moves) or time.monotonic() - self._gone_t < 0.5:
            return
        self._gone_t = time.monotonic()
        if m:
            m.pause(GONE_TEXT)
        (self.mlog or self.syslog).warn(GONE_TEXT)
        self._halt()
        if m:                                   # a motion command that was on its way
            with m.fire_lock:
                pass
            self.base.safe_stop()

    def act_abort(self) -> dict:
        return self.act_stop()

    def act_clear(self) -> dict:
        if self._look()[1]:
            return {"ok": False, "msg": self._look()[1] + " Go and look, then press Recover dart: it asks what you saw"}
        self.base.clear()
        return {"ok": True, "msg": "fault cleared"}

    def act_cock(self) -> dict:
        """Cock (base cock): about a minute of small moves, then COCKED and READY. The spring stays drawn until a shot."""
        if self._busy():
            return {"ok": False, "msg": "mission running"}
        self.moved_t = time.time()
        self.base.cock()
        return {"ok": True, "msg": "cocking: about a minute of small moves, then READY. Treat it as loaded from now on"}

    def act_retrieve(self) -> dict:
        """Reel the dart home into the carriage (base retrieve; needs the launcher at rest)."""
        if self._busy():
            return {"ok": False, "msg": "mission running"}
        self.moved_t = time.time()
        c = self.cfg.mission
        max_n = min(c.retrieve_limit_n, tip_cap_n(c))
        if self._arms_maybe_out():
            max_n = min(max_n, c.gentle_pull_n)
            self.base.retrieve(duty=c.approach_duty, max_n=max_n)
            return {"ok": True, "msg": f"retrieving with {max_n:g} N at most: the dart's arms may still be out "
                                       "(Recover dart folds them first)"}
        self.base.retrieve(duty=c.approach_duty, max_n=max_n)
        return {"ok": True, "msg": "retrieving: full speed to 1.5 m, then slowly into the carriage (SEATED)"}

    def _arms_maybe_out(self) -> bool:
        """Nobody promises that the arms are folded (the dart, or the last mission's memory): no hard pull by hand either."""
        d, m = self.dart.last or {}, self.mission
        if self.dart.link()["connected"] and folded(d):
            return False
        never = bool(m and m.knows_dart and not m.dart_anchored and not m.shot.get("arms_out"))     # flew, never anchored
        return not (self.dart.link()["connected"] and never and d.get("phase") in ("IDLE", "LANDED", "ARMED")
                    and d.get("arms_on_stops") is False and not fold_unsure(d))

    def act_jog(self, dir: int, ms: int = 300, motor: str = "wiper") -> dict:
        """Motor jog (deadman). -1 reels in; 1 turns forward only until the carriage leaves its stop (then cock)."""
        if self._busy():
            return {"ok": False, "msg": "mission running"}
        if motor not in ("wiper", None):
            return {"ok": False, "msg": "there is only the wiper motor"}
        d, m = self.dart.last or {}, self.mission
        out = (d.get("phase") in ("ANCHORING", "ANCHORED", "RELEASING") or fold_unsure(d)
               or bool(m and (m.dart_anchored or m.shot.get("arms_out"))))
        if int(dir) < 0 and out and not folded(d) and not arms_down(d):         # a jog pulls with up to 10 N
            return {"ok": False, "msg": "the dart's arms may stand half way: a pull could break their motor. Use Recover dart"}
        self.moved_t = time.time()
        self.base.jog(int(dir), min(int(ms), 1500))
        return {"ok": True, "msg": "jog"}

    def act_dart_key(self, c: str, ms: int = 350) -> dict:
        if self._busy():
            return {"ok": False, "msg": "mission running"}
        self.dart.key(c, min(int(ms), 400))
        return {"ok": True, "msg": "key"}

    def act_dart_stop(self) -> dict:
        ok = self.dart.safe_stop()
        return {"ok": ok, "msg": "dart stop" if ok else "dart not answering"}

    def act_set(self, key: str, val: Any) -> dict:
        """Mission settings from the page only (review r2_H #1): tow_limit_n (max 40 N = 4 kg at the dart, 50 with the
        drills proven), tip_pull_n (tipping test by hand, 0 = not done), check_n, retrieve_limit_n, range_m (how far out the dart
        lands, measured; 0 = computed) and the drag_in switch. Base tuning and calibration stay on the CLI (python3 -m grappstar base cmd ...)."""
        top = pull_ceiling_n(self.cfg.mission)
        limits = {"tow_limit_n": (1, top), "check_n": (1, top), "retrieve_limit_n": (1, top), "range_m": (0, 12),
                  "tip_pull_n": (0, 200)}
        if key == "drag_in":                # allowed at any time: switching it off ends a running wind-in
            self.cfg.mission.drag_in = val in (True, 1, "1", "true", "on")
            return {"ok": True, "msg": f"gentle wind-in while drilling: {'on' if self.cfg.mission.drag_in else 'off'}"}
        if key == "phone_gone":
            if val not in PHONE_GONE:
                return {"ok": False, "msg": "phone_gone: stop or go_on"}
            self.cfg.mission.phone_gone = val
            return {"ok": True, "msg": f"phone goes away: {PHONE_GONE[val][0]}"}
        if key not in limits:
            return {"ok": False, "msg": f"unknown setting {key} (base settings: use the CLI)"}
        if self._busy() and key not in ("tow_limit_n", "tip_pull_n"):
            return {"ok": False, "msg": "mission running"}
        v = float(val)
        if key == "tip_pull_n" and not (v == 0 or 5 <= v <= 200):
            return {"ok": False, "msg": "the tipping pull must be 5 to 200 N (scale in kg: times 10), or 0 = not tested"}
        if not (limits[key][0] <= v <= limits[key][1]) or (key == "range_m" and 0 < v < 1):
            return {"ok": False, "msg": "range_m must be 0 (computed) or 1 to 12 m" if key == "range_m" else
                    f"{key} must be {limits[key][0]:g} to {limits[key][1]:g} N" + (
                        ": 4 kg (40 N) is the most the dart's drills are asked to hold" if limits[key][1] == DART_MAX_N else "")}
        setattr(self.cfg.mission, key, v)
        if self.target:
            self._update_solution()
        return {"ok": True, "msg": f"{key} = {v}"}

    def act_record(self, on: bool = True) -> dict:
        if on:
            d = self.run_dir or self._new_run()
            for n, cam in self.cams.items():
                cam.start_recording(os.path.join(d, f"{n}_manual_{time.strftime('%H%M%S')}.avi"))
            return {"ok": True, "msg": f"recording to {d}"}
        paths = [cam.stop_recording() for cam in self.cams.values()]
        return {"ok": True, "msg": "recording stopped", "files": [p for p in paths if p]}

    def _old_picture(self, cam: str) -> str:
        """The page keeps the last picture of a camera that died, and a hanging camera can go on sending the same picture
        (age_s counts from the last picture that was new). It says nothing about where things are now."""
        st = self.cams[cam].status() if cam in self.cams and hasattr(self.cams[cam], "status") else {}
        if st.get("age_s") is not None and (st.get("connected") is False or st["age_s"] > 3.0):
            return f"the {cam} picture is old ({st['age_s']:.0f} s): check the camera cable"
        return ""

    def _image_size(self, cam: str):
        c = self.cams.get(cam)
        f = c.latest() if c else None
        if f is None:
            return None
        h, w = f.img.shape[:2]
        return (w, h)

    def _set_target(self, u: float, v: float, size, source: str) -> dict:
        try:                                   # jetson-vision: range and bearing from the pivot ground point (D29)
            from .campose import target_info_pivot
            info = target_info_pivot(self.cam_model, u, v, image_size=size)
        except ImportError:
            from .vision.target import target_info
            info = target_info(self.cam_model, u, v, image_size=size)
            off = float(getattr(self.cam_model, "range_offset_m", 0.0) or 0.0)
            if info.get("range_m") is not None and off:
                info["range_cam_m"] = info["range_m"]
                info["range_m"] = round(info["range_m"] + off, 2)
        info.update(u=u / size[0], v=v / size[1], cam="rover", source=source, t=time.time())
        self.target = info
        self._update_solution()
        return self.target

    def _expected_m(self) -> float:
        """How far out the dart lands: the measured distance when it was entered, else the computed one."""
        return float(self.cfg.mission.range_m or self.bal.at_pitch(self.cfg.mission.rail_deg)["range_m"])

    def _update_solution(self) -> None:
        """How to place the rover for this target (the rail is fixed: there is nothing to aim)."""
        t = self.target
        if t and t.get("range_m"):
            t["move"] = placement(t, self._expected_m(), self.cfg.mission.range_tol_m)
            t["in_place"] = not t["move"]

    def act_target_click(self, u: float, v: float, cam: str = "rover") -> dict:
        if cam != "rover":
            return {"ok": False, "msg": "targets are picked on the rover view"}
        if self._old_picture("rover"):
            return {"ok": False, "msg": self._old_picture("rover")}
        size = self._image_size("rover") or tuple(self.cfg.rover_size)
        t = self._set_target(float(u) * size[0], float(v) * size[1], size, "click")
        return {"ok": bool(t.get("ok")), "msg": t.get("msg", ""), "target": t}

    def act_target_auto(self) -> dict:
        from .vision.target import detect_orange
        c = self.cams.get("rover")
        f = c.latest() if c else None
        if f is None:
            return {"ok": False, "msg": "no rover video"}
        if self._old_picture("rover"):
            return {"ok": False, "msg": self._old_picture("rover")}
        d = detect_orange(f.img)
        if d is None:
            return {"ok": False, "msg": "no orange marker found"}
        h, w = f.img.shape[:2]
        t = self._set_target(d[0], d[1], (w, h), "orange marker")
        return {"ok": bool(t.get("ok")), "msg": t.get("msg", ""), "target": t}

    def act_target_range(self, range_m: float, bearing_deg: float = 0.0) -> dict:
        """Type a range by hand (for example measured with a tape)."""
        import math
        if not (math.isfinite(float(range_m)) and float(range_m) > 0) or not math.isfinite(float(bearing_deg)):
            return {"ok": False, "msg": "range must be a positive number of metres"}
        self.target = {"ok": True, "range_m": float(range_m), "bearing_deg": float(bearing_deg), "source": "manual",
                       "msg": f"manual target {float(range_m):.1f} m", "t": time.time()}
        self._update_solution()
        return {"ok": True, "msg": self.target["msg"], "target": self.target}

    def act_analyse(self) -> dict:
        """Re-run the landing analysis on the dart video buffer (manual use)."""
        from .analysis import run_post_flight
        cam = self.cams.get("dart")
        frames = cam.buffer() if cam else []
        from .comms.dart import remap_flightlog
        try:
            fl = self.dart.flightlog()
            fl = remap_flightlog(fl, self.cfg.mission.imu_axes) if fl.get("samples") else None
        except DartError:
            fl = None
        d = self.run_dir or self._new_run()
        m = self.cfg.mission
        res = run_post_flight(frames, fl, d, terrain_model=self.terrain_model, clock_offset_s=self.dart.clock_offset(),
                              dart_lens=m.dart_lens, video_latency_s=m.video_latency_s, aim_pitch_deg=m.rail_deg,
                              ballistics=self.bal.with_range(m.range_m, m.rail_deg) if m.range_m else self.bal)
        self._on_results(res)
        tr = res.get("terrain") or {}
        return {"ok": True, "msg": f"{tr.get('cls')} {tr.get('score')} {tr.get('verdict')}"}
