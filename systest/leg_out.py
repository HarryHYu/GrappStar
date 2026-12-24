#!/usr/bin/env python3
"""LEG OUT FIRST missions: the dart program with the switch ON (built by leg_out_sim.py; it is OFF in firmware/dart/).

  python3 systest/leg_out.py --dart                 the dart alone, every ground
  python3 systest/leg_out.py --list                 names of the whole missions
  python3 systest/leg_out.py NAME[,NAME] | all      whole missions (launcher, dart, rover programs)

Like hard_ground.py these OBSERVE. Every ground is made up (nobody has measured how deep a drill gets in any of them);
they only show what the programs do. Results: systest/runs/leg_dart/dart.json and systest/runs/lg_<name>/observed.json.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H                      # noqa: E402
import hard_ground as HG                 # noqa: E402
import leg_out_sim                       # noqa: E402

# name: (what, dart knobs, hold_n, whole mission too)
GROUNDS = {
    "loam_in": ("moist garden soil, bites after 20 s, all the way in", "ground=20", 25.0, True),
    "loam_top": ("moist garden soil, stops at 4 mm, keeps turning", HG.ground(4, 4), 4.0, False),
    "bed": ("dug bed, bites after 8 s", "ground=8", 20.0, False),
    "lawn": ("lawn, stops at 4 mm, keeps turning", HG.ground(4, 4) + "&ground=5", 4.0, True),
    "damp_sand": ("damp sand, bites after 1 s", "ground=1", 20.0, True),
    "stone2": ("leg on a stone 2 cm high (turns 10)", "ground=8&leg_turn=10", 20.0, True),
    "stone_high": ("leg on a stone that is too high (turns 20)", "ground=8&leg_turn=20", 20.0, False),
    "hole": ("a hole under the leg (turns 0)", "ground=8&leg_turn=0", 20.0, False),
    "blocked": ("the swing is blocked half way", "ground=8&leg_block=1500", 20.0, False),
    "slips": ("the leg creeps back under the drills (0.2 deg/s), tail sinks after 30 s", "ground=30&leg_creep=0.2", 20.0, True),
    "slips_top": ("the leg creeps back and the tail never sinks", HG.ground(0, 0) + "&leg_creep=0.2", 3.0, False),
    "hot": ("lawn, then RELEASE and AUTO again at once: hot drill motors", HG.ground(4, 4) + "&ground=5", 4.0, False),
}


def wait_end(d, limit):
    seqs, t0 = [], time.time()
    while True:
        s = d.status()
        if not seqs or seqs[-1] != s["seq"]:
            seqs.append(s["seq"])
        if s["phase"] in ("ANCHORED", "FAULT") or time.time() - t0 > limit:
            return s, seqs, round(time.time() - t0, 1)
        time.sleep(0.1)


def release(d):
    d.get("/release")
    t0 = time.time()
    while True:
        s = d.status()
        if s["seq"] == "released" or s["phase"] == "FAULT" or time.time() - t0 > 190:
            return s
        time.sleep(0.2)


def one(name: str) -> dict:
    what, knobs, _, _ = GROUNDS[name]
    out = os.path.join(H.RUNS, "leg_dart", name)
    os.makedirs(out, exist_ok=True)
    d = H.DartProc(out)
    try:
        d.get("/sim/set?" + knobs)
        time.sleep(1.0)
        d.get("/auto")
        s, seqs, secs = wait_end(d, 260)
        p = json.loads(d.get("/sim/state"))
        row = {"name": name, "ground": what, "phase": s["phase"], "verdict": s.get("ground"), "why": s.get("ground_why"),
               "s": secs, "warnings": s["warnings"], "leg_steps": [q for q in seqs if q.startswith("leg")],
               "leg_min_tail_mm": p["leg_min_tail_mm"], "drill_mm": p["drill_mm"], "kick_pos": p["kick_pos"], "rest_s": s["rest_s"]}
        end = release(d)
        row["release"] = end["seq"] if end["phase"] != "FAULT" else f"FAULT {end['fault']}"
        if name == "hot":
            try:
                d.get("/auto")
            except urllib.error.HTTPError:
                pass                      # refused: the event says why
            time.sleep(1.0)
            s = d.status()
            row["second_try"] = {"phase": s["phase"], "seq": s["seq"], "rest_s": s["rest_s"], "event": s["event"]}
        print(json.dumps(row), flush=True)
        return row
    finally:
        d.stop()


def scenarios() -> dict:
    table = {n: HG.Ground(n, w, k, h, False) for n, (w, k, h, whole) in GROUNDS.items() if whole}
    w, k, h, _ = GROUNDS["lawn"]       # the second shot finds the drill motors hot
    table["hot_reshoot"] = HG.Ground("hot_reshoot", w + ", then a second shot", k, h, True)
    return table


def mission(s) -> None:
    n = s.name
    s.name = "lg_" + n
    rig = HG.Watch(s, 2.0)
    try:
        res = rig.run()
        seen = {"ground": s.desc, "mission_state": res["mission_state"], "error": res["error"], "hung": res["hung"],
                "steps": res["steps"], "dart_at_anchor": getattr(rig, "anchors", []), "shots": res["plant"].get("shots"),
                "prompts": [[p["step"], p["text"], p["answer"]] for p in res["prompts"]],
                "seated_at_end": bool(res["plant"].get("seated")), "minutes": round(res["duration_s"] / 60, 1)}
        with open(os.path.join(rig.dir, "observed.json"), "w") as f:
            json.dump(seen, f, indent=1)
        print(f"=== {s.name}: {seen['mission_state']} ({seen['error']}), {seen['shots']} shots, seated {seen['seated_at_end']}, {seen['minutes']} min", flush=True)
    finally:
        rig.close()


def main() -> int:
    args = sys.argv[1:]
    table = scenarios()
    if not args or args == ["--list"]:
        for n, s in table.items():
            print(f"{n:12s} {s.desc}")
        return 0
    H.build()
    H.DART_SIM = leg_out_sim.build()
    if args[0] == "--dart":
        os.makedirs(os.path.join(H.RUNS, "leg_dart"), exist_ok=True)
        with ThreadPoolExecutor(3) as ex:
            rows = list(ex.map(one, args[1].split(",") if len(args) > 1 else GROUNDS))
        with open(os.path.join(H.RUNS, "leg_dart", "dart.json"), "w") as f:
            json.dump(rows, f, indent=1)
        return 0
    names = list(table) if args == ["all"] else args[0].split(",")
    if len(names) > 1:
        return max(subprocess.call([sys.executable, __file__, n]) for n in names)
    mission(table[names[0]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
