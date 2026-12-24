"""GrappStar SYSTEM SIM: the D51 base station and the KEDGE v37 dart together through the whole mission, in real time.

    python -m tools.system_sim [OUT] [--rebuild] [--shots] [--dt 0.05]

OUT defaults to base/out/system. Writes OUT/sim.html (one self-contained offline page: three.js vendored inline like
tools.sim, data and app inline), OUT/system.json (schedule, numbers and checks behind the page) and, with --shots,
OUT/shots/*.png (every phase, headless Chromium). The D51 build is forced (GRAPPSTAR_BUILD=D51).

Sources (nothing hard coded that the APIs give):
- Base: tools.assembly (cad/parts frame, drum, launch, winch) for the parts, meshes, joints and kin(); the mission
  order and the state keys from the D51 TIMELINE in spec/params.py (tools.timeline phase names), driven at real-time
  motor speeds (wiper 45 rpm no load, 15 N m stall: base/physics common.Wiper) with the line counted on the D52 winch
  drum (1.5 x wiper, pack radius from the fill; the sleeve's 36 deg of play, the collar in after 29.3 backward deg,
  out after 29.3 forward deg; the fire in three stages). The tether: winch.line_head at the drum top, then straight
  along the line axis to the pusher hole, over the muzzle lip roller when the dart is ahead and below (launch line
  rules), and render/motion/rope.py for the free line (the drag pad's payout drag).
- Dart: kedge/out37 parts.json and meshes (joints "leg" and "deploy", world = T(pos) RotY(sgn deg) local).
- Dart motion: render/motion (motion.json flight from the rail with tip-off, then the landing sim trace
  sim/sim_pick_out35.json: impact, bounce, righting by the leg, pod deploy, drills, the tow pitching the nose up).
  Their base was D50: the dart is posed on the D51 carriage up to the end of the stroke and its flight blended from
  the D51 seat into the physics path before the impact, so the landing and everything after it are the physics'.
- After the anchor (D51 TIMELINE tow -> reel_in -> approach): the rover winches itself toward the anchor at the 40 N
  tow limit until the 1.6 m tow cap (line 4.6 -> 1.6 m in the TIMELINE), the dart releases (drills reverse, pods fold),
  is dragged home tail first, lifted over the lip roller and pulled tail first into the carriage (kinematic: no sim).
"""
from __future__ import annotations

import os
import sys

os.environ["GRAPPSTAR_BUILD"] = "D51"          # before tools.params: the D51 overlay of spec/params.py

import argparse  # noqa: E402
import base64  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
MOTION = os.path.join(ROOT, "render", "motion")
for p in (BASE, os.path.join(BASE, "cad", "parts"), MOTION):
    if p not in sys.path:
        sys.path.insert(0, p)

from tools.params import load_params  # noqa: E402
from tools.assembly import Assembly  # noqa: E402
from tools import timeline as TL  # noqa: E402
from tools.render import encode_mesh, run_shots, WEB  # noqa: E402

os.environ.setdefault("KEDGE_OUT", os.path.join(ROOT, "kedge", "out37"))
import dart_motion as DM  # noqa: E402
from rope import Rope  # noqa: E402

DART_OUT = os.path.join(ROOT, "kedge", "out37")
DROP = ("launch_dart", "launch_line_a*", "launch_line_p")      # the base's folded dart solid and tether stand-ins
GROUND_BASE_Z = -173.0             # deck underside (deck top -165, 8 thick) = the ground the motion world puts at z 0

# motor and line (base/physics common.Wiper, d51.py; params D51)
WIPER_FREE = 270.0                 # deg/s, 45 rpm no load at 12 V
WIPER_STALL = 15.0                 # N m
SPIN_UP = 0.06                     # s, first-order spin-up of the wiper
PIN_TRAVEL = 29.33                 # D52: wiper deg for the winch collar to screw fully in or out (params cock_steps.clutch_deg)
PLAY_DEG = 36.0                    # D52: the sleeve hex ring's lost motion (params cock_steps.play_deg)
W_LINE = 0.006                     # N/m, 1 mm Dyneema (0.6 g/m)
W_DRAG_FLIGHT = 0.010              # N/m, air drag on the line sweeping sideways in the flight (render/motion)
EA_LINE = 30000.0                  # N, line stretch under the tow (render/motion)
T_TAUT = 5.0                       # N, "taut" at the end of the tow take-up
T_DRAG = 1.5                       # N, dart dragged on its belly (0.6 x 2.45 N)
LANDED_DELAY = 0.8                 # s, the dart's ANCHORED report reaches the base
DRILL_RPM = 45.0                   # auger under load on 2S (render/motion)
POD_FREE_DEG_S = 6.25              # deploy worm free speed (sim)
LIFT_START_M = 0.30                # approach: the tail lifts once it is this close (horizontal) to the lip roller
K_HEAD, K_EP, K_ARC, K_FREE = 13, 12, 8, 26      # line points per sample: reel, eye -> pusher, roller arc, free line


