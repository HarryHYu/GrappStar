"""Motion of the mission: the numbers behind the mission page (data/mission.npz, see export_mission.py),
read at any time t. All lengths in mm in the base's own frame, angles in degrees."""
import json, os
import numpy as np
DATA = os.environ.get("GS_DATA") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


class Mission:
    def __init__(self, data=None):
        """data: folder with mission.npz (export_mission.py cuts it out of the mission page's data)"""
        z = np.load(os.path.join(data or DATA, "mission.npz")); i = json.loads(str(z["info"])); self.t = z["t"]; self.ev = i["events"]; self.phases = i["phases"]; n = len(self.t)
        self.J = {k[2:]: (z[k].astype(float) if len(z[k]) == n else np.full(n, float(z[k][0]))) for k in z.files if k.startswith("j|")}; self.states = {k[2:]: z[k] for k in z.files if k.startswith("s|")}
        self.p = z["p"].astype(float); self.q = z["q"].astype(float); self.line = z["line"].astype(float)              # q: x y z w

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
        i, u = self._i(t)
        return self.line[i] * (1 - u) + self.line[i + 1] * u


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
