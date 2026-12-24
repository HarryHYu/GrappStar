"""Motion of the mission: the numbers behind the mission page (data/mission.npz, see export_mission.py),
read at any time t. All lengths in mm in the base's own frame, angles in degrees."""
import json, os
import numpy as np
DATA = os.environ.get("GS_DATA") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


class Mission:
    def __init__(self, data=None, near=0.0):
        """data: folder with mission.npz (export_mission.py cuts it out of the mission page's data). GS_MISSION: another folder for the movement alone, data/springs is the one with today's springs"""
        z = np.load(os.path.join(data or os.environ.get("GS_MISSION") or DATA, "mission.npz")); i = json.loads(str(z["info"])); self.t = z["t"]; self.ev = i["events"]; self.phases = i["phases"]; n = len(self.t)
        self.J = {k[2:]: (z[k].astype(float) if len(z[k]) == n else np.full(n, float(z[k][0]))) for k in z.files if k.startswith("j|")}; self.states = {k[2:]: z[k] for k in z.files if k.startswith("s|")}
        self.p = z["p"].astype(float); self.q = z["q"].astype(float); self.line = z["line"].astype(float)              # q: x y z w
        self._thread(); self.soft = "GS_MISSION" in os.environ and not data
        if near: self._nearer(near)

    DRILL_IN = dict(L=-1, R=1)          # which way a drill turns to go in, seen along the drill towards its tip (+ = clockwise): the left one has a left-hand thread, the right one a right-hand thread (kedge/out37)

    def _thread(self):
        """the stored data can still turn the drills as for an older dart, whose threads were the other way round. Corrected here, once, for all films and stills; if the data is right nothing changes.
        check_drill_hand.py reads the threads from the drawing and compares"""
        for q, want in self.DRILL_IN.items():
            k = "dart_auger_" + q; a, b = np.interp([self.ev["drills0"], self.ev["anchored"]], self.t, self.J[k])
            if (b - a) * want < 0: self.J[k] = -self.J[k]

    def _nearer(self, d):
        """the launcher stands d mm nearer to where the dart landed (the newest range, 4.83 m, is shorter than the one in the data); it still stops at the same place"""
        r = self.J["rover"].copy(); end = r.max(); new = d + r * (end - d) / end; L = self.line; i = 33; lip0 = L[:, i, 0].copy(); sh = new - r; tie = L[:, -1, 0]; k = (tie - (lip0 + sh)) / np.maximum(tie - lip0, 1.0); L[:, i:, 0] = tie[:, None] - (tie[:, None] - L[:, i:, 0]) * k[:, None]; L[:, :i, 0] += sh[:, None]; self.J["rover"] = new

    def _i(self, t):
        i = int(np.clip(np.searchsorted(self.t, t) - 1, 0, len(self.t) - 2))
        u = float(np.clip((t - self.t[i]) / max(self.t[i + 1] - self.t[i], 1e-9), 0, 1))
        return i, u

    def joints(self, t):
        i, u = self._i(t)
        return {k: float(v[i] * (1 - u) + v[i + 1] * u) for k, v in self.J.items()}

    def state(self, k, t): return float(np.interp(t, self.t, self.states[k]))

    def dart(self, t):
        """4x4 of the dart's root (mm)"""
        i, u = self._i(t)
        a, b = self.q[i], self.q[i + 1]
        if a @ b < 0: b = -b
        q = a * (1 - u) + b * u; q = q / np.linalg.norm(q)
        x, y, z, w = q
        M = np.eye(4)
        M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        M[:3, 3] = self.p[i] * (1 - u) + self.p[i + 1] * u
        return M

    def rope(self, t):
        i, u = self._i(t); q = self.line[i] * (1 - u) + self.line[i + 1] * u
        return self._soften(q) if self.soft and self.ev["release"] < t < self.ev["impact"] else q

    def _soften(self, q, n=40):
        """only with GS_MISSION: just after the shot the line behind the dart is loose, and its 26 calculated points make sharp corners. A real line of 1 mm bends in curves (the website's scene does the same).
        Both ends stay where they are"""
        q = q.copy()
        for _ in range(n): q[34:-1] += 0.5 * ((q[33:-2] + q[35:]) / 2 - q[34:-1])
        return q