# ============================================================================================== small helpers
def b64(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode("ascii")


def T(p):
    M = np.eye(4)
    M[:3, 3] = p
    return M


def rot_axis(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    c, s, C = math.cos(t), math.sin(t), 1 - math.cos(t)
    x, y, z = a
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def line_slack(d, T_, w=W_LINE):
    """extra length of a shallow catenary of span d at tension T_ (render/motion make_motion.line_slack)"""
    s = w * d * d / (8.0 * max(T_, 1e-3))
    return 8.0 * s * s / (3.0 * max(d, 1e-6))


def catenary(a, b, L, n):
    """n points of a hanging line of length L between a and b (gravity -z): the catenary in the vertical plane through
    a and b (straight when L is not longer than the chord)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    chord = float(np.linalg.norm(b - a))
    if L <= chord * 1.0005:
        return np.array([a + (b - a) * u for u in np.linspace(0, 1, n)])
    hvec = np.array([b[0] - a[0], b[1] - a[1], 0.0])
    h = float(np.linalg.norm(hvec))
    v = b[2] - a[2]
    if h < 1e-6:                                   # vertical chord: a hanging loop straight below
        e = np.array([1.0, 0.0, 0.0])
        h = 1e-3
    else:
        e = hvec / h
    k = math.sqrt(L * L - v * v) / h               # solve sinh(z)/z = k for z = h / (2c)
    z = 1.0
    for _ in range(60):
        f = math.sinh(z) / z - k
        df = (math.cosh(z) * z - math.sinh(z)) / (z * z)
        z = max(1e-6, z - f / df)
    c = h / (2 * z)
    x1 = 0.5 * (h - c * math.log((L + v) / (L - v))) if abs(v) < L else 0.5 * h
    pts = []
    for x in np.linspace(0.0, h, n):
        zz = c * (math.cosh((x - x1) / c) - math.cosh((0 - x1) / c))
        pts.append(a + e * x + np.array([0.0, 0.0, zz]))
    return np.array(pts)


def pad(pts, k):
    pts = [np.asarray(p, float) for p in pts]
    if len(pts) > k:
        idx = np.linspace(0, len(pts) - 1, k).round().astype(int)
        return [pts[i] for i in idx]
    return pts + [pts[-1]] * (k - len(pts))


def resample(p, k):
    p = np.asarray(p, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if s[-1] < 1e-9:
        return np.repeat(p[:1], k, axis=0)
    q = np.linspace(0, s[-1], k)
    return np.stack([np.interp(q, s, p[:, j]) for j in range(3)], axis=1)


# ============================================================================================== base
class Base:
    """D51 base: kinematics through the cad/parts modules (joints + kin, no solids: fast), parts and meshes from an
    Assembly export cached in OUT/base (rebuilt when any CAD source or the params are newer, or with --rebuild)."""

    def __init__(self, out, rebuild=False, say=print):
        P = load_params()
        if getattr(P, "BUILD", "") != "D51":
            raise SystemExit("params did not load the D51 build")
        self.P = P
        cache = os.path.join(out, "base")
        man = os.path.join(cache, "asm.json")
        srcs = [os.path.join(BASE, "spec", "params.py")] + [os.path.join(BASE, "cad", "parts", f)
                                                            for f in os.listdir(os.path.join(BASE, "cad", "parts")) if f.endswith(".py")]
        srcs += [os.path.join(BASE, "cad", "lib", f) for f in os.listdir(os.path.join(BASE, "cad", "lib")) if f.endswith(".py")]
        stale = not os.path.exists(man) or max(os.path.getmtime(s) for s in srcs) > os.path.getmtime(man)
        if rebuild or stale:
            t0 = time.time()
            say("building the D51 assembly from base/cad/parts (Assembly.load + export) ...")
            asm = Assembly.load(P)
            if asm.errors:
                say("assembly errors:", asm.errors)
            os.makedirs(cache, exist_ok=True)
            asm.export(cache)
            say(f"  {len(asm.parts)} parts, {len(asm.joints)} joints, {time.time() - t0:.0f} s")
        self.man = json.load(open(man))
        self.cache = cache
        mods = {n: importlib.import_module(f"cad.parts.{n}") for n in self.man["subsystems"]}
        A = Assembly.__new__(Assembly)
        A.P, A.modules, A.joints = P, mods, {}
        for m in mods.values():
            for j in m.joints(P):
                A.joints[j.name] = j
        self.A = A
        from fnmatch import fnmatchcase
        self.parts = [p for p in self.man["parts"] if not any(fnmatchcase(p["name"], d) for d in DROP)]
        self.dart_place = np.array([p for p in self.man["parts"] if p["name"] == "launch_dart"][0]["place"], float)
        import launch as LA
        import launch_line as LN
        import launch_muzzle as MZ
        import winch as SC
        self.LA, self.LN, self.MZ, self.SC = LA, LN, MZ, SC
        n = LA.L(P)
        self.n = n
        self.g = LN.geom(n)
        d51 = P.D51
        self.d51 = d51
        self.pitch = float(d51["pitch_deg"])
        self.ratio = float(LA.K.gears(P)["ratio"])
        self.W = LA._rail_to_world(P, self.pitch)               # rail frame -> base frame (mm)
        self.Wi = np.linalg.inv(self.W)
        rt = LA.release_table(P)
        self.rt_x, self.rt_y = -np.asarray(rt["theta"], float), np.asarray(rt["travel"], float)
        self.theta_rel = float(rt["theta_release"])
        import launch_d54 as D54
        s_n, w_n, r_n = D54.nose_axis()                         # D54: the sled's fixed round nose does the old lip roller's job
        self.ur, self.wr, self.rp = s_n + n["u_c_home"], w_n, r_n
        self.roller_r = D54.NOSE_R
        # where the line leaves the carriage toward the eye: the rear face of the yoke's centre spring post (D51i: the line runs
        # through it on the axis) or the pusher's rear face; the cock slack hangs between the eye and this point
        self.u_exit_back = n["u_c_home"] - n["pusher_t"]
        try:
            yk = [q for q in self.man["parts"] if q["name"] == "launch_carriage_yoke"][0]
            zv = np.load(os.path.join(cache, "meshes", "launch_carriage_yoke.npz"))["v"]
            v = (np.asarray(yk["place"], float)[:3, :3] @ np.asarray(zv, float).T).T + np.asarray(yk["place"], float)[:3, 3]
            near = (np.abs(v[:, 1] - self.g["y_line"]) < 9.0) & (np.abs(v[:, 2] - self.g["w_line"]) < 9.0) & (v[:, 0] < n["u_c_home"])
            if near.any():
                self.u_exit_back = float(v[near, 0].min())
        except Exception:
            pass
        r = d51["reel"]
        self.r_empty, self.r_full, self.spool_m = r["spool_r_empty"], r["spool_r_full"], r["line_m"]
        self.rotor_ratio = r["rotor_ratio"]
        self.peel = r["peel_n"]
        sh = d51["shot"]
        self.cock_stop, self.release_deg, self.rest_deg = sh["cock_stop_deg"], sh["release_deg"], sh["cycle_deg"]
        self.tow_limit = d51["tension"]["tow_limit_n"]
        self.tow_cap_m = d51["tension"]["tow_cap_m"]["n40"]
        try:
            self.cock_torque_cs = json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))["cock"]["torque_nm_at_cock_stop"]
        except Exception:
            self.cock_torque_cs = 2.9
        self.cock_frac = d51["cock_frac"]
        # the D51 TIMELINE (spec/params.py) through tools.timeline: phase names, texts and its line_out targets
        self.tl = TL.phases(P)
        self.tl_targets = {x[0]: (x[3] if len(x) > 3 else {}) for x in P.TIMELINE}

    # ---- kinematics
    def travel_for_gear(self, gdeg):
        """carriage travel (mm) on the tooth for a big gear angle (deg, negative = drawing): release table upper envelope"""
        xs, ys = self.rt_x, self.rt_y
        k = int(np.clip(np.searchsorted(xs, -gdeg), 1, len(xs) - 1))
        return float(max(ys[k - 1], ys[k]))

    def values(self, S):
        return self.A.values(S)

    def joint_world(self, S, v=None):
        return self.A.joint_world(S, v)

    def r_pack(self, line_out_m):
        """spool pack radius (mm) with line_out_m of the 20 m off the spool"""
        f = min(1.0, max(0.0, (self.spool_m - line_out_m) / self.spool_m))
        return math.sqrt(self.r_empty ** 2 + (self.r_full ** 2 - self.r_empty ** 2) * f)

    def line_per_wiper_deg(self, line_out_m):
        """m of line wound per wiper degree (rotor 1.25 x wiper on the pack radius)"""
        return math.radians(1.0) * self.rotor_ratio * self.r_pack(line_out_m) / 1000.0

    def rail(self, u, y, w):
        return (self.W @ np.array([u, y, w, 1.0]))[:3]

    def to_rail(self, p):
        return (self.Wi @ np.r_[p, 1.0])[:3]

    def pusher(self, travel):
        return self.rail(self.n["u_c_home"] - travel, self.g["y_line"], self.g["w_line"])

    def eye(self):
        return self.rail(*self.g["eye"])

    def roller_c(self, travel):
        return np.array([self.ur - travel, 0.0, self.wr])        # rail frame (u, y, w)

    def exit_path(self, travel, q, dx=0.0):
        """the line from the pusher hole toward point q (base frame, rover offset dx applied to the base): straight, or
        over the lip roller when q is ahead and below the pusher -> roller-top ray (launch._line_path_d51 rule), when q
        hangs below the roller top though its rail u is behind the roller (the dart hanging under it in the approach,
        which the base rule does not cover) and when q is behind the pusher. Returns (points after the pusher, base
        frame incl. dx; wrapped?)"""
        off = np.array([dx, 0.0, 0.0])
        qr = self.to_rail(np.asarray(q, float) - off)
        pu = np.array([self.n["u_c_home"] - travel, self.g["y_line"], self.g["w_line"]])
        c = self.roller_c(travel)
        top = c[2] + self.rp
        if qr[0] <= pu[0] + 1.0:
            below = True
        elif qr[0] <= c[0]:
            below = qr[2] < c[2] + self.rp - 1.0               # under the roller top (hanging below it): over the roller
        else:
            w_at = pu[2] + (c[0] - pu[0]) * (qr[2] - pu[2]) / (qr[0] - pu[0])
            below = w_at < top + 1.5
        if not below:
            return [], False
        dxr, dzr = qr[0] - c[0], qr[2] - c[2]
        d = math.hypot(dxr, dzr)
        base = math.degrees(math.atan2(dzr, dxr))
        a_d = base + math.degrees(math.acos(min(1.0, self.rp / max(d, 1e-9))))
        a_d = min(90.0, a_d)
        a_end = max(a_d, -170.0)
        pts = [self.rail(c[0] + self.rp * math.cos(math.radians(a)), 0.0, c[2] + self.rp * math.sin(math.radians(a))) + off
               for a in np.linspace(90.0, a_end, K_ARC)]
        return pts, True


# ============================================================================================== dart
class Dart:
    """KEDGE v37 from kedge/out37: parts, meshes and the joint groups the page poses (dart frame mm: nose tip origin,
    +x to the tail, +z up)."""

    def __init__(self):
        J = json.load(open(os.path.join(DART_OUT, "parts.json")))
        self.J, self.P = J, J["P"]
        self.PP = {p["name"]: p for p in J["parts"]}
        self.knot = np.array(self.P["TIE"]["knot"], float)
        JM = DM.joint_map(DART_OUT)
        self.JM = JM
        leg, podL, podR = self.PP["righting_leg"], self.PP["drill_leg_L"], self.PP["drill_leg_R"]
        axle = self.PP["coupler_L"]
        # page joints: (name, parent, kind, origin, axis); dart_root is a free joint the page sets from its own track
        self.joints = [
            ("dart_root", None, "free", (0, 0, 0), (1, 0, 0)),
            ("dart_leg", "dart_root", "rev", tuple(leg["pos"]), (0, float(leg.get("sgn", 1)), 0)),
            ("dart_pod_L", "dart_root", "rev", tuple(podL["pos"]), (0, float(podL.get("sgn", 1)), 0)),
            ("dart_pod_R", "dart_root", "rev", tuple(podR["pos"]), (0, float(podR.get("sgn", 1)), 0)),
            ("dart_axle", "dart_root", "rev", tuple(axle["pos"]), (0, float(axle.get("sgn", 1)), 0)),
            ("dart_auger_L", "dart_pod_L", "rev", (0, 0, 0), tuple(JM["augers"]["L"]["axis"])),
            ("dart_auger_R", "dart_pod_R", "rev", (0, 0, 0), tuple(JM["augers"]["R"]["axis"])),
        ]
        spin = {"drill_leg_L_auger": "dart_auger_L", "drill_leg_L_shaft": "dart_auger_L", "drill_leg_L_nut": "dart_auger_L",
                "drill_leg_R_auger": "dart_auger_R", "drill_leg_R_shaft": "dart_auger_R", "drill_leg_R_nut": "dart_auger_R"}
        jmap = {"righting_leg": "dart_leg", "drill_leg_L": "dart_pod_L", "drill_leg_R": "dart_pod_R",
                "coupler_L": "dart_axle", "coupler_R": "dart_axle", "deploy_shaft": "dart_axle"}
        self.assign = {}
        for n, p in self.PP.items():
            if n in spin:
                self.assign[n] = (spin[n], T(p["pos"]))            # the auger axis passes through the pod pivot
                continue
            M, q = np.eye(4), p
            grp = "dart_root"
            while True:
                if q["name"] in jmap:
                    grp = jmap[q["name"]]
                    break
                M = T(q["pos"]) @ M
                if not q.get("parent"):
                    break
                q = self.PP[q["parent"]]
            self.assign[n] = (grp, M)
        self.cloud = DM.dart_cloud(J, step=4) * 1000.0             # folded surface points (dart frame, mm)
        self.cloud_coarse = self.cloud[::7]

    def meshes(self):
        out = {}
        for n in self.PP:
            z = np.load(os.path.join(DART_OUT, n + ".npz"))
            out["dart_" + n] = encode_mesh(np.asarray(z["v"], float), np.asarray(z["f"], np.int64))
        return out


# ============================================================================================== motor moves
def motor_move(t0, w0, dw, speed_fn, tau=SPIN_UP, dt=0.002):
    """wiper from w0 by dw degrees (sign = direction) starting at t0: speed_fn(progress deg) -> steady speed (deg/s),
    first-order spin-up, braked stop. Returns (t_end, times, angles)."""
    sgn = 1.0 if dw >= 0 else -1.0
    tot = abs(dw)
    ts, ws = [t0], [w0]
    a, om, t = 0.0, 0.0, t0
    while a < tot - 1e-9:
        om += (speed_fn(a) - om) * min(1.0, dt / tau)
        a = min(tot, a + max(om, 1.0) * dt)
        t += dt
        ts.append(t)
        ws.append(w0 + sgn * a)
    return t, ts, ws


def wiper_speed(duty, torque):
    return max(5.0, WIPER_FREE * (duty - torque / WIPER_STALL))


# ============================================================================================== the mission
class Mission:
    def __init__(self, B: Base, D: Dart, say=print):
        self.B, self.D, self.say = B, D, say
        self.motion = json.load(open(os.path.join(MOTION, "motion.json")))      # the D50 stroke shape only
        lp = os.path.join(BASE, "out", "system", "landing", os.environ.get("SYSTEM_PICK", "pick_d51.json"))
        if not os.path.exists(lp):
            raise SystemExit("no D51 landing pick: run python -m tools.system_landing --node-path <rapier dir> first")
        self.pick = json.load(open(lp))
        self.search = json.load(open(os.path.join(ROOT, self.pick["search"])))
        self.sim = DM.SimTrace(os.path.join(ROOT, self.pick["sim"]))
        fr = np.array(self.pick["rows"], float)
        self.f_t, self.f_cg, self.f_th, self.f_psi = fr[:, 0], fr[:, 1:4], fr[:, 4], fr[:, 5]
        self.f_cgd = np.array(self.pick["cg_d"], float)
        self.t_fl = float(self.pick["t_flight"])
        self.v0 = float(self.pick["inputs"]["v0"])
        self.slide_m = float(self.pick["slide_m"])
        self.SMAP = DM.SimMap(0.0, np.zeros(3))
        self.B2W = np.array(self.motion["base_to_world"], float)
        self.events = {}
        self.phases = []
        self.wt, self.ww = [0.0], [0.0]           # wiper track (time, deg)
        self.set_rover([(0.0, 0.0)])              # (time, dx mm)
        self.line_events = []
        self._prep_motion()

    # ---- frames: motion world (m, ground z 0) <-> base frame (mm)
    def w2b(self, p):
        return (np.asarray(p, float) - self.B2W[:3, 3]) * 1000.0

    def b2w(self, p):
        return np.asarray(p, float) / 1000.0 + self.B2W[:3, 3]

    def _prep_motion(self):
        mo = self.motion
        ev = {e["name"]: e["real_time"] for e in mo["events"]}
        self.m_fire = ev["fire"]
        cut = mo["cut"]

        def rt(f):
            f = np.asarray(f, float)
            return np.where(f < cut["frame"], f / mo["fps"], cut["real_time_after"] + (f - cut["frame"]) / mo["fps"])
        # the carriage stroke of the D50 shot (same springs, carriage, release table): travel vs time from the release
        oc = mo["objects"]["base:launch_carriage"]
        tc = rt(oc["frames"])
        pc = (np.array(oc["loc"]) - self.B2W[:3, 3]) * 1000.0
        a = math.radians(mo["dart"]["launch_inputs"]["rail_deg"])
        u = pc[:, 0] * math.cos(a) + pc[:, 2] * math.sin(a)
        trav = self.B.n["u_c_home"] - u                       # the part's place is at u_c_home at travel 0
        m = (tc >= self.m_fire - 0.002) & (tc <= self.m_fire + 0.25)
        self.stroke_t = tc[m] - self.m_fire
        self.stroke_x = trav[m]
        self.stroke_x[0] = self.B.travel_for_gear(self.B.theta_rel)
        k = int(np.argmax(self.stroke_x <= 0.0))
        x0, x1 = self.stroke_x[k - 1], self.stroke_x[k]
        t50 = float(self.stroke_t[k - 1] + (self.stroke_t[k] - self.stroke_t[k - 1]) * x0 / (x0 - x1))
        t51 = None
        try:
            t51 = json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))["launch_accel"]["t_stroke_ms"] / 1000.0
        except Exception:
            pass
        self.t_stroke50 = t50
        self.t_stroke = t51 or t50
        self.stroke_t = self.stroke_t * (self.t_stroke / t50)     # same travel shape, the D51 springs' stroke time
        sm = self.sim.summary
        self.sim_ph = {p["p"]: p["t"] for p in sm["phases"]}
        self.sim_rightT = sm["rightT"]
        st = self.sim.t
        dL, dR, aL, aR = (self.sim.col(c) for c in ("drillL", "drillR", "anchorL", "anchorR"))
        run = ((dL > 0.5) & (aL < 0.5)) | ((dR > 0.5) & (aR < 0.5))
        self.sim_drill0 = float(st[run][0])
        w_dr = DRILL_RPM * 6.0
        spin = np.zeros_like(st)
        om = 0.0
        for i in range(1, len(st)):
            dt = st[i] - st[i - 1]
            om += np.clip((w_dr if run[i] else 0.0) - om, -w_dr * dt / 0.15, w_dr * dt / 0.15)
            spin[i] = spin[i - 1] + om * dt
        self.sim_spin = spin
        Tc = self.sim.col("T")
        self.sim_T = Tc
        k40 = int(np.argmax(Tc >= self.B.tow_limit))
        self.sim_t40 = float(st[k40])
        self.sim_tow0 = float(self.sim_ph["tow"])
        # first contact after the handover (lowest point of the folded dart <= 2 mm)
        tcon = None
        for i in np.where(st <= 0.6)[0]:
            p_, q_, *_ = self.sim.at(float(st[i]))
            rp, R = self.SMAP.root(p_, q_, self.sim.cgX)
            if float((self.D.cloud / 1000.0 @ R.T + rp)[:, 2].min()) <= 0.002:
                tcon = float(st[i])
                break
        self.sim_contact = tcon if tcon is not None else 0.0

    def flight_pose(self, tf):
        """the D51 pick's flight at flight time tf (0 = the CG passes the lip roller): (CG world m, R)"""
        cg = np.array([np.interp(tf, self.f_t, self.f_cg[:, j]) for j in range(3)])
        th, psi = float(np.interp(tf, self.f_t, self.f_th)), float(np.interp(tf, self.f_t, self.f_psi))
        return cg, DM.R_flight(th, 0.0, psi)

    def sim_pose(self, ts):
        p_, q_, leg, pl, pr, i = self.sim.at(ts)
        rp, R = self.SMAP.root(p_, q_, self.sim.cgX)
        k = self.D.JM
        spin = float(np.interp(ts, self.sim.t, self.sim_spin))
        return dict(p=rp, R=R, leg=max(0.0, k["k_leg"] * leg), podL=max(0.0, k["k_pod"] * pl), podR=max(0.0, k["k_pod"] * pr),
                    augL=k["augers"]["L"]["drill_in_sign"] * spin, augR=k["augers"]["R"]["drill_in_sign"] * spin,
                    T=float(np.interp(ts, self.sim.t, self.sim_T)))

    # ---- wiper track
    def add_move(self, dw, speed_fn, t0=None):
        t0 = self.wt[-1] if t0 is None else t0
        if t0 > self.wt[-1] + 1e-9:
            self.wt.append(t0)
            self.ww.append(self.ww[-1])
        t1, ts, ws = motor_move(t0, self.ww[-1], dw, speed_fn)
        self.wt += ts[1:]
        self.ww += ws[1:]
        return t1

    def hold(self, t1):
        if t1 > self.wt[-1]:
            self.wt.append(t1)
            self.ww.append(self.ww[-1])

    def wiper(self, t):
        return float(np.interp(t, self.wt, self.ww))

    def set_rover(self, pts):
        self.rover = list(pts)
        self._rov = (np.array([r[0] for r in pts], float), np.array([r[1] for r in pts], float))

    def cock_cycle(self, t, names):
        """the interleaved cock and take-up of the D51 TIMELINE (spec/params.py): each FORWARD step draws the carriage at full
        duty against the springs (sprag #1 drives the big gear, after the collar screws out of the drum and the sleeve's play), each BACKWARD
        step first screws the winch collar into the drum's dogs and then winds the slack that step made (the backstop holds the
        cock); a step lasts at least its TIMELINE duration (the reversal gaps). A TIMELINE with one cock and one take-up
        entry gives the plain cock then take-up."""
        B = self.B
        tl = list(B.P.TIMELINE)
        i0 = next(i for i, x in enumerate(tl) if x[0] == names[0])
        prev_w = float(tl[i0 - 1][3].get("wiper_deg", 0.0)) if i0 > 0 and len(tl[i0 - 1]) > 3 and tl[i0 - 1][3] else 0.0
        steps = []
        for x in tl[i0:]:
            if x[0] not in names:
                break
            steps.append(x)
        st = B.d51.get("cock_steps", {}) or {}
        duty_w = float(st.get("wind_duty", 0.3))
        tq_cs = B.cock_torque_cs
        fwd = 0.0
        last_fwd_end, n_f, n_b, w_f, w_b = t, 0, 0, 0.0, 0.0
        for x in steps:
            name, dur, tg = x[0], float(x[1]), x[3] or {}
            dw = float(tg.get("wiper_deg", prev_w)) - prev_w
            prev_w = float(tg.get("wiper_deg", prev_w))
            t0 = t
            if dw > 0:
                f0 = fwd
                self.add_move(dw, lambda a, f0=f0: wiper_speed(1.0, tq_cs * (0.42 + 0.58 * min(1.0, (f0 + a) / B.cock_stop))), t0=t0)
                fwd += dw
                n_f += 1
                w_f += dw
            elif dw < 0:
                self.add_move(dw, lambda a: wiper_speed(duty_w, 0.3), t0=t0)
                n_b += 1
                w_b += -dw
            t = max(self.wt[-1], t0 + dur)
            self.hold(t)
            if dw > 0:
                last_fwd_end = self.wt[-1] if self.wt[-1] < t else t
        mm = st.get("mm_per_deg", 0.567)
        n_c = max(1, sum(1 for x in steps if x[0] in ("cock", "re_cock")))   # one cock entry per step (4 entries a step)
        if n_f > 1:
            text = (f"{n_c} interleaved steps (D51 TIMELINE, D52 winch): wiper FORWARD about {w_f / n_c:.0f} deg: the first "
                    f"{PIN_TRAVEL:.0f} deg screw the winch collar out of the drum's dogs, the sleeve's play ends at {PLAY_DEG:g}, then "
                    f"the carriage draws about {(w_f / n_c - PLAY_DEG) * mm:.0f} mm and that much line goes slack between the drum and "
                    f"the yoke post; then BACKWARD about {w_b / n_c:.0f} deg: the first {PIN_TRAVEL:.0f} deg screw the collar "
                    f"back in, the rest winds the slack (stops at 3 N); the backstop holds the cock. Cock stop at {B.cock_stop:.0f} "
                    f"deg of drive, {B.cock_frac * B.n['stroke']:.0f} mm drawn.")
        else:
            text = " ".join(x[2] for x in steps)
        return t, dict(n_fwd=n_f, n_back=n_b, fwd_deg=w_f, back_deg=w_b, last_fwd_end=last_fwd_end, text=text, t1=t)

    def phase(self, name, t0, t1, text):
        self.phases.append(dict(name=name, t0=round(t0, 4), t1=round(t1, 4), text=text))

    # ---- build the schedule up to the anchor (fixed by the physics), the rest after the line has been simulated
    def build_front(self):
        B, ev = self.B, self.events
        tl_text = {p["name"]: p["text"] for p in B.tl}
        t = 2.0
        self.hold(t)
        self.phase("load", 0.0, t, tl_text.get("load", ""))
        cs = B.cock_stop
        self.L0 = float(np.linalg.norm(B.pusher(0.0) - B.eye())) / 1000.0 + float(np.linalg.norm(self.D.knot - np.array([float(self.D.P["L"]), *self.D.knot[1:]]))) / 1000.0
        ev["cock0"] = t
        t, info = self.cock_cycle(t, ("unclutch", "cock", "clutch_in", "take_up"))
        ev["cocked"], ev["takeup1"] = info["last_fwd_end"], t
        self.cycle1 = info
        self.phase("cock_take_up", ev["cock0"], t, info["text"])
        t += 0.6
        self.hold(t)
        # fire (D52, three stages): FORWARD through the play (the collar screws out) and on to the plateau middle; BACKWARD
        # at full draw (the collar in, the drum winds the slack); FORWARD through the play (the collar out, the line stays
        # taut on the drag pad) and on to the release (431.9) and the rest (553.8)
        ev["fire0"] = t
        w_f0 = self.ww[-1]
        st_ = B.d51.get("cock_steps", {}) or {}
        fs = float(B.d51["shot"].get("fire_stop_deg", cs))
        full = float(B.d51["shot"].get("full_draw_deg", fs))
        tq_cs = B.cock_torque_cs
        self.add_move(PLAY_DEG + (fs - cs), lambda a: wiper_speed(1.0, 0.3 if a < PLAY_DEG else tq_cs * 1.05))
        t = self.wt[-1] + 0.3
        self.hold(t)
        slack_f = (full - cs) * float(st_.get("mm_per_deg", 0.567))
        wb = PIN_TRAVEL + float(st_.get("wind_margin_deg", 3.0)) + slack_f / (B.line_per_wiper_deg(0.0) * 1000.0)
        self.add_move(-wb, lambda a: wiper_speed(float(st_.get("wind_duty", 0.6)), 0.3), t0=t)
        t = self.wt[-1] + 0.3
        self.hold(t)
        ev["fire3"] = t
        w_f3 = self.ww[-1]
        i0 = len(self.ww) - 1
        to_rel = PLAY_DEG + (B.release_deg - fs)
        t_end = self.add_move(PLAY_DEG + (B.rest_deg - fs), lambda a: wiper_speed(1.0, 0.3 if a < PLAY_DEG else (3.0 if a < to_rel else 0.6)), t0=t)
        seg_w, seg_t = np.array(self.ww[i0:]), np.array(self.wt[i0:])
        ev["release"] = float(np.interp(w_f3 + to_rel, seg_w, seg_t))
        ev["fire_end"] = t_end
        self.w_fire0 = w_f0
        # the dart: on the D51 carriage through the stroke, then the motion's flight (blended into the physics path),
        # then the sim from the handover
        tR = ev["release"]
        ev["home"] = tR + self.t_stroke
        ev["sep"] = ev["home"] + self.slide_m / self.v0
        ev["hand"] = ev["sep"] + self.t_fl
        ev["impact"] = ev["hand"] + self.sim_contact
        ev["righting0"] = ev["hand"] + self.sim_ph["righting"]
        ev["righted"] = ev["hand"] + self.sim_rightT
        ev["deploy0"] = ev["hand"] + self.sim_ph["anchor"]
        ev["drills0"] = ev["hand"] + self.sim_drill0
        ev["anchored"] = ev["hand"] + self.sim_tow0
        self.phase("fire", ev["fire0"], ev["sep"], "FIRE in three stages (D52): forward to the plateau, a take-up at full draw, "
                   f"forward through the play to the release, so the line is taut and the free drum spins up with the dart. "
                   f"Release {ev['release'] - ev['fire0']:.2f} s after the fire starts, carriage home {self.t_stroke * 1000:.0f} ms "
                   "later (the shot trace), the dart leaves the cradle.")
        li = self.pick["inputs"]
        self.phase("flight", ev["sep"], ev["impact"], f"Free flight from the D51 rail at {li['v0']} m/s, 34 deg, with the tip-off "
                   f"({li['q0']:+.2f} rad/s, {li['dth']:+.1f} deg) and {li['wind_y']:+.2f} m/s cross-wind (render/motion Flight3D: "
                   "kedge/flight34 strip aero in 3D); the free winch drum pays out against its drag pad (about 0.5 N) and the line runs "
                   "over the lip roller once the dart is below the axis.")
        self.phase("landing", ev["impact"], ev["righting0"], "Impact nose first, bounce and roll (landing sim, loam, started from the "
                   "flight's end state). The drag pad stops the drum within about 0.2 s; it throws about 0.6 m of loose line in "
                   "front of the rail (base/physics d51).")
        mv = self.sim.summary["moves"]
        if mv and mv[0]["move"].startswith("leg"):
            rtxt = "The dart lies inverted; the righting leg swings over the nose and flips it belly down, then folds back (landing sim)."
        elif mv:
            side = {"L": "left", "R": "right"}.get(mv[0]["move"].split(":")[-1], "")
            rtxt = (f"The dart settles on its flank (tilt {mv[0]['tilt']:.0f} deg); the firmware rolls it upright with the {side} pod "
                    f"({mv[0]['move']}), the righting leg stays folded (landing sim). At the D51 launch the dart never landed inverted "
                    f"in the search batch (NOTES.md), so the leg is not needed here.")
        else:
            rtxt = "The dart comes to rest belly down; nothing to right (landing sim)."
        self.phase("righting", ev["righting0"], ev["deploy0"], rtxt)
        self.phase("anchor", ev["deploy0"], ev["anchored"], "Pods swing down on the flanks (one deploy worm), the drills spin "
                   "in counter-rotating (left-hand left, right-hand right) until both anchors are set about 41 and 44 mm deep.")
        return t_end

    # ---- dart pose (front part: carriage, flight, sim)
    def dart_front(self, t):
        ev = self.events
        if t < ev["home"]:
            return dict(mode="carriage")
        if t < ev["sep"]:
            # sliding out of the cradle on the D51 rail at the muzzle speed: no rotation while the tail is in the cradle
            p = self.p_home + self.u_rail * self.v_slide * (t - ev["home"]) * 1000.0
            return dict(mode="flight", p=p, R=self.R_home.copy(), leg=0.0, podL=0.0, podR=0.0, augL=0.0, augR=0.0, T=self.B.peel)
        if t < ev["hand"]:
            tf = t - ev["sep"]
            cg, R = self.flight_pose(tf)
            s_rot = smooth(tf / 0.15)                            # the tip-off attitude comes in as the tail leaves the carriage
            R = DM.q2R(DM.slerp(DM.R2q(self.R_home), DM.R2q(R), s_rot))
            p = self.w2b(cg - R @ self.f_cgd)
            return dict(mode="flight", p=p, R=R, leg=0.0, podL=0.0, podR=0.0, augL=0.0, augR=0.0, T=self.B.peel)
        ts = t - ev["hand"]
        d = self.sim_pose(min(ts, self.sim_tow0))
        d["p"] = self.w2b(d["p"])
        d["mode"] = "sim"
        d["T"] = self.B.peel if ts < self.sim_ph["righting"] else 0.0     # peels while the dart pulls, then slack
        return d

    def set_blend(self, Wd_home):
        """the D51 seat at the end of the stroke; the dart slides from it at the muzzle speed to the separation, where
        the D51 pick's flight starts (same seat: tools.system_landing launches from it)"""
        ev = self.events
        self.p_home, self.R_home = Wd_home[:3, 3].copy(), Wd_home[:3, :3].copy()
        self.u_rail = self.B.W[:3, 0].copy()
        self.v_slide = self.v0
        p51 = self.p_home + self.u_rail * self.v_slide * (ev["sep"] - ev["home"]) * 1000.0
        cg0, R0 = self.flight_pose(0.0)
        self.sep_gap_mm = float(np.linalg.norm(self.w2b(cg0 - self.R_home @ self.f_cgd) - p51))
        self.tipoff_deg = math.degrees(math.acos(min(1.0, (np.trace(self.R_home @ R0.T) - 1) / 2)))


# ============================================================================================== main build
def build(out, rebuild=False, dt=0.05, say=print):
    t_start = time.time()
    B = Base(out, rebuild, say)
    D = Dart()
    M = Mission(B, D, say)
    ev = M.events
    say(f"stroke {M.t_stroke * 1000:.1f} ms (D50 trace {M.t_stroke50 * 1000:.1f} ms scaled); sim contact {M.sim_contact:.3f} s, "
        f"tow 40 N at sim {M.sim_t40:.2f} s")
    M.build_front()

    def base_S(t, travel=None, gdeg=None, pin=None, line_out=0.0, drum=None):
        w = M.wiper(t)
        cl = pin if pin is not None else 1.0
        S = dict(phase="", wiper_deg=w, sleeve_deg=w, cock=0.0, fired=0, pin_out=cl, clutch=cl,
                 line_out_m=line_out, dart_flight=0.0, dart_return=0.0, aim_deg=B.pitch,
                 launch_travel=travel, launch_gear_deg=gdeg)
        if drum is not None:
            S["winch_deg"] = drum
        return S

    # ---------------- gear and carriage from the wiper: sprag #1 locks on every forward degree, the backstop holds the gear
    # in every backward run, so the big gear follows the CUMULATIVE forward wiper angle of the cycle (interleaved steps)
    def update_cf():
        w = np.asarray(M.ww, float)
        dw = np.diff(w, prepend=w[0])
        fwd = np.zeros(len(dw))                                   # D52: forward sleeve motion (the hex ring's play first)
        rel = 0.0
        for k_, d_ in enumerate(dw):
            if d_ > 0:
                pl = min(d_, PLAY_DEG - rel)
                rel += pl
                fwd[k_] = d_ - pl
            else:
                rel = max(0.0, rel + d_)
        tt = np.asarray(M.wt, float)
        cf = np.cumsum(fwd)
        r0 = ev.get("recock0")
        if r0 is not None:
            k = int(np.searchsorted(tt, r0))
            cf[k:] -= cf[k - 1] if k > 0 else 0.0
        M.cf_t, M.cf = tt, cf
    M.update_cf = update_cf
    update_cf()

    def cfwd(t):
        return float(np.interp(t, M.cf_t, M.cf))

    def gear_travel(t):
        if t < ev["cock0"]:
            return 0.0, 0.0
        if t < ev["release"]:
            g = -cfwd(t) / B.ratio
            return g, B.travel_for_gear(g)
        if t <= ev["fire_end"]:
            g = -cfwd(t) / B.ratio
            x = float(np.interp(t - ev["release"], M.stroke_t, M.stroke_x))
            return max(g, -360.0), x
        if ev.get("recock0") is not None and t >= ev["recock0"]:
            g = -360.0 - cfwd(t) / B.ratio
            return g, B.travel_for_gear(g + 360.0)
        x = float(np.interp(t - ev["release"], M.stroke_t, M.stroke_x)) if t - ev["release"] < M.stroke_t[-1] else 0.0
        return -360.0, x

    # pin: in after 22.4 forward wiper deg, out after 22.4 backward (drag disc slot), from the load state (out)
    def pin_track():
        pins, pin = [1.0], 1.0
        for i in range(1, len(M.ww)):
            pin = min(1.0, max(0.0, pin - (M.ww[i] - M.ww[i - 1]) / PIN_TRAVEL))
            pins.append(pin)
        return np.array(pins)

    M.set_rover([(0.0, 0.0)])
    attach(M, B, D, gear_travel, base_S)
    # the D51 carriage dart pose at the end of the stroke (travel 0) for the flight blend
    S_home = base_S(ev["home"], travel=0.0, gdeg=-300.0)
    JW = B.joint_world(S_home)
    Wd_home = JW["launch_dart_rot"] @ B.dart_place
    M.set_blend(Wd_home)
    say(f"D51 pick: slide {M.slide_m:.3f} m at {M.v0} m/s, flight {M.t_fl:.3f} s; slide end vs flight start {M.sep_gap_mm:.2f} mm, "
        f"tip-off {M.tipoff_deg:.2f} deg (let in over 0.15 s)")

    # ---------------- the line: rope from the end of the stroke, payout by the peel, through the anchor phase
    t_tow0 = ev["anchored"] + LANDED_DELAY
    ev["tow0"] = t_tow0
    knot_d = D.knot
    line = LineSim(M, B, D)
    line.run_front(t_tow0)
    slack0 = line.slack_at_end
    say(f"line at the tow start: free {line.L_free:.3f} m over {line.d_end:.3f} m: slack {slack0 * 1000:.0f} mm")

    # ---------------- tow: take-up (the line lifts off the ground), tension ramp (sim), the rover winches itself
    # toward the anchor at the 40 N tow limit until the tow cap (1.6 m), hold
    st = M.sim.t
    ts_ramp = st[(st >= M.sim_tow0) & (st <= M.sim_t40)]
    exit0 = line.exit_w                                          # world m, rover still at 0
    knot_ramp = []
    for ts in ts_ramp:
        d = M.sim_pose(ts)
        knot_ramp.append(d["p"] + d["R"] @ (knot_d / 1000.0))
    knot_ramp = np.array(knot_ramp)
    dist = np.linalg.norm(knot_ramp - exit0, axis=1)
    Tn = np.interp(ts_ramp, st, M.sim_T)
    take = (Tn - Tn[0]) * dist / EA_LINE + (dist[0] - dist)          # m of line taken in over the ramp
    lo = line.line_out()

    def v_line(torque, duty=1.0, line_out=lo):
        return wiper_speed(duty, torque) * B.line_per_wiper_deg(line_out)

    tq40 = B.tow_limit / (B.d51["tension"]["k_n_per_a"]) * 0.909      # wiper N m at the limit (11.7 N/A, 0.909 N m/A)
    t = t_tow0
    w_take = slack0 / B.line_per_wiper_deg(lo)
    M.add_move(-w_take, lambda a: wiper_speed(1.0, 0.2), t0=t)
    t = M.wt[-1]
    ev["taut"] = t
    t_take = t - t_tow0
    ramp_t = [t]
    for i in range(1, len(ts_ramp)):
        dT = 0.5 * (Tn[i] + Tn[i - 1])
        dd = max(0.0, take[i] - take[i - 1])
        ramp_t.append(ramp_t[-1] + dd / v_line(dT / B.tow_limit * tq40))
    ramp_t = np.array(ramp_t)
    M.ramp_t, M.ramp_ts = ramp_t, ts_ramp
    w0 = M.ww[-1]
    for tt, tk in zip(ramp_t[1:], take[1:]):
        M.wt.append(float(tt))
        M.ww.append(w0 - tk / B.line_per_wiper_deg(lo))
    t = float(ramp_t[-1])
    ev["tension40"] = t
    # rover: knot horizontal distance to the lip roller down to the tow cap
    d40 = M.sim_pose(M.sim_t40)
    knot40 = M.w2b(d40["p"] + d40["R"] @ (knot_d / 1000.0))
    roller_b = B.rail(*B.roller_c(0.0))
    dx_total = (knot40[0] - roller_b[0]) - B.tow_cap_m * 1000.0
    v40 = v_line(tq40)
    ev["rover0"] = t
    nstep = int(math.ceil(dx_total / 1000.0 / v40 / 0.01))
    dxs, tt_, x_, L_ = [], t, 0.0, lo
    rov = [(t, 0.0)]
    w = M.ww[-1]
    for k in range(nstep):
        v = v_line(tq40, line_out=L_)
        step = min(v * 0.01, dx_total / 1000.0 - x_)
        x_ += step
        L_ -= step
        w -= step / B.line_per_wiper_deg(L_)
        tt_ += step / v if v > 0 else 0.01
        rov.append((tt_, x_ * 1000.0))
        M.wt.append(tt_)
        M.ww.append(w)
        if x_ >= dx_total / 1000.0 - 1e-9:
            break
    M.set_rover([(0.0, 0.0)] + rov)
    M.line_out_at_tow1 = lo - slack0 - float(take[-1]) - dx_total / 1000.0
    t = tt_
    ev["rover1"] = t
    t += 2.0
    M.hold(t)
    ev["tow1"] = t
    M.phase("tow", t_tow0, t, f"Wiper BACKWARD (pin out): the line comes off the ground and goes taut ({slack0 * 1000:.0f} mm of slack, "
            f"{t_take:.1f} s), the tension builds to the {B.tow_limit:.0f} N tow limit in {ramp_t[-1] - ramp_t[0]:.2f} s (line stretch + "
            f"the dart pitching nose up about its tail edge: landing sim), then the rover winches itself toward the anchor at "
            f"{v40:.3f} m/s until the dart is {B.tow_cap_m:.1f} m off the lip roller (tow cap at 40 N), and holds (the worm).")

    # ---------------- release, reel in, approach, re-cock (kinematic dart)
    M.dart_back = DartBack(M, B, D, knot40, roller_b)
    t = M.dart_back.build(t, v_line)
    ev["seated"] = t
    t += 1.0
    M.hold(t)
    ev["recock0"] = t
    names = ("re_unclutch", "re_cock", "re_clutch_in", "re_take_up")
    t, info = M.cock_cycle(t, names)
    ev["recocked"] = t
    M.phase("re_cock", ev["recock0"], t + 1.0, "The next cock with the dart seated: " + info["text"])
    t_end = t + 1.0
    M.hold(t_end)
    ev["end"] = t_end
    update_cf()
    pins = pin_track()
    M.pins = pins
    # line slack between the eye and the pusher: carriage draw since the cycle start less the line wound with the pin out
    # (a take-up winds until the line is taut, 3 N, so the slack never goes below 0)
    tt, ww = np.asarray(M.wt, float), np.asarray(M.ww, float)
    slack = np.zeros(len(tt))
    wound, drawn0, cyc = 0.0, 0.0, None
    lpd = B.line_per_wiper_deg(M.L0) * 1000.0
    for i in range(1, len(tt)):
        t_ = tt[i]
        in1 = ev["cock0"] <= t_ < ev["release"]
        in2 = t_ >= ev["recock0"]
        if not (in1 or in2):
            wound = 0.0
            continue
        c_ = 1 if in1 else 2
        if c_ != cyc:
            cyc, wound = c_, 0.0
        drawn = gear_travel(t_)[1]
        dw = ww[i] - ww[i - 1]
        if dw < 0 and pins[i - 1] >= 1.0 - 1e-9:
            wound = min(drawn, wound - dw * lpd)
        slack[i] = max(0.0, drawn - wound)
    M.slack_mm = slack

    # ---------------- the rest of the line
    line.run_back(t_end)

    # ---------------- samples: fine where things move fast
    ts = set(np.round(np.arange(0.0, t_end + 1e-9, dt), 4))
    for a_, b_ in ((ev["deploy0"] + 0.5, ev["anchored"] - 0.2), (ev["rover0"] + 0.5, ev["rover1"] - 0.2)):
        ts = set(x for x in ts if not (a_ < x < b_)) | set(np.round(np.arange(a_, b_, 0.1), 4))
    for a, b, h in ((ev["release"] - 0.02, ev["sep"] + 0.06, 0.002), (ev["sep"], ev["impact"], 1 / 120),
                    (ev["impact"] - 0.02, ev["righting0"] + 0.3, 0.004), (ev["righting0"], ev["deploy0"], 1 / 60),
                    (ev["fire0"] - 0.05, ev["fire_end"] + 0.05, 0.01), (ev["taut"] - 0.2, ev["tension40"] + 0.2, 0.01),
                    (ev["cock0"], ev["takeup1"], 1 / 25), (ev["recock0"], ev["recocked"], 1 / 25)):
        ts |= set(np.round(np.arange(a, b, h), 4))
    for k_, v_ in ev.items():
        ts.add(round(float(v_), 4))
    for p in M.phases:
        ts.add(p["t0"])
        ts.add(round(max(0.0, p["t0"] - 1e-3), 4))
    ts = np.array(sorted(x for x in ts if 0.0 <= x <= t_end))
    say(f"{len(ts)} samples over {t_end:.1f} s")
    return M, B, D, line, ts, gear_travel, base_S


# ============================================================================================== the line over time
class LineSim:
    """Tether from the eye out: base part (eye -> pusher hole -> lip roller) from the base geometry, free part a
    render/motion rope (gravity, drag, ground) from the end of the stroke until it is taut in the tow, then straight
    (parabola sag at the line tension) until the dart is back. Line conserved: it pays out only by the peel (the dart
    pulling at 0.8 N; no overrun, the spool does not turn) and goes in only by the reel."""

    def __init__(self, M, B, D):
        self.M, self.B, self.D = M, B, D
        self.rope = None
        self.L_free = 0.0
        self.samples = {}           # time -> (free points world m)
        self.rt, self.rpts, self.rL, self.rexit, self.rwrap, self.rtot = [], [], [], [], [], []
        self.exit_w = None

    def knot_w(self, t):
        d = self.M.dart_state(t)
        return self.M.b2w(d["knot"])

    def exit_at(self, t, toward_w):
        """exit point (world m) and the base path length (eye -> exit, m) for the dart free"""
        B, M = self.B, self.M
        dx = M.rover_dx(t)
        travel = M.travel_at(t)
        q = M.w2b(toward_w)
        arc, wrapped = B.exit_path(travel, q, dx)
        off = np.array([dx, 0.0, 0.0])
        pts = [B.eye() + off, B.pusher(travel) + off] + arc
        bl = float(np.sum(np.linalg.norm(np.diff(np.array(pts), axis=0), axis=1))) / 1000.0
        return M.b2w(pts[-1]), bl, wrapped

    def run_front(self, t_end):
        M = self.M
        ev = M.events
        t = ev["home"]
        kn = self.knot_w(t)
        ex, bl, _ = self.exit_at(t, kn)
        self.rope = Rope(kn, ex)
        self.L_free = self.rope.L
        self.bl = bl
        self.total = bl + self.L_free
        self._record(t, ex, False)
        while t < t_end - 1e-9:
            h = 0.001 if t < ev["impact"] + 1.5 else (0.002 if t < ev["righting0"] + 2.0 else 0.005)
            t = min(t_end, t + h)
            kn = self.knot_w(t)
            toward = self.rope.x[-2] if self.rope.n() > 2 else kn
            ex, bl, wr = self.exit_at(t, toward)
            d = float(np.linalg.norm(kn - ex))
            L = self.total - bl
            need = d + line_slack(d, self.B.peel, W_LINE + (W_DRAG_FLIGHT if t < ev["impact"] else 0.0))
            if L < need:                                        # the dart pulls: the line peels at 0.8 N
                L = need
            self.total = bl + L
            self.L_free, self.bl = L, bl
            self.rope.step(h, kn, ex, L, iters=6)
            self._record(t, ex, wr)
        self.exit_w = ex
        self.d_end = float(np.linalg.norm(kn - ex))
        self.slack_at_end = max(0.0, self.L_free - (self.d_end + line_slack(self.d_end, T_TAUT)))

    def run_back(self, t_end):
        """the tow take-up: the free length reeled in at the line speed until the line is taut (5 N); after that the
        line is drawn straight"""
        M = self.M
        ev = M.events
        t, t0, t1 = ev["tow0"], ev["tow0"], ev["taut"]
        L0 = self.L_free
        while t < t1 - 1e-9:
            h = 0.005
            t = min(t1, t + h)
            kn = self.knot_w(t)
            toward = self.rope.x[-2] if self.rope.n() > 2 else kn
            ex, bl, wr = self.exit_at(t, toward)
            d = float(np.linalg.norm(kn - ex))
            u = (t - t0) / max(1e-6, t1 - t0)
            L = max(d + line_slack(d, T_TAUT), (1 - u) * L0 + u * (d + line_slack(d, T_TAUT)))
            self.rope.step(h, kn, ex, L, iters=8)
            self.L_free = L
            self._record(t, ex, wr)
        self.t_rope_end = t

    def _record(self, t, ex, wrapped):
        self.rt.append(t)
        self.rpts.append(self.rope.points(K_FREE))
        self.rL.append(self.L_free)
        self.rexit.append(ex)
        self.rwrap.append(wrapped)
        self.rtot.append(self.bl + self.L_free)

    def line_out(self):
        return self.total - self.M.L0

    def line_out_at(self, t):
        """line paid out beyond the load state at time t while the rope runs (0 before the shot)"""
        if not self.rt or t < self.rt[0]:
            return 0.0
        return float(np.interp(t, self.rt, self.rtot)) - self.M.L0

    def free_points(self, t):
        """free line (world m, exit -> knot) at time t from the recorded rope, or None when outside it"""
        if not self.rt or t < self.rt[0] or t > self.rt[-1]:
            return None
        i = int(np.clip(np.searchsorted(self.rt, t), 0, len(self.rt) - 1))
        return self.rpts[i], self.rL[i]


# ============================================================================================== dart after the tow
class DartBack:
    """release (drills reverse while the pods fold), reel in (dragged on the belly, tail first), approach (lifted
    tail first over the lip roller, hanging from the line, then tipped into the cradle and pulled to the pusher)."""

    def __init__(self, M, B, D, knot40, roller_b):
        self.M, self.B, self.D = M, B, D
        self.knot40 = knot40
        self.roller_b = roller_b

    def build(self, t, v_line):
        M, B, D = self.M, self.B, self.D
        ev = M.events
        sim = M.sim
        d40 = M.sim_pose(M.sim_t40)
        d0 = M.sim_pose(M.sim_tow0)                        # anchored, before the tension
        self.d40, self.d0 = d40, d0
        # release: drills reverse while the pods fold back to the 13 deg the drills started at (the anchor's rate), then
        # the pods fold on to 0 at the worm's free speed; the nose comes down as the anchors let go
        pod40 = 0.5 * (d40["podL"] + d40["podR"])
        rate_in = (46.9 - 13.0) / max(1e-6, (M.sim_tow0 - M.sim_drill0))
        t_unscrew = (pod40 - 13.0) / rate_in
        t_fold = 13.0 / POD_FREE_DEG_S
        self.t_rel0 = t
        self.t_rel1 = t + t_unscrew + t_fold
        self.pod40, self.t_unscrew = pod40, t_unscrew
        ev["release0"], ev["release1"] = t, self.t_rel1
        M.hold(self.t_rel1)
        M.phase("release", t, self.t_rel1, f"The base holds (worm); the dart reverses its drills and folds the pods: the drills "
                f"screw out while the pods swing back to 13 deg ({t_unscrew:.1f} s), then the pods fold to their stops "
                f"({t_fold:.1f} s); the nose comes down as the anchors let go.")
        # ground pose after the release: belly down, axis level, heading kept (tail to the base)
        R0 = d0["R"]
        th, phi, psi = DM.decompose(R0)
        self.psi0 = psi
        kn = M.w2b(d0["p"] + d0["R"] @ (D.knot / 1000.0))
        self.kn_rel = kn                                       # knot on the ground at the release (base mm)
        # reel in: the knot along the ground toward the point under the roller exit until LIFT_START from the roller
        dxr = M.rover_dx(t)
        rb = self.roller_b + np.array([dxr, 0.0, 0.0])
        self.rb = rb
        g = np.array([rb[0], rb[1], kn[2]])
        dirv = g - kn
        dirv[2] = 0.0
        dist = float(np.linalg.norm(dirv))
        e = dirv / dist
        self.e = e
        tgt_tl = (M.B.tl_targets.get("reel_in") or {}).get("line_out_m", 0.4)
        self.reel_stop = max(LIFT_START_M, float(tgt_tl))
        s_reel = dist - self.reel_stop * 1000.0
        lo = M.line_out_at_tow1
        v_reel = v_line(T_DRAG * 0.909 / B.d51["tension"]["k_n_per_a"], 1.0, lo)
        self.v_reel = v_reel
        t = self.t_rel1 + 0.5
        ev["reel0"] = t
        self.s_reel = s_reel
        t_reel = s_reel / 1000.0 / v_reel + SPIN_UP
        w_reel = s_reel / 1000.0 / B.line_per_wiper_deg(lo)
        M.add_move(-w_reel, lambda a: wiper_speed(1.0, 0.15), t0=t)
        t = M.wt[-1]
        ev["reel1"] = t
        self.t_reel = (ev["reel0"], t)
        M.phase("reel_in", ev["reel0"], t, f"Wiper BACKWARD, full duty: the dart is dragged home on its belly, tail first "
                f"({s_reel / 1000:.2f} m at {v_reel:.3f} m/s), until its tail is {self.reel_stop:.2f} m from the lip roller "
                f"(the TIMELINE's 0.4 m).")
        # approach at 30 percent: last drag to LIFT_START, the lift (nose on the ground, then hanging from the line), over
        # the roller into the cradle, slide to the pusher (SW_SEATED)
        v_app = v_line(3.0 * 0.909 / B.d51["tension"]["k_n_per_a"], 0.3, lo)
        self.v_app = v_app
        self._approach_path()
        L_app = self.app_s[-1] / 1000.0
        t += 0.3
        ev["approach0"] = t
        w_app = L_app / B.line_per_wiper_deg(lo)
        M.add_move(-w_app, lambda a: wiper_speed(0.3, 0.2), t0=t)
        t = M.wt[-1]
        self.t_app = (ev["approach0"], t)
        M.phase("approach", ev["approach0"], t, f"Wiper BACKWARD at 30 percent ({v_app:.3f} m/s): the tail lifts off the ground, "
                f"the dart hangs from the line under the lip roller, its tail goes over the roller, it tips into the cradle and "
                f"slides tail first down to the pusher until SW_SEATED ({L_app:.2f} m of line).")
        return t

    # ---- the approach path: knot positions (base mm, rover offset in) and the dart's world pitch / heading along it
    def _approach_path(self):
        B, D, M = self.B, self.D, self.M
        e = self.e
        rb = self.rb
        dxr = rb[0] - self.roller_b[0]
        off = np.array([dxr, 0.0, 0.0])
        Lk = float(D.knot[0])                                # nose tip to the knot along the axis (154.2)
        R_nose = float(D.P.get("NOSE_R0", 11.0))
        g_z = GROUND_BASE_Z
        kz = self.kn_rel[2]
        psi_t = math.atan2(-e[1], -e[0])
        self.psi_t = psi_t
        # 1. the last drag on the ground: the knot from reel_stop to LIFT_START from the roller (horizontal)
        k_start = np.array([rb[0], rb[1], kz]) - e * self.reel_stop * 1000.0
        k_end_drag = np.array([rb[0], rb[1], kz]) - e * LIFT_START_M * 1000.0
        # 2. the lift: the knot on the straight line to where the dart hangs from the roller: its body tangent to the
        # circle rho = roller + hull radius round the roller centre, on the outside where the tangent is vertical
        # (rail angle -pitch); the nose on the ground until the knot is a dart length up, then hanging
        cr = B.roller_c(0.0)
        a_h = -B.pitch
        rho = B.roller_r + float(D.P["R_OUT"])
        yk = -float(D.knot[1])                               # the knot sits 3.5 off the dart axis: keep the dart centred
        hang_tp = B.rail(cr[0] + rho * math.cos(math.radians(a_h)), yk, cr[2] + rho * math.sin(math.radians(a_h))) + off
        pts, oris = [], []
        for u in np.linspace(0, 1, 30):
            pts.append(k_start + (k_end_drag - k_start) * u)
            oris.append(("ground", 0.0, psi_t))
        # 2a. the tail rises along the line while the nose drags on the ground toward the point under the roller; the
        # dart is vertical when the knot is a dart length up, directly under where the line leaves the roller
        a_v = -B.pitch                                       # rail angle where the line leaves the roller vertically
        x_v = B.rail(cr[0] + B.rp * math.cos(math.radians(a_v)), yk, cr[2] + B.rp * math.sin(math.radians(a_v))) + off
        p1 = np.array([x_v[0], x_v[1], g_z + R_nose + Lk])
        for u in np.linspace(0, 1, 60)[1:]:
            k = k_end_drag + (p1 - k_end_drag) * u
            pts.append(k)
            h = k[2] - (g_z + R_nose)
            oris.append(("nose", -math.degrees(math.asin(min(1.0, max(0.0, h) / Lk))), psi_t))
        # 2b. hanging from the line: the knot rises (nearly) straight up under the roller; near the top the hull leans out
        # to rest against the roller front (its axis rho off the roller centre)
        for u in np.linspace(0, 1, 40)[1:]:
            pts.append(p1 + (hang_tp - p1) * u)
            oris.append(("hang", -90.0, psi_t))
        # 3. over the roller: the body stays tangent to the rho circle, tangent point beta from -pitch (hanging) to 90
        # (on top): body direction (tail -> nose) beta - 90 in the rail plane, i.e. world pitch = pitch + beta - 90; the
        # tail slides behind the tangent point by s = 0 .. (tail to CG) so the CG ends over the roller
        cg_tail = float(D.P["L"]) - float(M.sim.cgX * 1000.0)
        for u in np.linspace(0, 1, 60)[1:]:
            beta = a_h + (90.0 - a_h) * u
            tpr = np.array([cr[0] + rho * math.cos(math.radians(beta)), cr[2] + rho * math.sin(math.radians(beta))])
            dr = np.array([math.cos(math.radians(beta - 90.0)), math.sin(math.radians(beta - 90.0))])
            kr = tpr - dr * cg_tail * u
            pts.append(B.rail(kr[0], yk, kr[1]) + off)
            oris.append(("rail", B.pitch + beta - 90.0, psi_t * (1.0 - smooth(u / 0.4))))
        # 4. tipped into the cradle (belly on the cradle rings, axis 85) and slid tail first to the pusher
        seat = B.rail(B.n["u_tail_home"] + float(D.P["L"]) - D.knot[0], -D.knot[1], B.n["w_dart"] - 0.4 + D.knot[2]) + off
        k3 = pts[-1]
        n_w = B.W[:3, 2]                                     # rail w (normal to the cradle) in the base frame
        for u in np.linspace(0, 1, 60)[1:]:
            lift = 1.5 * (1.0 - smooth((u - 0.8) / 0.2))      # rides the cradle lead-in chamfer, settles at the end
            pts.append(k3 + (seat - k3) * u + n_w * lift)
            oris.append(("rail", B.pitch, 0.0))
        pts = np.array(pts)
        self.app_pts = pts
        self.app_s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        self.app_ori = oris
        self.hang_tp, self.k_end_drag, self.k_start, self.seat = hang_tp, k_end_drag, k_start, seat

    def lift_off_ground(self, p, R):
        """raise a pose so its lowest point is on the ground (never inside it)"""
        z = float((self.D.cloud_coarse @ R.T)[:, 2].min() + p[2])
        if z < GROUND_BASE_Z:
            p = p.copy()
            p[2] += GROUND_BASE_Z - z
        return p

    # ---- dart pose at time t (base mm)
    def pose(self, t):
        M, B, D = self.M, self.B, self.D
        knd = D.knot
        R_out = float(D.P["R_OUT"])
        if t < self.t_rel1 + 0.5:
            u_rel = t - self.t_rel0
            relax = smooth(u_rel / 3.0)
            R = DM.q2R(DM.slerp(DM.R2q(self.d40["R"]), DM.R2q(self.d0["R"]), relax))
            p40, p0 = M.w2b(self.d40["p"]), M.w2b(self.d0["p"])
            p = p40 + (p0 - p40) * relax
            if u_rel < self.t_unscrew:
                pod = self.pod40 - (self.pod40 - 13.0) * u_rel / self.t_unscrew
                aug = -DRILL_RPM * 6.0 * u_rel
            else:
                pod = max(0.0, 13.0 - POD_FREE_DEG_S * (u_rel - self.t_unscrew))
                aug = -DRILL_RPM * 6.0 * self.t_unscrew
            f = smooth((13.0 - min(13.0, pod)) / 13.0)        # pods folding: roll back to 0 on the round belly
            if f > 0:
                th, phi, psi = DM.decompose(R)
                R = DM.R_flight(th * (1 - f), phi * (1 - f), psi)
                p = p.copy()
                p[2] = p[2] * (1 - f) + (GROUND_BASE_Z + R_out) * f
            jL = self.d40["augL"] + D.JM["augers"]["L"]["drill_in_sign"] * aug
            jR = self.d40["augR"] + D.JM["augers"]["R"]["drill_in_sign"] * aug
            return dict(p=p, R=R, leg=0.0, podL=pod, podR=pod, augL=jL, augR=jR, T=max(T_DRAG, B.tow_limit * (1 - relax)))
        sg = (D.JM["augers"]["L"]["drill_in_sign"], D.JM["augers"]["R"]["drill_in_sign"])
        base = dict(leg=0.0, podL=0.0, podR=0.0, augL=self.d40["augL"] - sg[0] * DRILL_RPM * 6.0 * self.t_unscrew,
                    augR=self.d40["augR"] - sg[1] * DRILL_RPM * 6.0 * self.t_unscrew)
        if t < self.t_app[0]:
            r0, r1 = self.t_reel
            u = min(1.0, max(0.0, (t - r0) / max(1e-6, r1 - r0))) if t >= r0 else 0.0
            k = self.kn_rel + self.e * self.s_reel * u
            k[2] = self.kn_rel[2]
            psi = self.psi0 + (self.psi_t - self.psi0) * smooth(u / 0.3)
            R = DM.R_flight(0.0, 0.0, psi)
            p = k - R @ knd
            p[2] = GROUND_BASE_Z + R_out
            return dict(base, p=p, R=R, T=T_DRAG if r0 <= t <= r1 else 0.0)
        a0, a1 = self.t_app
        u = min(1.0, max(0.0, (t - a0) / max(1e-6, a1 - a0)))
        s = u * self.app_s[-1]
        i = int(np.clip(np.searchsorted(self.app_s, s) - 1, 0, len(self.app_s) - 2))
        f = (s - self.app_s[i]) / max(1e-9, self.app_s[i + 1] - self.app_s[i])
        k = self.app_pts[i] + (self.app_pts[i + 1] - self.app_pts[i]) * f
        kind = self.app_ori[i + 1][0]
        th = self.app_ori[i][1] + (self.app_ori[i + 1][1] - self.app_ori[i][1]) * f
        psi = self.app_ori[i][2] + (self.app_ori[i + 1][2] - self.app_ori[i][2]) * f
        R = DM.R_flight(math.radians(th), 0.0, psi)
        p = k - R @ knd
        if kind == "ground":
            p[2] = GROUND_BASE_Z + R_out
        elif kind == "nose":
            p = self.lift_off_ground(p, R)
        Tq = T_DRAG if kind == "ground" else (2.6 if kind in ("nose", "hang") else 1.5)
        return dict(base, p=p, R=R, T=Tq if u < 1.0 else 0.0)


# ============================================================================================== glue: per-time state
def attach(M, B, D, gear_travel, base_S):
    ev = M.events

    def rover_dx(t):
        return float(np.interp(t, M._rov[0], M._rov[1]))

    def travel_at(t):
        return gear_travel(t)[1]
    M.rover_dx, M.travel_at = rover_dx, travel_at
    cache = {}

    def dart_state(t):
        key = round(t, 6)
        if key in cache:
            return cache[key]
        if t < ev["home"] or (ev.get("seated") is not None and t >= ev["seated"]):
            g, x = gear_travel(t)
            S = base_S(t, travel=x, gdeg=g)
            v = B.values(S)
            JW = B.joint_world(S, v)
            Wd = JW["launch_dart_rot"] @ B.dart_place
            Wd = T((rover_dx(t), 0, 0)) @ Wd
            d = dict(mode="carriage", p=Wd[:3, 3], R=Wd[:3, :3], leg=0.0, podL=0.0, podR=0.0, augL=0.0, augR=0.0, T=0.0)
            if ev.get("seated") is not None and t >= ev["seated"]:
                d.update(M.dart_back.pose(ev["seated"] - 1e-6), p=Wd[:3, 3], R=Wd[:3, :3], T=0.0)
        elif t < ev.get("tow0", 1e9):
            d = M.dart_front(t)
        elif t < ev.get("release0", 1e9):
            if t < ev.get("taut", 1e9):
                d = M.sim_pose(M.sim_tow0)
            elif t < ev["tension40"]:
                ts = float(np.interp(t, M.ramp_t, M.ramp_ts))
                d = M.sim_pose(ts)
            else:
                d = M.sim_pose(M.sim_t40)
            d["p"] = M.w2b(d["p"])
            d["mode"] = "sim"
            if t < ev.get("taut", 1e9):
                d["T"] = 0.0
            elif t >= ev["tension40"]:
                d["T"] = B.tow_limit
        else:
            d = M.dart_back.pose(t)
            d["mode"] = "back"
        d["knot"] = d["p"] + d["R"] @ D.knot
        cache[key] = d
        return d
    M.dart_state = dart_state


# ============================================================================================== line polyline per sample
def line_points(M, B, D, line, t, S, travel, dx):
    """the tether polyline (base frame mm) at time t: reel inside (spincast.line_head), eye, eye -> pusher (a hanging
    loop while the cock slack is out), roller arc, free line to the knot. Fixed point counts (padded)."""
    ev = M.events
    off = np.array([dx, 0.0, 0.0])
    spans, eye = B.SC.line_head(B.P, S)
    head = [np.asarray(p, float) + off for p in spans[0][0]]
    eye = np.asarray(eye, float) + off
    pu = B.pusher(travel) + off
    d = M.dart_state(t)
    kn = d["knot"]
    # eye -> pusher: straight, or the hanging slack loop between the cock and the end of the take-up
    slack = float(np.interp(t, M.wt, M.slack_mm)) / 1000.0 if t < ev["release"] or t >= ev["recock0"] else 0.0
    if slack > 1e-4:                           # the slack hangs between the eye and where the line leaves the carriage (yoke post)
        xb = B.rail(B.u_exit_back - travel, B.g["y_line"], B.g["w_line"]) + off
        d_ep = float(np.linalg.norm(xb - eye)) / 1000.0
        ep = list(catenary(eye, xb, (d_ep + slack) * 1000.0, K_EP - 1)) + [pu]
    else:
        ep = [eye, pu]
    ep = pad(list(ep), K_EP)
    # pusher -> dart
    attached = d["mode"] == "carriage" or (d["mode"] == "back" and t >= M.dart_back.t_app[0] and
                                           B.to_rail(kn - off)[0] < B.roller_c(travel)[0] + 1.0)
    fr = line.free_points(t)
    if attached:
        arc, wr = B.exit_path(travel, kn, dx) if d["mode"] == "back" else ([], False)
        arc_pts = pad(arc if arc else [pu], K_ARC)
        free = [kn] * K_FREE if not arc else list(resample(np.array([arc[-1], kn]), K_FREE))
    elif fr is not None:
        pts_w, Lf = fr
        pts = [M.w2b(p) for p in pts_w]
        arc, wr = B.exit_path(travel, pts[1] if len(pts) > 1 else kn, dx)
        arc_pts = pad(arc if arc else [pu], K_ARC)
        start = arc[-1] if arc else pu
        pts[0] = start
        free = list(resample(np.array(pts), K_FREE))
    else:
        arc, wr = B.exit_path(travel, kn, dx)
        arc_pts = pad(arc if arc else [pu], K_ARC)
        start = arc[-1] if arc else pu
        Tn = max(0.5, d.get("T", T_DRAG))
        span = float(np.linalg.norm(kn - start)) / 1000.0
        sag = W_LINE * span * span / (8.0 * Tn) * 1000.0
        free = []
        for u in np.linspace(0, 1, K_FREE):
            pt = start + (kn - start) * u
            pt = pt.copy()
            pt[2] = max(GROUND_BASE_Z + 2.1, pt[2] - 4 * sag * u * (1 - u))
            free.append(pt)
    out = pad(head, K_HEAD) + ep + arc_pts + free
    return np.array(out)


# ============================================================================================== encode the page data
def encode(M, B, D, line, ts, gear_travel, base_S, say=print):
    ev = M.events
    n = len(ts)
    t0 = time.time()
    pins = np.interp(ts, M.wt, M.pins)
    states, vals, darts, lines = [], [], [], []
    drum, w_prev, lo_prev = 0.0, None, None
    for i, t in enumerate(ts):
        g, x = gear_travel(t)
        lo = max(0.0, line.line_out_at(t))
        w_now = M.wiper(t)
        if w_prev is not None:                    # D52: the drum turns with the shaft when the collar is in, with the line when free
            if pins[i] >= 0.999 and pins[i - 1] >= 0.999:
                drum += B.rotor_ratio * (w_now - w_prev)
            elif pins[i] < 0.5:
                drum += max(0.0, lo - lo_prev) * 1000.0 / B.r_pack(lo) * 180.0 / math.pi
        w_prev, lo_prev = w_now, lo
        S = base_S(t, travel=x, gdeg=g, pin=float(pins[i]), line_out=lo, drum=drum)
        v = B.values(S)
        vals.append(v)
        d = M.dart_state(t)
        darts.append(d)
        dx = M.rover_dx(t)
        lines.append(line_points(M, B, D, line, t, S, x, dx))
        states.append((S, x, g, dx))
    say(f"posed {n} samples in {time.time() - t0:.0f} s")
    # line out from the eye (m) per sample: polyline length from the eye to the knot, less the load state
    L_eye = []
    for L in lines:
        seg = np.linalg.norm(np.diff(L[K_HEAD - 1:], axis=0), axis=1)
        L_eye.append(float(seg.sum()) / 1000.0)
    L_eye = np.array(L_eye)
    line_out = L_eye - L_eye[0]
    # joints: rover, base (root joints under the rover), dart
    bj = B.A.joints
    need = set()
    for p in B.parts:
        k = p["joint"]
        while k is not None and k in bj and k not in need:
            need.add(k)
            k = bj[k].parent
    order, done = [], set()

    def visit(k):
        if k in done:
            return
        if bj[k].parent in need:
            visit(bj[k].parent)
        done.add(k)
        order.append(k)
    for k in bj:
        if k in need:
            visit(k)
    J = [dict(name="rover", parent=-1, kind="slide", origin=[0, 0, 0], axis=[1, 0, 0], base=None,
              vals=np.array([s[3] for s in states]))]
    idx = {"rover": 0}
    for k in order:
        j = bj[k]
        par = idx.get(j.parent, 0) if j.parent is not None else 0
        vv = np.array([v.get(k, 0.0) for v in vals]) if j.kind != "fixed" else np.zeros(n)
        J.append(dict(name=k, parent=par, kind=j.kind, origin=[float(c) for c in j.origin], axis=[float(c) for c in j.axis],
                      base=None if j.base is None else np.asarray(j.base, float).reshape(-1).tolist(), vals=vv))
        idx[k] = len(J) - 1
    dval = {"dart_leg": [d["leg"] for d in darts], "dart_pod_L": [d["podL"] for d in darts], "dart_pod_R": [d["podR"] for d in darts],
            "dart_axle": [0.5 * (d["podL"] + d["podR"]) for d in darts], "dart_auger_L": [d["augL"] for d in darts],
            "dart_auger_R": [d["augR"] for d in darts]}
    for name, par, kind, origin, axis in D.joints:
        J.append(dict(name=name, parent=-1 if par is None else idx[par], kind=kind, origin=[float(c) for c in origin],
                      axis=[float(c) for c in axis], base=None, vals=np.array(dval.get(name, np.zeros(n)), float)))
        idx[name] = len(J) - 1
    joints = []
    for j in J:
        rec = {k: v for k, v in j.items() if k != "vals"}
        vv = j["vals"]
        if n == 0 or np.all(vv == vv[0]):
            rec["c"] = float(vv[0]) if n else 0.0
        else:
            rec["v"] = b64(vv.astype(np.float32))
            rec["f64"] = False
        joints.append(rec)
    # dart root track (free joint): position (mm) + quaternion (x, y, z, w for three.js)
    P_ = np.array([d["p"] for d in darts], np.float32)
    Q_ = []
    for d in darts:
        q = DM.R2q(d["R"])
        if Q_ and float(np.dot(q, Q_[-1])) < 0:
            q = -q
        Q_.append(q)
    Q_ = np.array(Q_)
    Qx = np.c_[Q_[:, 1], Q_[:, 2], Q_[:, 3], Q_[:, 0]].astype(np.float32)
    # line
    LP = np.array(lines, np.float32)
    cnt = np.full(n, LP.shape[1], np.uint16)
    tracks = dict(n=n, t=[round(float(x), 4) for x in ts], joints=joints,
                  line=dict(cnt=b64(cnt), p=b64(LP.reshape(-1, 3))))
    # parts
    parts, meshes = [], {}
    for p in B.parts:
        gi = idx.get(p["joint"], 0) if p["joint"] is not None else 0
        parts.append(dict(name=p["name"], color=p["color"], material=p["material"], notes=p["notes"], subsystem=p["subsystem"],
                          joint=p["joint"], bought_ref=p["bought_ref"], printed=bool(p["printed"]), qty=p["qty"],
                          mass_g=p["mass_g"], group=gi, place=np.round(np.asarray(p["place"], float), 9).reshape(-1).tolist(), side="base"))
        z = np.load(os.path.join(B.cache, "meshes", p["name"] + ".npz"))
        meshes[p["name"]] = encode_mesh(z["v"], z["f"])
    dm = D.meshes()
    for nm, pp in D.PP.items():
        grp, place = D.assign[nm]
        parts.append(dict(name="dart_" + nm, color=pp.get("color") or "#c8ccd2", material="PLA" if pp.get("printable") else "bought",
                          notes=pp.get("note", ""), subsystem="dart " + (pp.get("group") or ""), joint=grp, bought_ref="" if pp.get("printable") else "KEDGE v37",
                          printed=bool(pp.get("printable")), qty=1, mass_g=pp.get("mass_g"), group=idx[grp] + 1,
                          place=np.round(place, 9).reshape(-1).tolist(), side="dart"))
    meshes.update(dm)
    # groups in viewer_core are joint index + 1 (0 = world)
    for p in parts:
        if p["side"] == "base":
            p["group"] = p["group"] + 1 if p["joint"] is not None else 1          # world-fixed base parts ride the rover
    # readout columns
    knot_x = np.array([d["knot"][0] for d in darts])
    roller_x = np.array([B.rail(*B.roller_c(s[1]))[0] + s[3] for s in states])
    pitch_deg = []
    for d in darts:
        th, phi, psi = DM.decompose(d["R"])
        pitch_deg.append(math.degrees(th))
    phase_of = []
    for t in ts:
        nm = ""
        for p in M.phases:
            if p["t0"] <= t + 1e-9:
                nm = p["name"]
        phase_of.append(nm)
    cols = dict(
        wiper_deg=[round(s[0]["wiper_deg"], 1) for s in states],
        pin_out=[round(float(x), 2) for x in pins],
        carriage_mm=[round(s[1], 1) for s in states],
        line_out_m=[round(float(x), 3) for x in line_out],
        tension_n=[round(float(d.get("T", 0.0)), 1) for d in darts],
        rover_m=[round(s[3] / 1000.0, 3) for s in states],
        dart_x_m=[round(float(x) / 1000.0, 3) for x in knot_x],
        dart_to_roller_m=[round(float(a - b) / 1000.0, 3) for a, b in zip(knot_x, roller_x)],
        dart_pitch_deg=[round(x, 1) for x in pitch_deg],
        leg_deg=[round(d["leg"], 1) for d in darts],
        pods_deg=[round(0.5 * (d["podL"] + d["podR"]), 1) for d in darts],
        auger_turns=[round(abs(d["augL"]) / 360.0, 2) for d in darts],
    )
    return dict(parts=parts, meshes=meshes, tracks=tracks, states=cols, phase=phase_of,
                dart_track=dict(root=idx["dart_root"], p=b64(P_), q=b64(Qx)),
                lines=LP, darts=darts, states_raw=states, line_out=line_out)


def box_track(enc, B):
    LP = enc["lines"]
    lo = LP.reshape(-1, 3).min(0)
    hi = LP.reshape(-1, 3).max(0)
    P_ = np.array([d["p"] for d in enc["darts"]])
    lo = np.minimum(lo, P_.min(0) - 200)
    hi = np.maximum(hi, P_.max(0) + 200)
    bl, bh = np.array([-420.0, -110.0, GROUND_BASE_Z]), np.array([380.0, 260.0, 520.0])
    rx = max(s[3] for s in enc["states_raw"])
    lo = np.minimum(lo, bl)
    hi = np.maximum(hi, bh + np.array([rx, 0, 0]))
    lo[2] = GROUND_BASE_Z
    return [[round(float(x), 2) for x in lo], [round(float(x), 2) for x in hi]]


# ============================================================================================== checks
def checks(M, B, D, enc, ts, say=print):
    """numbers for NOTES.md: the dart on the rail, the line at load, landing and rest, nothing below the ground or
    floating, line conservation"""
    ev = M.events
    out = {}
    darts = enc["darts"]
    cloud = D.cloud
    zmin = []
    for d in darts:
        pts = cloud @ d["R"].T + d["p"]
        zmin.append(float(pts[:, 2].min()) - GROUND_BASE_Z)
    zmin = np.array(zmin)
    out["dart_lowest_above_ground_mm"] = dict(min=round(float(zmin.min()), 2), at_t=round(float(ts[int(np.argmin(zmin))]), 3))
    on_ground = []
    for name in ("righting", "anchor", "release", "reel_in"):
        ph = [p for p in M.phases if p["name"] == name][0]
        m = (ts >= ph["t0"] + 0.05) & (ts <= ph["t1"] - 0.05)
        if m.any():
            on_ground.append(dict(phase=name, lowest_mm_min=round(float(zmin[m].min()), 2), lowest_mm_max=round(float(zmin[m].max()), 2)))
    out["dart_lowest_on_ground_phases"] = on_ground
    # the dart on the rail at load: belly to the cradle, tail to the pusher (mesh points, rail frame)
    d0 = darts[0]
    pts = cloud @ d0["R"].T + d0["p"]
    pr = (B.Wi @ np.c_[pts, np.ones(len(pts))].T).T[:, :3]
    n = B.n
    out["seat"] = dict(belly_w_mm=round(float(pr[:, 2].min()), 2), cradle_belly_w_mm=round(n["w_dart"] - 21.0, 2),
                       tail_u_mm=round(float(pr[:, 0].min()), 2), pusher_face_u_mm=round(n["u_c_home"] + n["pusher_t"], 2),
                       axis_w_mm=round(float((B.Wi @ np.r_[d0["p"], 1])[2]), 2))
    # line at load: eye, pusher hole and knot collinear
    L0 = enc["lines"][0]
    eye, pu, kn = L0[K_HEAD - 1], L0[K_HEAD + K_EP - 1], darts[0]["knot"]
    a, b = pu - eye, kn - eye
    out["line_load"] = dict(eye=np.round(eye, 2).tolist(), pusher=np.round(pu, 2).tolist(), knot=np.round(kn, 2).tolist(),
                            off_axis_mm=round(float(np.linalg.norm(np.cross(a, b)) / np.linalg.norm(b)), 3),
                            knot_rail=np.round(B.to_rail(kn), 2).tolist(), eye_rail=np.round(B.to_rail(eye), 2).tolist())
    out["base_knot_rail_mm"] = [round(float(c), 2) for c in B.LN.tie(B.n)["knot"]]
    out["knot_dart_mm"] = D.knot.tolist()
    # landing and rest (distance from the ground point under the rail pivot = base x 0)
    imp = M.dart_state(ev["impact"])
    rest = M.dart_state(ev["anchored"] - 0.01)
    out["impact"] = dict(t=round(ev["impact"], 3), nose_x_m=round(float(imp["p"][0]) / 1000.0, 3),
                         knot_x_m=round(float(imp["knot"][0]) / 1000.0, 3))
    out["rest"] = dict(nose_x_m=round(float(rest["p"][0]) / 1000.0, 3), nose_y_mm=round(float(rest["p"][1]), 1),
                       knot_x_m=round(float(rest["knot"][0]) / 1000.0, 3), off_line_axis_mm=round(float(rest["p"][1]) - 140.0 + 3.5, 1))
    out["separation"] = dict(slide_m=round(M.slide_m, 4), v0=M.v0, gap_mm=round(M.sep_gap_mm, 3), tipoff_deg=round(M.tipoff_deg, 2),
                             t_flight_s=round(M.t_fl, 3), apex_cg_m=round(float(M.f_cg[:, 2].max()), 3))
    cls = lambda r: (r["moves"][0].split(":")[0] if r["moves"] else "none")

    def stats(srch):
        sr = srch["runs"]
        leg_runs = [r for r in sr if any(m.startswith("leg") for m in r["moves"])]
        return dict(n=len(sr), seed=srch["seed"], wide=srch.get("wide", 1.0),
                    moves={c: sum(cls(r) == c for r in sr) for c in sorted(set(cls(r) for r in sr))}, leg=len(leg_runs),
                    leg_ok=sum(1 for r in leg_runs if r["righted"] and r["anchored"] == 2 and r["held"] >= 40),
                    righted_anchored_held=sum(1 for r in sr if r["righted"] and r["anchored"] == 2 and r["held"] >= 40),
                    held=sorted(set(r["held"] for r in sr)),
                    rest_x_m=[round(float(np.percentile([r["final_p"][0] - M.B2W[0, 3] for r in sr], q)), 2) for q in (0, 50, 100)],
                    impact_pitch_deg=[round(min(r["flight"]["body_pitch_deg"] for r in sr), 1), round(max(r["flight"]["body_pitch_deg"] for r in sr), 1)],
                    first_tilt_max=round(max((r["first_tilt"] or 0) for r in sr), 1))
    out["d51_batch"] = dict(stats(M.search), pick=M.pick["search_id"], inputs=M.pick["inputs"], file=M.pick["search"])
    import glob
    out["d51_batches"] = [dict(stats(json.load(open(f))), file=os.path.relpath(f, ROOT))
                          for f in sorted(glob.glob(os.path.join(BASE, "out", "system", "landing", "search_d51_*.json")))]
    try:
        d50 = json.load(open(os.path.join(MOTION, "search", "search_results_s12.json")))
        out["d50_batch"] = dict(n=len(d50["runs"]), leg=sum(any(m.startswith("leg") for m in r["moves"]) for r in d50["runs"]))
    except Exception:
        pass
    lf = B.P.LAUNCH["flight"]
    out["d51_range_m"] = lf["range_m"]
    out["d51_t_flight_s"] = lf["t_flight_s"]
    out["d51_apex_m"] = lf.get("apex_m")
    out["d51_flight_note"] = lf.get("note", "")
    out["motion_launch"] = M.motion["dart"]["launch_inputs"]
    out["d51_muzzle_mps"] = lf.get("v_muzzle")
    if out["d51_muzzle_mps"] is None:
        try:
            out["d51_muzzle_mps"] = json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))["at_34"]["v_muzzle"]
        except Exception:
            pass
    lo = enc["line_out"]
    out["line_out_m"] = dict(after_flight=round(float(np.interp(ev["impact"], ts, lo)), 3),
                             at_tow_start=round(float(np.interp(ev["tow0"], ts, lo)), 3),
                             at_tow_end=round(float(np.interp(ev["tow1"], ts, lo)), 3),
                             max=round(float(lo.max()), 3))
    out["timeline_line_out_m"] = {k: v.get("line_out_m") for k, v in B.tl_targets.items() if v and "line_out_m" in v}
    out["rover_travel_m"] = round(max(r[1] for r in M.rover) / 1000.0, 3)
    out["cap_tow"] = M.pick.get("cap_tow")
    d40 = M.dart_state(ev["tension40"] + 0.01)
    rt_top = B.rail(*B.roller_c(0.0)) + np.array([0, 0, B.rp])
    h_r = (rt_top[2] - GROUND_BASE_Z) / 1000.0
    kz = (d40["knot"][2] - GROUND_BASE_Z) / 1000.0
    d_start = (d40["knot"][0] - rt_top[0]) / 1000.0
    reel = M.sim.meta["reel"]
    d_sim = M.sim_pose(M.sim_t40)
    kw = d_sim["p"] + d_sim["R"] @ (D.knot / 1000.0)
    sim_deg = math.degrees(math.atan2(reel["y"] - kw[2], kw[0] - reel["x"]))
    out["tow_angle"] = dict(roller_m=round(h_r, 3), start_deg=round(math.degrees(math.atan2(h_r - kz, d_start)), 1),
                            cap_deg=round(math.degrees(math.atan2(h_r - kz, B.tow_cap_m)), 1), sim_deg=round(sim_deg, 1))
    out["events"] = {k: round(float(v), 3) for k, v in ev.items()}
    c1 = M.cycle1
    m1 = (np.asarray(M.wt) >= ev["cock0"]) & (np.asarray(M.wt) < ev["fire0"])
    mr = (np.asarray(M.wt) >= ev["fire0"]) & (np.asarray(M.wt) < ev["release"])
    out["cock_cycle"] = dict(n_fwd=c1["n_fwd"], n_back=c1["n_back"], fwd_deg=round(c1["fwd_deg"], 1), back_deg=round(c1["back_deg"], 1),
                             duration_s=round(ev["takeup1"] - ev["cock0"], 2), max_slack_mm=round(float(M.slack_mm[m1].max()), 1),
                             slack_at_release_mm=round(float(M.slack_mm[mr].max()) if mr.any() else 0.0, 1),
                             params_max_slack_mm=(B.d51.get("cock_steps") or {}).get("max_slack_mm"))
    out["approach"] = dict(v_mps=round(M.dart_back.v_app, 4), reel_mps=round(M.dart_back.v_reel, 4))
    out["timeline_durations_s"] = {p["name"]: round(p["t1"] - p["t0"], 2) for p in B.tl}
    out["system_durations_s"] = {p["name"]: round(p["t1"] - p["t0"], 2) for p in M.phases}
    out["sim"] = dict(contact_s=M.sim_contact, t40_s=M.sim_t40, tow0_s=M.sim_tow0, pitch_at_40n_deg=round(math.degrees(DM.decompose(M.sim_pose(M.sim_t40)["R"])[0]), 2))
    return out


