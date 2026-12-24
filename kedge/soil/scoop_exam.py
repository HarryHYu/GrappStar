"""The exam for the scoop: do the two sums behind it (sum C = docs/next_version/anchor_c/dragsim.py, sum A = docs/next_version/anchor_a/sums/dragsim.py) foresee what others
MEASURED on small plates and anchors in dry sand and dry grains? Result: SOIL_CHECK.md, part 7b.   python3 kedge/soil/scoop_exam.py   (numpy, numba, under a minute)
Nothing was fitted here. Which cases a sum had already seen when it was made stands beside them: those prove little."""
import math, os, sys; sys.dont_write_bytecode = True
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ONE = H + "/../../docs/next_version/one_scoop"; sys.path.insert(0, ONE); _a = sys.argv; sys.argv = ["swap"]
import swap; from swap import simA, simC, FIT; sys.argv = _a
import validate                                          # the ship anchor model, as sum C drew it
sys.path.insert(0, ONE + "/../which_ground/pull_check"); import own_pull as LI
R = math.radians



def _fc(E, v, phi, g):
    o = np.zeros(4); simC.forces(np.zeros(4), np.array([v[0], v[1], 0., 0.]), np.array([(1, x, z, nx, nz, A, w, 0) for x, z, nx, nz, A, w in E], float), simC.soil(phi, g), np.array(simC.PAR, float), o); return o[0], o[1]


def _fa(E, v, n, g):
    k = simA.pack(swap.rivalA(), simA.Soil("x", g, 0, 33, 22, *n)); f = np.array([simA.strip(k, z, v[0], v[1], nx, nz, A, .05) for x, z, nx, nz, A, w in E]); return f.sum(0)


def plate(w, L, mid, tilt, way, both):
    """faces of a plate: w wide, L long along the slope, its middle `mid` deep"""
    t = R(tilt); n = (math.sin(t), math.cos(t)); E = []
    for i in range(20):
        s = ((i + .5) / 20 - .5) * L; x, z = s * math.cos(t), -mid - s * math.sin(t)
        for sg in ((1, -1) if both else (1,)): E.append((x, z, sg * n[0], sg * n[1], w * L / 20, w))
    return [e for e in E if e[1] < 0]


def against(f, way): return -(f[0] * math.cos(R(way)) + f[1] * math.sin(R(way)))


def two(w, L, mid, tilt, way, phi, g):
    v = (.05 * math.cos(R(way)), .05 * math.sin(R(way))); c = against(_fc(plate(w, L, mid, tilt, way, True), v, phi, g), way); a = [against(_fa(plate(w, L, mid, tilt, way, False), v, n, g), way) for n in FIT]; return c, float(np.median(a)), min(a), max(a)


rows = []
def add(group, name, measured, c, a, seen="", ours=None): rows.append((group, name, measured, c, a, seen, ours))      # ours: sum C with the friction we would have taken for loose sand, 33 degrees


def plates():
    for d, m0, m in ((10, .3, .6), (20, .9, 1.8), (30, 1.9, 3.7), (40, 2.9, 6.5)):
        c, a, *_ = two(.03, d / 1e3, d / 2e3, 90, 0, 38.1, 14.5e3); add("upright plate", f"steel plate 30 mm wide, from the surface to {d} mm, dry sand, after 25 cm", m, c, a)
    for nm, rho, ph, z in (("poppy seeds, loose", 1.1 * .58, 36, .248), ("poppy seeds, packed", 1.1 * .62, 47, .488), ("glass 0.3 mm, loose", 2.5 * .58, 25, .194), ("glass 0.3 mm, packed", 2.5 * .62, 35, .371), ("glass 3 mm, packed", 2.6 * .63, 21, .214)):
        for tilt, gr in ((90, "upright plate"), (28, "blade tilted like our scoop")):
            m = z * abs(float(LI.alpha(R(tilt), 0.)[1])) * 5.08 * 3.81 * 2.54; c, a, *_ = two(.0254, .0381, .0508, tilt, 0, ph, rho * 9810); add(gr, f"plate 38 x 25 mm, 51 mm deep, {'upright' if tilt == 90 else '28 degrees, nose down'}, {nm}", m, c, a)
    for B, HB, m, ph, g in ((.1524, 1, 102, 43, 14850), (.1524, 2, 363, 42.2, 14810), (.1524, 3, 621, 41.9, 14800), (.3048, 1, 601, 42.7, 14910)):
        c, a, *_ = two(B, B, HB * B, 40, 50, ph, g); o = two(B, B, HB * B, 40, 50, 33, g)[0]; add("buried plate, pulled slanting up", f"plate {B * 1e3:.0f} x {B * 1e3:.0f} mm, {HB * B * 1e3:.0f} deep, loose dry sand, pulled 40 degrees off straight up", m, c, a, ours=o)


