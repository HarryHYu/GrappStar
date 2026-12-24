"""What becomes of our decisions if the LOW sum is the right one?   python3 low_end.py > low_end.txt   (about 3 minutes, needs numpy, scipy, trimesh)
Every garden number of ours comes from the high sum (Brinch Hansen). The low one is Broms, both in kedge/soil/stick.py. Here the older programs run again with the low sum in place of the
high one: same drawn soils, same depths, nothing else moved. The guesses that were fixed before the tests stay as they are. CALCULATED, nothing measured by us."""
import math, os, sys
import numpy as np
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, ".."); T = os.path.join(H, "../../..")
sys.path[:0] = [os.path.join(N, p) for p in ("which_way", "set_before/hold_checked", "set_before/machine", "drill_bite/pull_there")] + [os.path.join(T, "kedge/soil")]
import stick as K
G = 9.81; hansen = K.stick; pct = lambda v, x: 100 * float(np.mean(np.asarray(v) >= x))
def low(L, w, c, ph, g, f="hansen", e=0., n=40, de=0.): return hansen(L, w, c, ph, g, "broms", e, n, de)
low_11 = lambda *a, **k: low(*a, **k) / 1.1                 # the older programs multiply by 1.1, that is the fit of the HIGH sum

def tree():
    import new_numbers as NN, places, today, one_rule
    keep, printed = NN.stick, dict(today.Z)
    try:
        high = places.table(); ok = np.allclose(high, printed["main"]); NN.stick = low_11; lo, bed = places.table(), places.table(12, "dug bed")
    finally: NN.stick = keep
    assert ok and np.allclose(high[:, 4::3], lo[:, 4::3])       # the printed places come out again, and the depths are the same
    out = {}
    for name, z in (("high sum, as printed", printed), ("low sum", dict(printed, main=lo, wet=bed)), ("half of the places each", dict(printed, main=np.vstack([high, lo]), wet=np.vstack([printed["wet"], bed])))):
        today.Z = z
        for nm, a in (("2 kg", dict(kg=2)), ("3 kg", dict(kg=3)), ("5 kg", dict(kg=5)), ("3 kg, dug bed", dict(kg=3, soil="wet"))):
            y, w, e = one_rule.rule(**a); out[name, nm] = [y[0], y[1] + y[2], y[3], 100 * float((w["o_screw3"] >= 2).mean())]
    today.Z = printed; c = places.COL(68, "hand 0.9") + 2
    return out, {n: [float(np.median(v[:, c])) / G, pct(v[:, c], 24.5)] for n, v in (("high", high), ("low", lo))}

def hole():
    """screw in a hole knocked in before, as hole_attack.py: settled soil, 0.9 kg of push"""
    import holds as h, deeper as d
    i = [k for k, v in enumerate(d.V) if v[0].startswith("hole 6")][0]; out = {}
    for nm in ("settled loam", "dug bed"):
        S = [s for s, _ in h.mo.soils(nm, rng_q=h.mo.BOOKS[nm], N=d.N)]; L = np.concatenate([[x[0] for x in d.go((nm, i, .9 * G, w))[1]] for w in (0, 1)]) / 1e3
        for t, soft, lose in (("wall as strong as before", 1, 0), ("half of the stickiness, top 1 cm lost", .5, .01)):
            for n, f in (("high", hansen), ("low", low_11)):
                r = np.random.default_rng(3); v = [h.FIT * f(l - lose, .0115, s["c"] * soft, s["phi"], s["g"]) * h.lever(l) * math.exp(.22 * r.standard_normal()) / G for l, s in zip(L, S + S)]; out[nm, t, n] = [float(np.median(v)), pct(v, 2.5)]
    return out

def drill():
    """one drill pulled where it stopped: the table of PULL_IT_THERE, middle garden, loose top / firm top, kg at 2, 3, 5, 6 cm"""
    import pull as P
    keep = P.press; out = {}
    for n, f in (("high", None), ("low", lambda z, w, c, ph, g, _: keep(z, w, c, ph, g, "broms") / 1.1)):
        P.press = f or keep
        for g in ("settled loam", "dug bed"): v = [P.job((g, s))[1] for s in (0, 1)]; out[g, n] = [[min(float(np.median(a[:, t, k])) for a in v) / G if t == 0 else max(float(np.median(a[:, t, k])) for a in v) / G for k in (1, 2, 3, 4)] for t in (0, 1)]
    P.press = keep; return out

def stake():
    """set by hand 20 cm deep (docs/report/STAKE.md): middle soil, high and low sum, kg"""
    return {(w, k): [K.spread(k, .2, w, 160)[x][1] / G for x in ("hansen", "broms")] for w in (.006, .020) for k in ("sand_damp", "bed_dug", "loam_settled")}

