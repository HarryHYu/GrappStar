"""D51 landing search for the system sim: the KEDGE v37 dart launched from the REAL D51 carriage (34 deg fixed, the
params muzzle speed, the 0.8 N spincast peel as the flight's payout drag), flown with render/motion's Flight3D
(kedge/flight34 strip aero in 3D, tip-off, cross-wind), then the kedge/sim_righting v37 job (sim_dump.mjs: landing,
bounce, righting, pods, drills, tow) started from the flight's end state with the line pulled from the D51 lip roller.

    python -m tools.system_landing [--n 48] [--seed 1] --node-path <dir with @dimforge/rapier3d-compat 0.14.0>

Writes base/out/system/landing/search_d51_s<seed>.json (every run) and, for the pick (a qualifying run that rights
with the leg, plants both drills and holds, landing nearest the batch median), landing/pick_d51.json (inputs, flight
rows) and landing/sim_pick_d51.json (the per-step sim trace). tools.system_sim flies the page from those two files,
so the page rebuilds without node; rerun this when the launch (params LAUNCH.flight) or the dart changes.
Same pipeline as render/motion/search_landing.py + landing.py (which launch from the D50 base): this file only swaps in
the D51 seat, rail, speed and peel.
"""
from __future__ import annotations

import os
import sys

os.environ["GRAPPSTAR_BUILD"] = "D51"

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
MOTION = os.path.join(ROOT, "render", "motion")
for p in (BASE, os.path.join(BASE, "cad", "parts"), MOTION):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("KEDGE_OUT", os.path.join(ROOT, "kedge", "out37"))

import dart_motion as DM  # noqa: E402

B2W_SHIFT = np.array([0.0705, -0.0485, 0.173])      # base mm -> world m (render/motion BASE_TO_WORLD: deck underside on z 0)
HANDOVER_Z = 0.02                                   # m: lowest point of the folded dart above the ground at the handover
LEG_MOVES = ("legFlip", "legRock", "podsThenFlip")
HELD_MIN = 40.0                                     # N: the landing sim holds 40-45 N in loam; the D51 tow limit is 40 N


def b2w(p_mm):
    return np.asarray(p_mm, float) / 1000.0 + B2W_SHIFT


class Geom:
    """the dart at HOME on the D51 carriage (base kinematics, 34 deg): world metres"""

    def __init__(self, B, cgx_m):
        S = dict(phase="", wiper_deg=0.0, sleeve_deg=0.0, cock=0.0, fired=0, pin_out=1.0, line_out_m=0.0, dart_flight=0.0,
                 dart_return=0.0, aim_deg=B.pitch, launch_travel=0.0, launch_gear_deg=-300.0)
        Wd = B.joint_world(S)["launch_dart_rot"] @ B.dart_place
        W = Wd.copy()
        W[:3, :3] = Wd[:3, :3]
        W[:3, 3] = b2w(Wd[:3, 3])
        self.Wh = W
        self.pitch = B.pitch
        n = B.n
        u_cg_home = n["u_tail_home"] + float(DM.dart_parts()["P"]["L"]) - cgx_m * 1000.0
        self.slide = (B.ur - u_cg_home) / 1000.0              # m along the rail: CG from HOME to the lip roller
        r = B.roller_c(0.0)
        self.reel = b2w(B.rail(r[0], r[1], r[2] + B.rp))       # the line leaves over the lip roller top
        a = math.radians(B.pitch)
        self.u = np.array([math.cos(a), 0.0, math.sin(a)])