def collide(M, B, D, enc, ts, say=print):
    """the dart (folded surface points) and the tether (eye -> knot) against the posed base meshes at the states where
    they meet the base: max depth inside each base part (mm, signed distance > 0.3 counts). The line is allowed in
    the reel cover (the eye) and in the lip roller groove (0.5 below the roller rim)."""
    import trimesh
    ev = M.events
    meshes = {}

    def mesh(n):
        if n not in meshes:
            z = np.load(os.path.join(B.cache, "meshes", n + ".npz"))
            meshes[n] = trimesh.Trimesh(np.asarray(z["v"], float), np.asarray(z["f"], np.int64), process=False)
        return meshes[n]
    place = {p["name"]: np.asarray(p["place"], float) for p in B.parts}
    joint = {p["name"]: p["joint"] for p in B.parts}
    names = [p["name"] for p in B.parts]
    cloud = D.cloud[::3]
    picks = [("load", 1.0)]
    sl, tw = np.asarray(M.slack_mm), np.asarray(M.wt)
    for i in range(1, len(sl) - 1):                      # every slack peak of the cock / take-up cycles (end of each forward step)
        if sl[i] > 1.0 and sl[i] >= sl[i - 1] and sl[i] > sl[i + 1] and (not picks or tw[i] - picks[-1][1] > 0.2):
            picks.append((f"cock step, slack {sl[i]:.0f} mm", float(tw[i])))
    picks += [("take-up end", ev["takeup1"]), ("release", ev["release"]), ("stroke half", ev["release"] + 0.02)]
    for k in range(9):
        tt = ev["home"] + (ev["sep"] + 0.06 - ev["home"]) * k / 8.0
        picks.append((f"slide / exit {1000 * (tt - ev['home']):.0f} ms", tt))
    a0, a1 = M.dart_back.t_app
    for k, u in enumerate(np.linspace(0.0, 1.0, 21)):
        picks.append((f"approach {u:.2f}", a0 + (a1 - a0) * u))
    picks += [("seated", ev["seated"] + 0.2), ("re-cocked", ev["recocked"] - 0.01)]
    rows = []
    gear_travel = M.travel_at
    for label, t in picks:
        i = int(np.argmin(np.abs(ts - t)))
        t = float(ts[i])
        S, x, g, dx = enc["states_raw"][i]
        JW = B.joint_world(S)
        d = M.dart_state(t)
        pts = cloud @ d["R"].T + d["p"]
        L = enc["lines"][i][K_HEAD - 1:]
        lpts = resample(L, 400)
        hits, lhits = {}, {}
        for n in names:
            W = JW.get(joint[n], np.eye(4)) if joint[n] else np.eye(4)
            W = T((dx, 0, 0)) @ W @ place[n]
            m = mesh(n)
            Wi = np.linalg.inv(W)
            for P_, store, tol in ((pts, hits, 0.3), (lpts, lhits, 0.3)):
                q = (Wi[:3, :3] @ P_.T).T + Wi[:3, 3]
                lo, hi = m.bounds
                sel = np.all((q > lo - 1) & (q < hi + 1), axis=1)
                if not sel.any():
                    continue
                sd = trimesh.proximity.signed_distance(m, q[sel])
                dmax = float(sd.max())
                if dmax > tol:
                    store[n] = round(dmax, 2)
        for ok in ("winch_drum", "winch_line_pack", "launch_carriage"):
            if ok in lhits and lhits[ok] <= (40.0 if ok != "launch_carriage" else 0.8):
                lhits.pop(ok)
        rows.append(dict(state=label, t=round(t, 3), dart_inside=hits, line_inside=lhits))
        if hits or lhits:
            say(f"  {label:18s} t {t:7.3f}  dart in {hits}  line in {lhits}")
    return rows


