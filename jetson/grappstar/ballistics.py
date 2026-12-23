"""How the launcher shoots: muzzle speed, range, flight time and height of the arc at the fixed rail angle.

The numbers come from the base physics (base/out/d51/physics/d51_physics.json: a few rail angles around the built 34 deg,
one column per push of the finger that rubs on the line drum, for three launch springs and for two; for one spring only
the shot at 34 deg). They are used to say how far out the dart will land, as the starting guess for the flight analysis,
and by the flight simulator. There is no aiming: the rail is fixed, so the rover is placed at the right distance instead.

- How many springs are fitted is a setting of the base ("set springs"); the client reads it and the mission takes that table.

- range_m is measured from the point on the ground under the front of the rail (the rail pivot of the CAD).
- After the first shots measured with a tape: type the measured distance on the page (or serve --range-m), or let
  `python3 -m grappstar learn flight` write "table_scale" (measured / computed) into jetson/calib/flight_tuning.json.
"""
from __future__ import annotations

import json
import os
from typing import List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_TABLE = os.path.normpath(os.path.join(HERE, "..", "..", "base", "out", "d51", "physics", "d51_physics.json"))
TUNING = os.path.normpath(os.path.join(HERE, "..", "calib", "flight_tuning.json"))
RAIL_DEG = 34.0                  # the fixed rail angle


def _rows(*rows):
    return [{"pitch_deg": p, "v_muzzle": [v], "range_m": [r], "t_flight_s": [t], "apex_m": [a], "overrun_m": [o]}
            for p, v, r, t, a, o in rows]


# only when the physics file is missing: its values for the finger as built (0.5 N)
FALLBACK = {"pads_n": [0.5], "pad_n": 0.5, "n_springs": 3,
            "table": _rows((26.0, 7.272, 4.473, 0.741, 0.944, 1.06), (34.0, 7.243, 4.786, 0.883, 1.248, 0.81),
                           (42.0, 7.219, 4.81, 1.013, 1.579, 0.58)),
            "two_springs": {"at_34": {"v_muzzle": 6.034, "range_m": 3.505, "t_flight_s": 0.77, "apex_m": 1.012,
                                      "overrun_after_landing_m": 0.58}},
            "one_spring": {"at_34": {"v_muzzle": 3.821, "range_m": 1.676, "t_flight_s": 0.573, "apex_m": 0.688,
                                     "overrun_after_landing_m": 0.27}}}


def _lerp(a: float, b: float, f: float) -> float:
    return a + (b - a) * f


def site_table_scale(path: Optional[str] = None) -> float:
    """Measured range factor: measured ranges / computed ranges from tape-measured shots (learn flight writes
    "table_scale" into jetson/calib/flight_tuning.json). 1.0 without the file. Only 0.7..1.3 is accepted."""
    p = path or os.environ.get("GRAPPSTAR_FLIGHT_TUNING") or TUNING
    try:
        with open(p) as f:
            v = float(json.load(f).get("table_scale", 1.0))
        return v if 0.7 <= v <= 1.3 else 1.0
    except Exception:
        return 1.0