class Case:
    """launch -> slide off the cradle -> Flight3D until the folded dart is HANDOVER_Z above the ground (landing.Case
    with the D51 seat and the peel as the payout drag)"""

    def __init__(self, geom, inp, cloud, peel):
        self.inp = dict(inp)
        p, v0 = geom.pitch, inp["v0"]
        self.Wh, self.R_rail, self.u, self.slide = geom.Wh, geom.Wh[:3, :3], geom.u, geom.slide
        FL = DM.Flight3D(v0=v0, T=peel, q0=inp["q0"], r0=inp["r0"], dth=inp["dth"], dpsi=inp["dpsi"], wind_y=inp["wind_y"])
        self.FL = FL
        self.cg_d = FL.cg.copy()
        root_sep = self.Wh[:3, 3] + self.u * self.slide
        cg_sep = root_sep + self.R_rail @ self.cg_d
        self.root_sep = root_sep

        def stop(t, x, th, psi):
            if x[2] > 0.35:
                return False
            R = DM.R_flight(th, 0.0, psi)
            z = (cloud @ R.T)[:, 2] + (x[2] - (R @ self.cg_d)[2])
            return float(z.min()) <= HANDOVER_Z
        self.rows = FL.run3(cg_sep, p, stop)
        self.t_fl = float(self.rows[-1, 0])

    def end_state(self):
        r = self.rows[-1]
        R = DM.R_flight(r[4], 0.0, r[5])
        cg = r[1:4]
        return dict(root=cg - R @ self.cg_d, R=R, cg=cg, v=r[6:9], w=DM.Flight3D.omega(r[4], r[5], r[9], r[10]))

    def sim_init(self, cgx_m, reel_world):
        e = self.end_state()
        C = DM.C_SIM
        R_body = C.T @ e["R"] @ DM.M_D2S.T
        p_body = C.T @ (e["root"] + e["R"] @ np.array([cgx_m, 0.0, 0.0]))
        return dict(p=p_body.tolist(), q=DM.R2q(R_body).tolist(), v=(C.T @ e["v"]).tolist(), w=(C.T @ e["w"]).tolist(),
                    cg=(C.T @ e["cg"]).tolist(), reel=(C.T @ np.asarray(reel_world, float)).tolist())

    def summary(self):
        e = self.end_state()
        r = self.rows[-1]
        return dict(t_flight=round(self.t_fl, 4), cg=np.round(e["cg"], 4).tolist(), speed=round(float(np.linalg.norm(e["v"])), 3),
                    body_pitch_deg=round(math.degrees(r[4]), 2), heading_deg=round(math.degrees(r[5]), 2),
                    apex_cg_m=round(float(self.rows[:, 3].max()), 3))


def run_sims(job_base, inits, node_path, workdir, nproc=4):
    env = dict(os.environ)
    if node_path:
        env["NODE_PATH"] = node_path
    procs, outs = [], []
    for k in range(nproc):
        chunk = inits[k::nproc]
        if not chunk:
            continue
        out = os.path.join(workdir, f"_chunk_{k}.json")
        job = dict(job_base, out=out, inits=chunk)
        procs.append(subprocess.Popen(["node", os.path.join(MOTION, "sim_dump.mjs"), json.dumps(job)], env=env, cwd=workdir,
                                      stderr=subprocess.DEVNULL))
        outs.append(out)
    for p in procs:
        p.wait()
    res = []
    for o in outs:
        if os.path.exists(o):
            res += json.load(open(o))
            os.remove(o)
    return res


def qualifies(r, need_leg=False):
    """rights itself, plants both drills and holds the tow limit (render/motion's rule; the leg only with need_leg: at the
    D51 launch the dart does not land inverted)"""
    mv = [m["move"] for m in r["moves"]]
    first_tilt = r["moves"][0]["tilt"] if r["moves"] else 0.0
    leg = any(m in LEG_MOVES for m in mv) and first_tilt > 60.0
    return bool(r["righted"] and r["anchored"] == 2 and r["held"] >= HELD_MIN and not r["blowup"] and (leg or not need_leg)
                and "align" not in [p["p"] for p in r["phases"]])