def flight_crosscheck(M, B, D):
    """the dart team's flight model (render/motion Flight3D: kedge/flight34 strip aero in 3D) from the D51 lip roller:
    the pick as flown, the pick on the D51 rail, and the D51 launch (base physics muzzle speed, 0.8 N peel)"""
    cloud = D.cloud / 1000.0
    FL0 = DM.Flight3D(v0=7.0)
    cg = FL0.cg * 1000.0
    v51 = B.P.LAUNCH["flight"].get("v_muzzle")
    if v51 is None:
        try:
            v51 = json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))["at_34"]["v_muzzle"]
        except Exception:
            v51 = 7.558
    li = dict(M.pick["inputs"])
    lm = M.motion["dart"]["launch_inputs"]

    def sep(pitch):
        a = math.radians(pitch)
        u, w = B.ur, B.n["w_dart"] - 0.4 + cg[2]
        p = np.array([u * math.cos(a) - w * math.sin(a), B.n["Y0"], u * math.sin(a) + w * math.cos(a)])
        return M.b2w(p)

    def run(v0, T_, pitch, tip=True, L=None):
        L = L or li
        kw = dict(q0=L["q0"], r0=L["r0"], dth=L["dth"], dpsi=L["dpsi"], wind_y=L["wind_y"]) if tip else {}
        FL = DM.Flight3D(v0=v0, T=T_, **kw)

        def stop(t, x, th, psi):
            if x[2] > 0.35:
                return False
            R = DM.R_flight(th, 0.0, psi)
            return float(((cloud @ R.T)[:, 2] + (x[2] - (R @ FL.cg)[2])).min()) <= 0.0
        rows = FL.run3(sep(pitch), pitch, stop)
        r = rows[-1]
        R = DM.R_flight(r[4], 0.0, r[5])
        nose = M.w2b(r[1:4] - R @ FL.cg)
        return dict(v0=v0, peel_n=T_, rail_deg=pitch, tip_off=tip, impact_nose_m=round(float(nose[0]) / 1000.0, 3), t_s=round(float(r[0]), 3),
                    apex_cg_m=round(float(rows[:, 3].max()), 3), impact_pitch_deg=round(math.degrees(r[4]), 1))
    return dict(v51=v51, rows=[run(li["v0"], B.peel, B.pitch), run(v51, B.peel, B.pitch, tip=False), run(v51, 0.25, B.pitch, tip=False),
                               run(lm["v0"], 0.25, lm["rail_deg"], L=lm)])


