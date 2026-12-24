#!/usr/bin/env python3
"""KNOWN, NOT REPAIRED: whole missions that show what the machine cannot do yet. They are allowed to fail.

    python3 systest/known_gaps.py                 all of them, one after the other, about 25 minutes
    python3 systest/known_gaps.py known_drag20    one
    python3 systest/known_gaps.py --list

Not part of the 23 missions, of batch.sh or of again.py. Each one measures ONE number and holds it against the number it would have to be.
The needed numbers are worked out in NEED below. Result: systest/results/KNOWN_GAPS.json and KNOWN_GAPS.md. Exit code 0 when all ran, also when
they fail: only a mission that did not run at all is an error. When a gap is closed the table says "works": then write it on the student's page too.

All three programs run in real time here (the 23 missions run the launcher at double speed), so the seconds are the machine's seconds.
Everything is a simulation: no motor, no battery, no soil. The soil is one number, the pull at which the dart begins to slide."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H                      # noqa: E402

OUT = os.path.join(H.HERE, "results")
G = 9.81
# ---------------------------------------------------------------------------------------------- what it would have to be, and why
ROVER_KG, SET_KG = 3.0, 6.6              # the smallest rover of our papers, and launcher + battery + dart on it (docs/NUMBERS.md, calculated)
SHARE, SHARE_DEAD = 0.3, 1.3             # pull / weight for a rover dug in to the axles: wheels turning slowly, wheels dead (docs/NUMBERS.md, from guesses)
DRILL_M = 0.05                           # the drills are 5 cm in the ground at most (kedge, drawing)
NEED = {
    "pull_n": round(SHARE * (ROVER_KG + SET_KG) * G),            # 28 N
    "pull_dead_n": round(SHARE_DEAD * (ROVER_KG + SET_KG) * G),  # 122 N: more than the winch may ever pull (50 N)
    "slide_m": DRILL_M,                  # a dart that has slid by the depth of its own drills has left the hole it was holding in
}


def say(rig, text):
    rig.note("info", msg=text)


class Gap(H.Scenario):
    """samples the pretend world 10 to 20 times a second"""
    def __init__(self, name, desc, measure, **kw):
        self.log, self.measure = [], measure
        super().__init__(name, desc, checks=[("ran to an end", lambda r, res: (not res["hung"], res["mission_state"]))], expect_faults=True, timeout_s=1500, **kw)
        self.triggers = [("watch (never fires)", self._watch, None)] + self.triggers

    def _watch(self, rig):
        p = rig.plant_last
        self.log.append((time.time() - rig.t0, rig.step(), p.get("state"), float(p.get("tension") or 0), float(p.get("lineOut") or 0), (rig.app.base.tel or {}).get("line_m")))
        return False


def first_prompt_after(rig, t):
    """the first thing the person is told after t, with its time"""
    for l in open(os.path.join(rig.dir, "timeline.jsonl")):
        r = json.loads(l)
        if r["kind"] == "prompt" and r["t"] > t: return r["t"], r["text"].replace("\n", " ")
    return None, "nothing"


def tow_peak(sc): return max([n for _, step, _, n, _, _ in sc.log if step == "TOW"], default=0.0)


# ---------------------------------------------------------------------------------------------- 1 the dart is dragged
def m_drag(rig, res):
    sc = rig.sc; pull = [x for x in sc.log if x[1] == "TOW" and x[3] > 0.95 * sc.slip_n]
    if not pull: return None
    t0, l0 = pull[0][0], pull[0][4]
    t1, text = first_prompt_after(rig, t0); told = [x for x in sc.log if t1 and x[0] <= t1]
    slid = l0 - told[-1][4] if told else None
    later = [x for x in pull if x[4] <= l0 - DRILL_M]; need_s = later[0][0] - t0 if later else None
    return {"what": "seconds until the person is told that something is wrong", "got": round(t1 - t0), "need": round(need_s, 1), "unit": "s", "ok": t1 - t0 <= need_s,
            "also": {"slid_m": round(slid, 2), "need_slid_m": DRILL_M, "told": text[:200], "says_dart_is_coming": bool(re.search(r"slid|drag|moving|pulled out", text, re.I))}}


# ---------------------------------------------------------------------------------------------- 2 and 3 the battery
def sag(rig):
    rig.base.set(vbatOverride=9.0); H.later(3.0, lambda r: r.base.set(vbatOverride=-1))(rig)


def m_pull(rig, res):
    best = tow_peak(rig.sc)
    faults = [e.get("code") for e in rig.events if e.get("evt") == "FAULT"]
    pr = [p["text"].replace("\n", " ")[:150] for p in res["prompts"] if p["step"] in ("CHECK", "TOW") and "failed" in p["text"]]
    tow = [x for x in rig.sc.log if x[1] == "TOW"]
    return {"what": "highest pull on the dart in the tow", "got": round(best, 1), "need": NEED["pull_n"], "unit": "N", "ok": best >= NEED["pull_n"],
            "also": {"faults": faults, "told": pr[:4], "rope_out_m": round(tow[0][4], 1), "rope_length_known": tow[len(tow) // 2][5] is not None}}


RETRY = {"BROWNOUT": "Retry", "BASE_RESET": "Retry"}



GAPS = {s.name: s for s in (
    Gap("known_drag20", "the soil lets the dart slide at 20 N, flat and quietly, while the winch tows", m_drag, slip_n=20.0, stiff=True),
    Gap("known_sag", "the battery sags for 3 s in the tow, then it is well again, and the person presses Retry", m_pull, policy=RETRY,
        triggers=[("sag", H.plant_state("TOW", step="TOW", delay=0.5), sag)]),
    Gap("known_power_creep", "the power goes for 2 s while the winch winds in and the drills go in", m_pull, policy=RETRY,
        triggers=[("power cut", H.in_state("CREEP", "ANCHOR", delay=1.0), lambda r: r.restart_base(2.0))]),
)}


def one(name):
    sc = GAPS[name]; rig = H.Rig(sc, 1.0)
    try:
        res = rig.run(); m = sc.measure(rig, res)
        if m is None or res["hung"]: say(rig, "no result"); return 1
        m = {"mission": name, "desc": sc.desc, "end": res["mission_state"], "steps": res["steps"], **m}
        m["pull_curve"] = [[round(t - sc.log[0][0], 1), s, st, n, l] for i, (t, s, st, n, l, _) in enumerate(sc.log) if s in ("CHECK", "TOW") and i % 10 == 0]
        json.dump(m, open(os.path.join(rig.dir, "gap.json"), "w"))
        print(json.dumps({k: v for k, v in m.items() if k != "pull_curve"}, indent=1)); return 0
    finally: rig.close()


def paper(rows, versions):
    word = lambda r: "**works**" if r["ok"] else "**known, not repaired**"
    o = ["# Known, not repaired: three weak places, each measured once in the simulation", "", "Made by `systest/known_gaps.py`, do not change by hand. " + versions + " All of it is simulated: no motor, battery or soil.", "",
         "| Mission | What is measured | Got | Would have to be | State |", "|---|---|---|---|---|"]
    o += [f"| `{r['mission']}`: {r['desc']} | {r['what']} | {r['got']} {r['unit']} | {'at most' if r['unit'] == 's' else 'at least'} {r['need']} {r['unit']} | {word(r)} |" for r in rows]
    o += ["", "**Why these numbers:**", "",
          f"- **{NEED['pull_n']} N:** a rover dug in to its axles whose wheels still turn slowly needs about {SHARE} times its weight (from guesses, `docs/NUMBERS.md`). {ROVER_KG:g} kg of rover and {SET_KG} kg of machine on it: {SHARE} x {ROVER_KG + SET_KG:g} kg x {G} = {NEED['pull_n']} N. With dead wheels it would be {NEED['pull_dead_n']} N, more than the winch may ever pull (50 N).",
          f"- **The seconds:** the drills stand {DRILL_M * 100:.0f} cm deep at most. A dart that has slid that far has left the hole that held it. The seconds are the time in which the winch winds in those {DRILL_M * 100:.0f} cm at that pull.", ""]
    if any(r["mission"] == "known_power_creep" for r in rows):
        o.append(f"- **What a repair of the power cut would need:** the launcher allows 11.1 N when it does not know how much rope is out, {NEED['pull_n']} N from 1.3 m of rope on and 40 N from 2.3 m on (its own formula, three springs). So it need not know the length well. \"At least 1.3 m are out\" would do.")
    for r in rows:
        a = r["also"]
        if "slid_m" in a: o.append(f"- `{r['mission']}`: the dart had slid {a['slid_m']} m when the person was told. The words: \"{a['told']}\". Do they say that the dart is coming? {'Yes' if a['says_dart_is_coming'] else '**No**'}.")
        else: o.append(f"- `{r['mission']}`: faults {', '.join(a['faults']) or 'none'}; {a['rope_out_m']} m of rope were out, and the launcher {'knew it' if a['rope_length_known'] else '**did not know it any more**'}. Told as failed: " + ("; ".join(f'"{t}"' for t in a["told"]) or "nothing") + ".")
    return "\n".join(o) + "\n"


def main() -> int:
    a = sys.argv[1:]
    if a == ["--list"]: print("\n".join(f"{n:22} {s.desc}" for n, s in GAPS.items())); return 0
    if a[:1] == ["--one"]: return one(a[1])
    H.build(); names = a[0].split(",") if a else list(GAPS); bad = 0
    for n in names: bad |= subprocess.call([sys.executable, os.path.abspath(__file__), "--one", n])       # a process each: the pictures of a run are several hundred MB
    if bad: return 1
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, "KNOWN_GAPS.json"); old = json.load(open(f))["missions"] if os.path.exists(f) else {}
    old.update({n: json.load(open(os.path.join(H.RUNS, n, "gap.json"))) for n in names})
    import again
    v = again.now(); json.dump({"what": v, "missions": {n: old[n] for n in GAPS if n in old}}, open(f, "w"), indent=1)
    open(os.path.join(OUT, "KNOWN_GAPS.md"), "w", encoding="utf-8").write(paper([old[n] for n in GAPS if n in old], f"Dart program {v['dart']}, launcher program {v['launcher']}, {v['day']}."))
    print(open(os.path.join(OUT, "KNOWN_GAPS.md"), encoding="utf-8").read()); return 0


if __name__ == "__main__":
    sys.exit(main())