def main(argv=None):
    from tools.system_sim import Base, Dart
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--node-path", default=os.environ.get("NODE_PATH", ""))
    ap.add_argument("--out", default=os.path.join(BASE, "out", "system"))
    ap.add_argument("--nproc", type=int, default=4)
    ap.add_argument("--dv", type=float, default=0.1, help="muzzle speed spread (m/s) round the params value")
    ap.add_argument("--wide", type=float, default=1.0, help="scale the tip-off, yaw and wind ranges (render/motion's x 1)")
    ap.add_argument("--need-leg", action="store_true", help="only runs the righting leg rights (lands inverted)")
    ap.add_argument("--tag", default="")
    ap.add_argument("--cap-tow", action="store_true", help="rerun the pick's sim with the line pulled from the lip roller at the "
                    "tow cap distance (the rover has closed in): the tow pitch at the steepest line")
    a = ap.parse_args(argv)
    t0 = time.time()
    B = Base(a.out, False, print)
    D = Dart()
    job = DM.sim_job()
    cgx = job["D"]["hull"]["cgX"] / 1000.0
    geom = Geom(B, cgx)
    cloud = DM.dart_cloud()
    lf = B.P.LAUNCH["flight"]
    v51 = float(lf.get("v_muzzle") or json.load(open(os.path.join(BASE, "out", "d51", "physics", "d51_physics.json")))["at_34"]["v_muzzle"])
    peel = float(B.peel)
    wd = os.path.join(a.out, "landing")
    if a.cap_tow:
        return cap_tow(a, B, geom, cloud, cgx, job, peel, wd)
    rng = np.random.default_rng(a.seed)
    os.makedirs(wd, exist_ok=True)
    cases, inits = [], []
    for i in range(a.n):
        w_ = a.wide
        inp = dict(rail_deg=B.pitch, v0=round(float(rng.uniform(v51 - a.dv, v51 + a.dv)), 3),
                   q0=round(float(rng.uniform(-1.0, 1.0) * w_), 3), dth=round(float(rng.uniform(-5.0, 5.0) * w_), 2),
                   r0=round(float(rng.uniform(-1.0, 1.0) * w_), 3), dpsi=round(float(rng.uniform(-5.0, 5.0) * w_), 2),
                   wind_y=round(float(rng.uniform(-1.5, 1.5) * w_), 3), slope_deg=0.0)
        c = Case(geom, inp, cloud, peel)
        cases.append((inp, c.summary()))
        inits.append(dict(id=i, init=c.sim_init(cgx, geom.reel)))
    print(f"{a.n} D51 flights ({v51} m/s, {peel} N peel, {B.pitch} deg) in {time.time() - t0:.0f} s; sims ...", flush=True)
    res = run_sims(job, inits, a.node_path, wd, a.nproc)
    res.sort(key=lambda r: r["id"])
    rows = []
    for r in res:
        inp, cs = cases[r["id"]]
        rows.append(dict(id=r["id"], inputs=inp, flight=cs, righted=r["righted"], rightT=r["rightT"], moves=[m["move"] for m in r["moves"]],
                         first_tilt=r["moves"][0]["tilt"] if r["moves"] else None, anchored=r["anchored"], held=r["held"],
                         blowup=r["blowup"], final_p=r["final_p"], t=r["t"], qualifies=qualifies(r, a.need_leg)))
    good = [r for r in rows if r["qualifies"]]
    xs = [r["final_p"][0] for r in rows if not r["blowup"]]
    med = float(np.median(xs)) if xs else 0.0
    # representative: the most common righting (first move class) and, within it, the rest point nearest the median
    cls = lambda r: (r["moves"][0].split(":")[0] if r["moves"] else "none")
    modal = max(set(cls(r) for r in good), key=lambda c: sum(cls(r) == c for r in good)) if good else None
    pick = min((r for r in good if cls(r) == modal), key=lambda r: abs(r["final_p"][0] - med)) if good else None
    out = dict(what=__doc__.split("\n\n")[0], seed=a.seed, n=a.n, v_muzzle=v51, peel_n=peel, rail_deg=B.pitch, wide=a.wide,
               need_leg=a.need_leg,
               reel_world=np.round(geom.reel, 4).tolist(), median_final_x=round(med, 3), runs=rows,
               qualifying=[g["id"] for g in good], pick=pick["id"] if pick else None)
    path = os.path.join(wd, f"search_d51_s{a.seed}{a.tag}.json")
    json.dump(out, open(path, "w"), indent=1)
    cnt = {}
    for row in rows:
        k = "+".join(row["moves"]) or "none"
        cnt[k] = cnt.get(k, 0) + 1
    print("moves:", cnt)
    print(f"{len(good)} of {len(rows)} qualify; median rest x {med:.2f} m (world); {path}")
    if not pick:
        print("no qualifying run: try another --seed or a larger --n")
        return 1
    if a.tag:                                       # a side batch (e.g. --wide): no pick files
        return 0
    print("pick", pick["id"], pick["inputs"], "final", pick["final_p"], "rightT", pick["rightT"], "held", pick["held"])
    # the pick: flight rows and the per-step sim trace
    inp = pick["inputs"]
    c = Case(geom, inp, cloud, peel)
    init = c.sim_init(cgx, geom.reel)
    sim_path = os.path.join(wd, "sim_pick_d51.json")
    dj = dict(job, out=sim_path, seed=0, init=init, dump=True, dtFine=0.002, tFine=3.0, dtCoarse=0.01)
    env = dict(os.environ)
    if a.node_path:
        env["NODE_PATH"] = a.node_path
    subprocess.run(["node", os.path.join(MOTION, "sim_dump.mjs"), json.dumps(dj)], check=True, env=env, cwd=wd)
    json.dump(dict(inputs=inp, search=os.path.relpath(path, ROOT), search_id=pick["id"], v_muzzle=v51, peel_n=peel, rail_deg=B.pitch,
                   slide_m=geom.slide, cg_d=c.cg_d.tolist(), reel_world=geom.reel.tolist(), t_flight=c.t_fl,
                   rows_cols="t, x, y, z (CG world m), th, psi, vx, vy, vz, q, r",
                   rows=np.round(c.rows[::5].tolist() + [c.rows[-1].tolist()], 7).tolist(), summary=c.summary(),
                   sim=os.path.relpath(sim_path, ROOT), job=job),
              open(os.path.join(wd, "pick_d51.json"), "w"))
    print(f"wrote {sim_path} and pick_d51.json; {time.time() - t0:.0f} s")
    return 0


