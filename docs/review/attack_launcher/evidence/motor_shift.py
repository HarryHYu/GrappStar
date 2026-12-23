"""The wiper motor is not what the drawing guesses: the white wheel sits aside or higher or lower by some tenths. Does the printed coupling still turn? Print meshes, one full turn."""
from common import *
def J(n):
    j = next(q for q in ASM["joints"] if q["name"] == n); M = np.eye(4) if j["base"] is None else np.array(j["base"], float); M = M.copy(); M[:3, 3] = j["origin"]; return M
def Rz(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M
Wm, Pm = J("motor_wheel"), J("motor_pinion")
disc, puck, shaft = model("motor_disc"), model("motor_puck"), model("motor_shaft")
cover = T(np.array(PART["motor_cover"]["place"], float), model("motor_cover")); plate = T(np.array(PART["motor_plate"]["place"], float), model("motor_plate"))
E3 = lambda v: np.block([[np.eye(3), np.array(v, float)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])
at = lambda a, d: T(E3(d) @ Wm @ Rz(a), disc)
import concurrent.futures as cf
ph = None
def base(a_s, d, da, pf):
    sh = T(Pm @ Rz(a_s), shaft); di = at(ph + a_s + da, d); pu = T(E3(pf) @ Pm @ Rz(a_s), puck)
    return (pu ^ di).volume() + (pu ^ sh).volume() + (pu ^ cover).volume() + (di ^ cover).volume(), dict(ring_disc=(pu ^ di).volume(), ring_shaft=(pu ^ sh).volume(), ring_cover=(pu ^ cover).volume(), disc_cover=(di ^ cover).volume())
def job(q):
    global ph
    nm, d, ph = q; worst = 0; w = {}
    for a in range(0, 180, 30):
        # a cross-slider ring: along each pair of claws it can follow only one of the two sides, so its middle lies on the circle over the offset
        u = np.array((Pm @ Rz(a))[:3, 0]); on = [np.zeros(3), np.array(d, float) * [1, 0, 1], np.dot(d, u) * u, np.array(d, float) * [1, 0, 1] - np.dot(d, u) * u]
        best = min((base(a, d, da, p + np.array([0, f * d[1], 0])) for da in (0, .5, -.5) for p in on for f in (0, .5, 1)), key=lambda t: t[0])
        if best[0] > worst: worst, w = best
    return f"  {nm:34s} {max(map(abs, d)):.1f} mm: worst overlap in a turn {worst:7.1f} mm3 " + (str({k: round(v) for k, v in w.items() if v > 1}) if worst > 1 else "turns freely")
if __name__ == "__main__":
    f = lambda a: (T(Pm, puck) ^ at(a, (0, 0, 0))).volume()
    c = min(np.arange(0, 180, 2.0), key=f); g = [a for a in np.arange(c - 3, c + 3, .1) if f(a) < .05]; ph = float(np.mean(g)); print("claws are free over", round(g[-1] - g[0], 1), "deg")
    Q = [("aside", (e, 0, 0), ph) for e in (0, .5, 1, 1.5, 2, 3)] + [("aside, other way", (0, 0, e), ph) for e in (.5, 1.5)] + [("wheel higher (towards the cover)", (0, e, 0), ph) for e in (.5, 1, 1.5)] + [("wheel lower", (0, -e, 0), ph) for e in (.5, 1, 2)]
    with cf.ProcessPoolExecutor(4) as ex: print("\n".join(ex.map(job, Q)))
