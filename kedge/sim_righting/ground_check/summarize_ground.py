#!/usr/bin/env python3
"""summarize_ground.py RUNDIR -> ground_check.json (all cases, all runs in short form) and the tables on the screen.  summarize_ground.py alone reads the json again."""
import json, sys, os, glob, math, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "ground_check.json"); FAR = 1.0   # m. About 1 m of loose line lies behind the dart: one that moves further is counted as lost


def wilson(k, n, z=1.96):
    if not n: return [0.0, 1.0]
    p = k / n; d = 1 + z * z / n; m = p + z * z / 2 / n; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n); return [round(100 * max(0, (m - h) / d), 1), round(100 * min(1, (m + h) / d), 1)]


def kind(r):
    if r["ok"]: return "ok"
    if r["gone"] > FAR: return "slid or rolled away"
    if r["why"] == "upright": return "drill on stone or wall" if r.get("stone") else "a drill too shallow" if r.get("up") else "tipped over again"
    if r["why"] == "fault": return "gave up lying right" if r["tiltG"] < 35 else "gave up on its back" if r["tiltG"] > 120 else "gave up on its side"
    return r["why"]


def gaps_of(r):   # arm angle at which each drill tip meets the ground, height of the second one then. A dart that already stands on its arms at their stop reads 2 to 3 mm (it rests on the thread's edge, not on the tip): counted as reached
    R = [v if v is not None else 49.75 if e <= 3 else None for v, e in zip(r["reach"], r["end"])]; r["reach"] = R
    if r.get("gap") is None: r["gap"] = max(0, max(r["end"])) if any(v is not None for v in R) else None
    if r["gap"] is not None and r["gap"] <= 3 and r["podDeg"] > 49.4: r["gap"] = 0
    return r


def case(rows):
    n = len(rows); ok = sum(r["ok"] for r in rows); up = [gaps_of(r) for r in rows if r["why"] == "upright"]; K = {}
    for r in rows: K[kind(r)] = K.get(kind(r), 0) + 1
    gaps = [r["gap"] for r in up if r.get("gap") is not None]; dep = [min(r["depth"]) for r in up if not r.get("stone")]
    q = lambda v, p: round(sorted(v)[min(len(v) - 1, int(p * len(v)))], 1) if v else None
    over = lambda k: sum((r.get(k) if r.get(k) is not None else r["tiltG"]) > 20 for r in up)   # false "upright": accepted, but the belly is more than 20 degrees off the ground
    low = [(r, a, m) for r in rows for a, m in r.get("rolls", []) if a < 42 and m > a + 3]        # arm rolls that began under 42 degrees and first got worse (only the newer runs store them)
    return dict(n=n, ok=ok, pct=round(100 * ok / n, 1), wilson95=wilson(ok, n), upright=(U := sum(r["tiltG"] < 45 and r["gone"] <= FAR for r in up)), upright_pct=round(100 * U / n, 1), upright_wilson95=wilson(U, n), said_upright=len(up), false_upright=over("tiltG"), false_upright_soil_under_it=over("tiltL"), false_upright_not_drilled_in=sum(r["tiltG"] > 20 and not r["ok"] for r in up), starts_under_42_that_got_worse=len(low), of_these_false_upright=sum(r["why"] == "upright" and r["tiltG"] > 20 for r, _, _ in low), ends=dict(sorted(K.items(), key=lambda x: -x[1])),
                arms_reach_both=sum(all(v is not None for v in r["reach"]) for r in up), one_drill_hangs_over_5mm=sum(1 for r in up if r.get("gap") is None or r["gap"] > 5), gap_mm=dict(median=q(gaps, .5), p95=q(gaps, .95), max=q(gaps, 1)),
                shallower_drill_mm=dict(p05=q(dep, .05), median=q(dep, .5)), arm_deg_needed_max=max((max(v for v in r["reach"] if v is not None) for r in up if any(v is not None for v in r["reach"])), default=None),
                time_s=dict(median=round(st.median(r["t"] for r in rows), 1), max=round(max(r["t"] for r in rows), 1)), moves=round(sum(r["moves"] for r in rows) / n, 1), on_back_at_first=sum(r["rest"] > 120 for r in rows),
                leg_stuck=sum(r["legStuck"] for r in rows), leg_torque_Nm_max=max(r["legT"] for r in rows), leg_sinks_mm_max=round(1000 * max(r["sink"] for r in rows), 1), moved_mm_median=round(1000 * st.median(r["gone"] for r in rows)))