def cap_tow(a, B, geom, cloud, cgx, job, peel, wd):
    """the pick again, the reel point (the lip roller top) moved along x so it is tow_cap_m (horizontal) from where the
    knot rests: the sim's tow then pulls at the cap's line angle. Writes landing/sim_pick_d51_cap.json and a summary
    into pick_d51.json (cap_tow)."""
    pk_path = os.path.join(wd, "pick_d51.json")
    pk = json.load(open(pk_path))
    tr = DM.SimTrace(os.path.join(ROOT, pk["sim"]))
    SM = DM.SimMap(0.0, np.zeros(3))
    knot = np.array(DM.dart_parts()["P"]["TIE"]["knot"], float) / 1000.0
    k_rest = None
    t_tow = [p["t"] for p in tr.summary["phases"] if p["p"] == "tow"][0]
    p_, q_, *_ = tr.at(t_tow)
    rp, R = SM.root(p_, q_, tr.cgX)
    k_rest = rp + R @ knot
    reel = np.array(geom.reel, float)
    cap = float(B.tow_cap_m)
    reel_cap = np.array([k_rest[0] - cap, k_rest[1], reel[2]])
    c = Case(geom, pk["inputs"], cloud, peel)
    init = c.sim_init(cgx, reel_cap)
    out = os.path.join(wd, "sim_pick_d51_cap.json")
    dj = dict(job, out=out, seed=0, init=init, dump=True, dtFine=0.002, tFine=3.0, dtCoarse=0.01)
    env = dict(os.environ)
    if a.node_path:
        env["NODE_PATH"] = a.node_path
    subprocess.run(["node", os.path.join(MOTION, "sim_dump.mjs"), json.dumps(dj)], check=True, env=env, cwd=wd)
    t2 = DM.SimTrace(out)
    res = {}
    for name, T_ in (("roller_at_base", tr), ("roller_at_cap", t2)):
        Tc = T_.col("T")
        k40 = int(np.argmax(Tc >= 40.0)) if (Tc >= 40.0).any() else len(Tc) - 1
        p_, q_, *_ = T_.at(float(T_.t[k40]))
        rp, R = SM.root(p_, q_, T_.cgX)
        th = math.degrees(DM.decompose(R)[0])
        ang = math.degrees(math.atan2(T_.meta["reel"]["y"] - (rp + R @ knot)[2], abs((rp + R @ knot)[0] - T_.meta["reel"]["x"])))
        res[name] = dict(pitch_at_40n_deg=round(th, 2), line_deg=round(ang, 1), held_n=T_.summary["held"], anchored=T_.summary["anchored"],
                         righted=T_.summary["righted"], moved_at_n=round(T_.summary.get("movedAt") or 0, 1))
    pk["cap_tow"] = dict(res, cap_m=cap, sim=os.path.relpath(out, ROOT))
    json.dump(pk, open(pk_path, "w"))
    print(json.dumps(pk["cap_tow"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