class Flight:
    """The flight with the newest springs (base/out/d51/physics/d51_physics.json, three springs, 34 degrees: 7.28 m/s, 4.83 m, 0.886 s, highest point 1.26 m above
    the ground), worked out again step by step from the same forces (weight, air drag area 0.0026 m2, line drag 0.46 N). How the dart is turned against its path, and the
    shape of the line, come from the mission data at the same part of the flight."""
    V, PITCH, MASS, CDA, LINE = 7.284, 34.0, 0.2547, 0.0026, 0.46

    def __init__(self, m, ground=-173.0, T=0.886):
        """ground: its height in the launcher's frame (mm). T: seconds in the air, None: until the middle of the dart is 24 mm above the ground"""
        self.m = m; a = np.radians(self.PITCH); v = self.V * np.array([np.cos(a), np.sin(a)]); self.t0, self.t1 = m.ev["sep"], m.ev["impact"]; self.x0 = (m.dart(self.t0) @ [80, 0, 0, 1])[:3]
        p = np.zeros(2); dt = 1e-4; P, W, H = [p], [v], (self.x0[2] - ground) / 1000.0
        while (len(P) * dt < T) if T else (P[-1][1] + H > 0.024):
            s = np.linalg.norm(v); acc = np.array([0, -9.81]) - v / s * (0.6 * self.CDA * s * s + self.LINE) / self.MASS; v = v + acc * dt; p = p + v * dt; P.append(p); W.append(v)
        self.P, self.W, self.T = np.array(P), np.array(W), len(P) * dt; self.apex = self.P[:, 1].max() + H; self.range = self.P[-1, 0]; self.drop = self.P[-1, 1] + H

    def at(self, t):
        """t: seconds after leaving the sled. 4x4 of the dart's root and the line's points (mm)"""
        u = float(np.clip(t / self.T, 0, 1)); i = min(int(u * (len(self.P) - 1)), len(self.P) - 1); m = self.m; to = self.t0 + u * (self.t1 - self.t0); X = m.dart(to); cg = lambda q: (m.dart(q) @ [80, 0, 0, 1])[:3]; e = 2e-3; a, b = cg(max(self.t0, to - e)), cg(min(self.t1, to + e)); old = np.degrees(np.arctan2(b[2] - a[2], np.hypot(*(b - a)[:2]))); new = np.degrees(np.arctan2(self.W[i, 1], self.W[i, 0])); c0 = cg(to)
        yaw = c0[1] - self.x0[1]; c = self.x0 + np.array([self.P[i, 0] * 1000, yaw * self.P[i, 0] * 1000 / max(c0[0] - self.x0[0], 1e-6) if u > 0.01 else 0, self.P[i, 1] * 1000]); Y = T(c) @ Rot((0, -1, 0), new - old) @ T(-c0) @ X; r = m.rope(to).copy(); lip = r[33]; tie = (Y @ [173.0, 3.6, -1.1, 1])[:3]; k = np.clip((r[33:, 0] - lip[0]) / max(r[-1, 0] - lip[0], 1e-6), 0, 1)[:, None]; r[33:] = r[33:] + k * (tie - r[-1]); return Y, r


def T(p):
    M = np.eye(4); M[:3, 3] = p; return M


def Rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    M = np.eye(4); M[:3, :3] = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K; return M


class BaseKin:
    """joint chain of the launcher (from export_base.py)"""
    def __init__(self, info): self.J = {j["name"]: j for j in info["joints"]}; self.v0 = {j["name"]: j["v0"] for j in info["joints"]}

    def world(self, vals):
        out = {}
        def get(n):
            if n in out: return out[n]
            j = self.J[n]; M = T(j["origin"])
            if j["base"] is not None: M = M @ np.array(j["base"], float)
            v = vals.get(n, self.v0[n])
            if j["kind"] == "rev": M = M @ Rot(j["axis"], v)
            elif j["kind"] == "slide": M = M @ T(np.array(j["axis"]) * v)
            out[n] = (get(j["parent"]) if j["parent"] in self.J else np.eye(4)) @ M
            return out[n]
        for n in self.J: get(n)
        return out


if __name__ == "__main__":
    M = Mission(); np.set_printoptions(precision=3, suppress=True, linewidth=200)
    for k in ("fire0", "release", "home", "sep", "impact", "righting0", "righted", "deploy0", "drills0", "anchored", "tension40", "release0", "release1", "reel0", "seated"):
        t = M.ev[k]; j = M.joints(t); print(k, t, "dart", M.dart(t)[:3, 3], "leg %.1f pods %.1f %.1f aug %.0f %.0f" % (j["dart_leg"], j["dart_pod_L"], j["dart_pod_R"], j["dart_auger_L"], j["dart_auger_R"]), "x-axis", M.dart(t)[:3, 0], "z", M.dart(t)[:3, 2], "car %.0f" % j["launch_carriage"], "rover %.0f" % j["rover"])
    print(M.rope(M.ev["tension40"]))