def anchors():
    for nm, an, S, drag, st, m in validate.cases()[:4]:
        r = simC.simulate(an, S, drag, step=.001); k = int(.93 * len(r["T"]))
        ch = swap.simA.Anchor("ship anchor model", .0715, .0903, .010, .138, .012, .010, 35, .63, .15, 0, 1.5e-3, .6, 1.0); a = np.median([simA.run(ch, simA.Soil("x", S[0], 0, 33, 22, *n), .6, .002)[-30:, 1].mean() for n in FIT])
        add("whole anchor", "ship anchor model, blade 71 x 90 mm, " + nm.split(", ")[1], m["F"], r["T"][k:].mean(), a, "both sums were fitted to it")
    c = np.median([swap.design.pull(swap.design.rival(), s, 1.2, start=simC.on_ground(swap.design.rival()))["T"].max() for s in swap.SC]); a = np.median([simA.run(swap.rivalA(), s, 1.2, .002, line0=3.5)[:, 1].max() for s in swap.SA]); add("whole anchor", "thrown plough 250 g, about 110 x 100 mm", 75, c, a, "sum A was fitted to it")
    for HB, m, ph, g in ((1, 272, 43, 14850), (1.5, 945, 41.1, 14660)):
        an = simC.Anchor((.2544, .1469), 0, .39, .15, 2.32, .076, fixed=True, line_d=.006); an.plate(1, 0, .1524, 0, .1524, .0127, wref=.1524); an.cross(1, .1524, -.00635, .00635, .1524, n=2); an.bar(0, (0, 0), (.2544, .1469), .025, .019)
        r, r2 = (simC.simulate(an, simC.soil(p, g), .25, start=(-HB * .1524, 0., 0.), k=2e4, ks=3e4, step=.001) for p in (ph, 33)); eye = HB * .1524 - .1469
        q = simA.Anchor("buried", .1524, .1524, .0127, .2937, .025, .019, 30, 2.71, .15, 0, 6e-3, .999, 1.0); a = np.median([simA.run(q, simA.Soil("x", g, 0, 33, 22, *n), .25, .002, line0=.5, psi0=R(30), bury=eye + .002)[:, 1].max() for n in FIT])
        add("whole anchor", f"fixed anchor, blade 152 x 152 mm, buried {HB * 152:.0f} mm deep, loose dry sand, highest pull in 25 cm", m, r["T"].max(), a, ours=r2["T"].max())


def verdict(x): f = max(x, 1 / x); return "within 1.5" if f <= 1.5 else "within 2" if f <= 2 else "worse"


if __name__ == "__main__":
    plates(); anchors(); out = []; say = lambda s: (print(s), out.append(s)); say("measured by others, our two sums, sum / measured: over 1 = our sum is too hopeful"); last = ""
    for g, n, m, c, a, s, o in sorted(rows, key=lambda r: [q[0] for q in rows].index(r[0])):
        if g != last: say(f"\n{g.upper()}"); last = g
        say(f"  {n:108s} {m:6.1f} N | C {c:6.1f} {c / m:5.2f} {verdict(c / m):10s} | A {a:6.1f} {a / m:5.2f} {verdict(a / m):10s} {s}" + (f"C with 33 degrees: {o:.0f} N, {o / m:.2f}" if o else ""))
    say("")
    for t, q in [(g, [r for r in rows if r[0] == g]) for g in dict.fromkeys(r[0] for r in rows)] + [("all that neither sum had seen", [r for r in rows if not r[5]]), ("the same, only pulled level", [r for r in rows if not r[5] and "slanting" not in r[0]])]:
        for nm, i in (("C", 3), ("A", 4)): v = np.array([r[i] / r[2] for r in q]); say(f"{t}, sum {nm}: middle {np.nanmedian(v):.2f}, {np.nanmin(v):.2f} to {np.nanmax(v):.2f}; within 1.5: {sum(verdict(x) == 'within 1.5' for x in v)}, within 2: {sum(verdict(x) != 'worse' for x in v)} of {len(v)}")
    open(H + "/scoop_exam.txt", "w").write("\n".join(out) + "\n")
