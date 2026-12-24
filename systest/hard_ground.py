#!/usr/bin/env python3
"""HARD GROUND missions: what do the programs do when the drills cannot get into the soil?

  python3 systest/hard_ground.py --dart                 the dart alone: what it reports after /auto, per ground
  python3 systest/hard_ground.py --list                 names of the whole missions
  python3 systest/hard_ground.py NAME[,NAME] | all      whole missions (launcher, dart, rover programs), 3 to 12 min each

These OBSERVE, they do not pass or fail: the result of each is what the programs said and did, in
systest/runs/hg_<name>/observed.json. Findings: docs/test_runs/HARD_GROUND.md. Not part of batch.sh.

Operator: "hurried" takes the way forward every time (Anchor, Pull gently, hand anchor, Retry); "careful" takes
"Release and reshoot" whenever it is offered. The ground stays the same for every new shot.
The holding force on the line (hold_n) is made up: nobody has measured it for any of these grounds.
The rover is the harness's pretend rover: after 3 tow rounds it says it is free, whether it moved or not.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H                      # noqa: E402
import hard_ground_sim                   # noqa: E402

FULL = 50                             # mm: all the way in (the tail is down at 49.4)


def ground(l=FULL, r=FULL, stall=0, skid=0):
    return f"ground=1&depth_l={l}&depth_r={r}&at_depth_stall={stall}&skid={skid}"


# name: (what, dart knobs, hold_n)
GROUNDS = {
    "a_spin": ("(a) drills turn, tips do not go in, tail lifted", ground(0, 0), 3.0),
    "a_skid": ("(a) drills turn, tips slide away, tail stays down", ground(0, 0, skid=1), 3.0),
    "b_stall4": ("(b) bite and stop turning at 4 mm", ground(4, 4, 1), 5.0),
    "b_stall10": ("(b) bite and stop turning at 10 mm", ground(10, 10, 1), 10.0),
    "b_spin4": ("(b) stop going in at 4 mm, keep turning", ground(4, 4), 4.0),
    "c_one_spin": ("(c) one drill goes in, the other turns on the surface", ground(FULL, 0), 12.0),
    "c_one_stall": ("(c) one drill goes in, the other stops at 4 mm", ground(FULL, 4, 1), 12.0),
    "d_half_spin": ("(d) both stop going in at 20 mm, keep turning", ground(20, 20), 20.0),
    "d_half_stall": ("(d) both stop turning at 20 mm", ground(20, 20, 1), 20.0),
    "f_deep": ("(f) stop turning at 44 mm, tail nearly down: the dart is not sure", ground(44, 44, 1), 20.0),
    "f_deep_drags": ("(f) the same, but the dart drags at 3 N", ground(44, 44, 1), 3.0),
    "e_slip8": ("(e) both in, the anchor slips at 8 N", ground(), 8.0),
    "e_slip25": ("(e) both in, the anchor slips at 25 N", ground(), 25.0),
    "e_slip25_tilts": ("(e) both in, slips at 25 N and the dart tilts 8 degrees", ground(), 25.0),
}
SWEEP = [("normal ground (control)", ground())] + [(w, k) for n, (w, k, _) in GROUNDS.items() if not n.startswith("e_") and n != "f_deep_drags"] + \
        [(f"both stop going in at {d} mm, keep turning", ground(d, d)) for d in (30, 38, 42)]


# ------------------------------------------------------------------------------------------------------ the dart alone
def dart_alone(binary: str) -> list:
    rows = []
    out = os.path.join(H.RUNS, "hg_dart")
    os.makedirs(out, exist_ok=True)
    H.DART_SIM = binary
    for what, knobs in SWEEP:
        d = H.DartProc(out)
        try:
            d.get("/sim/set?" + knobs)
            time.sleep(1.0)
            t0 = time.time()
            d.get("/auto")
            while True:
                s = d.status()
                if s["phase"] in ("ANCHORED", "FAULT") or time.time() - t0 > 250:
                    break
                time.sleep(0.2)
            p = json.loads(d.get("/sim/state"))
            row = {"ground": what, "knobs": knobs, "phase": s["phase"], "verdict": s.get("ground"), "why": s.get("ground_why"), "s": round(time.time() - t0, 1), "warnings": s["warnings"],
                   "arms_on_stops": s["arms_on_stops"], "tilt_deg": s["tilt_deg"], "drill_l_mm": p["drill_l_mm"],
                   "drill_r_mm": p["drill_r_mm"], "soil_mA": s["soil_mA"], "event": s["event"]}
            d.get("/release")
            t0 = time.time()
            while True:
                s = d.status()
                if s["seq"] == "released" or s["phase"] == "FAULT" or time.time() - t0 > 190:
                    break
                time.sleep(0.2)
            row["release"] = s["seq"] if s["phase"] != "FAULT" else f"FAULT {s['fault']}"
            row["release_warnings"] = s["warnings"]
            rows.append(row)
            print(json.dumps(row), flush=True)
        finally:
            d.stop()
    with open(os.path.join(out, "dart.json"), "w") as f:
        json.dump(rows, f, indent=1)
    return rows


# ------------------------------------------------------------------------------------------------------ whole missions
class Ground(H.Scenario):
    def __init__(self, name, what, knobs, hold_n, careful):
        super().__init__(name, what + (", careful operator" if careful else ", hurried operator"),
                         dart_setup=[knobs], slip_n=hold_n, timeout_s=1200, expect_faults=True,
                         checks=[("observed", lambda r, res: (True, ""))])
        self.careful = careful
        if name.startswith("e_slip25_tilts"):
            self.triggers = [("the dart tilts under the pull", lambda r: r.step() == "TOW" and
                              float(r.plant_last.get("tension") or 0) > 20, lambda r: r.dart.get("/sim/set?pose=8"))]

    def answer(self, rig, step, text, choices):
        if "failed" in text.lower() or "FAULT" in text:
            time.sleep(2.0)
        if self.careful:
            for c in ("Release and reshoot", "Release the dart"):
                if c in choices:
                    return c
        if "Anchor" in choices or "Anchor anyway" in choices:
            return "Anchor" if "Anchor" in choices else "Anchor anyway"
        for c in choices:
            if c.startswith("Pull gently"):
                return c
        if "Use a hand anchor" in choices:
            return "Use a hand anchor"
        return super().answer(rig, step, text, choices)


class Watch(H.Rig):
    def note(self, kind, **kw):
        super().note(kind, **kw)
        if kind == "dart" and kw.get("phase") in ("ANCHORED", "FAULT") and getattr(self, "dart", None):
            s = self.dart.status()
            self.anchors = getattr(self, "anchors", []) + [{k: s.get(k) for k in
                ("phase", "fault", "warnings", "arms_on_stops", "tilt_deg", "soil_mA", "event", "ground", "ground_why")}]


def scenarios() -> dict:
    out = {}
    for n, (what, knobs, hold) in GROUNDS.items():
        out[n] = Ground(n, what, knobs, hold, False)
    for n in ("a_spin", "b_stall4"):
        what, knobs, hold = GROUNDS[n]
        out[n + "_careful"] = Ground(n + "_careful", what, knobs, hold, True)
    return out


def mission(s: Ground) -> dict:
    s.name = "hg_" + s.name
    rig = Watch(s, 2.0)
    try:
        res = rig.run()
        pulls = []
        d = rig.app.run_dir
        for line in open(os.path.join(d, "mission.jsonl")):
            r = json.loads(line)
            o = r.get("obj") or {}
            if r.get("kind") == "base_tx" and "max_n" in o:
                pulls.append([o.get("cmd"), o.get("until"), o["max_n"]])
        seen = {"ground": s.desc, "hold_n": s.slip_n, "mission_state": res["mission_state"], "error": res["error"],
                "hung": res["hung"], "steps": res["steps"], "dart_at_anchor": getattr(rig, "anchors", []),
                "pull_commands": pulls,
                "plant_peak_n": {k.split(":")[0]: round(v, 1) for k, v in rig.plant_max.items() if k.endswith(":tension")},
                "tow_rounds_reported_by_rover": rig.tow_rounds, "shots": res["plant"].get("shots"),
                "prompts": [[p["step"], p["text"], p["answer"]] for p in res["prompts"]],
                "seated_at_end": bool(res["plant"].get("seated")), "minutes": round(res["duration_s"] / 60, 1)}
        with open(os.path.join(rig.dir, "observed.json"), "w") as f:
            json.dump(seen, f, indent=1)
        print(f"=== {s.name}: {seen['mission_state']} ({seen['error']}), {seen['shots']} shots, {seen['minutes']} min", flush=True)
        return seen
    finally:
        rig.close()


def main() -> int:
    args = sys.argv[1:]
    table = scenarios()
    if not args or args == ["--list"]:
        for n, s in table.items():
            print(f"{n:24s} {s.desc}")
        return 0
    H.build()
    binary = hard_ground_sim.build()
    if args == ["--dart"]:
        dart_alone(binary)
        return 0
    H.DART_SIM = binary
    names = list(table) if args == ["all"] else args[0].split(",")
    if len(names) > 1:                   # one process each: the pictures of a run are several hundred MB
        return max(subprocess.call([sys.executable, __file__, n]) for n in names)
    mission(table[names[0]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
