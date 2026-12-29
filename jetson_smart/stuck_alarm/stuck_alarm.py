"""STUCK ALARM: is the rover digging itself in?  ok / warning / stop.

    from stuck_alarm import check
    check(current, wheel, camera, pitch, cmd)        -> "ok", "warning" or "stop" (the state at the last sample)

All signals: one value every 0.1 s, the newest last.
    current  motor current, any unit (only its change against the usual counts)
    wheel    speed of the wheel rim in m/s, counted (not only ordered)
    camera   speed over ground from the camera in m/s, NaN when it cannot say
    pitch    nose up in degrees, from the camera or a tilt sensor, NaN if there is none
    cmd      ordered speed in m/s
By default the SIMPLE rule is used (rule=False takes the small net of model.json, trained on SIMULATED drives only).
It never ran on a rover. "stop" means: stop the wheels, then look.
It commands nothing: no motor, no anchor."""
from __future__ import annotations

import json
import os

import numpy as np

DT = .1
NAMES = ("lost_1s", "lost_4s", "amps_up", "wheel_droop", "pitch_change", "spun_m", "blind")
USES = {"current": (2,), "wheel": (0, 1, 3, 5), "camera": (0, 1, 5, 6), "pitch": (4,)}   # which numbers need which signal
MODEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.json")


class Features:
    """the seven numbers both detectors look at, built only from the past; n rovers side by side"""

    def __init__(self, n: int = 1):
        z = lambda *s: np.zeros((n, *s))
        self.lost, self.amps, self.wheel, self.pitch = z(40) + np.nan, z(10) + np.nan, z(10), z(10) + np.nan
        self.usual, self.slow_pitch, self.spun, self.last1, self.last4, self.t = z() + np.nan, z() + np.nan, z(), z(), z(), 0

    @staticmethod
    def _mean(x, old):
        ok = np.isfinite(x)
        k = ok.sum(1)
        return np.where(k > 0, np.where(ok, x, 0).sum(1) / np.maximum(k, 1), old)

    def step(self, current, wheel, camera, pitch, cmd):
        i, j = self.t % 40, self.t % 10
        going = wheel > .02
        lost = np.where(going, np.clip(1 - camera / np.maximum(wheel, .02), -.5, 1.2), np.nan)     # NaN: blind or standing
        self.lost[:, i], self.amps[:, j], self.wheel[:, j], self.pitch[:, j] = lost, current, wheel, pitch
        self.t += 1
        ten = np.arange(self.t - 10, self.t) % 40
        l1 = self.last1 = self._mean(self.lost[:, ten], self.last1)
        l4 = self.last4 = self._mean(self.lost, self.last4)
        amps = self._mean(self.amps, 0.0)
        calm = (l1 < .3) & going                                                   # "usual" current: learned while it drives well
        self.usual = np.where(np.isnan(self.usual), amps, np.where(calm, self.usual + (amps - self.usual) * DT / 8, self.usual))
        up = np.clip(amps / np.maximum(self.usual, 1e-6) - 1, -1, 3)
        droop = np.where(cmd > .02, np.clip(self.wheel.mean(1) / np.maximum(cmd, .02) - 1, -1, 1), 0.0) if self.t >= 10 else wheel * 0
        p = self._mean(self.pitch, np.nan)
        self.slow_pitch = np.where(np.isnan(self.slow_pitch), p, self.slow_pitch + np.nan_to_num(p - self.slow_pitch) * DT / 8)
        tilt = np.nan_to_num(p - self.slow_pitch)
        # metres the rim has run for nothing, forgotten again when the rover gets ahead: a stand-in for the depth of the pit
        self.spun = np.clip(self.spun + DT * wheel * np.where(l1 > .35, l1, 0) - DT * wheel * np.clip(1 - l1, 0, 1) * .8 * (l1 < .35) * (self.spun > 0), 0, 3)
        blind = 1 - np.isfinite(self.lost[:, ten]).mean(1)
        return np.stack([l1, l4, up, droop, tilt, self.spun, blind], 1)


def simple_rule(F, lost=0.5, amps=-9.0, spun=0.0):
    """The simple rule, all of it. F: the seven numbers. Returns 0 ok, 1 warning, 2 stop (one per rover).
    As set here it is just: half of the way is lost -> warning; still so over 4 s -> stop. amps and spun can make it
    stricter (study.py tries that): fewer alarms in the simulation, but it then misses the real dig-ins."""
    lost_1s, lost_4s, amps_up, spun_m = F[:, 0], F[:, 1], F[:, 2], F[:, 5]
    slipping = (lost_1s > lost) & (F[:, 6] < 1)                    # most of the way is lost, and the camera can see
    warning = slipping & ((amps_up > amps) | (spun_m > spun))      # and the motors work harder, or it has spun a while
    stop = slipping & (lost_4s > lost) & (spun_m > 2 * spun)       # still so after seconds
    return np.where(stop, 2, np.where(warning | stop, 1, 0))


def score(F, model):
    """the learned detector: a net of 8 hidden numbers. Returns 0..1 for each rover."""
    x = (F[:, model["use"]] - np.array(model["mean"])) / np.array(model["std"])
    h = np.tanh(x @ np.array(model["W1"]) + np.array(model["b1"]))
    return 1 / (1 + np.exp(-(h @ np.array(model["W2"]) + model["b2"])))


def learned(F, model):
    p = score(F, model)
    return np.where(p > model["stop_at"], 2, np.where(p > model["warn_at"], 1, 0))


def load_model(path: str = MODEL_FILE) -> dict:
    with open(path) as f:
        return json.load(f)


def check(current, wheel, camera, pitch=None, cmd=None, rule: bool = True, model: dict | None = None) -> str:
    """ok / warning / stop for the newest moment of the signals (give at least the last 5 s, better 30)."""
    current, wheel, camera = (np.asarray(a, float) for a in (current, wheel, camera))
    n = len(wheel)
    if not (len(current) == len(camera) == n) or n == 0:
        raise ValueError("current, wheel and camera must have the same length, at least one value")
    pitch = np.full(n, np.nan) if pitch is None else np.asarray(pitch, float)
    cmd = wheel if cmd is None else np.asarray(cmd, float)
    if not rule:
        model = model or load_model()
    f, held, state = Features(1), 0, 0
    for i in range(n):
        F = f.step(current[i:i + 1], wheel[i:i + 1], camera[i:i + 1], pitch[i:i + 1], cmd[i:i + 1])
        s = int((simple_rule(F) if rule else learned(F, model))[0])
        held = held + 1 if s else 0
        state = s if held >= 3 and i >= 20 else 0                  # 0.3 s long, and not in the first 2 s
    return ("ok", "warning", "stop")[state]
