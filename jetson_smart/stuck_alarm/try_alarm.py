#!/usr/bin/env python3
"""TRY THE STUCK ALARM with a webcam on a toy car in a sand box.

    python3 try_alarm.py                    camera 0, then keys (shown on the screen): OK / WARNING / STOP / BLIND
    python3 try_alarm.py --ruler            first! push the cart 1 m along a ruler three times: how far off is the camera?
    python3 try_alarm.py --demo             no camera needed: drawn pictures, shows what you will see
    python3 try_alarm.py --video drive.mp4 --wheel 0.15

Keys   SPACE  motor on (a new run)     D  it really dug in (press at once)     N  it did not dig in
       C      the wheels' speed is what the camera sees now (press while it rolls freely)      q  end
The motor is yours: the program switches nothing. Every call goes into a CSV; at the end: how often it called in time."""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import cv2
    import eye as E
    import stuck_alarm as A
except ImportError as error:
    raise SystemExit(f"Something is missing: {error}. Needed: numpy and OpenCV (pip install opencv-python), and the folders jetson and jetson_smart.")

GOAL, GRACE, QUIET = 20, 1.5, 2.0      # runs to collect; seconds after motor on without calls; a call is new after this long without
FIELDS = ["when", "session", "run", "t", "event", "camera_m_s", "wheel_m_s"]


class Trial:
    """the runs, the calls and the CSV. No camera and no window in here, so it can be tested"""

    def __init__(self, path: str, session: str | None = None):
        self.path, self.session = path, session or time.strftime("%Y%m%d-%H%M%S")
        self.run = max([int(r["run"]) for r in read(path)] or [0])
        self.on, self.t0, self.last_call, self.calling, self.wheel = False, 0.0, -1e9, False, None
        self.shown = 0
        self.speeds, self.level, self.t_row = [], 0, -1e9   # (t, camera speed) of the last second, for key C
        self.f, self.held, self.next = A.Features(1), 0, None

    def write(self, t, event, cam=None):
        new = not os.path.exists(self.path)
        with open(self.path, "a", newline="") as f:
            w = csv.DictWriter(f, FIELDS)
            if new:
                w.writeheader()
            w.writerow(dict(when=time.strftime("%Y-%m-%d %H:%M:%S"), session=self.session, run=self.run, t=f"{t - self.t0:.2f}", event=event,
                            camera_m_s="" if cam is None else f"{cam:.3f}", wheel_m_s="" if self.wheel is None else f"{self.wheel:.3f}"))

    def key(self, k: str, t: float):
        """-> a sentence for the screen, or None"""
        if k == " ":
            if self.on:
                self.write(t, "thrown_away")
                self.on = False
                return "Run thrown away."
            if not self.wheel:
                return "First the wheel speed: let it roll freely and press C."
            self.run, self.on, self.t0, self.calling, self.held, self.next, self.f = self.run + 1, True, t, False, 0, None, A.Features(1)
            self.last_call, self.level, self.t_row = -1e9, 0, -1e9
            self.write(t, "start")
            return f"Run {self.run}: drive."
        if k in "dn" and self.on:
            self.write(t, "dug_in" if k == "d" else "fine")
            self.on = self.calling = False
            return f"Run {self.run} noted: {'DUG IN' if k == 'd' else 'no dig-in'}. Motor off, then SPACE for the next."
        if k == "c":
            v = [v for s, v in self.speeds if s > t - 1.0]
            if len(v) < 5 or np.median(v) < .02:
                return "The camera sees too little movement. Let it roll while you press C."
            self.wheel = float(np.median(v))
            return f"Wheel speed: {self.wheel:.2f} m/s."
        return None

    def picture(self, t: float, cam_speed):
        """cam_speed: m/s, or None when the eye is blind. -> (words for the screen, True when a new call starts)"""
        if cam_speed is not None:
            self.speeds = [x for x in self.speeds if x[0] > t - 1.5] + [(t, cam_speed)]
        if not self.on:
            if cam_speed is None and self.wheel:
                return "BLIND", False
            return "MOTOR OFF" if self.wheel else "PRESS C WHILE IT ROLLS", False
        self.next = t if self.next is None else self.next
        new_call = False
        while t >= self.next - 1e-9:                       # the rule looks ten times a second
            one = lambda x: np.array([x], float)
            F = self.f.step(one(1.0), one(self.wheel), one(np.nan if cam_speed is None else cam_speed), one(np.nan), one(self.wheel))
            s = int(A.simple_rule(F)[0])                   # 1: half of the way is lost, 2: still so after seconds
            self.held = self.held + 1 if s else 0
            level = s if self.held >= 3 and t - self.t0 > GRACE and cam_speed is not None else 0
            if level:
                if not self.calling and self.next - self.last_call >= QUIET:
                    self.write(t, "call", cam_speed)
                    new_call, self.level = True, 1
                if level == 2 and self.level < 2:
                    self.write(t, "stop", cam_speed)
                    new_call, self.level = True, 2
                self.last_call = self.next
            elif self.next - self.last_call >= QUIET:
                self.level = 0
            self.calling = bool(level)
            self.shown = level
            self.next += .1
        if t - self.t_row >= 1.0:                          # one row a second, to look at later
            self.write(t, "second", cam_speed)
            self.t_row = t
        if cam_speed is None:
            return "BLIND", new_call
        return ("OK", "WARNING", "STOP")[self.shown], new_call