class Ballistics:
    """The table. data: the physics file, or a dict with "pads_n" (the columns) and "table" (rows by pitch_deg)."""

    KEYS = ("v_muzzle", "range_m", "t_flight_s", "apex_m")

    def __init__(self, data: dict, source: str = "", range_scale: float = 1.0):
        self.data, self.source, self.range_scale = data, source, float(range_scale)
        self.springs = int(data.get("n_springs", 3))
        self.pads = [float(x) for x in data["pads_n"]]
        self.default_pad = float(data.get("pad_n", self.pads[0]))
        self.rows = sorted(data["table"], key=lambda r: r["pitch_deg"])
        if len(self.rows) < 2:
            raise ValueError("the shot table needs at least 2 rail angles")
        self.pitch_min, self.pitch_max = self.rows[0]["pitch_deg"], self.rows[-1]["pitch_deg"]
        for r in self.rows:
            for k in self.KEYS[1:]:
                if len(r[k]) != len(self.pads):
                    raise ValueError(f"row {r['pitch_deg']}: {k} must have one value per column")

    @classmethod
    def load(cls, path: Optional[str] = None) -> "Ballistics":
        p = path or os.environ.get("GRAPPSTAR_BALLISTICS") or REPO_TABLE
        try:
            with open(p) as f:
                return cls(json.load(f), source=p, range_scale=site_table_scale())
        except OSError:
            if path:
                raise
            return cls(FALLBACK, source="built-in numbers", range_scale=site_table_scale())

    def with_springs(self, n: Optional[int]) -> "Ballistics":
        """The table for n launch springs (None, 0 = not known or a bench test: this one). A file without the whole table
        for n: this table scaled to its shot at 34 deg."""
        block = self.data.get({1: "one_spring", 2: "two_springs"}.get(n or 0, ""))
        if not block or n == self.springs:
            return self
        rows = block.get("table")
        if not rows:
            to = {("overrun_after_landing_m" if k == "overrun_m" else k): k for k in self.KEYS + ("overrun_m",)}
            raw = Ballistics(self.data).at_pitch(RAIL_DEG)
            f = {k: block["at_34"][name] / raw[k] for name, k in to.items() if k in raw}
            rows = [{k: [x * f[k] for x in v] if k in f else v for k, v in r.items()} for r in self.rows]
        return Ballistics(dict(self.data, table=rows, n_springs=n), self.source, self.range_scale)

    def with_range(self, range_m: float, pitch_deg: float = RAIL_DEG) -> "Ballistics":
        """The same table scaled so that the shot at pitch_deg lands at the measured range_m. A shot that lands shorter is
        taken as a slower one (friction, softer springs), not as one with more air drag."""
        raw = Ballistics(self.data, self.source)
        return Ballistics(self.data, self.source, range_scale=float(range_m) / raw.at_pitch(pitch_deg)["range_m"])

    def _cell(self, row: dict, key: str, pad_n: float) -> float:
        v, d = row[key], self.pads
        if not isinstance(v, (list, tuple)):
            return float(v)
        x = min(max(pad_n, d[0]), d[-1])
        for j in range(len(d) - 1):
            if x <= d[j + 1]:
                return _lerp(v[j], v[j + 1], (x - d[j]) / (d[j + 1] - d[j]))
        return float(v[-1])

    def at_pitch(self, pitch_deg: float = RAIL_DEG, pad_n: Optional[float] = None) -> dict:
        """Muzzle speed, range, flight time, height of the arc and loose line after the landing for one rail angle
        (kept inside the table). pad_n: another push of the finger on the drum (default: as built)."""
        dn = self.default_pad if pad_n is None else float(pad_n)
        p = min(max(float(pitch_deg), self.pitch_min), self.pitch_max)
        i = next(i for i in range(len(self.rows) - 1) if p <= self.rows[i + 1]["pitch_deg"])
        a, b = self.rows[i], self.rows[i + 1]
        f = (p - a["pitch_deg"]) / (b["pitch_deg"] - a["pitch_deg"])
        out = {"pitch_deg": p}
        for k in self.KEYS + (("overrun_m",) if "overrun_m" in a else ()):
            out[k] = _lerp(self._cell(a, k, dn), self._cell(b, k, dn), f)
        s = self.range_scale                       # range and height go with the square of the speed
        for k, x in (("v_muzzle", s ** 0.5), ("t_flight_s", s ** 0.5), ("range_m", s), ("apex_m", s), ("overrun_m", s)):
            if k in out:
                out[k] *= x
        return out

    @property
    def speeds(self) -> List[float]:
        return [self._cell(r, "v_muzzle", self.default_pad) * self.range_scale ** 0.5 for r in self.rows]