def source_state():
    import subprocess
    def git(*a):
        try:
            return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True, timeout=30).stdout
        except Exception:
            return ""
    head = git("rev-parse", "--short", "HEAD").strip()
    dirty = [ln[3:] for ln in git("status", "--porcelain", "--", "base/cad", "base/spec").splitlines() if ln.strip()]
    return dict(head=head, dirty=dirty, built=time.strftime("%Y-%m-%d %H:%M"))


def write_notes(out, M, B, D, chk, fx, src):
    c = chk
    ev = c["events"]
    li = c["motion_launch"]
    sd = c["system_durations_s"]
    td = c["timeline_durations_s"]
    r_now = B.r_pack(0.3)
    lines = []
    A = lines.append
    A("# GrappStar system sim: notes")
    A("")
    A("Page: `base/out/system/sim.html`, built by `python -m tools.system_sim --shots` (from `base/`; the D51 build is forced). "
      f"Built {src['built']} from base/cad/parts and spec/params.py at {src['head']}"
      + (f" with uncommitted changes in {', '.join(src['dirty'])} (the base was being made more compact while this ran)" if src["dirty"] else "")
      + ", kedge/out37 and the D51 landing pick in base/out/system/landing (tools/system_landing.py; render/motion/motion.json only "
      "for the carriage stroke shape). Rerun `python -m tools.system_landing --node-path <rapier dir>` when the launch or the dart "
      "changes, then `python -m tools.system_sim --shots`: every number below is recomputed.")
    A("")
    A("**The page and these notes can differ.** While the landing here was found with older, stronger springs, the page shows the "
      "mission with today's springs (tools/mission_page_springs.py, called at the end of this program). The numbers below belong to "
      "the older landing until tools/system_landing.py has found a new one.")
    A("")
    A("## How the page is put together")
    A("")
    A("- Base: the D51 Assembly (frame, drum, launch, winch) for parts, meshes, joints and kin(); the mission order and "
      "state keys from the D51 TIMELINE, driven at real-time motor speeds (wiper 45 rpm no load, 15 N m stall; the D52 winch "
      "drum 1.5 x wiper, the collar in or out in 29.3 wiper deg, the sleeve's 36 deg of play; line counted on the drum pack "
      "radius). The rover is not modelled: during the tow the whole base slides along x.")
    A("- Dart: kedge/out37 parts and meshes; leg, pods, deploy axle and augers posed with the parts.json joints (world = T(pos) "
      "RotY(sgn deg) local).")
    A("- Dart motion: the shot on the D51 carriage (stroke time from base/physics d51, the D50 carriage trace shape), the slide out "
      "of the cradle, then the D51 flight and the v37 righting / anchoring / tow sim of the representative run from "
      "tools/system_landing.py (base/out/system/landing: the flight rows and the per-step sim trace, committed so the page "
      "rebuilds without node). Release, reel-in and the approach into the carriage are kinematic (no sim).")
    A("- Line: winch.line_head at the top of the drum, straight along the line axis to the pusher hole, over the lip "
      "roller when the dart is ahead and below (the launch line rule), and render/motion/rope.py for the free line from the end "
      "of the stroke until it is taut in the tow (the drag pad's payout drag).")
    A("")
    A("## Where the base and the dart data disagree")
    A("")
    f0, f1, f2, f3 = fx["rows"]
    db, sp = c["d51_batch"], c["separation"]
    nomb = max((x for x in c["d51_batches"] if x["wide"] == 1.0), key=lambda x: x["n"], default=db)
    pin = db["inputs"]
    A(f"1. **Range.** The page now flies the real D51 launch: {pin['v0']} m/s (params LAUNCH.flight {c['d51_muzzle_mps']:.2f}), 34 deg, "
      f"{B.peel} N drum drag as the payout drag, from the D51 seat (tools/system_landing.py: render/motion's Flight3D, then the "
      f"kedge v37 righting sim from the flight's end state). Nose impact **{c['impact']['nose_x_m']:.2f} m** from the ground point "
      f"under the rail pivot, rest and anchor at **{c['rest']['nose_x_m']:.2f} m** (tail knot {c['rest']['knot_x_m']:.2f} m); over the "
      f"nominal batch the rest point spans {nomb['rest_x_m'][0]:.2f} to {nomb['rest_x_m'][2]:.2f} m (median {nomb['rest_x_m'][1]:.2f}). The base's "
      f"point-mass physics says **{c['d51_range_m']:.2f} m**: the dart model lands {f1['impact_nose_m']:.2f} m without tip-off and wind "
      f"({100 * (f1['impact_nose_m'] / c['d51_range_m'] - 1):+.0f} percent), {f2['impact_nose_m']:.2f} m at 0.25 N, and the dart then rolls "
      f"{c['rest']['nose_x_m'] - c['impact']['nose_x_m']:.2f} m on, which the base never counts. The old render/motion pick (D50 rail, "
      f"{li['v0']} m/s, 0.25 N) landed at {f3['impact_nose_m']:.2f} m: no longer used.")
    A(f"2. **Launch speed and stroke.** Agree now: the page uses the params muzzle speed and the base physics stroke "
      f"({c['events']['home'] - c['events']['release']:.4f} s for the three springs; the D50 carriage trace shape is scaled to it). "
      f"render/motion's pick used {li['v0']} m/s (base/physics launcher.py with its 279 g default dart and the D50 two springs).")
    A(f"3. **Seat and separation.** The search launched from the D51 seat itself, so the slide out of the cradle ends "
      f"{sp['gap_mm']:.2f} mm from the flight's start. The dart slides without rotation while its tail is in the cradle (the render "
      f"model rotated it there, which dipped the pods 0.6 mm into the stop frames) and the {sp['tipoff_deg']:.1f} deg tip-off attitude "
      "comes in over the first 0.15 s of flight. The dart on the cradle: tail exactly on the pusher face "
      f"(u {c['seat']['tail_u_mm']:.1f} vs {c['seat']['pusher_face_u_mm']:.1f}), axis at w {c['seat']['axis_w_mm']:.1f} (the base rests it 0.4 low), no "
      "overlap with any base part, also passing under the D51i centre spring bridge (check below).")
    A(f"4. **Flight time and apex.** Base physics {c['d51_t_flight_s']:.2f} s, apex {c.get('d51_apex_m') or 0:.2f} m; the dart model "
      f"{f0['t_s']:.2f} s from the lip roller, CG apex {f0['apex_cg_m']:.2f} m above the ground, impact {f0['impact_pitch_deg']:.0f} deg "
      f"nose down (nominal batch {nomb['impact_pitch_deg'][0]:.0f} to {nomb['impact_pitch_deg'][1]:.0f}).")
    nom = max((x for x in c["d51_batches"] if x["wide"] == 1.0), key=lambda x: x["n"], default=None)
    wid = max((x for x in c["d51_batches"] if x["wide"] > 1.0), key=lambda x: x["n"], default=None)
    leg_pick = any(m.startswith("leg") for m in [mm["move"] for mm in M.sim.summary["moves"]])
    txt = "5. **The righting leg is rarely needed at the D51 launch.** "
    if nom:
        txt += (f"In {nom['n']} D51 launches with render/motion's disturbances (tip-off up to 1 rad/s and 5 deg, yaw alike, cross-wind "
                f"1.5 m/s) the dart never lands inverted: {', '.join(f'{k} {v}' for k, v in nom['moves'].items())}, {nom['leg']} used the leg, "
                f"largest tilt after landing {nom['first_tilt_max']:.0f} deg; {nom['righted_anchored_held']} of {nom['n']} righted, planted both "
                f"drills and held {', '.join(str(h) for h in nom['held'])} N; rest {nom['rest_x_m'][0]:.2f} to {nom['rest_x_m'][2]:.2f} m. ")
    if wid:
        txt += (f"With the disturbances doubled ({wid['n']} runs) {wid['leg']} landed inverted and used the leg, {wid['leg_ok']} of them also "
                "righted, anchored and held. ")
    txt += (f"At the D50 launch {c.get('d50_batch', {}).get('leg', '?')} of {c.get('d50_batch', {}).get('n', '?')} needed the leg. The faster, "
            "flatter D51 shot hits nose down and the dart falls onto a flank, which a pod roll fixes. ")
    if leg_pick:
        txt += (f"The page flies one of the leg runs (batch {db['file'].split('/')[-1]} run {db['pick']}: tip-off {pin['q0']:+.2f} rad/s and "
                f"{pin['dth']:+.1f} deg, yaw {pin['r0']:+.2f} rad/s, cross-wind {pin['wind_y']:+.2f} m/s) so the leg's job is visible; it is not the "
                "typical D51 landing. `python -m tools.system_sim --pick pick_d51_podroll.json` flies the representative nominal run "
                "(pod roll, rest at the median).")
    else:
        txt += f"The page flies the representative run (commonest righting, rest nearest the median: run {db['pick']})."
    A(txt)
    A(f"6. **Line out.** TIMELINE: {c['timeline_line_out_m'].get('flight')} m after the flight, tow to {c['timeline_line_out_m'].get('tow')} m, "
      f"reel-in to {c['timeline_line_out_m'].get('reel_in')} m. Here: {c['line_out_m']['after_flight']:.2f} m at the impact, "
      f"{c['line_out_m']['at_tow_start']:.2f} m once the dart is at rest, {c['line_out_m']['at_tow_end']:.2f} m at the tow cap (the dart "
      f"{B.tow_cap_m:.1f} m off the lip roller; line out counts from the load state and includes the "
      f"{np.linalg.norm(B.rail(*B.roller_c(0.0)) - B.pusher(0.0)) / 1000:.2f} m from the pusher to the roller once the dart is off the carriage). "
      f"The spool holds {B.spool_m:.0f} m. The page reads the TIMELINE's tow and reel-in lengths as distances from the lip roller.")
    tlo = c["timeline_line_out_m"]
    A(f"7. **The tow moves the rover.** The TIMELINE winds {tlo.get('flight', 0) - tlo.get('tow', 0):.1f} m in the tow with the base fixed and "
      f"the dart anchored, which only works if the rover moves: here it winches itself {c['rover_travel_m']:.2f} m toward the anchor at "
      f"the {B.tow_limit:.0f} N tow limit (the rover at {c['rover_travel_m'] / max(1e-6, ev['rover1'] - ev['rover0']):.3f} m/s). That is a "
      "stuck rover dragged at the limit; the firmware TOW state stops when the tension reaches max_n, so a free-rolling rover ends the "
      "tow by the cap with the tension below the limit. The tow pitch is simulated with the line from the D51 lip roller top "
      f"({c['tow_angle']['roller_m']:.2f} m up): at the start of the tow ({c['tow_angle']['start_deg']:.0f} deg down to the tail) the dart pitches "
      f"{c['sim']['pitch_at_40n_deg']:.1f} deg nose up at 40 N"
      + (f"; rerun with the roller at the {c['cap_tow']['cap_m']:.1f} m cap (line {c['cap_tow']['roller_at_cap']['line_deg']:.0f} deg) it pitches "
         f"{c['cap_tow']['roller_at_cap']['pitch_at_40n_deg']:.1f} deg and the anchors let go at {c['cap_tow']['roller_at_cap']['moved_at_n']:.1f} N "
         f"(at the start {c['cap_tow']['roller_at_base']['moved_at_n']:.1f} N): the steeper line costs about "
         f"{c['cap_tow']['roller_at_base']['moved_at_n'] - c['cap_tow']['roller_at_cap']['moved_at_n']:.1f} N of holding, still above the 40 N limit "
         "(sim_pick_d51_cap.json). The page shows the start-of-tow pitch through the whole tow." if c.get("cap_tow") else "; the cap angle is not simulated.")
      + f" The D51 tow cap is {B.tow_cap_m:.1f} m at 40 N now (three springs hold the carriage on its stop).")
    cc = c["cock_cycle"]
    A(f"8. **Cock slack: resolved by the interleaved cock.** The TIMELINE now cocks in {cc['n_fwd']} forward steps with a take-up after each "
      f"({cc['fwd_deg']:.0f} deg forward, {cc['back_deg']:.0f} deg backward, {cc['duration_s']:.1f} s here): the slack between the eye and the "
      f"pusher peaks at {cc['max_slack_mm']:.0f} mm (params cock_steps max_slack_mm {cc['params_max_slack_mm']}), counted here from the carriage "
      f"draw less the line wound once the pin is out. The fire run draws the last {cc['slack_at_release_mm']:.0f} mm after the final "
      "take-up (D51.md short-cock note). The small loop is drawn hanging free and the check below finds "
      + ("no base part in its way." if not any(r_["line_inside"] for r_ in c.get("collide", []) if r_["state"].startswith("cock step")) else
         "it touching base parts at some steps (table).")
      + " The previous one-shot cock left 224 mm of slack that had nowhere to go.")
    A(f"9. **Durations.** The TIMELINE is schematic; real time here: " + ", ".join(
        f"{k} {td.get(k, '-')} s -> {sd[k]:.1f} s" for k in ("fire", "anchor", "tow", "release", "reel_in", "approach") if k in sd)
      + f"; the cock and take-up {sd.get('cock_take_up', 0):.1f} s (TIMELINE step durations)"
      + f". The dart's own landing, righting and anchoring take {sd['landing'] + sd['righting'] + sd['anchor']:.1f} s.")
    A("10. **Reel-in end.** D51.md section 6 ends REEL_IN at about 1.5 m of line and runs APPROACH (30 percent) from there; the TIMELINE "
      "reels in at full duty to 0.4 m. The page follows the TIMELINE.")
    A(f"11. **The dart rests off the line axis** by {abs(c['rest']['off_line_axis_mm']):.0f} mm to the "
      f"{'left' if c['rest']['off_line_axis_mm'] > 0 else 'right'} (cross-wind {pin['wind_y']:+.2f} m/s); the base assumes "
      "the dart on the axis. Harmless for the line over the lip roller groove.")
    A(f"12. **Agree:** the tail knot (parts.json {tuple(c['knot_dart_mm'])}): eye, pusher hole and knot collinear within "
      f"{c['line_load']['off_axis_mm']:.1f} mm; dart mass and CG (the landing sim's job is written from the final CAD), folded envelope, the tail tie, "
      "the launch speed and stroke (item 2).")
    A("13. **Sim contact.** The sim's soft contact lets the dart dip "
      f"{-c['dart_lowest_above_ground_mm']['min']:.1f} mm into the ground in the bounce and about 0.2 mm at rest (render/motion README).")
    A("")
    A("## Checks")
    A("")
    A("Dart (folded surface points) and line (eye to knot) against every posed base mesh; depth inside a part in mm (over 0.3 counts; "
      "the line may touch the reel cover at the eye and the lip roller groove).")
    A("")
    A("| state | t (s) | dart inside | line inside |")
    A("|---|---|---|---|")
    for r_ in c.get("collide", []):
        A(f"| {r_['state']} | {r_['t']} | {', '.join(f'{k} {v}' for k, v in r_['dart_inside'].items()) or 'none'} | "
          f"{', '.join(f'{k} {v}' for k, v in r_['line_inside'].items()) or 'none'} |")
    A("")
    A("Lowest point of the dart above the ground (mm) while it lies on it: " + "; ".join(
        f"{g['phase']} {g['lowest_mm_min']} to {g['lowest_mm_max']}" for g in c["dart_lowest_on_ground_phases"]) + ".")
    A("")
    A("## Approximations")
    A("")
    A("- The approach is kinematic: the tail lifts once it is 0.3 m from the lip roller, the dart hangs from the line under the "
      "roller, its body rolls over the roller (hull tangent to it) and it tips into the cradle; no sim, no friction.")
    A("- Release: the drills screw out while the pods fold back to 13 deg at the anchor's rate, then the pods fold at the worm's free "
      "speed; the nose comes down as the anchors let go.")
    A("- The pods and leg come from the sim's joint angles; the augers spin at 45 rpm while the sim drills (render/motion).")
    A("- The cock slack is drawn as a free hanging catenary (see 8).")
    A("")
    with open(os.path.join(out, "NOTES.md"), "w") as fh:
        fh.write("\n".join(lines))