def dart():
    """the leaning drills of the dart, all the way in, middle of the settled soil: the sum that was used, and the same with the low pressure"""
    import dart_hold as D
    s = dict(c=5500., phi=30., g=16e3, d=0.); return {m: D.hold(s, model=m)["T"] for m in ("low", "wedge", "hansen", "broms")}

def there():
    """the dart at the depth it really reaches (HOLD_THERE), second sum, and a steel peg 10 x 100 mm in the same soils, N"""
    import importlib.util as I; q = I.spec_from_file_location("hold_there", os.path.join(N, "drill_bite/hold_there/hold.py")); O = I.module_from_spec(q); q.loader.exec_module(O)      # another hold.py is loaded already
    keep, keep_stick = O.press, O.stick; out = {}
    for n in ("high", "low"):
        if n == "low": O.press = lambda z, w, c, ph, g, _: keep(z, w, c, ph, g, "broms") / 1.1; O.stick = low_11
        for g in ("settled loam", "dug bed"): v = O.job((g, 1))[2]; out[g, n] = [np.percentile(v[:, 1], (50, 10, 90)), float(np.median(v[:, 3]))]
    O.press, O.stick = keep, keep_stick; return out

def others():
    import cases; sys.modules.pop("predict", None); sys.path.insert(0, H); import two_sums as two
    q = [(k, *cases.both(k)) for k in cases.C if k[0] == "sticky and rubbing"]; r = {}
    for name, sel in (("tines 25 to 102 mm wide, 5 to 15 cm deep, 7 kinds (Swick 1984)", q[:7]), ("shafts 20 cm thick, 1.2 m deep, 20 in 5 soils (Helmers 1997)", q[7:])): r[name] = [min(k[2] / h for k, h, _ in sel), max(k[2] / h for k, h, _ in sel), min(k[2] / l for k, _, l in sel), max(k[2] / l for k, _, l in sel)]
    v = [(x / two.tine(w, "hansen"), x / two.tine(w, "broms")) for w, m in two.TINE["newton"].items() for x in m]; r["tines 10 and 51 mm wide, 15 cm deep, 2 kinds, 3 strengths (Manuwa and Ademosun 2007)"] = [min(a for a, _ in v), max(a for a, _ in v), min(b for _, b in v), max(b for _, b in v)]
    return r

if __name__ == "__main__":
    stops = there()                                          # first, because the drill of part 4 is set to another angle in the same module
    t, first = tree(); print("CALCULATED. High sum = as in all our papers, low sum = the same programs with the other pressure of the soil.\n\n1. WHICH MACHINE IS WORTH BUILDING, of 100 imagined places: small screw / scoop laid out by hand / none")
    for (n, k), y in t.items(): print(f"   {n:24s} {k:14s} {y[0]:3.0f} / {y[1]:3.0f} / {y[2]:3.0f}    the first three screws pass in {y[3]:.0f}")
    print("\n2. FIRST HOUR, long point, 0.9 kg of push, cord at the ground, settled soil: middle hold, places that hold 2.5 kg\n" + "\n".join(f"   {n} sum: {a:.1f} kg, {b:.0f} of 100" for n, (a, b) in first.items()))
    print("\n3. HOLE FIRST, 0.9 kg of push: middle hold, holds 2.5 kg"); [print(f"   {g:13s} {a:40s} {n:4s} sum: {v[0]:4.1f} kg, {v[1]:3.0f} of 100") for (g, a, n), v in hole().items()]
    print("\n4. ONE DRILL PULLED WHERE IT STOPPED, kg at 2 / 3 / 5 / 6 cm, middle garden"); [print(f"   {g:13s} {n:4s} sum: loose top " + " / ".join(f"{x:.1f}" for x in v[0]) + "   firm top " + " / ".join(f"{x:.1f}" for x in v[1])) for (g, n), v in drill().items()]
    print("\n5. STAKE SET BY HAND, 20 cm deep, middle soil, kg, high / low sum"); [print(f"   {1e3 * w:2.0f} mm, {k:13s} {v[0]:5.1f} / {v[1]:4.1f}") for (w, k), v in stake().items()]
    print("\n6. THE DART, all the way in, one middle settled soil, N: " + ", ".join(f"{n} {v:.0f}" for n, v in (lambda d: (("sum we used", d["low"]), ("low sum (Broms)", d["broms"]), ("high sum upright", d["hansen"])))(dart())))
    print("\n7. THE DART WHERE IT STOPS, second sum, N, middle (8 of 10 soils); beside it a steel peg 10 mm thick, 10 cm deep"); [print(f"   {g:13s} {n:4s} sum: {v[0][0]:.0f} ({v[0][1]:.0f} to {v[0][2]:.0f}); peg {v[1]:.0f}") for (g, n), v in stops.items()]
    print("\n8. MEASURED BY OTHERS in soil that sticks and rubs, divided by our sums. 1 = fits"); [print(f"   {n}: high sum {v[0]:.1f} to {v[1]:.1f}, low sum {v[2]:.1f} to {v[3]:.1f}") for n, v in others().items()]
