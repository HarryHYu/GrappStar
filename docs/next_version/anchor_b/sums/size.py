"""Which screw is best for one small motor? Sweep of thread width, depth and threaded length.
Turning force two ways: skin (shear on the thread's outer cylinder, plus the smooth shaft) and energy (advance work + thread sliding).
Pull-in check: grip of the thread against the push the point needs. Run: python size.py (under a minute)"""
import json, os, itertools
from hold import *
CORE = .008                                    # smooth shaft incl. sleeve
MED = {"dry sand": dict(c=0., phi=34., g=15.8e3, qc=.15e6), "damp sand": dict(c=1200., phi=35., g=17e3, qc=.3e6), "dug bed": dict(c=2000., phi=28., g=12.5e3, qc=.2e6),
       "settled loam": dict(c=5500., phi=30., g=16e3, qc=.6e6), "firm lawn": dict(c=12000., phi=32., g=16.5e3, qc=1.5e6)}   # qc: hardness for a point, GUESSED (SOIL_CHECK 4.3 for bed and lawn)
def tau(so, z, rem): return rem * .8 * so["c"] + so["g"] * z * math.tan(R(so["phi"])) * (.5 if so["c"] == 0 else .6)
def torque(so, L, D, Lt, sl=1., rem=.75, spike=.025):
    """thread occupies [L - spike - Lt, L - spike] counted from the surface"""
    b = L - spike; a = max(0, b - Lt); t = tau(so, (a + b) / 2 * sl, rem) * math.pi * D ** 2 * max(0, b - a) / 2
    return t + tau(so, a / 2 * sl, rem * .5) * math.pi * CORE ** 2 * a / 2 + tau(so, L * sl, 1) * math.pi * .006 ** 2 * min(spike, L) / 2
def grip(so, L, D, Lt, sl=1., rem=.75, spike=.025):
    b = L - spike; a = max(0, b - Lt); return tau(so, (a + b) / 2 * sl, rem) * math.pi * D * max(0, b - a)
def push(so, L, D, core=.007): return so["qc"] * (math.pi * core ** 2 / 4 * .5 + (D - core) / 2 * .0012)   # turning halves the point's need (sources: 60 to 80 % less); plus the cutting edge of the thread, 1.2 mm thick
def torque2(so, L, D, Lt, sl=1., pitch=.010):
    """second way: energy for one turn = push x pitch + sliding on both thread faces under the soil's pressure"""
    F = push(so, L, D); z = (L - .025 - Lt / 2) * sl; b = L - .025; a = max(0, b - Lt); n = (b - a) / pitch
    face = math.pi * (D ** 2 - .008 ** 2) / 4; sig = so["g"] * z * 3 + F / max(n * face, 1e-9); shear = sig * math.tan(R(.67 * so["phi"])) + .4 * so["c"]
    slide = 2 * n * face * shear * 2 * math.pi * (D + .008) / 4; rim = tau(so, z, .75) * math.pi * D * .0012 * n * math.pi * D * 2   # rim of the thread
    core = tau(so, z, .5) * math.pi * .008 * (b - a) * math.pi * .008
    return (F * pitch + slide + rim + core) / (2 * math.pi)
def reach(so, D, Lt, Lmax, Tmax, sl=1., rem=.75):
    L = Lmax
    while L > .03 and torque(so, L, D, Lt, sl, rem) > Tmax: L -= .002
    return L
def wf(D, Lt, L, spike=.025): return lambda s: D if L - spike - Lt <= s <= L - spike else (.006 if s > L - spike else CORE)
def job(a):
    D, L, Lt, cl, lean = a; q = []
    v = (L, wf(D, Lt, L), lean, 0, 1); f = []
    for so, kw in draws(cl, 10): f.append(math.sqrt(way_a(so, *v[:4], kw["rope_up"]) * way_b(so, *v[:4], kw["rope_up"])))
    return a, float(np.median(f))
if __name__ == "__main__":
    from multiprocessing import Pool
    G = [(D, L, Lt, cl, 110) for D in (.012, .016, .020, .028) for L in (.13, .17, .21) for Lt in (.06, .10, L - .025) for cl in ("dry firm sand", "settled moist loam")]
    with Pool() as p: r = dict(p.imap_unordered(job, G, chunksize=2))
    print("lean 20 deg to the rover, tied at the ground. hold N sand / loam; torque N m loam skin / energy; grip / push N in loam, in sand")
    for D, L, Lt in sorted({k[:3] for k in r}):
        s, m = MED["dry sand"], MED["settled loam"]
        print(f"D {D*1e3:.0f} L {L*1e3:.0f} thread {Lt*1e3:3.0f}: {r[D,L,Lt,'dry firm sand',110]:5.0f} / {r[D,L,Lt,'settled moist loam',110]:4.0f}   T {torque(m,L,D,Lt):.2f} / {torque2(m,L,D,Lt):.2f}   loam {grip(m,L,D,Lt):3.0f}/{push(m,L,D):.0f}  sand {grip(s,L,D,Lt):.1f}/{push(s,L,D):.1f}")