class Ruler:
    """the ten minutes test: push the cart a known way, add up what the camera saw"""

    def __init__(self, path: str, metres: float, height: float, session: str | None = None):
        self.path, self.metres, self.height, self.session = path, metres, height, session or time.strftime("%Y%m%d-%H%M%S")
        self.pushes, self.on, self.t, self.way, self.speed, self.blind, self.n, self.t_seen = [], False, None, 0.0, 0.0, 0, 0, -1e9

    def picture(self, t: float, raw_speed):
        """raw_speed: from this pair of pictures alone, None when blind (then the last speed stands in)"""
        if raw_speed is not None:
            self.speed, self.t_seen = raw_speed, t
        elif t - self.t_seen > .3:                         # blind for longer: do not go on adding an old speed
            self.speed = 0.0
        if self.on:
            if self.t is not None:
                self.way += self.speed * (t - self.t)
                self.n += 1
                self.blind += raw_speed is None
        self.t = t

    def key(self, k: str, t: float):
        if k != " ":
            return None
        if not self.on:
            self.on, self.way, self.speed, self.blind, self.n = True, 0.0, 0.0, 0, 0
            return f"Push {len(self.pushes) + 1}: push it {self.metres} m now, then SPACE."
        self.on = False
        way, blind = abs(self.way), self.blind / max(1, self.n)
        self.pushes.append((way, blind))
        new = not os.path.exists(self.path)
        with open(self.path, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["when", "session", "push", "true_m", "camera_m", "off_percent", "blind_percent", "height_m"])
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), self.session, len(self.pushes), self.metres, f"{way:.3f}", f"{100 * (way / self.metres - 1):+.1f}",
                        f"{100 * blind:.0f}", self.height])
        return f"Push {len(self.pushes)}: camera says {way:.2f} m ({100 * (way / self.metres - 1):+.0f} %), blind {100 * blind:.0f} % of the time."

    def words(self) -> str:
        if not self.pushes:
            return "No push measured."
        off = [100 * (w / self.metres - 1) for w, _ in self.pushes]
        s = [f"{len(off)} pushes of {self.metres} m. Off by: " + ", ".join(f"{o:+.0f} %" for o in off) + f". In the middle {np.median(np.abs(off)):.0f} %."]
        mid = float(np.median([w for w, _ in self.pushes]))
        if max(b for _, b in self.pushes) > .3:
            s.append("Blind more than a third of the time: more light, or ground with more grain.")
        elif mid > .2 * self.metres and abs(mid / self.metres - 1) > .05 and max(off) - min(off) < 10:
            s.append(f"All off the same way: try --height {self.height * self.metres / mid:.3f} and push again.")
        elif np.median(np.abs(off)) <= 10:
            s.append("Good enough for the alarm (it asks whether HALF of the way is lost).")
        else:
            s.append("Not good enough yet. Check height, tilt and light, and push slowly and straight.")
        return "\n".join(s)