# ============================================================================================== page
DROP_DART = ("dart_tow_line", "dart_ballast")                    # the rope is drawn by the page; the putty is not used


def plain(data):
    """what the page shows: a plain title and one plain sentence for every part (dart: the names of kedge/viewer.html, base:
    the part's own note), the first righting move for the film's words, and the viewer's lighter mesh for the heavy dart parts"""
    import re
    src = open(os.path.join(ROOT, "kedge", "viewer.html")).read()
    names = json.loads(re.search(r"const PLAIN=(\{.*?\});\n", src).group(1))
    light = json.load(open(os.path.join(DART_OUT, "meshes.json")))
    out = dict(data, meshes=dict(data["meshes"]), parts=[])
    for p in data["parts"]:
        if p["name"] in DROP_DART:
            out["meshes"].pop(p["name"], None)
            continue
        p = dict(p)
        if p["side"] == "dart":
            n = p["name"][5:]
            p["title"], p["say"] = names.get(n, [n.replace("_", " "), ""])
            m = re.search(r"\((PPA-CF|TPU|PETG)|^(TPU|PETG)\b", p.get("notes") or "")
            if m and p["printed"]:
                p["material"] = m.group(1) or m.group(2)
            if data["meshes"][p["name"]].get("nf", 0) > 60000 and n in light:
                out["meshes"][p["name"]] = encode_mesh(np.asarray(light[n]["v"], float).reshape(-1, 3), np.asarray(light[n]["f"], np.int64).reshape(-1, 3))
        else:
            t = (p.get("notes") or "").split(":")[0].split(",")[0].split(". ")[0].strip()
            p["title"] = t[0].upper() + t[1:] if 3 < len(t) <= 46 else p["name"].split("_", 1)[-1].replace("_", " ").capitalize()
            p["say"] = p.get("notes") or ""
        out["parts"].append(p)
    out["title"] = "GrappStar, one whole mission"
    try:
        pk = json.load(open(os.path.join(BASE, "out", "system", "landing", os.environ.get("SYSTEM_PICK", "pick_d51.json"))))
        out["moves"] = [m["move"] for m in json.load(open(os.path.join(ROOT, pk["sim"])))["summary"]["moves"]]
    except Exception:
        out["moves"] = []
    return out