if len(sys.argv) > 1:
    D = {"note": "simulated, never compared with a real dart", "columns": ["seed", "nose direction", "roll at the start", "how it ended", "tilt to the ground", "gap of the second drill mm", "drill depths mm", "time s"], "cases": {}}
    for f in sorted(x for x in glob.glob(sys.argv[1] + "/*.jsonl") if os.path.getsize(x)):
        rows = [json.loads(l) for l in open(f)]; [r.update(ok=r["ok"] and r["gone"] <= FAR) for r in rows]; k = os.path.basename(f)[:-6]
        c = case(rows); "soil_" in k or c.pop("leg_sinks_mm_max")   # stored finely enough only in the soil cases
        D["cases"][k] = dict(c, runs=[[r["seed"], r.get("phi"), r["roll0"], kind(r), r["tiltG"], r.get("gap"), r.get("depth"), r["t"]] for r in rows])
    s = json.dumps(D, separators=(",", ":")).replace('"cases":{', '"cases":{\n').replace(']]},"', ']]},\n"'); open(OUT, "w").write(s)
D = json.load(open(OUT))["cases"]


def line(k, c): print(f"{k:42s} up {c['upright']:3d}  ok {c['ok']:4d}/{c['n']:<4d} {c['pct']:5.1f} %  ({c['wilson95'][0]:.0f} to {c['wilson95'][1]:.0f})  hang>5 {c['one_drill_hangs_over_5mm']:3d}  gap med {c['gap_mm']['median']} max {c['gap_mm']['max']}  leg stuck {c['leg_stuck']}  {c['ends']}")


VERS = [("", "4.7"), ("v48_", "4.8"), ("noisy_", "4.8, shaking sensor")]


def add(ks):   # several cases together
    cs = [D[k] for k in ks if k in D]; t = {x: sum(c[x] for c in cs) for x in ("n", "ok", "upright", "said_upright", "false_upright", "false_upright_soil_under_it", "false_upright_not_drilled_in", "starts_under_42_that_got_worse", "of_these_false_upright")}; return t


def slopes(pre, kinds, lo, hi):   # all smooth ground cases of one version between two slopes
    out = []
    for k in D:
        v = "v48_" if k.startswith("v48_") else "noisy_" if k.startswith("noisy_") else "" if not k.startswith("noisy") else None
        if v != pre: continue
        p = k[len(v):].split("_"); p = ["slope"] + p if p[0] == "loam" else p
        if p[0] in kinds and len(p) == 4 and p[1] in ("loam", "drysand") and lo <= int(p[2]) <= hi: out.append(k)
    return out


if __name__ == "__main__":
    for k, c in D.items(): line(k, c)
    row = lambda t: f"{t['ok']:5d}/{t['n']:<5d} {100 * t['ok'] / t['n']:5.1f} % {str(wilson(t['ok'], t['n'])):14s} up {t['upright']:4d}  false {t['false_upright']:3d} (soil {t['false_upright_soil_under_it']}, not drilled in {t['false_upright_not_drilled_in']})  under 42 and worse {t['starts_under_42_that_got_worse']}, false {t['of_these_false_upright']}" if t["n"] else "-"
    print("\nALL TOGETHER, smooth ground (loam and dry sand)")
    for lo, hi in [(0, 5), (0, 10), (0, 15), (0, 0), (5, 5), (7, 7), (8, 8), (10, 10), (12, 12), (15, 15), (20, 20), (25, 25), (30, 30), (35, 35)]:
        for kinds in (("slope", "thrown"), ("slope",), ("thrown",)):
            for pre, v in VERS: print(f"{lo:2d} to {hi:2d}  {'+'.join(kinds):13s} {v:20s} {row(add(slopes(pre, kinds, lo, hi)))}")
    print("\nROUGH GROUND")
    for g in ("rough_bumps_50_5 rough_bumps_100_5 rough_bumps_200_5", "rough_bumps_50_10 rough_bumps_100_10 rough_bumps_200_10", "rough_bumps_50_20 rough_bumps_100_20 rough_bumps_200_20", "rough_bumps_100_40 rough_bumps_200_40", "rough_stone_20 rough_stone_40 rough_stone_60", "rough_furrow_rut_40_deep__150_apart rough_furrow_furrow_60_deep__250_apart rough_furrow_furrow_100_deep__400_apart", "rough_wall_flank_0 rough_wall_flank_30", "rough_wall_nose_0 rough_wall_nose_30", "rough_wall_tail_0 rough_wall_tail_30", "rough_wall15_0 rough_wall15_20"):
        for pre, v in VERS: print(f"{g[:32]:34s} {v:20s} {row(add([pre + k for k in g.split()]))}")
    print("\nALL RUNS OF ONE KIND")
    for g in ("rough_", "soil_", "motor_", "battery_", "line_"):
        for pre, v in VERS: print(f"{g:10s} {v:20s} {row(add([k for k in D if k.startswith(pre + g)]))}")
    print("runs", sum(c["n"] for c in D.values()))