def read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def table(path) -> dict:
    """over everything in the file, all sessions"""
    runs = {}
    for r in read(path):
        x = runs.setdefault((r["session"], r["run"]), {"calls": [], "end": None, "as": None})
        if r["event"] == "call":
            x["calls"].append(float(r["t"]))
        elif r["event"] in ("dug_in", "fine", "thrown_away"):
            x["as"], x["end"] = r["event"], float(r["t"])
    dug = [x for x in runs.values() if x["as"] == "dug_in"]
    fine = [x for x in runs.values() if x["as"] == "fine"]
    lead = [x["end"] - x["calls"][-1] for x in dug if x["calls"] and x["calls"][-1] <= x["end"]]
    minutes = sum(x["end"] for x in fine) / 60
    false = sum(len(x["calls"]) for x in fine)
    return dict(dug_in_runs=len(dug), called_in_time=len(lead), seconds_before_D=round(float(np.median(lead)), 1) if lead else None,
                fine_runs=len(fine), false_calls=false, false_calls_per_minute=round(false / minutes, 1) if minutes else None)


def words(t: dict) -> str:
    s = [f"Dug in: {t['dug_in_runs']} of {GOAL} runs wanted.   CALLED IN TIME: {t['called_in_time']} of {t['dug_in_runs']}"]
    if t["seconds_before_D"] is not None:
        s.append(f"In the middle {t['seconds_before_D']} s before you pressed D.")
    s.append(f"Runs without a dig-in: {t['fine_runs']}.   False calls: {t['false_calls']}"
             + (f", that is {t['false_calls_per_minute']} a minute." if t["false_calls_per_minute"] is not None else "."))
    return "\n".join(s)


def demo_pictures(plan=None):
    """drawn ground under a webcam 20 cm up: a run that digs in, a run that goes well. -> (picture, t, key or None)"""
    r = np.random.default_rng(0)
    ground = cv2.GaussianBlur(r.integers(0, 255, (5000, 1200)).astype(np.uint8), (0, 0), 3)
    ground = cv2.normalize(ground, None, 20, 235, cv2.NORM_MINMAX)
    cam, x, i = E.webcam(640, 480, .20, 60), 0.0, 0
    R = cam.rotation()
    plan = plan or [(1.5, .2, None), (0, .2, "c"), (.5, .2, None), (0, .2, " "), (4.0, .2, None), (2.5, .02, None), (0, .0, "d"),
            (1.0, .0, None), (.6, .2, None), (0, .2, " "), (5.0, .2, None), (0, .2, "n"), (.5, .0, None)]
    for seconds, v, key in plan:
        for _ in range(max(1, round(seconds * 15)) if not key else 1):
            x += v / 15
            H = cam.K() @ np.column_stack([R.T[:, 0], R.T[:, 1], R.T @ np.array([0, -x, -.20])])
            T = np.array([[1e-3, 0, -.6], [0, -1e-3, 4.6], [0, 0, 1]])
            img = cv2.warpPerspective(ground, H @ T, (640, 480))
            yield np.clip(img + r.normal(0, 1.5, img.shape), 0, 255).astype(np.uint8), i / 15, key      # a camera always has a little noise
            i += 1


RULER_DEMO = [(.6, .0, None), (0, .0, " "), (.5, .0, None), (5.0, .2, None), (.8, .0, None), (0, .0, " ")] * 3        # three pushes of 1 m


def camera_pictures(source, video: bool):
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise SystemExit(f"No {'video file' if video else 'camera'}: {source}")
    if not video:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    fps, i, t0 = cap.get(cv2.CAP_PROP_FPS) or 30.0, 0, time.monotonic()
    try:
        while True:
            ok, img = cap.read()
            if not ok:
                return
            yield img, (i / fps if video else time.monotonic() - t0), None
            i += 1
    finally:
        cap.release()


KEYS = "SPACE motor on   D dug in   N did not   C wheel speed   q end"
RULER_KEYS = "SPACE start of a push, SPACE at its end   q end"