def write_page(out, data):
    data = plain(data)
    with open(os.path.join(WEB, "system_template.html")) as fh:
        t = fh.read()
    chunks = [open(os.path.join(WEB, "vendor", "three.min.js")).read(), open(os.path.join(WEB, "vendor", "OrbitControls.js")).read(),
              "window.CAD_DATA=" + json.dumps(data, separators=(",", ":")) + ";\n",
              open(os.path.join(WEB, "viewer_core.js")).read(), open(os.path.join(WEB, "system_app.js")).read()]
    page = t.replace("<!--LIBS-->", "".join("<script>\n%s\n</script>\n" % c.replace("</script", "<\\/script") for c in chunks))
    dst = os.path.join(out, "sim.html")
    with open(dst, "w") as fh:
        fh.write(page)
    return dst


def shots(out, data, say=print):
    """every phase (light, 1500 x 900): the base and the dart in context, plus close-ups where it matters"""
    sd = os.path.join(out, "shots")
    os.makedirs(sd, exist_ok=True)
    for f in os.listdir(sd):
        if f.endswith(".png"):
            os.unlink(os.path.join(sd, f))
    url = "file://" + os.path.abspath(os.path.join(out, "sim.html"))
    job, files = [], []
    for k, p in enumerate(data["phases"]):
        for frac, cam in SHOT_PLAN.get(p["name"], [(0.5, "auto")]):
            if isinstance(frac, str):
                t = data["events"][frac] + (0.002 if frac != "sep" else -0.004)
                tag = frac
            else:
                t = p["t0"] + (p["t1"] - p["t0"]) * frac
                tag = f"{int(round(frac * 100)):02d}"
            f = os.path.join(sd, f"{k + 1:02d}_{p['name']}_{tag}_{cam}.png")
            job.append(dict(file=f, ops=[["SIM_PAUSE"], ["SIM_SHOW", True, True, True], ["SIM_CUT", None], ["SIM_EXPLODE", 0.0],
                                         ["SIM_SEEK", t], ["SIM_CAM", cam]]))
            files.append(f)
    # the tools: explode, a section cut through the line axis, the base hidden
    ev = data["events"]
    for nm, t, ops in (("x1_explode_load", 1.0, [["SIM_CAM", "rail"], ["SIM_EXPLODE", 0.6]]),
                       ("x2_cut_line_axis_load", 1.0, [["SIM_CAM", "seat"], ["SIM_CUTAT", "y", data["marks"]["rail_y"], False]]),
                       ("x3_cut_line_axis_cocked", ev["cocked"] + 0.1, [["SIM_CAM", "seat"], ["SIM_CUTAT", "y", data["marks"]["rail_y"], False]]),
                       ("x4_cut_line_axis_takeup_end", ev["takeup1"] - 0.05, [["SIM_CAM", "seat"], ["SIM_CUTAT", "y", data["marks"]["rail_y"], False]]),
                       ("x5_dart_only_anchor", ev["anchored"] - 0.1, [["SIM_SHOW", False, True, True], ["SIM_CAM", "soil"]]),
                       ("x6_explode_dart_anchor", ev["anchored"] - 0.1, [["SIM_CAM", "dart"], ["SIM_EXPLODE", 0.8]])):
        f = os.path.join(sd, nm + ".png")
        job.append(dict(file=f, ops=[["SIM_PAUSE"], ["SIM_SHOW", True, True, True], ["SIM_CUT", None], ["SIM_EXPLODE", 0.0],
                                     ["SIM_SEEK", t]] + ops))
        files.append(f)
    res = run_shots(dict(url=url, width=1500, height=900, ready="window.READY === true", shots=job), timeout=1800)
    for e in res.get("errors", []):
        say("page:", e)
    from PIL import Image
    for f in files:                                   # 256-colour PNGs: a third of the size, fine for review
        if os.path.exists(f):
            Image.open(f).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f, optimize=True)
    return files


