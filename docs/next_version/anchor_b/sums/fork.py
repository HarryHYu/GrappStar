"""The chosen anchor: a stiff fork with two straight screws that turn against each other. All final numbers. Run: python fork.py (under a minute). Writes fork.json"""
from start import *
P = dict(D=.016, core=.006, spike=.012, Lt=.095, L=.170, gap=.030, m=.130, v=8.0, lean=112, T=.18, blow=.040, eff=.5, spring=4.0, blows=150)
SL = math.sin(R(P["lean"]))
def width(L): return lambda s: P["D"] if L - P["spike"] - P["Lt"] <= s <= L - P["spike"] else P["core"]
def group(so, L, up):
    """two screws 30 mm apart can share one wedge of soil: never more than one block as wide as both together"""
    w = width(L); one = way_a(so, L, w, P["lean"], 0, up); both = way_a(so, L, lambda s: w(s) + P["gap"], P["lean"], 0, up); return one, min(2., both / max(one, 1e-9))
def hold2(so, L, up):
    a, k = group(so, L, up); return k * a, k * way_b(so, L, width(L), P["lean"], 0, up)
def go_in(so, L0, hammer):
    """from the landing depth on: (depth reached, blows used, what stopped it)"""
    L = L0; used = 0.; W = P["m"] * 9.81 / 2 * SL
    while L < P["L"]:
        q = so["qc"] * (min(1, L / .1) if so["c"] < 400 else 1); need = q * (math.pi * P["core"] ** 2 / 4 * so["turn"] + (P["D"] - P["core"]) / 2 * .0012)
        gr = grip(so, L, P["D"], P["Lt"], SL, so["rem"], P["spike"]); lack = need - gr - W
        if torque(so, L, P["D"], P["Lt"], SL, so["rem"], P["spike"]) > P["T"]: return L, used, "turning force"
        if lack > 0:
            if not hammer: return L, used, "does not feed"
            if 2 * (gr + W) < P["spring"]: return L, used, "recoil lifts it"
            used += 2 * lack * .002 / (P["blow"] * P["eff"])
            if used > P["blows"]: return L, used, "out of blows"
        L += .002
    return P["L"], used, "all the way in"
def job(nm):
    r = []; E = .5 * P["m"] * P["v"] ** 2
    for so, kw in soils(nm, 60):
        L0 = min(P["L"], impact(so, E, P["D"], P["core"], P["spike"])); d = {}
        full = min(P["L"], reach(so, P["D"], P["Lt"], P["L"], P["T"], SL, so["rem"])); d["full"] = hold2(so, full, kw["rope_up"]); d["Lfull"] = full
        for h in (0, 1): L, n, why = go_in(so, L0, h); d[h] = (L, n, why, hold2(so, L, kw["rope_up"]))
        d["L0"] = L0; r.append(d)
    return nm, r
def stat(v): a = [x[0] for x in v]; b = [x[1] for x in v]; return [min(np.percentile(a, 10), np.percentile(b, 10)), math.sqrt(np.median(a) * np.median(b)), max(np.percentile(a, 90), np.percentile(b, 90)), np.median(a), np.median(b)]
if __name__ == "__main__":
    from multiprocessing import Pool; from collections import Counter
    with Pool() as p: res = dict(p.map(job, SOILS, chunksize=1))
    out = {}
    for nm, r in res.items():
        o = dict(landing_mm=1e3 * np.median([d["L0"] for d in r]), torque_depth_mm=1e3 * np.median([d["Lfull"] for d in r]), hold_if_in=[round(float(x), 1) for x in stat([d["full"] for d in r])])
        for h, t in ((0, "plain"), (1, "hammer")):
            o[t] = dict(all_in=float(np.mean([d[h][0] >= d["Lfull"] - .003 for d in r])), depth_mm=1e3 * float(np.median([d[h][0] for d in r])), hold=[round(float(x), 1) for x in stat([d[h][3] for d in r])], blows=float(np.median([d[h][1] for d in r])), stop=dict(Counter(d[h][2] for d in r)))
        out[nm] = o; m = MED[nm]
        print(f"{nm:13s} lands {o['landing_mm']:.0f} mm deep; the motor could turn it to {o['torque_depth_mm']:.0f}; hold if in there: best {o['hold_if_in'][1]:.0f} ({o['hold_if_in'][0]:.0f} to {o['hold_if_in'][2]:.0f}), A {o['hold_if_in'][3]:.0f} B {o['hold_if_in'][4]:.0f};  torque skin {torque(m, .17, .016, .095, SL, .75, .012):.2f} energy {torque2(m, .17, .016, .095, SL):.2f} N m")
        for t in ("plain", "hammer"): q = o[t]; print(f"     {t:7s} fully in {100*q['all_in']:.0f} %  depth {q['depth_mm']:.0f}  hold {q['hold'][1]:.0f} ({q['hold'][0]:.0f} to {q['hold'][2]:.0f})  blows {q['blows']:.0f}  {q['stop']}")
    json.dump(out, open(os.path.join(HERE, "fork.json"), "w"), indent=1)
    # how much hangs on the guessed hardness and on the guessed share of a blow
def sens(a):
    k, eff, nm = a; P["eff"] = eff; E = .5 * P["m"] * P["v"] ** 2; g = []; pl = []
    for so, kw in soils(nm, 60):
        so["qc"] *= k; L0 = min(P["L"], impact(so, E, P["D"], P["core"], P["spike"])); full = reach(so, P["D"], P["Lt"], P["L"], P["T"], SL, so["rem"])
        g.append(go_in(so, L0, 1)[0] >= full - .003); pl.append(go_in(so, L0, 0)[0] >= full - .003)
    return a, 100 * np.mean(pl), 100 * np.mean(g)
if __name__ == "__main__":
    print("fully in, % plain / with hammer, if the soil is k times as hard and a blow gives the share eff")
    with Pool() as p: r = p.map(sens, [(k, e, n) for k, e in ((.5, .5), (1, .5), (2, .5), (1, .25), (2, .25)) for n in SOILS])
    for i in range(0, len(r), 5): print(f"   k {r[i][0][0]} eff {r[i][0][1]}: " + ", ".join(f"{a[2]} {x:.0f}/{y:.0f}" for a, x, y in r[i:i + 5]))