def screen(img, big: str, small: str, keys: str = KEYS):
    out = cv2.resize(img, (960, round(img.shape[0] * 960 / img.shape[1])))
    out = cv2.cvtColor(out, cv2.COLOR_GRAY2BGR) if out.ndim == 2 else out.copy()
    colour = {"OK": (60, 200, 60), "WARNING": (0, 140, 255), "STOP": (0, 0, 255), "BLIND": (0, 220, 255)}.get(big, (255, 255, 255))
    cv2.rectangle(out, (0, 0), (960, 150), (0, 0, 0), -1)
    cv2.putText(out, big, (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 2.2 if len(big) < 17 else 1.7, colour, 5, cv2.LINE_AA)
    cv2.putText(out, small, (20, 135), cv2.FONT_HERSHEY_SIMPLEX, .65, (220, 220, 220), 1, cv2.LINE_AA)
    cv2.putText(out, keys, (10, out.shape[0] - 12),
                cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 2, cv2.LINE_AA)
    return out


def beep():
    try:
        import winsound
        winsound.Beep(1500, 300)
    except ImportError:
        print("\a", end="", flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--video", help="a recorded file in place of the camera")
    ap.add_argument("--demo", action="store_true", help="drawn pictures, the keys press themselves")
    ap.add_argument("--ruler", action="store_true", help="measure how far off the camera is: push the cart along a ruler")
    ap.add_argument("--metres", type=float, default=1.0, help="length of one push in the ruler test")
    ap.add_argument("--wheel", type=float, help="speed of the wheel rim in m/s, if you know it (else press C)")
    ap.add_argument("--height", type=float, default=.20, help="of the lens above the ground, m")
    ap.add_argument("--tilt", type=float, default=60.0, help="degrees it looks down; 90 = straight down")
    ap.add_argument("--fov", type=float, default=60.0, help="how wide the webcam sees, degrees")
    ap.add_argument("--csv", default=None, help="default: try_alarm.csv (the demo: a new file of its own)")
    ap.add_argument("--no-window", action="store_true", help="only words in the terminal (for the demo or a video)")
    a = ap.parse_args(argv)
    if not (.04 <= a.height <= 1.5 and 20 <= a.tilt <= 90 and 20 <= a.fov <= 140 and (a.wheel is None or .01 <= a.wheel <= 3) and .2 <= a.metres <= 10):
        print("Check the numbers: --height 0.04 to 1.5 (metres), --tilt 20 to 90, --fov 20 to 140, --wheel 0.01 to 3 (m/s).")
        return 2
    if not a.no_window and sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        print("No screen here. Use a computer with a monitor, or --demo --no-window.")      # OpenCV would crash, not just fail
        return 2
    path = a.csv or (("ruler" if a.ruler else "try_alarm") + ("_demo.csv" if a.demo else ".csv"))
    if a.demo and not a.csv and os.path.exists(path):
        os.remove(path)
    trial, watch, note, shown = (Ruler(path, a.metres, a.height) if a.ruler else Trial(path)), None, "", None
    if not a.ruler:
        trial.wheel = a.wheel
    source = demo_pictures(RULER_DEMO if a.ruler else None) if a.demo else camera_pictures(a.video or a.camera, bool(a.video))
    try:
        for img, t, scripted in source:
            if watch is None:
                h, w = img.shape[:2]
                watch = E.eye(cam=E.webcam(w, h, a.height, a.tilt, a.fov))
            m = watch.update(img, t)
            if a.ruler:
                trial.picture(t, float(watch.raw.v) if watch.raw.ok else None)
                big, call = (f"{abs(trial.way):.2f} m" if trial.on else ("READY" if m.ok else "BLIND")), False
            else:
                big, call = trial.picture(t, float(m.v) if m.ok else None)
            if call:
                beep()
                print(f"run {trial.run}: {big}: half of the way is lost   (camera {m.v:.2f} m/s, wheels {trial.wheel:.2f})", flush=True)
            key = scripted
            if not a.no_window:
                small = (f"ground speed {m.v:.2f} m/s   " if m.ok else f"({m.why})   ") + note
                try:
                    cv2.imshow("stuck alarm", screen(img, big, small, RULER_KEYS if a.ruler else KEYS))
                    k = cv2.waitKey(30 if a.demo else 1) & 0xFF
                except cv2.error:
                    print("No window here. Install opencv-python (not the headless one), or use --demo --no-window.")
                    return 2
                if k in (ord("q"), 27):
                    break
                if key is None and k != 255:
                    key = chr(k).lower()
            if key:
                said = trial.key(key, t)
                if said:
                    note = said
                    print(said, flush=True)
            if big != shown and a.no_window and not a.ruler:
                print(f"{t:6.1f} s  {big}", flush=True)
                shown = big
    except KeyboardInterrupt:
        pass
    finally:
        if not a.no_window:
            try:
                cv2.destroyAllWindows()
            except cv2.error:
                pass
    if a.ruler:
        print("\n" + trial.words() + (f"\nEvery push: {path}" if trial.pushes else ""))
        return 0
    if trial.on:
        trial.write(trial.t0, "thrown_away")
    print("\n" + words(table(path)) + f"\nEvery call: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
