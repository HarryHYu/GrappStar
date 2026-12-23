"""Rest of the sums: bending of the rods, does it stay standing before it drills, hammer share, comparison of the ways to hold, what the launcher weighs. Run: python extra.py (under a minute)"""
from fork import *
import json
M = json.load(open(os.path.join(HERE, "mass.json"))); G = 9.81
def bend():
    print("== bending of one 4 mm steel rod (whole anchor in, load shared equally), by the soil balance of way A, line 6 mm above the ground")
    for nm in ("settled loam", "firm lawn"):
        m = MED[nm]; so = dict(c=m["c"], phi=m["phi"], g=m["g"], d=10.); T, Mb = stake(so, .17, .016, 90, 0, 6, n=30, wfun=width(.17), detail=True)
        for pull in (30., 40.): mm = Mb / T * pull + pull * .006; print(f"   {nm}: pull {pull:.0f} N on one rod: {mm:.2f} N m, {mm/(math.pi*.004**3/32)/1e6:.0f} MPa (cheap drill rod or spring wire yields above about 500: from memory)")
    print(f"   twist .18 N m: {.18/(math.pi*.004**3/16)/1e6:.0f} MPa in the rod; gear teeth: {.18/.015:.0f} N at most, {6*12*2.2/(3*1.9**2)/1:.0f} MPa in a printed tooth root (3 wide, 1.9 thick) if one motor carries all")
    print(f"   printed thread, one turn carries 10 N at 2.5 mm: {6*10*2.5/(35*2.4**2):.1f} MPa")
def stands():
    print("== stays up after landing? tipping moment of its weight, leaning 22 deg, against the soil (way B), both prongs, times; and side pull of the line at the plate that throws it over")
    for nm in SOILS:
        r = []; pl = []
        for so, _ in soils(nm, 60):
            L = min(.17, impact(so, .5 * M["m"] * 64, P["D"], P["core"], P["spike"])); n = 60; s = (np.arange(n) + .5) * L / n; w = np.array([width(L)(q) for q in s]); Kp = math.tan(R(45 + so["phi"] / 2)) ** 2
            p = 2 * (3 * Kp * so["g"] * s + np.minimum(3 + .5 * s / w, 9) * so["c"]) * w * L / n; F = lambda arm: min(float((p * abs(s - x)).sum() / (x + arm)) for x in np.linspace(.1 * L, .98 * L, 40))
            side = M["m"] * G * math.sin(R(22)); r.append(F(M["xcg"] - L) / side); pl.append(F(.172 - L))
        print(f"   {nm:13s} safety {np.percentile(r,10):.1f} / {np.median(r):.1f} (worst tenth / middle), line pull it stands {np.percentile(pl,10):.1f} / {np.median(pl):.1f} N")
def hammer():
    h = M["hammer"]; a = M["m"] - h; v = math.sqrt(2 * P["blow"] / h)
    print(f"== hammer: sliding part {h*1e3:.0f} g, rods and screws {a*1e3:.0f} g, {v:.1f} m/s, share of a blow that drives the rods: " + ", ".join(f"{100*(h+e*e*a)/(h+a):.0f} % (bounce {e})" for e in (0, .3, .5)), "(pile formula). 3 blows a turn need", round(3 * P["blow"] / 2 / math.pi, 3), "N m")
def cjob(a):
    nm, cl = a; L, w, lean, k = COMP[nm]; q = [(k * way_a(so, L, w, lean, 0, kw["rope_up"]), k * way_b(so, L, w, lean, 0, kw["rope_up"])) for so, kw in draws(cl, 24)]; return a, np.median(np.array(q), 0)
W16 = lambda s: .016
COMP = {"one screw 61 mm deep-in, like one of today's": (.061, W16, 90, 1), "one screw 170 mm, upright": (.17, W16, 90, 1), "one screw 170, leans 22 to the rover": (.17, W16, 112, 1), "one screw 170, leans 22 away (swinging arms)": (.17, W16, 68, 1),
        "7 mm rod 170 with a 35 mm plate low down": (.17, bands(.035, .13, .145, .007), 112, 1)}
def launcher():
    m = M["m"]; E = .5 * m * 64; sled = .045; spr = .095; st = E * (m + sled + spr / 3) / m / .85; print(f"== launcher: {E:.1f} J in the dart, {st:.1f} J in the springs (today 14.8)")
    rows = [("winch motor, 25 mm class, for 80 N on a 20 mm drum", 105, "G"), ("drum, plates, ratchet, line 10 m, low roller", 130, "G"), ("computer board, driver, wires, box", 110, "G"), ("two aluminium rails 15 x 15 x 1.5, 40 cm", 92, "C"), ("sled", 45, "G"), ("two of today's springs", 95, "C"), ("ends, stops, muzzle, trigger", 130, "G"), ("tilt hinge with servo", 120, "G")]
    for r in rows: print(f"   {r[0]:55s} {r[1]:4d} g {r[2]}")
    s = sum(r[1] for r in rows); print(f"   sum {s} g, with 20 % reserve {1.2*s:.0f} g, with dart {s+m*1e3:.0f} / {1.2*s+m*1e3:.0f} g")
    f = json.load(open(os.path.join(HERE, "fork.json")))
    for nm in SOILS: h = f[nm]["hammer"]["hold"]; print(f"   {nm:13s} hold {h[1]:.0f} N moves, all together, on a 30 degree slope with freely rolling wheels (drag 0.2): {h[1]/G/(.5+.2*.866):.1f} kg; 15 degrees loose (0.3): {h[1]/G/(math.sin(R(15))+.3*math.cos(R(15))):.1f} kg")
    print(f"   line drum on the screw heads (the pull turns the screws, 8 mm radius): needs {.16/.008:.0f} N on each line in loam while the thread still has to feed")
if __name__ == "__main__":
    bend(); stands(); hammer()
    from multiprocessing import Pool
    with Pool() as p: r = dict(p.imap_unordered(cjob, [(n, c) for n in COMP for c in CLS], chunksize=2))
    print("== ways to hold, one anchor, middle N by way A / way B: " + ", ".join(CLS))
    for n in COMP: print(f"   {n:48s}" + "  ".join(f"{r[n,c][0]:4.0f}/{r[n,c][1]:3.0f}" for c in CLS))
    launcher()