SHOT_PLAN = {         # (fraction of the phase, camera); "@t" fractions are absolute event names
    "load": [(0.5, "overview"), (0.5, "rail"), (0.5, "seat")],
    "cock_take_up": [(0.5, "rail"), ("cocked", "seat"), (0.97, "seat")],
    "fire": [("release", "seat"), ("home", "rail"), ("sep", "muzzle")],
    "flight": [(0.25, "follow"), (0.5, "overview"), (0.85, "follow")],
    "landing": [(0.03, "dart"), (0.3, "dart"), (0.9, "dart")],
    "righting": [(0.3, "dart"), (0.6, "dart"), (0.99, "dart")],
    "anchor": [(0.3, "dart"), (0.99, "dart"), (0.99, "soil")],
    "tow": [(0.005, "overview"), ("tension40", "dart"), (0.5, "overview"), (0.97, "side"), (0.97, "base")],
    "release": [(0.3, "soil"), (0.85, "dart")],
    "reel_in": [(0.1, "overview"), (0.6, "dart")],
    "approach": [(0.15, "muzzle"), (0.35, "muzzle"), (0.5, "muzzle"), (0.62, "muzzle"), (0.72, "muzzle"), (0.82, "muzzle"), (0.95, "seat")],
    "re_cock": [(0.6, "seat")],
}


def springs_of_today(a):
    """The landing in OUT/landing may have been found with older, stronger springs. Then the finished page gets the mission with
    today's springs instead (tools/mission_page_springs.py); system.json and NOTES.md keep the numbers of the older landing."""
    pick = os.path.join(BASE, "out", "system", "landing", a.pick)
    v0 = float(json.load(open(pick))["inputs"]["v0"])
    now = float(json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))["at_34"]["v_muzzle"])
    if abs(v0 - now) < 0.4 or os.path.realpath(a.out) != os.path.realpath(os.path.join(BASE, "out", "system")):
        return False
    from tools import mission_page_springs
    print(f"{a.pick} flies at {v0:.1f} m/s, today's springs give {now:.1f}: the page gets today's mission")
    mission_page_springs.main()
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", nargs="?", default=os.path.join(BASE, "out", "system"))
    ap.add_argument("--rebuild", action="store_true", help="rebuild the D51 assembly export (else only when the CAD is newer)")
    ap.add_argument("--shots", action="store_true", help="screenshots of every phase into OUT/shots")
    ap.add_argument("--dt", type=float, default=0.05)
    ap.add_argument("--page-only", action="store_true", help="rewrite sim.html from the cached data (after page edits)")
    ap.add_argument("--pick", default="pick_d51.json", help="landing pick in OUT/landing (pick_d51_podroll.json: the nominal "
                    "representative D51 landing, righted by a pod roll)")
    a = ap.parse_args(argv)
    os.environ["SYSTEM_PICK"] = a.pick
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    cache = os.path.join(a.out, "base", "page_data.json")
    if a.page_only:
        data = json.load(open(cache))
        dst = write_page(a.out, data)
        springs_of_today(a)
        print(f"{dst} {os.path.getsize(dst) / 1e6:.2f} MB (cached data)")
        if a.shots:
            for f in shots(a.out, data):
                print(f)
        return 0
    M, B, D, line, ts, gear_travel, base_S = build(a.out, a.rebuild, a.dt)
    enc = encode(M, B, D, line, ts, gear_travel, base_S)
    chk = checks(M, B, D, enc, ts)
    print("collision check (dart and line inside base parts):")
    chk["collide"] = collide(M, B, D, enc, ts)
    fx = flight_crosscheck(M, B, D)
    chk["flight_crosscheck"] = fx
    src = source_state()
    chk["source"] = src
    for i in range(len(M.phases) - 1):                       # contiguous phases: pauses belong to the phase before
        M.phases[i]["t1"] = M.phases[i + 1]["t0"]
    M.phases[-1]["t1"] = round(float(ts[-1]), 4)
    marks = dict(range_m=chk["d51_range_m"], impact_m=chk["impact"]["nose_x_m"], rest_m=chk["rest"]["nose_x_m"],
                 rail_y=B.n["Y0"] + B.g["y_line"], ground_z=GROUND_BASE_Z)
    data = dict(title="GrappStar system sim: base + KEDGE dart", parts=enc["parts"], meshes=enc["meshes"],
                tracks=enc["tracks"], phases=M.phases, states=enc["states"], dart_track=enc["dart_track"],
                box_track=box_track(enc, B), ground_z=GROUND_BASE_Z, marks=marks,
                events={k: round(float(v), 4) for k, v in M.events.items()})
    dst = write_page(a.out, data)
    json.dump(data, open(cache, "w"), separators=(",", ":"))
    json.dump(dict(checks=chk, phases=M.phases), open(os.path.join(a.out, "system.json"), "w"), indent=1, default=float)
    write_notes(a.out, M, B, D, chk, fx, src)
    springs_of_today(a)
    print(f"{dst} {os.path.getsize(dst) / 1e6:.2f} MB, {len(ts)} samples, {time.time() - t0:.0f} s")
    if a.shots:
        for f in shots(a.out, data):
            print(f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
