"""Your nail readings in, prediction out: today's dart, the fork, one test screw turned by hand.
    python predict.py my_readings.csv            the table of NAIL_TEST.md (columns as in nail_readings_example.csv)
    python predict.py --t7 T7_soil.csv           the dropped rod of test T7 (rougher)
Force on the rod = scale reading + weight of scale and board (own_g) - friction_kg (what the scale shows when you pull the rod straight out again)."""
import csv, sys, math
G = 9.81
T7_KIND = {"bed_dug": "dug bed", "loam_settled": "settled loam", "sand_dry": "dry sand", "sand_damp": "damp sand", "lawn_hard": "firm lawn"}      # names of testkit/templates/COLUMNS.md
def pressure(kg, own_g, friction_kg, rod_mm):
    """MPa on the end of the rod"""
    F = (kg + own_g / 1000 - friction_kg) * G
    if F <= 0: raise ValueError("friction is larger than the push: check this line")
    return F / (math.pi * rod_mm ** 2 / 4)
def drop_pressure(rod_g, drop_cm, depth_mm, rod_mm): return rod_g / 1000 * G * (drop_cm / 100 + depth_mm / 1000) / (depth_mm / 1000) / (math.pi * rod_mm ** 2 / 4)      # same formula as testkit/analyse.py
def read_nail(path):
    """{soil: [spot, spot, ...]}, spot = {depth mm: MPa}, and remarks"""
    from model import SOILS
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8-sig")) if (r.get("kg") or "").strip()]; out = {}; say = []; share = {}
    f = lambda r, k: float(r[k].replace(",", "."))
    for i, r in enumerate(rows, 2):
        s = r["soil"].strip().lower()
        if s not in SOILS: raise ValueError(f"line {i}: soil '{r['soil']}' is not one of {', '.join(SOILS)}")
        r["soil"] = s
        if not 1 <= f(r, "rod_mm") <= 20 or not 5 <= f(r, "depth_mm") <= 300 or not 0 <= f(r, "kg") <= 60 or not 0 <= f(r, "own_g") <= 5000: raise ValueError(f"line {i}: a number is outside what is possible (rod 1 to 20 mm, depth 5 to 300 mm, 0 to 60 kg, own weight in GRAMS)")
        if (r.get("friction_kg") or "").strip(): share.setdefault((s, f(r, "depth_mm")), []).append(f(r, "friction_kg") / (f(r, "kg") + f(r, "own_g") / 1000))
    for r in rows:
        s, d = r["soil"], f(r, "depth_mm"); tot = f(r, "kg") + f(r, "own_g") / 1000
        if (r.get("friction_kg") or "").strip(): fr = f(r, "friction_kg")
        elif (s, d) in share: fr = tot * sum(share[s, d]) / len(share[s, d])
        else: fr = 0.; say.append(f"{s}, {d:g} mm: friction never measured, so the hardness comes out too high")
        out.setdefault(s, {}).setdefault((r.get("date"), r["place"], r["spot"]), {})[d] = pressure(f(r, "kg"), f(r, "own_g"), fr, f(r, "rod_mm"))
    return {s: list(v.values()) for s, v in out.items()}, sorted(set(say))
def read_t7(path):
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        s = T7_KIND.get((r.get("soil_kind") or "").strip())
        if not s or not all((r.get(k) or "").strip() for k in ("rod_mm", "rod_g", "drop_cm")): continue
        for k in range(1, 6):
            if (r.get(f"rod{k}_mm") or "").strip() and float(r[f"rod{k}_mm"]) > 0: d = float(r[f"rod{k}_mm"]); out.setdefault(s, []).append({d: drop_pressure(float(r["rod_g"]), float(r["drop_cm"]), d, float(r["rod_mm"]))})
    return out, ["dropped rod: a fast blow reads higher than a slow push, so take this as the hard end"]
def verdict(p): return "will go in" if p >= 80 else "may go in" if p >= 20 else "will not go all the way in"
def predict(spots, soil, N=60):
    import numpy as np; from model import job, share
    _, r = job((soil, dict(spots=spots), N, True)); lohi = lambda f: sorted((f(0), f(1))); q = lambda v: [float(x) for x in np.percentile(v, (10, 50, 90))]
    o = dict(q=q([x for s in spots for x in s.values()]), spots=len(spots)); o["dart"] = {t: lohi(lambda k: share(r["dart"][t, k])) for t in ("slack", "200 g", "300 g")}; o["push"] = lohi(lambda k: float(np.median(r["need"][k])))
    o["dart_full"] = q(r["dart_full"]); o["fork"] = lohi(lambda k: share(r["fork"][k])); o["fork_plain"] = lohi(lambda k: share(r["fork", "plain", k])); o["fork_deep"] = lohi(lambda k: 1e3 * float(np.median([x[1] for x in r["fork"][k]])))
    o["fork_N"] = q(r["fork_N", 0] + r["fork_N", 1]); o["hand"] = lohi(lambda k: float(np.median(r["hand"][k]))); return o
def text(soil, o):
    rng = lambda v, u: f"{v[0]:.0f}{u}" if round(v[0]) == round(v[1]) else f"{v[0]:.0f} to {v[1]:.0f}{u}"; far = lambda x: "not even from 150 mm" if x > 900 else f"from {x:.0f} mm"
    m = lambda v: verdict(sum(v) / 2)
    return "\n".join([f"\n{soil.upper()}: {o['spots']} spots, hardness {o['q'][1]:.2f} MPa (most between {o['q'][0]:.2f} and {o['q'][2]:.2f})",
        f"  today's dart: {m(o['dart']['300 g'])}. Both drills in, rope pulled with 300 g: {rng(o['dart']['300 g'], ' %')}, 200 g: {rng(o['dart']['200 g'], ' %')}, slack: {rng(o['dart']['slack'], ' %')}",
        f"      push that one drill needs: {o['push'][0]:.1f} to {o['push'][1]:.1f} N (it has 0.2 to 1.6). If it gets in it should hold {o['dart_full'][1]:.0f} N ({o['dart_full'][0]:.0f} to {o['dart_full'][2]:.0f})",
        f"  fork: {m(o['fork'])}. With hammer fully in: {rng(o['fork'], ' %')}, without: {rng(o['fork_plain'], ' %')}. Middle depth {rng(o['fork_deep'], ' mm')} of 170, hold {o['fork_N'][1]:.0f} N ({o['fork_N'][0]:.0f} to {o['fork_N'][2]:.0f})",
        f"  one test screw by hand, no push: goes on by itself {far(o['hand'][0])} (kind sum) or {far(o['hand'][1])} (strict sum)"])
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    try: d, say = read_t7(a[1]) if a[0] == "--t7" else read_nail(a[0])
    except ValueError as e: sys.exit(f"Please correct the table. {e}")
    if not d: sys.exit("No readings found in this file.")
    print("Calculated from your readings, not tested. The two ends of each range are two ways to do the sum.")
    from multiprocessing import Pool
    with Pool(min(4, len(d))) as p: res = p.starmap(predict, [(v, s) for s, v in d.items()])
    for (s, v), o in zip(d.items(), res):
        print(text(s, o))
        if len(v) < 5: print("  only", len(v), "spots: too few, take at least 10")
    for x in say: print("remark:", x)
